"""
Repository Pattern - Abstract data access layer

This pattern provides abstraction over data persistence, following:
- Dependency Inversion Principle (DIP): High-level modules depend on abstractions
- Single Responsibility Principle (SRP): Each repository handles one entity type
"""
from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any, TypeVar

T = TypeVar('T')


class Repository(ABC):
    """
    Abstract repository interface - Interface Segregation Principle
    
    Defines contract for data access operations without exposing
    implementation details (database, ORM, etc.)
    """
    
    @abstractmethod
    def find_by_id(self, id: int) -> Optional[T]:
        """Find entity by ID"""
        pass
    
    @abstractmethod
    def find_all(self, filters: Optional[Dict] = None) -> List[T]:
        """Find all entities with optional filters"""
        pass
    
    @abstractmethod
    def create(self, entity: T) -> T:
        """Create new entity"""
        pass
    
    @abstractmethod
    def update(self, entity: T) -> T:
        """Update existing entity"""
        pass
    
    @abstractmethod
    def delete(self, id: int) -> bool:
        """Delete entity by ID"""
        pass

