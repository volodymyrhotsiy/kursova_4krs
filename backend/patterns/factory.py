"""
Factory Pattern - Create objects based on type

Single Responsibility: Each factory handles creation of one entity type
Open/Closed Principle: New factory methods can be added without modifying existing code
"""
from typing import Optional
from models.room import Room
from models.service import Service


class RoomFactory:
    """
    Factory for creating Room objects - Factory Pattern
    
    Single Responsibility: Encapsulates room creation logic
    Provides predefined room configurations for different categories
    """
    
    @staticmethod
    def create(category: str, price_per_night: float, capacity: int, 
               amenities: Optional[str] = None, description: Optional[str] = None) -> Room:
        """Create a new Room instance with specified parameters"""
        room = Room(
            category=category,
            price_per_night=price_per_night,
            capacity=capacity,
            amenities=amenities,
            description=description,
            is_available=True
        )
        return room
    
    @staticmethod
    def create_economy(price_per_night: float, capacity: int) -> Room:
        """Create economy room with predefined amenities"""
        return RoomFactory.create(
            category='economy',
            price_per_night=price_per_night,
            capacity=capacity,
            amenities='WiFi, TV',
            description='Comfortable economy room'
        )
    
    @staticmethod
    def create_standard(price_per_night: float, capacity: int) -> Room:
        """Create standard room with predefined amenities"""
        return RoomFactory.create(
            category='standard',
            price_per_night=price_per_night,
            capacity=capacity,
            amenities='WiFi, TV, Mini-bar, Air conditioning',
            description='Standard room with modern amenities'
        )
    
    @staticmethod
    def create_luxury(price_per_night: float, capacity: int) -> Room:
        """Create luxury room with predefined amenities"""
        return RoomFactory.create(
            category='luxury',
            price_per_night=price_per_night,
            capacity=capacity,
            amenities='WiFi, TV, Mini-bar, Air conditioning, Jacuzzi, Room service',
            description='Luxury suite with premium amenities'
        )


class ServiceFactory:
    """
    Factory for creating Service objects - Factory Pattern
    
    Single Responsibility: Encapsulates service creation logic
    Provides type-specific factory methods for different service types
    """
    
    @staticmethod
    def create(name: str, price: float, service_type: str, 
               description: Optional[str] = None) -> Service:
        """Create a new Service instance"""
        return Service(
            name=name,
            price=price,
            service_type=service_type,
            description=description,
            is_active=True
        )
    
    @staticmethod
    def create_food_service(name: str, price: float, 
                           description: Optional[str] = None) -> Service:
        """Create food service with type='food'"""
        return ServiceFactory.create(name, price, 'food', description)
    
    @staticmethod
    def create_transfer_service(name: str, price: float, 
                              description: Optional[str] = None) -> Service:
        """Create transfer service with type='transfer'"""
        return ServiceFactory.create(name, price, 'transfer', description)
    
    @staticmethod
    def create_spa_service(name: str, price: float, 
                          description: Optional[str] = None) -> Service:
        """Create spa service with type='spa'"""
        return ServiceFactory.create(name, price, 'spa', description)

