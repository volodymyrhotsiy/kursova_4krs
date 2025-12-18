"""
Service Repository - Repository Pattern implementation

Single Responsibility: Handles all Service entity data access operations
"""
from typing import List, Optional, Dict
from database import db
from models.service import Service
from patterns.repository import Repository


class ServiceRepository(Repository):
    """
    Repository for Service entities
    
    Implements Repository pattern with service-specific query methods
    """
    
    def find_by_id(self, id: int) -> Optional[Service]:
        """Find service by ID"""
        return Service.query.get(id)
    
    def find_all(self, filters: Optional[Dict] = None) -> List[Service]:
        """Find all services with optional filters"""
        query = Service.query
        
        if filters:
            if 'is_active' in filters:
                query = query.filter(Service.is_active == filters['is_active'])
            if 'service_type' in filters:
                query = query.filter(Service.service_type == filters['service_type'])
        
        return query.all()
    
    def find_by_ids(self, ids: List[int]) -> List[Service]:
        """Find services by list of IDs - specific query method"""
        if not ids:
            return []
        return Service.query.filter(Service.id.in_(ids)).all()
    
    def create(self, service: Service) -> Service:
        """Create new service"""
        db.session.add(service)
        db.session.commit()
        db.session.refresh(service)
        return service
    
    def update(self, service: Service) -> Service:
        """Update existing service"""
        db.session.commit()
        db.session.refresh(service)
        return service
    
    def delete(self, id: int) -> bool:
        """Delete service by ID"""
        service = self.find_by_id(id)
        if service:
            db.session.delete(service)
            db.session.commit()
            return True
        return False
