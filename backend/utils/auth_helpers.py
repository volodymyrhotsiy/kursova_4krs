"""
Authentication helper utilities
"""
from flask_jwt_extended import get_jwt_identity
from models.user import User

def get_current_user() -> User:
    """Get current authenticated user"""
    user_id = get_jwt_identity()
    return User.query.get(user_id)

def require_admin() -> User:
    """Require admin role, raise PermissionError if not admin"""
    user = get_current_user()
    if not user or user.role != 'admin':
        raise PermissionError('Admin access required')
    return user

def require_authenticated() -> User:
    """Require authenticated user"""
    user = get_current_user()
    if not user:
        raise PermissionError('Authentication required')
    return user
