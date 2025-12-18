"""
Strategy Pattern - Different pricing calculation strategies

Open/Closed Principle: New pricing strategies can be added without modifying existing code
Dependency Inversion Principle: High-level modules depend on PricingStrategy abstraction
"""
from abc import ABC, abstractmethod
from typing import List, Dict, Optional


class PricingStrategy(ABC):
    """
    Abstract pricing strategy - Strategy Pattern
    
    Defines interface for different pricing calculation algorithms
    """
    
    @abstractmethod
    def calculate(self, base_price: float, nights: int, services: Optional[List[Dict]] = None) -> float:
        """Calculate total price based on strategy"""
        pass

class StandardPricingStrategy(PricingStrategy):
    """
    Standard pricing strategy - no discounts
    
    Single Responsibility: Calculates standard pricing without any discounts
    """
    
    def calculate(self, base_price: float, nights: int, services: Optional[List[Dict]] = None) -> float:
        """Calculate standard price: (base_price * nights) + services"""
        room_total = base_price * nights
        services_total = sum(
            service.get('price', 0) * service.get('quantity', 1) 
            for service in (services or [])
        )
        return room_total + services_total

class LongStayPricingStrategy(PricingStrategy):
    """
    Long stay pricing strategy - 10% discount for stays >= 7 nights
    
    Single Responsibility: Applies long-stay discount to room pricing
    """
    
    def calculate(self, base_price: float, nights: int, services: Optional[List[Dict]] = None) -> float:
        """Calculate price with long stay discount (10% off for 7+ nights)"""
        room_total = base_price * nights
        if nights >= 7:
            room_total *= 0.9  # 10% discount
        services_total = sum(
            service.get('price', 0) * service.get('quantity', 1) 
            for service in (services or [])
        )
        return room_total + services_total

class BonusPointsPricingStrategy(PricingStrategy):
    """
    Bonus points pricing strategy - applies bonus points as discount
    
    Single Responsibility: Applies bonus points discount (1 point = 0.01 currency)
    Maximum discount: 50% of total price
    """
    
    def __init__(self, bonus_points: int = 0):
        self.bonus_points = bonus_points
    
    def calculate(self, base_price: float, nights: int, services: Optional[List[Dict]] = None) -> float:
        """Calculate price with bonus points discount"""
        room_total = base_price * nights
        services_total = sum(
            service.get('price', 0) * service.get('quantity', 1) 
            for service in (services or [])
        )
        total = room_total + services_total
        
        # Apply bonus points discount (max 50% of total)
        discount = min(self.bonus_points * 0.01, total * 0.5)
        return max(0, total - discount)

class CompositePricingStrategy(PricingStrategy):
    """
    Composite Strategy Pattern - combines multiple pricing strategies
    
    Single Responsibility: Orchestrates multiple pricing strategies
    Applies discounts in order: long stay -> bonus points
    """
    
    def __init__(self, strategies: List[PricingStrategy]):
        self.strategies = strategies
    
    def calculate(self, base_price: float, nights: int, services: Optional[List[Dict]] = None) -> float:
        """
        Calculate price by applying all applicable discounts
        
        Order of application:
        1. Long stay discount (applied to room portion)
        2. Bonus points discount (applied to final total)
        """
        # Base calculation
        room_total = base_price * nights
        services_total = sum(
            service.get('price', 0) * service.get('quantity', 1) 
            for service in (services or [])
        )
        total = room_total + services_total
        
        # Apply long stay discount to room portion
        long_stay_strategy = next(
            (s for s in self.strategies if isinstance(s, LongStayPricingStrategy)), 
            None
        )
        if long_stay_strategy and nights >= 7:
            room_total *= 0.9  # 10% discount on room
            total = room_total + services_total
        
        # Apply bonus points discount to final total
        bonus_strategy = next(
            (s for s in self.strategies if isinstance(s, BonusPointsPricingStrategy)), 
            None
        )
        if bonus_strategy:
            discount = min(bonus_strategy.bonus_points * 0.01, total * 0.5)
            total = max(0, total - discount)
        
        return total


class PricingContext:
    """
    Context for pricing strategy - Strategy Pattern
    
    Single Responsibility: Manages pricing strategy selection and execution
    Dependency Inversion: Depends on PricingStrategy abstraction
    """
    
    def __init__(self, strategy: Optional[PricingStrategy] = None):
        self._strategy = strategy or StandardPricingStrategy()
    
    def set_strategy(self, strategy: PricingStrategy) -> None:
        """Change pricing strategy"""
        self._strategy = strategy
    
    def set_composite_strategy(self, strategies: List[PricingStrategy]) -> None:
        """Set composite strategy combining multiple strategies"""
        self._strategy = CompositePricingStrategy(strategies)
    
    def calculate_price(self, base_price: float, nights: int, 
                       services: Optional[List[Dict]] = None) -> float:
        """Calculate price using current strategy"""
        return self._strategy.calculate(base_price, nights, services)

