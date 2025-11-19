"""Namecheap API integration for domain registration"""
import requests
import logging
from typing import Dict, Optional
import config
from xml.etree import ElementTree as ET

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class NamecheapAPI:
    """
    Namecheap API client for domain operations
    API Documentation: https://www.namecheap.com/support/api/intro/
    """

    def __init__(self):
        self.api_user = config.NAMECHEAP_API_USER
        self.api_key = config.NAMECHEAP_API_KEY
        self.username = config.NAMECHEAP_USERNAME
        self.client_ip = config.NAMECHEAP_CLIENT_IP

        # Namecheap API endpoints
        self.base_url = "https://api.namecheap.com/xml.response"
        self.sandbox_url = "https://api.sandbox.namecheap.com/xml.response"

        # Use sandbox for testing
        self.use_sandbox = True

    def check_availability(self, domain: str) -> Dict:
        """
        Check if domain is available for registration
        """
        try:
            params = self._get_base_params()
            params.update({
                'Command': 'namecheap.domains.check',
                'DomainList': domain
            })

            url = self.sandbox_url if self.use_sandbox else self.base_url
            response = requests.get(url, params=params, timeout=10)

            if response.status_code == 200:
                return self._parse_availability_response(response.text)
            else:
                return {
                    'available': False,
                    'error': f"API request failed: {response.status_code}"
                }

        except Exception as e:
            logger.error(f"Error checking availability for {domain}: {e}")
            return {
                'available': False,
                'error': str(e)
            }

    def register_domain(self, domain: str, years: int = 1) -> Dict:
        """
        Register a domain
        NOTE: This will actually register the domain and charge your account!
        Use with caution.
        """
        if not self._validate_config():
            return {
                'success': False,
                'error': 'Namecheap API not configured'
            }

        try:
            # First check if available
            availability = self.check_availability(domain)
            if not availability.get('available'):
                return {
                    'success': False,
                    'error': 'Domain not available'
                }

            params = self._get_base_params()
            params.update({
                'Command': 'namecheap.domains.create',
                'DomainName': domain,
                'Years': years,
                # Contact information - would need to be configured
                'AuxBillingFirstName': 'John',
                'AuxBillingLastName': 'Doe',
                'AuxBillingAddress1': '123 Main St',
                'AuxBillingCity': 'City',
                'AuxBillingStateProvince': 'State',
                'AuxBillingPostalCode': '12345',
                'AuxBillingCountry': 'US',
                'AuxBillingPhone': '+1.1234567890',
                'AuxBillingEmailAddress': 'email@example.com',
                # Same for tech, admin, registrant contacts
            })

            url = self.sandbox_url if self.use_sandbox else self.base_url

            logger.warning(f"Attempting to register domain: {domain}")
            response = requests.post(url, params=params, timeout=30)

            if response.status_code == 200:
                result = self._parse_registration_response(response.text)
                if result.get('success'):
                    logger.info(f"Successfully registered: {domain}")
                return result
            else:
                return {
                    'success': False,
                    'error': f"API request failed: {response.status_code}"
                }

        except Exception as e:
            logger.error(f"Error registering {domain}: {e}")
            return {
                'success': False,
                'error': str(e)
            }

    def get_pricing(self, domain: str) -> Dict:
        """
        Get pricing for domain registration
        """
        try:
            # Extract TLD
            tld = domain.split('.')[-1]

            params = self._get_base_params()
            params.update({
                'Command': 'namecheap.users.getPricing',
                'ProductType': 'DOMAIN',
                'ProductCategory': 'REGISTER',
                'ActionName': 'REGISTER',
            })

            url = self.sandbox_url if self.use_sandbox else self.base_url
            response = requests.get(url, params=params, timeout=10)

            if response.status_code == 200:
                return self._parse_pricing_response(response.text, tld)
            else:
                return {
                    'price': None,
                    'error': f"API request failed: {response.status_code}"
                }

        except Exception as e:
            logger.error(f"Error getting pricing: {e}")
            return {
                'price': None,
                'error': str(e)
            }

    def _get_base_params(self) -> Dict:
        """Get base parameters for all API requests"""
        return {
            'ApiUser': self.api_user,
            'ApiKey': self.api_key,
            'UserName': self.username,
            'ClientIp': self.client_ip,
        }

    def _validate_config(self) -> bool:
        """Check if API is properly configured"""
        return all([
            self.api_user,
            self.api_key,
            self.username,
            self.client_ip
        ])

    def _parse_availability_response(self, xml_response: str) -> Dict:
        """Parse XML response for domain availability"""
        try:
            root = ET.fromstring(xml_response)

            # Check for errors
            errors = root.findall('.//Errors/Error')
            if errors:
                error_msg = errors[0].text
                return {
                    'available': False,
                    'error': error_msg
                }

            # Parse domain check result
            domain_check = root.find('.//DomainCheckResult')
            if domain_check is not None:
                available = domain_check.get('Available', 'false').lower() == 'true'
                domain = domain_check.get('Domain', '')

                return {
                    'available': available,
                    'domain': domain,
                    'premium': domain_check.get('IsPremiumName', 'false').lower() == 'true'
                }

        except Exception as e:
            logger.error(f"Error parsing availability response: {e}")

        return {
            'available': False,
            'error': 'Failed to parse response'
        }

    def _parse_registration_response(self, xml_response: str) -> Dict:
        """Parse XML response for domain registration"""
        try:
            root = ET.fromstring(xml_response)

            # Check for errors
            errors = root.findall('.//Errors/Error')
            if errors:
                error_msg = errors[0].text
                return {
                    'success': False,
                    'error': error_msg
                }

            # Parse registration result
            domain_result = root.find('.//DomainCreateResult')
            if domain_result is not None:
                success = domain_result.get('Registered', 'false').lower() == 'true'
                domain = domain_result.get('Domain', '')

                return {
                    'success': success,
                    'domain': domain,
                    'transaction_id': domain_result.get('TransactionID', '')
                }

        except Exception as e:
            logger.error(f"Error parsing registration response: {e}")

        return {
            'success': False,
            'error': 'Failed to parse response'
        }

    def _parse_pricing_response(self, xml_response: str, tld: str) -> Dict:
        """Parse XML response for pricing"""
        try:
            root = ET.fromstring(xml_response)

            # Find pricing for the TLD
            for product in root.findall('.//ProductType[@Name="DOMAIN"]/ProductCategory/Product'):
                if product.get('Name', '').lower() == tld.lower():
                    price_elem = product.find('.//Price[@Duration="1"]')
                    if price_elem is not None:
                        return {
                            'price': float(price_elem.get('Price', 0)),
                            'currency': price_elem.get('Currency', 'USD'),
                            'duration': 1
                        }

        except Exception as e:
            logger.error(f"Error parsing pricing response: {e}")

        return {
            'price': None,
            'error': 'Pricing not found'
        }


class AutoRegistrar:
    """
    Automatic domain registration based on score threshold
    """

    def __init__(self):
        self.namecheap = NamecheapAPI()
        self.enabled = config.AUTO_REGISTER_ENABLED
        self.threshold = config.AUTO_REGISTER_THRESHOLD

    def should_auto_register(self, domain_data: Dict) -> bool:
        """Determine if domain should be auto-registered"""
        if not self.enabled:
            return False

        score = domain_data.get('score', 0)
        has_trademark = domain_data.get('analysis', {}).get('trademark', {}).get('has_conflict', False)

        return score >= self.threshold and not has_trademark

    def attempt_registration(self, domain_data: Dict) -> Dict:
        """
        Attempt to register domain if it meets criteria
        """
        domain = domain_data['domain_name']

        if not self.should_auto_register(domain_data):
            return {
                'registered': False,
                'reason': 'Does not meet auto-register criteria'
            }

        logger.info(f"Attempting auto-registration for {domain}")

        # Check availability
        availability = self.namecheap.check_availability(domain)
        if not availability.get('available'):
            return {
                'registered': False,
                'reason': 'Domain not available'
            }

        # Register domain
        result = self.namecheap.register_domain(domain)

        return {
            'registered': result.get('success', False),
            'details': result
        }
