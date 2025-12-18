"""
Observer Pattern - Notification system

Open/Closed Principle: New observers can be added without modifying existing code
Single Responsibility: Each observer handles one type of notification
"""
from abc import ABC, abstractmethod
from typing import List, Dict


class Observer(ABC):
    """
    Abstract observer interface - Observer Pattern
    
    Defines contract for objects that need to be notified of events
    """
    
    @abstractmethod
    def update(self, event: str, data: Dict) -> None:
        """Update observer with event data"""
        pass


class Subject(ABC):
    """
    Abstract subject interface - Observer Pattern
    
    Defines contract for objects that notify observers of state changes
    """
    
    def __init__(self):
        self._observers: List[Observer] = []
    
    def attach(self, observer: Observer) -> None:
        """Attach an observer to receive notifications"""
        if observer not in self._observers:
            self._observers.append(observer)
    
    def detach(self, observer: Observer) -> None:
        """Detach an observer from notifications"""
        if observer in self._observers:
            self._observers.remove(observer)
    
    def notify(self, event: str, data: Dict) -> None:
        """Notify all observers of an event"""
        for observer in self._observers:
            observer.update(event, data)

class BookingNotifier(Subject):
    """
    Booking notifier - Subject for booking events
    
    Single Responsibility: Manages observers and notifies them of booking events
    """
    
    def booking_created(self, booking_data: Dict) -> None:
        """Notify observers about booking creation"""
        self.notify('booking_created', booking_data)
    
    def booking_confirmed(self, booking_data: Dict) -> None:
        """Notify observers about booking confirmation"""
        self.notify('booking_confirmed', booking_data)
    
    def booking_cancelled(self, booking_data: Dict) -> None:
        """Notify observers about booking cancellation"""
        self.notify('booking_cancelled', booking_data)


class EmailNotificationObserver(Observer):
    """
    Email notification observer
    
    Single Responsibility: Handles email notifications for booking events
    """
    
    def update(self, event: str, data: Dict) -> None:
        """Send email notification (currently logs, can be extended to send actual emails)"""
        # In production, integrate with email service (SendGrid, AWS SES, etc.)
        print(f"[EMAIL] Event: {event}, Data: {data}")


class BonusPointsObserver(Observer):
    """
    Bonus points observer - logs bonus points awards
    
    Single Responsibility: Handles bonus points notification/logging
    Note: Actual points are awarded in booking service, this just logs
    """
    
    def __init__(self, user_repository=None):
        """Dependency Injection for user repository"""
        self.user_repository = user_repository
    
    def update(self, event: str, data: Dict) -> None:
        """Log bonus points award"""
        if event == 'booking_confirmed':
            booking_id = data.get('booking_id')
            user_id = data.get('user_id')
            total_price = data.get('total_price', 0)
            points = int(total_price * 10)
            print(f"[BONUS POINTS] Awarded {points} points (${total_price * 0.1:.2f}) "
                  f"to user {user_id} for booking {booking_id}")


class LoggingObserver(Observer):
    """
    Logging observer - logs all events
    
    Single Responsibility: Provides logging for all booking events
    """
    
    def update(self, event: str, data: Dict) -> None:
        """Log event"""
        print(f"[LOG] Event: {event}, Data: {data}")

