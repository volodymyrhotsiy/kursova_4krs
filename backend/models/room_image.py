"""
RoomImage model - Represents room images
"""
from database import db
from typing import Dict


class RoomImage(db.Model):
    """
    RoomImage entity - Single Responsibility: Represents an image for a room
    """
    __tablename__ = 'room_images'
    
    id = db.Column(db.Integer, primary_key=True)
    room_id = db.Column(db.Integer, db.ForeignKey('rooms.id'), nullable=False, index=True)
    image_url = db.Column(db.String(500), nullable=False)
    is_primary = db.Column(db.Boolean, default=False, nullable=False)
    
    def to_dict(self) -> Dict:
        """Convert to dictionary representation"""
        return {
            'id': self.id,
            'room_id': self.room_id,
            'image_url': self.image_url,
            'is_primary': self.is_primary
        }

