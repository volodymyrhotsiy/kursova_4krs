"""
Room model - Represents hotel rooms
"""
from database import db
from typing import Dict, List, Optional


class Room(db.Model):
    """
    Room entity - Single Responsibility: Represents a hotel room
    
    Categories: economy, standard, luxury
    """
    __tablename__ = 'rooms'
    
    id = db.Column(db.Integer, primary_key=True)
    category = db.Column(db.String(50), nullable=False, index=True)
    price_per_night = db.Column(db.Float, nullable=False)
    capacity = db.Column(db.Integer, nullable=False)
    amenities = db.Column(db.Text, nullable=True)
    description = db.Column(db.Text, nullable=True)
    is_available = db.Column(db.Boolean, default=True, nullable=False)
    owner_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp(), nullable=False)
    
    # Relationships
    bookings = db.relationship('Booking', backref='room', lazy=True)
    images = db.relationship('RoomImage', backref='room', lazy=True, cascade='all, delete-orphan')
    
    def get_amenities_list(self) -> List[str]:
        """Parse amenities string into list"""
        if not self.amenities:
            return []
        return [a.strip() for a in self.amenities.split(',') if a.strip()]
    
    def to_dict(self, include_bookings: bool = False) -> Dict:
        """Convert room to dictionary representation"""
        data = {
            'id': self.id,
            'category': self.category,
            'price_per_night': self.price_per_night,
            'capacity': self.capacity,
            'amenities': self.get_amenities_list(),
            'description': self.description,
            'is_available': self.is_available,
            'owner_id': self.owner_id,
            'images': [img.image_url for img in self.images] if self.images else []
        }
        if include_bookings:
            data['bookings'] = [booking.to_dict() for booking in self.bookings]
        return data

