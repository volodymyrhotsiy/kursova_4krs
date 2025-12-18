"""
Booking Service - Business logic for bookings

Single Responsibility: Handles all booking-related business logic
Dependency Inversion: Depends on repository abstractions
"""
from typing import List, Dict, Optional
from datetime import datetime, date
from repositories.booking_repository import BookingRepository
from repositories.room_repository import RoomRepository
from repositories.user_repository import UserRepository
from repositories.service_repository import ServiceRepository
from models.booking import Booking
from models.booking_service import BookingService
from patterns.pricing_strategy import (
    PricingContext, StandardPricingStrategy, LongStayPricingStrategy,
    BonusPointsPricingStrategy, CompositePricingStrategy
)
from patterns.observer import (
    BookingNotifier, EmailNotificationObserver, BonusPointsObserver, LoggingObserver
)
from database import db


class BookingServiceLayer:
    """
    Service layer for booking operations
    
    Single Responsibility: Manages booking business logic
    Dependency Injection: All dependencies injected via constructor
    """
    
    def __init__(self, booking_repo: Optional[BookingRepository] = None, 
                 room_repo: Optional[RoomRepository] = None,
                 user_repo: Optional[UserRepository] = None,
                 service_repo: Optional[ServiceRepository] = None):
        """
        Initialize booking service with dependency injection
        
        Args:
            booking_repo: Repository for booking operations
            room_repo: Repository for room operations
            user_repo: Repository for user operations
            service_repo: Repository for service operations
        """
        self.booking_repo = booking_repo or BookingRepository()
        self.room_repo = room_repo or RoomRepository()
        self.user_repo = user_repo or UserRepository()
        self.service_repo = service_repo or ServiceRepository()
        self.notifier = BookingNotifier()
        
        # Attach observers - Observer Pattern
        self.notifier.attach(EmailNotificationObserver())
        self.notifier.attach(BonusPointsObserver(self.user_repo))
        self.notifier.attach(LoggingObserver())
    
    def create_booking(self, user_id: int, room_id: int, check_in: str, 
                      check_out: str, service_ids: Optional[List[int]] = None, 
                      bonus_points_used: int = 0) -> Dict:
        """
        Create a new booking
        
        Uses Strategy Pattern for pricing calculation
        Uses Observer Pattern for notifications
        
        Args:
            user_id: ID of the user making the booking
            room_id: ID of the room to book
            check_in: Check-in date (YYYY-MM-DD)
            check_out: Check-out date (YYYY-MM-DD)
            service_ids: Optional list of service IDs to include
            bonus_points_used: Number of bonus points to use
            
        Returns:
            Dictionary representation of the created booking
            
        Raises:
            ValueError: If validation fails
        """
        # Validate dates
        check_in_date = datetime.strptime(check_in, '%Y-%m-%d').date()
        check_out_date = datetime.strptime(check_out, '%Y-%m-%d').date()
        
        if check_out_date <= check_in_date:
            raise ValueError("Check-out date must be after check-in date")
        
        # Check room availability
        available_rooms = self.room_repo.find_available(check_in, check_out)
        room = self.room_repo.find_by_id(room_id)
        
        if not room:
            raise ValueError("Room not found")
        if room not in available_rooms:
            raise ValueError("Room is not available for selected dates")
        
        # Calculate nights
        nights = (check_out_date - check_in_date).days
        
        # Get services
        services = []
        if service_ids:
            services = self.service_repo.find_by_ids(service_ids)
        
        # Get user and validate bonus points
        user = self.user_repo.find_by_id(user_id)
        if not user:
            raise ValueError("User not found")
        
        if bonus_points_used > (user.bonus_points or 0):
            raise ValueError("Insufficient bonus points")
        
        # Calculate price using Strategy Pattern
        total_price = self._calculate_price(
            room.price_per_night, nights, services, bonus_points_used
        )
        
        # Calculate bonus points earned (10% of total price)
        # 1 point = 0.01 currency unit, so 10% = total_price * 10
        bonus_points_earned = int(total_price * 10)
        
        # Create booking
        booking = Booking(
            user_id=user_id,
            room_id=room_id,
            check_in=check_in_date,
            check_out=check_out_date,
            status='pending',
            total_price=total_price,
            bonus_points_earned=bonus_points_earned,
            bonus_points_used=bonus_points_used
        )
        
        booking = self.booking_repo.create(booking)
        
        # Add services to booking
        for service in services:
            booking_service = BookingService(
                booking_id=booking.id,
                service_id=service.id,
                quantity=1,
                price_at_booking=service.price
            )
            db.session.add(booking_service)
        
        db.session.commit()
        
        # Update user bonus points (deduct used, earned points added on confirmation)
        user.bonus_points = max(0, (user.bonus_points or 0) - bonus_points_used)
        self.user_repo.update(user)
        
        # Notify observers - Observer Pattern
        self.notifier.booking_created({
            'booking_id': booking.id,
            'user_id': user_id,
            'total_price': total_price
        })
        
        return booking.to_dict()
    
    def _calculate_price(self, base_price: float, nights: int, 
                        services: List, bonus_points_used: int) -> float:
        """
        Calculate booking price using Strategy Pattern
        
        Single Responsibility: Encapsulates pricing calculation logic
        """
        strategies = [StandardPricingStrategy()]
        
        # Apply long stay discount if applicable
        if nights >= 7:
            strategies.append(LongStayPricingStrategy())
        
        # Apply bonus points if used
        if bonus_points_used > 0:
            strategies.append(BonusPointsPricingStrategy(bonus_points_used))
        
        pricing_context = PricingContext()
        if len(strategies) > 1:
            pricing_context.set_strategy(CompositePricingStrategy(strategies))
        else:
            pricing_context.set_strategy(strategies[0])
        
        services_data = [{'price': s.price, 'quantity': 1} for s in services]
        return pricing_context.calculate_price(base_price, nights, services_data)
    
    def confirm_booking(self, booking_id: int) -> Dict:
        """
        Confirm a booking - awards bonus points
        
        Args:
            booking_id: ID of the booking to confirm
            
        Returns:
            Dictionary representation of the confirmed booking
            
        Raises:
            ValueError: If booking not found or invalid status
        """
        booking = self.booking_repo.find_by_id(booking_id)
        if not booking:
            raise ValueError("Booking not found")
        
        if not booking.is_pending():
            raise ValueError("Only pending bookings can be confirmed")
        
        booking.status = 'confirmed'
        booking = self.booking_repo.update(booking)
        
        # Award bonus points on confirmation (10% of total price)
        user = self.user_repo.find_by_id(booking.user_id)
        if user:
            user.bonus_points = (user.bonus_points or 0) + booking.bonus_points_earned
            self.user_repo.update(user)
        
        # Notify observers - Observer Pattern
        self.notifier.booking_confirmed({
            'booking_id': booking.id,
            'user_id': booking.user_id,
            'total_price': booking.total_price
        })
        
        return booking.to_dict()
    
    def cancel_booking(self, booking_id: int) -> Dict:
        """
        Cancel a booking and refund bonus points
        
        Args:
            booking_id: ID of the booking to cancel
            
        Returns:
            Dictionary representation of the cancelled booking
            
        Raises:
            ValueError: If booking not found
        """
        booking = self.booking_repo.find_by_id(booking_id)
        if not booking:
            raise ValueError("Booking not found")
        
        # Store original status before cancelling
        original_status = booking.status
        
        booking.status = 'cancelled'
        booking = self.booking_repo.update(booking)
        
        # Refund bonus points
        user = self.user_repo.find_by_id(booking.user_id)
        if user:
            if original_status == 'confirmed':
                # If confirmed, remove earned points and refund used points
                user.bonus_points = max(0, (user.bonus_points or 0) - 
                                      booking.bonus_points_earned + booking.bonus_points_used)
            else:
                # If pending, just refund used points (no earned points were added yet)
                user.bonus_points = (user.bonus_points or 0) + booking.bonus_points_used
            self.user_repo.update(user)
        
        # Notify observers - Observer Pattern
        self.notifier.booking_cancelled({
            'booking_id': booking.id,
            'user_id': booking.user_id
        })
        
        return booking.to_dict()
    
    def get_user_bookings(self, user_id: int) -> List[Dict]:
        """Get all bookings for a user"""
        bookings = self.booking_repo.find_all({'user_id': user_id})
        return [booking.to_dict() for booking in bookings]
    
    def get_all_bookings(self, filters: Optional[Dict] = None) -> List[Dict]:
        """Get all bookings with optional filters"""
        bookings = self.booking_repo.find_all(filters)
        return [booking.to_dict() for booking in bookings]

