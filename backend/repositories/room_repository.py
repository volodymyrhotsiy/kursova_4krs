"""
Room Repository - Repository Pattern implementation

Single Responsibility: Handles all Room entity data access operations
"""
from typing import List, Optional, Dict
from datetime import date
from database import db
from models.room import Room
from models.booking import Booking
from patterns.repository import Repository


class RoomRepository(Repository):
    """
    Repository for Room entities
    
    Implements Repository pattern with room-specific query methods
    """
    
    def find_by_id(self, id: int) -> Optional[Room]:
        """Find room by ID"""
        return Room.query.get(id)
    
    def find_all(self, filters: Optional[Dict] = None) -> List[Room]:
        """Find all rooms with optional filters"""
        query = Room.query
        
        if filters:
            if 'category' in filters:
                query = query.filter(Room.category == filters['category'])
            if 'min_price' in filters:
                query = query.filter(Room.price_per_night >= filters['min_price'])
            if 'max_price' in filters:
                query = query.filter(Room.price_per_night <= filters['max_price'])
            if 'capacity' in filters:
                query = query.filter(Room.capacity >= filters['capacity'])
            if 'is_available' in filters:
                query = query.filter(Room.is_available == filters['is_available'])
            if 'owner_id' in filters:
                query = query.filter(Room.owner_id == filters['owner_id'])
        
        return query.all()
    
    def find_available(self, check_in: str, check_out: str) -> List[Room]:
        """
        Find available rooms for given dates
        
        A room is available if:
        1. It's marked as available (is_available = True)
        2. It has no conflicting bookings (pending or confirmed)
        """
        from datetime import datetime
        
        check_in_date = datetime.strptime(check_in, '%Y-%m-%d').date()
        check_out_date = datetime.strptime(check_out, '%Y-%m-%d').date()
        
        # Find rooms with conflicting bookings
        # Conflict occurs when booking dates overlap with requested dates
        conflicting_bookings = Booking.query.filter(
            Booking.status.in_(['pending', 'confirmed']),
            db.or_(
                # Booking starts before check-in and ends after check-in
                db.and_(
                    Booking.check_in <= check_in_date,
                    Booking.check_out > check_in_date
                ),
                # Booking starts before check-out and ends after check-out
                db.and_(
                    Booking.check_in < check_out_date,
                    Booking.check_out >= check_out_date
                ),
                # Booking is completely within requested period
                db.and_(
                    Booking.check_in >= check_in_date,
                    Booking.check_out <= check_out_date
                )
            )
        ).all()
        
        conflicting_room_ids = {booking.room_id for booking in conflicting_bookings}
        
        # Return available rooms (available flag and no conflicts)
        query = Room.query.filter(Room.is_available == True)
        if conflicting_room_ids:
            query = query.filter(~Room.id.in_(conflicting_room_ids))
        
        return query.all()
    
    def create(self, room: Room) -> Room:
        """Create new room"""
        db.session.add(room)
        db.session.commit()
        db.session.refresh(room)
        return room
    
    def update(self, room: Room) -> Room:
        """Update existing room"""
        db.session.commit()
        db.session.refresh(room)
        return room
    
    def delete(self, id: int) -> bool:
        """Delete room by ID"""
        room = self.find_by_id(id)
        if room:
            db.session.delete(room)
            db.session.commit()
            return True
        return False

