"""
Room Service - Business logic for rooms
"""
from typing import List, Dict, Optional
from repositories.room_repository import RoomRepository
from models.room import Room
from patterns.factory import RoomFactory

class RoomServiceLayer:
    """Service layer for room operations"""
    
    def __init__(self, room_repo: RoomRepository = None):
        """Dependency Injection - allows injecting repository for testing"""
        self.room_repo = room_repo or RoomRepository()
    
    def get_all_rooms(self, filters: Dict = None) -> List[Dict]:
        """Get all rooms with optional filters"""
        rooms = self.room_repo.find_all(filters)
        return [room.to_dict() for room in rooms]
    
    def get_room_by_id(self, room_id: int) -> Optional[Dict]:
        """Get room by ID"""
        room = self.room_repo.find_by_id(room_id)
        return room.to_dict() if room else None
    
    def get_available_rooms(self, check_in: str, check_out: str) -> List[Dict]:
        """Get available rooms for given dates"""
        rooms = self.room_repo.find_available(check_in, check_out)
        return [room.to_dict() for room in rooms]
    
    def create_room(self, room_data: Dict) -> Dict:
        """Create a new room using Factory Pattern"""
        category = room_data['category']
        price_per_night = room_data['price_per_night']
        capacity = room_data['capacity']
        
        # Use factory pattern based on category
        if category == 'economy':
            room = RoomFactory.create_economy(price_per_night, capacity)
        elif category == 'standard':
            room = RoomFactory.create_standard(price_per_night, capacity)
        elif category == 'luxury':
            room = RoomFactory.create_luxury(price_per_night, capacity)
        else:
            # Fallback to generic factory method
            room = RoomFactory.create(
                category=category,
                price_per_night=price_per_night,
                capacity=capacity,
                amenities=','.join(room_data.get('amenities', [])),
                description=room_data.get('description')
            )
        
        # Override with custom data if provided
        if room_data.get('amenities'):
            room.amenities = ','.join(room_data['amenities'])
        if room_data.get('description'):
            room.description = room_data['description']
        if 'is_available' in room_data:
            room.is_available = room_data['is_available']
        if 'owner_id' in room_data:
            room.owner_id = room_data['owner_id']
        
        room = self.room_repo.create(room)
        return room.to_dict()
    
    def update_room(self, room_id: int, room_data: Dict) -> Dict:
        """Update a room"""
        room = self.room_repo.find_by_id(room_id)
        if not room:
            raise ValueError("Room not found")
        
        if 'category' in room_data:
            room.category = room_data['category']
        if 'price_per_night' in room_data:
            room.price_per_night = room_data['price_per_night']
        if 'capacity' in room_data:
            room.capacity = room_data['capacity']
        if 'amenities' in room_data:
            room.amenities = ','.join(room_data['amenities'])
        if 'description' in room_data:
            room.description = room_data['description']
        if 'is_available' in room_data:
            room.is_available = room_data['is_available']
        
        room = self.room_repo.update(room)
        return room.to_dict()
    
    def delete_room(self, room_id: int) -> bool:
        """Delete a room"""
        return self.room_repo.delete(room_id)

