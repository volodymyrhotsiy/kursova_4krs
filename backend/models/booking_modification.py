"""
Booking Modification Request model - Simple change requests
"""
from database import db
from datetime import datetime

class BookingModification(db.Model):
    """Booking Modification Request entity - Simple requests to change dates or services"""
    __tablename__ = 'booking_modifications'
    
    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer, db.ForeignKey('bookings.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Requested changes (simple - just new dates or new service IDs)
    requested_check_in = db.Column(db.Date, nullable=True)
    requested_check_out = db.Column(db.Date, nullable=True)
    requested_service_ids = db.Column(db.Text)  # JSON string of service IDs
    
    # Status
    status = db.Column(db.String(20), default='pending')  # pending, approved, rejected
    reviewed_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    reviewed_at = db.Column(db.DateTime, nullable=True)
    review_notes = db.Column(db.Text)
    
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    
    # Relationships
    booking = db.relationship('Booking', backref='modification_requests', lazy=True)
    user = db.relationship('User', foreign_keys=[user_id], backref='modification_requests', lazy=True)
    reviewer = db.relationship('User', foreign_keys=[reviewed_by], lazy=True)
    
    def to_dict(self):
        """Convert to dictionary"""
        import json
        service_ids = []
        if self.requested_service_ids:
            try:
                service_ids = json.loads(self.requested_service_ids)
            except:
                pass
        
        return {
            'id': self.id,
            'booking_id': self.booking_id,
            'user_id': self.user_id,
            'requested_check_in': self.requested_check_in.isoformat() if self.requested_check_in else None,
            'requested_check_out': self.requested_check_out.isoformat() if self.requested_check_out else None,
            'requested_service_ids': service_ids,
            'status': self.status,
            'reviewed_by': self.reviewed_by,
            'reviewed_at': self.reviewed_at.isoformat() if self.reviewed_at else None,
            'review_notes': self.review_notes,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'booking': self.booking.to_dict() if self.booking else None
        }
