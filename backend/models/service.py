"""
Service model - Represents additional services (food, transfer, spa)
"""
from database import db
from typing import Dict


class Service(db.Model):
    """
    Service entity - Single Responsibility: Represents an additional service
    
    Service types: food, transfer, spa
    """
    __tablename__ = 'services'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Float, nullable=False)
    description = db.Column(db.Text, nullable=True)
    service_type = db.Column(db.String(50), nullable=False, index=True)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    
    # Relationships
    booking_services = db.relationship('BookingService', backref='service', lazy=True)
    
    def to_dict(self) -> Dict:
        """Convert service to dictionary representation"""
        return {
            'id': self.id,
            'name': self.name,
            'price': self.price,
            'description': self.description,
            'service_type': self.service_type,
            'is_active': self.is_active
        }

