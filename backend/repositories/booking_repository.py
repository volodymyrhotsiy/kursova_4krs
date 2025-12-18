"""
Booking Repository - Repository Pattern implementation

Single Responsibility: Handles all Booking entity data access operations
"""
from typing import List, Optional, Dict
from database import db
from models.booking import Booking
from patterns.repository import Repository


class BookingRepository(Repository):
    """
    Repository for Booking entities
    
    Implements Repository pattern with booking-specific query methods
    """
    
    def find_by_id(self, id: int) -> Optional[Booking]:
        """Find booking by ID"""
        return Booking.query.get(id)
    
    def find_all(self, filters: Optional[Dict] = None) -> List[Booking]:
        """Find all bookings with optional filters"""
        query = Booking.query
        
        if filters:
            if 'user_id' in filters:
                query = query.filter(Booking.user_id == filters['user_id'])
            if 'status' in filters:
                query = query.filter(Booking.status == filters['status'])
            if 'room_id' in filters:
                query = query.filter(Booking.room_id == filters['room_id'])
        
        return query.order_by(Booking.created_at.desc()).all()
    
    def create(self, booking: Booking) -> Booking:
        """Create new booking"""
        db.session.add(booking)
        db.session.commit()
        db.session.refresh(booking)
        return booking
    
    def update(self, booking: Booking) -> Booking:
        """Update existing booking"""
        db.session.commit()
        db.session.refresh(booking)
        return booking
    
    def delete(self, id: int) -> bool:
        """Delete booking by ID"""
        booking = self.find_by_id(id)
        if booking:
            db.session.delete(booking)
            db.session.commit()
            return True
        return False

