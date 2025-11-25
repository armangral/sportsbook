from typing import Optional, Tuple


class OddsConverter:
    """Utility class for converting between odds formats."""
    
    @staticmethod
    def american_to_decimal(american: int) -> float:
        """Convert American odds to decimal."""
        if american > 0:
            return round(1 + (american / 100), 3)
        else:
            return round(1 + (100 / abs(american)), 3)
    
    @staticmethod
    def decimal_to_american(decimal: float) -> int:
        """Convert decimal odds to American."""
        if decimal >= 2.0:
            return int(round((decimal - 1) * 100))
        else:
            return int(round(-100 / (decimal - 1)))
    
    @staticmethod
    def fractional_to_decimal(numerator: int, denominator: int) -> float:
        """Convert fractional odds to decimal."""
        return round(1 + (numerator / denominator), 3)
    
    @staticmethod
    def decimal_to_fractional(decimal: float) -> Tuple[int, int]:
        """Convert decimal odds to fractional (approximate)."""
        from fractions import Fraction
        frac = Fraction(decimal - 1).limit_denominator(100)
        return frac.numerator, frac.denominator
    
    @staticmethod
    def decimal_to_probability(decimal: float) -> float:
        """Convert decimal odds to implied probability."""
        return round(100 / decimal, 2)
    
    @staticmethod
    def probability_to_decimal(probability: float) -> float:
        """Convert probability to decimal odds."""
        return round(100 / probability, 3)
    
    @staticmethod
    def parse_odds(odds_str: str) -> Optional[float]:
        """
        Parse any odds format string and return decimal odds.
        
        Supports:
        - American: +150, -110
        - Decimal: 1.50, 2.25
        - Fractional: 3/1, 11/10
        """
        odds_str = odds_str.strip()
        
        try:
            # American odds
            if odds_str.startswith('+') or odds_str.startswith('-'):
                return OddsConverter.american_to_decimal(int(odds_str))
            
            # Fractional odds
            if '/' in odds_str:
                parts = odds_str.split('/')
                return OddsConverter.fractional_to_decimal(int(parts[0]), int(parts[1]))
            
            # Decimal odds
            decimal = float(odds_str)
            if 1.0 <= decimal <= 1000:
                return decimal
                
        except (ValueError, ZeroDivisionError):
            pass
            
        return None
    
    @staticmethod
    def calculate_vig(odds_list: list) -> float:
        """
        Calculate the vigorish/juice from a list of decimal odds.
        
        Returns the overround percentage.
        """
        if not odds_list:
            return 0.0
            
        total_probability = sum(1 / odds for odds in odds_list if odds > 0)
        return round((total_probability - 1) * 100, 2)
