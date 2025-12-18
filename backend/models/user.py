"""
User model - Represents system users (clients and room owners)
"""
from database import db
from werkzeug.security import generate_password_hash, check_password_hash
from typing import Dict, Optional


class User(db.Model):
    """
    User entity - Single Responsibility: Represents a user in the system
    
    Supports two roles:
    - client: Can book rooms and use services
    - room_owner: Can manage rooms and view reports
    """
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(20), default='client', nullable=False)
    bonus_points = db.Column(db.Integer, default=0, nullable=False)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp(), nullable=False)
    
    # Relationships
    bookings = db.relationship('Booking', backref='user', lazy=True, cascade='all, delete-orphan')
    owned_rooms = db.relationship('Room', backref='owner', lazy=True, foreign_keys='Room.owner_id')
    
    def set_password(self, password: str) -> None:
        """Hash and set password"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password: str) -> bool:
        """Verify password against stored hash"""
        return check_password_hash(self.password_hash, password)
    
    def is_client(self) -> bool:
        """Check if user is a client"""
        return self.role == 'client'
    
    def is_room_owner(self) -> bool:
        """Check if user is a room owner"""
        return self.role == 'room_owner'
    
    def to_dict(self) -> Dict:
        """Convert user to dictionary representation"""
        return {
            'id': self.id,
            'email': self.email,
            'name': self.name,
            'role': self.role,
            'bonus_points': self.bonus_points,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

