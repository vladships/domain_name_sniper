"""Domain valuation algorithm"""
import logging
from typing import Dict
import config
from .trademark_checker import TrademarkChecker
from .brandability import BrandabilityAnalyzer
from .traffic_analyzer import TrafficAnalyzer
from ..scrapers.expiring_domains import BacklinkChecker

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DomainValuator:
    """Comprehensive domain valuation engine"""

    def __init__(self):
        self.trademark_checker = TrademarkChecker()
        self.brandability_analyzer = BrandabilityAnalyzer()
        self.traffic_analyzer = TrafficAnalyzer()
        self.backlink_checker = BacklinkChecker()

    def evaluate(self, domain_name: str, expiry_date: str = None) -> Dict:
        """
        Comprehensive domain evaluation
        Returns complete analysis with score and value estimate
        """
        logger.info(f"Evaluating domain: {domain_name}")

        # Initialize result
        result = {
            'domain_name': domain_name,
            'expiry_date': expiry_date,
            'score': 0,
            'category': '',
            'analysis': {},
            'estimated_value': {'min': 0, 'max': 0},
            'recommendation': ''
        }

        try:
            # Run all analyses
            analysis = {
                'length': self._analyze_length(domain_name),
                'keywords': self._analyze_keywords(domain_name),
                'brandability': self.brandability_analyzer.analyze(domain_name),
                'trademark': self.trademark_checker.check_trademark(domain_name),
                'traffic': self.traffic_analyzer.analyze_traffic(domain_name),
                'backlinks': self._analyze_backlinks(domain_name),
                'extension': self._analyze_extension(domain_name)
            }

            result['analysis'] = analysis

            # Calculate overall score
            score = self._calculate_score(analysis)
            result['score'] = round(score, 2)

            # Determine category
            result['category'] = self._get_category(score)

            # Estimate value
            result['estimated_value'] = self._estimate_value(score, analysis)

            # Generate recommendation
            result['recommendation'] = self._generate_recommendation(result)

        except Exception as e:
            logger.error(f"Error evaluating {domain_name}: {e}")
            result['error'] = str(e)

        return result

    def _analyze_length(self, domain_name: str) -> Dict:
        """Analyze domain length (shorter is better)"""
        name = domain_name.split('.')[0]
        length = len(name)

        # Scoring based on length
        if length <= 5:
            score = 100
            rating = 'Excellent'
        elif length <= 7:
            score = 90
            rating = 'Very good'
        elif length <= 10:
            score = 75
            rating = 'Good'
        elif length <= 15:
            score = 50
            rating = 'Average'
        else:
            score = 25
            rating = 'Poor'

        return {
            'length': length,
            'score': score,
            'rating': rating
        }

    def _analyze_keywords(self, domain_name: str) -> Dict:
        """Analyze keyword/SEO value"""
        name = domain_name.split('.')[0].lower()

        found_keywords = []
        keyword_score = 0

        # Check for premium keywords
        for keyword in config.PREMIUM_KEYWORDS:
            if keyword in name:
                found_keywords.append(keyword)

        # Score based on premium keywords
        if len(found_keywords) >= 2:
            keyword_score = 100
        elif len(found_keywords) == 1:
            keyword_score = 80
        else:
            # Check for word-like structure
            if self._has_dictionary_words(name):
                keyword_score = 60
            else:
                keyword_score = 30

        return {
            'keywords_found': found_keywords,
            'score': keyword_score,
            'has_premium_keywords': len(found_keywords) > 0
        }

    def _analyze_backlinks(self, domain_name: str) -> Dict:
        """Analyze backlinks"""
        backlink_count = self.backlink_checker.get_backlink_count(domain_name)

        # Score based on backlinks
        if backlink_count > 1000:
            score = 100
        elif backlink_count > 500:
            score = 80
        elif backlink_count > 100:
            score = 60
        elif backlink_count > 50:
            score = 40
        else:
            score = 20

        return {
            'count': backlink_count,
            'score': score
        }

    def _analyze_extension(self, domain_name: str) -> Dict:
        """.com is the most valuable"""
        extension = domain_name.split('.')[-1].lower()

        extension_scores = {
            'com': 100,
            'net': 70,
            'org': 70,
            'io': 80,
            'ai': 85,
            'co': 75,
        }

        score = extension_scores.get(extension, 50)

        return {
            'extension': extension,
            'score': score,
            'is_com': extension == 'com'
        }

    def _calculate_score(self, analysis: Dict) -> float:
        """
        Calculate weighted overall score (0-100)
        Using weights from config
        """
        scores = {
            'length': analysis['length']['score'],
            'keywords': analysis['keywords']['score'],
            'brandability': analysis['brandability']['score'],
            'traffic': analysis['traffic'].get('traffic_score', 0),
            'backlinks': analysis['backlinks']['score'],
            'extension': analysis['extension']['score']
        }

        # Apply weights
        weighted_score = sum(
            scores[key] * config.WEIGHTS[key]
            for key in scores.keys()
        )

        # Penalty for trademark conflicts
        if analysis['trademark']['has_conflict']:
            weighted_score *= 0.5  # 50% penalty

        return min(100, max(0, weighted_score))

    def _get_category(self, score: float) -> str:
        """Get category based on score"""
        if score >= config.SCORE_BUY_IMMEDIATELY:
            return "Buy immediately"
        elif score >= config.SCORE_STRONG_OPPORTUNITY:
            return "Strong opportunity"
        elif score >= config.SCORE_MAYBE:
            return "Maybe"
        else:
            return "Pass"

    def _estimate_value(self, score: float, analysis: Dict) -> Dict:
        """
        Estimate domain value in USD
        Based on scoring and market data
        """
        # Base value on score
        if score >= 90:
            base_min = 10000
            base_max = 50000
        elif score >= 80:
            base_min = 5000
            base_max = 20000
        elif score >= 70:
            base_min = 2000
            base_max = 10000
        elif score >= 60:
            base_min = 1000
            base_max = 5000
        elif score >= 50:
            base_min = 500
            base_max = 2000
        else:
            base_min = 100
            base_max = 500

        # Adjustments based on specific factors

        # Premium keywords boost
        if analysis['keywords']['has_premium_keywords']:
            multiplier = 1.5
            base_min = int(base_min * multiplier)
            base_max = int(base_max * multiplier)

        # Short domain boost
        if analysis['length']['length'] <= 5:
            multiplier = 2.0
            base_min = int(base_min * multiplier)
            base_max = int(base_max * multiplier)

        # Traffic boost
        if analysis['traffic'].get('estimated_monthly_traffic', 0) > 10000:
            multiplier = 1.5
            base_min = int(base_min * multiplier)
            base_max = int(base_max * multiplier)

        # Trademark penalty
        if analysis['trademark']['has_conflict']:
            base_min = int(base_min * 0.3)
            base_max = int(base_max * 0.3)

        return {
            'min': base_min,
            'max': base_max,
            'currency': 'USD'
        }

    def _generate_recommendation(self, result: Dict) -> str:
        """Generate human-readable recommendation"""
        domain = result['domain_name']
        score = result['score']
        category = result['category']
        value = result['estimated_value']
        analysis = result['analysis']

        parts = [f"{domain}"]

        # Add expiry info
        if result.get('expiry_date'):
            parts.append(f"expires {result['expiry_date']}")

        # Add trademark info
        if analysis['trademark']['has_conflict']:
            parts.append("⚠️ TRADEMARK CONFLICT")
        else:
            parts.append("No trademarks")

        # Add value estimate
        parts.append(f"Est. value: ${value['min']:,}-${value['max']:,}")

        # Add traffic if significant
        traffic = analysis['traffic'].get('estimated_monthly_traffic', 0)
        if traffic > 1000:
            parts.append(f"Previous traffic: {traffic:,}/month")

        # Add score and category
        parts.append(f"Score: {score}/100 ({category})")

        return " | ".join(parts)

    def _has_dictionary_words(self, text: str) -> bool:
        """Check if text contains common English patterns"""
        # Simple heuristic - check for vowel patterns
        vowels = 'aeiou'
        has_vowels = any(v in text for v in vowels)
        has_consonants = any(c.isalpha() and c not in vowels for c in text)
        return has_vowels and has_consonants
