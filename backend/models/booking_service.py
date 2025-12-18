"""
BookingService model - Junction table for Booking-Service relationship
"""
from database import db
from typing import Dict, Optional


class BookingService(db.Model):
    """
    BookingService entity - Single Responsibility: Links bookings with services
    
    Stores service price at time of booking to preserve historical pricing
    """
    __tablename__ = 'booking_services'
    
    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer, db.ForeignKey('bookings.id'), nullable=False, index=True)
    service_id = db.Column(db.Integer, db.ForeignKey('services.id'), nullable=False)
    quantity = db.Column(db.Integer, default=1, nullable=False)
    price_at_booking = db.Column(db.Float, nullable=False)
    
    def get_total_price(self) -> float:
        """Calculate total price for this service (price * quantity)"""
        return self.price_at_booking * self.quantity
    
    def to_dict(self) -> Dict:
        """Convert to dictionary representation"""
        return {
            'id': self.id,
            'booking_id': self.booking_id,
            'service_id': self.service_id,
            'quantity': self.quantity,
            'price_at_booking': self.price_at_booking,
            'total_price': self.get_total_price(),
            'service': self.service.to_dict() if self.service else None
        }

