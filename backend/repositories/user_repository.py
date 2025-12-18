"""
User Repository - Repository Pattern implementation

Single Responsibility: Handles all User entity data access operations
Dependency Inversion: Depends on Repository abstraction
"""
from typing import List, Optional, Dict
from database import db
from models.user import User
from patterns.repository import Repository


class UserRepository(Repository):
    """
    Repository for User entities
    
    Implements Repository pattern to abstract data access logic
    """
    
    def find_by_id(self, id: int) -> Optional[User]:
        """Find user by ID"""
        return User.query.get(id)
    
    def find_by_email(self, email: str) -> Optional[User]:
        """Find user by email - specific query method"""
        return User.query.filter_by(email=email).first()
    
    def find_all(self, filters: Optional[Dict] = None) -> List[User]:
        """Find all users with optional filters"""
        query = User.query
        
        if filters:
            if 'role' in filters:
                query = query.filter(User.role == filters['role'])
        
        return query.all()
    
    def create(self, user: User) -> User:
        """Create new user"""
        db.session.add(user)
        db.session.commit()
        db.session.refresh(user)
        return user
    
    def update(self, user: User) -> User:
        """Update existing user"""
        db.session.commit()
        db.session.refresh(user)
        return user
    
    def delete(self, id: int) -> bool:
        """Delete user by ID"""
        user = self.find_by_id(id)
        if user:
            db.session.delete(user)
            db.session.commit()
            return True
        return False

