"""Traffic analyzer using Wayback Machine"""
import requests
from datetime import datetime
import logging
from typing import Dict
import config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TrafficAnalyzer:
    """Analyze previous traffic using Wayback Machine and other sources"""

    def __init__(self):
        self.wayback_api = "https://archive.org/wayback/available"
        self.session = requests.Session()
        self.session.headers.update({'User-Agent': config.USER_AGENT})

    def analyze_traffic(self, domain: str) -> Dict:
        """
        Analyze historical traffic for domain
        Returns estimated traffic and historical data
        """
        result = {
            'has_history': False,
            'snapshots': 0,
            'first_seen': None,
            'last_seen': None,
            'estimated_monthly_traffic': 0,
            'traffic_score': 0
        }

        try:
            # Check Wayback Machine
            wayback_data = self._check_wayback(domain)
            result.update(wayback_data)

            # Estimate traffic based on historical presence
            if result['has_history']:
                result['estimated_monthly_traffic'] = self._estimate_traffic(result)
                result['traffic_score'] = self._calculate_traffic_score(result)

        except Exception as e:
            logger.warning(f"Error analyzing traffic for {domain}: {e}")

        return result

    def _check_wayback(self, domain: str) -> Dict:
        """
        Check Wayback Machine for domain history
        """
        try:
            # Check if domain has been archived
            url = f"http://{domain}"
            response = self.session.get(
                self.wayback_api,
                params={'url': url},
                timeout=10
            )

            if response.status_code == 200:
                data = response.json()

                if data.get('archived_snapshots'):
                    closest = data['archived_snapshots'].get('closest', {})

                    if closest:
                        # Get snapshot count via CDX API
                        snapshots = self._get_snapshot_count(domain)

                        return {
                            'has_history': True,
                            'snapshots': snapshots,
                            'last_seen': closest.get('timestamp', ''),
                            'wayback_url': closest.get('url', '')
                        }

        except Exception as e:
            logger.debug(f"Wayback check failed for {domain}: {e}")

        return {
            'has_history': False,
            'snapshots': 0
        }

    def _get_snapshot_count(self, domain: str) -> int:
        """
        Get number of snapshots from Wayback Machine CDX API
        """
        try:
            cdx_url = "https://web.archive.org/cdx/search/cdx"
            params = {
                'url': domain,
                'output': 'json',
                'limit': 1000,
                'fl': 'timestamp'
            }

            response = self.session.get(cdx_url, params=params, timeout=10)

            if response.status_code == 200:
                data = response.json()
                # First item is header
                return max(0, len(data) - 1)

        except Exception as e:
            logger.debug(f"CDX API error: {e}")

        return 0

    def _estimate_traffic(self, history: Dict) -> int:
        """
        Estimate monthly traffic based on historical data
        This is a rough heuristic - not actual traffic data
        """
        if not history['has_history']:
            return 0

        # More snapshots suggests more active site
        snapshots = history.get('snapshots', 0)

        if snapshots > 1000:
            # Very active site
            estimated = 50000
        elif snapshots > 500:
            # Active site
            estimated = 20000
        elif snapshots > 100:
            # Moderate activity
            estimated = 5000
        elif snapshots > 10:
            # Some activity
            estimated = 1000
        else:
            # Minimal activity
            estimated = 100

        return estimated

    def _calculate_traffic_score(self, history: Dict) -> float:
        """
        Calculate traffic score (0-100) based on historical data
        """
        if not history['has_history']:
            return 0

        traffic = history.get('estimated_monthly_traffic', 0)
        snapshots = history.get('snapshots', 0)

        # Base score on traffic
        if traffic >= 50000:
            traffic_score = 100
        elif traffic >= 20000:
            traffic_score = 80
        elif traffic >= 5000:
            traffic_score = 60
        elif traffic >= 1000:
            traffic_score = 40
        else:
            traffic_score = 20

        # Bonus for many snapshots (indicates long-term value)
        if snapshots > 500:
            traffic_score = min(100, traffic_score + 20)
        elif snapshots > 100:
            traffic_score = min(100, traffic_score + 10)

        return traffic_score


class SimilarWebAnalyzer:
    """
    Alternative: Use SimilarWeb API for traffic data
    Requires API key
    """

    def __init__(self, api_key: str = None):
        self.api_key = api_key
        self.base_url = "https://api.similarweb.com/v1"

    def get_traffic(self, domain: str) -> Dict:
        """
        Get traffic data from SimilarWeb
        Note: Requires paid API subscription
        """
        if not self.api_key:
            return {'error': 'API key required'}

        # Implementation would go here
        # For now, placeholder
        return {
            'monthly_visits': 0,
            'error': 'Not implemented - requires API subscription'
        }
