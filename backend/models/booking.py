"""
Booking model - Represents room bookings
"""
from database import db
from datetime import date
from typing import Dict, List


class Booking(db.Model):
    """
    Booking entity - Single Responsibility: Represents a room booking
    
    Status flow: pending -> confirmed -> completed
                 pending -> cancelled
    """
    __tablename__ = 'bookings'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    room_id = db.Column(db.Integer, db.ForeignKey('rooms.id'), nullable=False, index=True)
    check_in = db.Column(db.Date, nullable=False, index=True)
    check_out = db.Column(db.Date, nullable=False, index=True)
    status = db.Column(db.String(20), default='pending', nullable=False, index=True)
    total_price = db.Column(db.Float, nullable=False)
    bonus_points_earned = db.Column(db.Integer, default=0, nullable=False)
    bonus_points_used = db.Column(db.Integer, default=0, nullable=False)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp(), nullable=False)
    updated_at = db.Column(db.DateTime, default=db.func.current_timestamp(), 
                          onupdate=db.func.current_timestamp(), nullable=False)
    
    # Relationships
    booking_services = db.relationship('BookingService', backref='booking', 
                                       lazy=True, cascade='all, delete-orphan')
    
    def calculate_nights(self) -> int:
        """Calculate number of nights for the booking"""
        return (self.check_out - self.check_in).days
    
    def is_pending(self) -> bool:
        """Check if booking is pending"""
        return self.status == 'pending'
    
    def is_confirmed(self) -> bool:
        """Check if booking is confirmed"""
        return self.status == 'confirmed'
    
    def is_cancelled(self) -> bool:
        """Check if booking is cancelled"""
        return self.status == 'cancelled'
    
    def is_completed(self) -> bool:
        """Check if booking is completed"""
        return self.status == 'completed'
    
    def to_dict(self, include_services: bool = True) -> Dict:
        """Convert booking to dictionary representation"""
        data = {
            'id': self.id,
            'user_id': self.user_id,
            'room_id': self.room_id,
            'check_in': self.check_in.isoformat() if self.check_in else None,
            'check_out': self.check_out.isoformat() if self.check_out else None,
            'status': self.status,
            'total_price': self.total_price,
            'bonus_points_earned': self.bonus_points_earned,
            'bonus_points_used': self.bonus_points_used,
            'nights': self.calculate_nights(),
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'room': self.room.to_dict() if self.room else None
        }
        if include_services:
            data['services'] = [bs.to_dict() for bs in self.booking_services]
        return data

