"""Brandability analyzer for domain names"""
import re
from typing import Dict
import config


class BrandabilityAnalyzer:
    """Analyze how brandable a domain name is"""

    def __init__(self):
        # Vowels for pronounceability check
        self.vowels = set('aeiou')

        # Common word patterns that are brandable
        self.brandable_patterns = [
            r'^[a-z]{4,8}$',  # Short, simple words
            r'^[a-z]+ly$',  # Ends with 'ly'
            r'^[a-z]+ify$',  # Ends with 'ify'
            r'^[a-z]+able$',  # Ends with 'able'
        ]

        # Difficult letter combinations
        self.hard_combinations = ['xz', 'qz', 'zx', 'qq', 'zz', 'xq']

    def analyze(self, domain_name: str) -> Dict:
        """
        Analyze brandability of domain
        Returns score (0-100) and breakdown
        """
        # Remove extension
        name = domain_name.split('.')[0].lower()

        scores = {
            'pronounceability': self._check_pronounceability(name),
            'memorability': self._check_memorability(name),
            'simplicity': self._check_simplicity(name),
            'uniqueness': self._check_uniqueness(name),
        }

        # Calculate weighted average
        total_score = sum(scores.values()) / len(scores)

        return {
            'score': round(total_score, 2),
            'breakdown': scores,
            'is_brandable': total_score >= 60,
            'notes': self._generate_notes(name, scores)
        }

    def _check_pronounceability(self, name: str) -> float:
        """
        Check how easy it is to pronounce (0-100)
        Good balance of vowels and consonants
        """
        if not name:
            return 0

        # Count vowels
        vowel_count = sum(1 for c in name if c in self.vowels)
        vowel_ratio = vowel_count / len(name)

        # Ideal ratio is around 0.4 (40% vowels)
        if 0.3 <= vowel_ratio <= 0.5:
            score = 100
        elif 0.2 <= vowel_ratio <= 0.6:
            score = 80
        else:
            score = 50

        # Penalize hard combinations
        for combo in self.hard_combinations:
            if combo in name:
                score -= 20

        # Penalize too many consonants in a row
        max_consonants = self._max_consecutive_consonants(name)
        if max_consonants > 3:
            score -= (max_consonants - 3) * 10

        return max(0, min(100, score))

    def _check_memorability(self, name: str) -> float:
        """
        Check how memorable the name is (0-100)
        Shorter and simpler is more memorable
        """
        length = len(name)

        # Optimal length is 5-8 characters
        if 5 <= length <= 8:
            length_score = 100
        elif 4 <= length <= 10:
            length_score = 80
        elif length < 4:
            length_score = 60
        else:
            # Penalize for each character over 10
            length_score = max(0, 80 - (length - 10) * 5)

        # Bonus for repeated letters (like google, twitter)
        has_doubles = bool(re.search(r'(.)\1', name))
        double_bonus = 10 if has_doubles else 0

        # Check for patterns
        pattern_bonus = 0
        for pattern in self.brandable_patterns:
            if re.match(pattern, name):
                pattern_bonus = 15
                break

        return min(100, length_score + double_bonus + pattern_bonus)

    def _check_simplicity(self, name: str) -> float:
        """
        Check how simple the name is (0-100)
        No numbers, hyphens, or complex spelling
        """
        score = 100

        # Penalize numbers
        if any(c.isdigit() for c in name):
            score -= 30

        # Penalize hyphens
        if '-' in name:
            score -= 20

        # Penalize mixed case complexity
        if any(c.isupper() for c in name):
            score -= 10

        # Penalize uncommon letters
        uncommon = set('qxz')
        uncommon_count = sum(1 for c in name if c in uncommon)
        score -= uncommon_count * 10

        return max(0, score)

    def _check_uniqueness(self, name: str) -> float:
        """
        Check uniqueness/distinctiveness (0-100)
        Not a common word, but not too weird
        """
        # Common dictionary words
        common_words = {
            'test', 'demo', 'sample', 'example', 'temp', 'data',
            'info', 'site', 'web', 'page', 'home', 'main'
        }

        if name in common_words:
            return 30  # Too common

        # Very short or very long is less unique
        length = len(name)
        if length < 4:
            return 40
        elif length > 15:
            return 50

        # Check for creative combinations
        has_creative_suffix = any(name.endswith(suffix) for suffix in
                                 ['ify', 'ly', 'hub', 'lab', 'io', 'ai'])
        if has_creative_suffix:
            return 90

        # Default for normal names
        return 70

    def _max_consecutive_consonants(self, name: str) -> int:
        """Count maximum consecutive consonants"""
        max_count = 0
        current_count = 0

        for c in name:
            if c.isalpha() and c not in self.vowels:
                current_count += 1
                max_count = max(max_count, current_count)
            else:
                current_count = 0

        return max_count

    def _generate_notes(self, name: str, scores: Dict) -> str:
        """Generate human-readable notes about brandability"""
        notes = []

        if scores['pronounceability'] < 50:
            notes.append("Difficult to pronounce")
        if scores['memorability'] < 50:
            notes.append("Not very memorable")
        if scores['simplicity'] < 50:
            notes.append("Too complex")
        if scores['uniqueness'] > 80:
            notes.append("Highly unique")

        if len(name) <= 6:
            notes.append("Great length")
        elif len(name) > 12:
            notes.append("Too long")

        if not notes:
            notes.append("Well-balanced domain")

        return "; ".join(notes)
