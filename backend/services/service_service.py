"""
Service Service - Business logic for services
"""
from typing import List, Dict, Optional
from repositories.service_repository import ServiceRepository
from models.service import Service
from patterns.factory import ServiceFactory

class ServiceServiceLayer:
    """Service layer for service operations"""
    
    def __init__(self, service_repo: ServiceRepository = None):
        """Dependency Injection - allows injecting repository for testing"""
        self.service_repo = service_repo or ServiceRepository()
    
    def get_all_services(self, filters: Dict = None) -> List[Dict]:
        """Get all services with optional filters"""
        services = self.service_repo.find_all(filters)
        return [service.to_dict() for service in services]
    
    def get_service_by_id(self, service_id: int) -> Optional[Dict]:
        """Get service by ID"""
        service = self.service_repo.find_by_id(service_id)
        return service.to_dict() if service else None
    
    def get_services_by_ids(self, service_ids: List[int]) -> List[Dict]:
        """Get services by list of IDs"""
        services = self.service_repo.find_by_ids(service_ids)
        return [service.to_dict() for service in services]
    
    def create_service(self, service_data: Dict) -> Dict:
        """Create a new service using Factory Pattern"""
        service = ServiceFactory.create(
            name=service_data['name'],
            price=service_data['price'],
            service_type=service_data.get('service_type', 'other'),
            description=service_data.get('description')
        )
        service = self.service_repo.create(service)
        return service.to_dict()
    
    def update_service(self, service_id: int, service_data: Dict) -> Dict:
        """Update a service"""
        service = self.service_repo.find_by_id(service_id)
        if not service:
            raise ValueError("Service not found")
        
        if 'name' in service_data:
            service.name = service_data['name']
        if 'price' in service_data:
            service.price = service_data['price']
        if 'description' in service_data:
            service.description = service_data['description']
        if 'service_type' in service_data:
            service.service_type = service_data['service_type']
        if 'is_active' in service_data:
            service.is_active = service_data['is_active']
        
        service = self.service_repo.update(service)
        return service.to_dict()
    
    def delete_service(self, service_id: int) -> bool:
        """Delete a service"""
        return self.service_repo.delete(service_id)
