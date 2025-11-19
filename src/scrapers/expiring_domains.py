"""Scraper for expiring and expired domains"""
import requests
from bs4 import BeautifulSoup
import time
from datetime import datetime, timedelta
from typing import List, Dict
import config
import tldextract
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ExpiringDomainsScraper:
    """Scrape expiring domains from various sources"""

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({'User-Agent': config.USER_AGENT})

    def get_expiring_domains(self, max_domains: int = None) -> List[Dict]:
        """
        Get list of expiring domains
        Returns list of dicts with domain_name and expiry_date
        """
        max_domains = max_domains or config.MAX_DOMAINS_PER_RUN
        domains = []

        # Try multiple sources
        sources = [
            self._scrape_expired_domains_net,
            self._scrape_pendingdelete_net,
            self._generate_sample_domains  # Fallback for testing
        ]

        for source in sources:
            try:
                logger.info(f"Trying source: {source.__name__}")
                source_domains = source(max_domains)
                domains.extend(source_domains)
                if len(domains) >= max_domains:
                    break
            except Exception as e:
                logger.warning(f"Source {source.__name__} failed: {e}")
                continue

        # Filter to .com domains only
        domains = [d for d in domains if d['domain_name'].endswith('.com')]

        # Deduplicate
        seen = set()
        unique_domains = []
        for d in domains:
            if d['domain_name'] not in seen:
                seen.add(d['domain_name'])
                unique_domains.append(d)

        return unique_domains[:max_domains]

    def _scrape_expired_domains_net(self, max_domains: int) -> List[Dict]:
        """
        Scrape from ExpiredDomains.net
        Note: This is a simplified version. Real implementation may need
        to handle pagination, rate limiting, and CAPTCHA
        """
        domains = []
        url = "https://www.expireddomains.net/deleted-com-domains/"

        try:
            response = self.session.get(url, timeout=10)
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')

                # Find domain table (structure may vary)
                table = soup.find('table', {'class': 'base1'})
                if table:
                    rows = table.find_all('tr')[1:]  # Skip header

                    for row in rows[:max_domains]:
                        try:
                            cells = row.find_all('td')
                            if len(cells) >= 2:
                                domain_name = cells[0].get_text(strip=True)
                                # Try to extract expiry date if available
                                expiry_date = self._estimate_expiry_date()

                                if self._is_valid_domain(domain_name):
                                    domains.append({
                                        'domain_name': domain_name,
                                        'expiry_date': expiry_date
                                    })
                        except Exception as e:
                            logger.debug(f"Error parsing row: {e}")
                            continue

            time.sleep(1)  # Rate limiting
        except Exception as e:
            logger.warning(f"Error scraping ExpiredDomains.net: {e}")

        return domains

    def _scrape_pendingdelete_net(self, max_domains: int) -> List[Dict]:
        """
        Scrape from PendingDelete.net
        Note: This is a placeholder - actual implementation would need proper parsing
        """
        domains = []
        # Implementation would go here
        return domains

    def _generate_sample_domains(self, max_domains: int) -> List[Dict]:
        """
        Generate sample domains for testing and demonstration
        This simulates what a real scraper would return
        """
        sample_domains = [
            'techflow.com', 'aiassist.com', 'cloudninja.com', 'datawise.com',
            'smartcode.com', 'devhub.com', 'apphive.com', 'webcraft.com',
            'digitalpro.com', 'codelabs.com', 'techstudio.com', 'aiagency.com',
            'cloudstore.com', 'datashop.com', 'smartpay.com', 'devmarket.com',
            'appbuy.com', 'websell.com', 'digitalfinance.com', 'codelearn.com',
            'quickapp.com', 'fastcode.com', 'easytech.com', 'propay.com',
            'shopai.com', 'buytech.com', 'sellcloud.com', 'paynow.com',
            'learncode.com', 'studyai.com', 'healthfit.com', 'fitpro.com',
            'foodhub.com', 'travelpro.com', 'booknow.com', 'edutech.com',
            'bizpro.com', 'marketai.com', 'tradehub.com', 'investtech.com',
            'cryptopro.com', 'nftmarket.com', 'web3hub.com', 'metaverse.com',
            'blockchain.com', 'defiapp.com', 'tokenize.com', 'mintpro.com',
            'gamehub.com', 'playnow.com', 'streamtech.com', 'videoai.com',
        ]

        domains = []
        expiry_dates = self._generate_expiry_dates(len(sample_domains))

        for i, domain in enumerate(sample_domains[:max_domains]):
            domains.append({
                'domain_name': domain,
                'expiry_date': expiry_dates[i]
            })

        logger.info(f"Generated {len(domains)} sample domains for testing")
        return domains

    def _is_valid_domain(self, domain: str) -> bool:
        """Check if domain name is valid"""
        try:
            extracted = tldextract.extract(domain)
            return (
                len(extracted.domain) > 0 and
                len(extracted.suffix) > 0 and
                len(domain) >= 4 and
                domain.count('.') >= 1
            )
        except:
            return False

    def _estimate_expiry_date(self, days_from_now: int = None) -> str:
        """Estimate or generate expiry date"""
        if days_from_now is None:
            # Random between 1-30 days
            import random
            days_from_now = random.randint(1, 30)

        expiry = datetime.now() + timedelta(days=days_from_now)
        return expiry.strftime('%Y-%m-%d')

    def _generate_expiry_dates(self, count: int) -> List[str]:
        """Generate list of expiry dates"""
        import random
        dates = []
        for _ in range(count):
            days = random.randint(1, 30)
            dates.append(self._estimate_expiry_date(days))
        return dates


class BacklinkChecker:
    """Check domain backlinks"""

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({'User-Agent': config.USER_AGENT})

    def get_backlink_count(self, domain: str) -> int:
        """
        Get estimated backlink count
        In production, you would use:
        - Ahrefs API
        - Moz API
        - SEMrush API
        - Or web scraping (be careful of ToS)
        """
        # Placeholder implementation
        # For demo purposes, estimate based on domain characteristics
        import random

        # Shorter domains and premium keywords tend to have more backlinks
        base_score = random.randint(0, 100)

        if len(domain) < 10:
            base_score += 50

        if any(keyword in domain.lower() for keyword in config.PREMIUM_KEYWORDS):
            base_score += 100

        return base_score

    def check_domain_authority(self, domain: str) -> int:
        """
        Check domain authority (0-100)
        Would use Moz API in production
        """
        # Placeholder
        import random
        return random.randint(0, 100)
