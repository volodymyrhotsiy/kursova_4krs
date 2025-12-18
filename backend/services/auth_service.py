"""
Auth Service - Authentication and authorization
"""
from typing import Optional, Dict
from repositories.user_repository import UserRepository
from models.user import User
from flask_jwt_extended import create_access_token

class AuthServiceLayer:
    """Service layer for authentication"""
    
    def __init__(self, user_repo: UserRepository = None):
        """Dependency Injection - allows injecting repository for testing"""
        self.user_repo = user_repo or UserRepository()
    
    def register(self, email: str, password: str, name: str, role: str = 'client') -> Dict:
        """Register a new user"""
        # Validate role
        valid_roles = ['client', 'room_owner']
        if role not in valid_roles:
            raise ValueError(f"Invalid role. Must be one of: {', '.join(valid_roles)}")
        
        # Check if user exists
        existing_user = self.user_repo.find_by_email(email)
        if existing_user:
            raise ValueError("User with this email already exists")
        
        # Create new user
        user = User(
            email=email,
            name=name,
            role=role
        )
        user.set_password(password)
        user = self.user_repo.create(user)
        
        # Generate token
        access_token = create_access_token(identity=user.id, additional_claims={'role': user.role})
        
        return {
            'user': user.to_dict(),
            'token': access_token
        }
    
    def login(self, email: str, password: str) -> Optional[Dict]:
        """Login user"""
        user = self.user_repo.find_by_email(email)
        if not user or not user.check_password(password):
            return None
        
        # Generate token
        access_token = create_access_token(identity=user.id, additional_claims={'role': user.role})
        
        return {
            'user': user.to_dict(),
            'token': access_token
        }
    
    def get_user(self, user_id: int) -> Optional[Dict]:
        """Get user by ID"""
        user = self.user_repo.find_by_id(user_id)
        return user.to_dict() if user else None

