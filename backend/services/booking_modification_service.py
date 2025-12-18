"""
Booking Modification Service - Simple modification requests
"""
from typing import List, Dict, Optional
from datetime import datetime
from database import db
from models.booking_modification import BookingModification
from models.booking import Booking
from models.booking_service import BookingService
from repositories.booking_repository import BookingRepository
from repositories.room_repository import RoomRepository
from repositories.user_repository import UserRepository
from repositories.service_repository import ServiceRepository
from patterns.pricing_strategy import PricingContext, StandardPricingStrategy, LongStayPricingStrategy, CompositePricingStrategy
import json

class BookingModificationService:
    """Service for handling booking modification requests"""
    
    def __init__(self, booking_repo: BookingRepository = None,
                 room_repo: RoomRepository = None,
                 user_repo: UserRepository = None,
                 service_repo: ServiceRepository = None):
        """Dependency Injection"""
        self.booking_repo = booking_repo or BookingRepository()
        self.room_repo = room_repo or RoomRepository()
        self.user_repo = user_repo or UserRepository()
        self.service_repo = service_repo or ServiceRepository()
    
    def create_modification_request(self, booking_id: int, user_id: int,
                                   requested_check_in: str = None,
                                   requested_check_out: str = None,
                                   requested_service_ids: List[int] = None) -> Dict:
        """Create a modification request"""
        booking = self.booking_repo.find_by_id(booking_id)
        if not booking:
            raise ValueError("Booking not found")
        
        if booking.user_id != user_id:
            raise ValueError("You can only request modifications to your own bookings")
        
        if booking.status not in ['pending', 'confirmed']:
            raise ValueError("Cannot modify completed or cancelled bookings")
        
        # Parse dates if provided
        check_in_date = None
        check_out_date = None
        if requested_check_in:
            check_in_date = datetime.strptime(requested_check_in, '%Y-%m-%d').date()
        if requested_check_out:
            check_out_date = datetime.strptime(requested_check_out, '%Y-%m-%d').date()
        
        # Validate dates if provided
        if check_in_date and check_out_date:
            if check_out_date <= check_in_date:
                raise ValueError("Check-out date must be after check-in date")
        
        # Create modification request
        modification = BookingModification(
            booking_id=booking_id,
            user_id=user_id,
            requested_check_in=check_in_date,
            requested_check_out=check_out_date,
            requested_service_ids=json.dumps(requested_service_ids) if requested_service_ids else None,
            status='pending'
        )
        
        db.session.add(modification)
        db.session.commit()
        return modification.to_dict()
    
    def approve_modification(self, request_id: int, reviewer_id: int, notes: str = None) -> Dict:
        """Approve a modification request"""
        modification = db.session.get(BookingModification, request_id)
        if not modification:
            raise ValueError("Modification request not found")
        
        if modification.status != 'pending':
            raise ValueError("Modification request already processed")
        
        booking = self.booking_repo.find_by_id(modification.booking_id)
        if not booking:
            raise ValueError("Booking not found")
        
        # Check if reviewer is room owner
        reviewer = self.user_repo.find_by_id(reviewer_id)
        if not reviewer or reviewer.role != 'room_owner':
            raise ValueError("Only room owners can approve modification requests")
        
        room = self.room_repo.find_by_id(booking.room_id)
        if not room or room.owner_id != reviewer_id:
            raise ValueError("You can only approve modifications for your own rooms")
        
        # Apply changes
        if modification.requested_check_in:
            booking.check_in = modification.requested_check_in
        if modification.requested_check_out:
            booking.check_out = modification.requested_check_out
        
        # Update services if requested
        if modification.requested_service_ids:
            service_ids = json.loads(modification.requested_service_ids)
            # Remove old services
            BookingService.query.filter_by(booking_id=booking.id).delete()
            # Add new services
            for service_id in service_ids:
                service = self.service_repo.find_by_id(service_id)
                if service:
                    booking_service = BookingService(
                        booking_id=booking.id,
                        service_id=service.id,
                        quantity=1,
                        price_at_booking=service.price
                    )
                    db.session.add(booking_service)
        
        # Recalculate price
        nights = booking.calculate_nights()
        services = [bs.service for bs in booking.booking_services if bs.service]
        services_data = [{'price': s.price, 'quantity': 1} for s in services]
        
        pricing_context = PricingContext(StandardPricingStrategy())
        if nights >= 7:
            pricing_context.set_strategy(LongStayPricingStrategy())
        
        total_price = pricing_context.calculate_price(booking.room.price_per_night, nights, services_data)
        booking.total_price = total_price
        
        # Update modification request
        modification.status = 'approved'
        modification.reviewed_by = reviewer_id
        modification.reviewed_at = datetime.now()
        modification.review_notes = notes
        
        db.session.commit()
        return modification.to_dict()
    
    def reject_modification(self, request_id: int, reviewer_id: int, notes: str) -> Dict:
        """Reject a modification request"""
        modification = db.session.get(BookingModification, request_id)
        if not modification:
            raise ValueError("Modification request not found")
        
        if modification.status != 'pending':
            raise ValueError("Modification request already processed")
        
        reviewer = self.user_repo.find_by_id(reviewer_id)
        if not reviewer or reviewer.role != 'room_owner':
            raise ValueError("Only room owners can reject modification requests")
        
        booking = self.booking_repo.find_by_id(modification.booking_id)
        room = self.room_repo.find_by_id(booking.room_id) if booking else None
        if not room or room.owner_id != reviewer_id:
            raise ValueError("You can only reject modifications for your own rooms")
        
        modification.status = 'rejected'
        modification.reviewed_by = reviewer_id
        modification.reviewed_at = datetime.now()
        modification.review_notes = notes
        
        db.session.commit()
        return modification.to_dict()
    
    def get_user_modifications(self, user_id: int) -> List[Dict]:
        """Get all modification requests for a user"""
        modifications = BookingModification.query.filter_by(user_id=user_id).order_by(BookingModification.created_at.desc()).all()
        return [m.to_dict() for m in modifications]
    
    def get_room_owner_modifications(self, owner_id: int) -> List[Dict]:
        """Get modification requests for rooms owned by user"""
        from models.room import Room
        user_rooms = Room.query.filter_by(owner_id=owner_id).all()
        room_ids = [room.id for room in user_rooms]
        
        if not room_ids:
            return []
        
        modifications = BookingModification.query.join(Booking).filter(
            Booking.room_id.in_(room_ids),
            BookingModification.status == 'pending'
        ).order_by(BookingModification.created_at.desc()).all()
        
        return [m.to_dict() for m in modifications]
