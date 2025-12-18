"""
Booking routes
"""
from flask import Blueprint, request, jsonify
from services.booking_service import BookingServiceLayer
from flask_jwt_extended import jwt_required, get_jwt_identity

booking_bp = Blueprint('bookings', __name__)
booking_service = BookingServiceLayer()

@booking_bp.route('', methods=['POST'])
@jwt_required()
def create_booking():
    """Create new booking (clients only)"""
    try:
        from utils.auth_helpers import get_current_user
        user = get_current_user()
        
        # Only clients can book rooms
        if not user or user.role != 'client':
            return jsonify({'error': 'Only clients can book rooms'}), 403
        
        user_id = get_jwt_identity()
        data = request.get_json()
        
        room_id = data.get('room_id')
        check_in = data.get('check_in')
        check_out = data.get('check_out')
        service_ids = data.get('service_ids', [])
        bonus_points_used = data.get('bonus_points_used', 0)
        
        if not room_id or not check_in or not check_out:
            return jsonify({'error': 'Missing required fields'}), 400
        
        booking = booking_service.create_booking(
            user_id=user_id,
            room_id=room_id,
            check_in=check_in,
            check_out=check_out,
            service_ids=service_ids,
            bonus_points_used=bonus_points_used
        )
        
        return jsonify(booking), 201
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@booking_bp.route('/my-bookings', methods=['GET'])
@jwt_required()
def get_my_bookings():
    """Get current user's bookings"""
    try:
        user_id = get_jwt_identity()
        bookings = booking_service.get_user_bookings(user_id)
        return jsonify(bookings), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@booking_bp.route('/<int:booking_id>', methods=['GET'])
@jwt_required()
def get_booking(booking_id):
    """Get booking by ID"""
    try:
        from repositories.booking_repository import BookingRepository
        from utils.auth_helpers import get_current_user
        booking_repo = BookingRepository()
        booking = booking_repo.find_by_id(booking_id)
        
        if not booking:
            return jsonify({'error': 'Booking not found'}), 404
        
        # Check if user owns booking
        user = get_current_user()
        user_id = get_jwt_identity()
        
        if booking.user_id != user_id:
            return jsonify({'error': 'Access denied'}), 403
        
        return jsonify(booking.to_dict()), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@booking_bp.route('/<int:booking_id>/approve', methods=['POST'])
@jwt_required()
def approve_booking(booking_id):
    """Approve booking request (room owner only - for their rooms)"""
    try:
        from utils.auth_helpers import get_current_user
        from repositories.booking_repository import BookingRepository
        from repositories.room_repository import RoomRepository
        
        user = get_current_user()
        if not user or user.role != 'room_owner':
            return jsonify({'error': 'Only room owners can approve bookings'}), 403
        
        booking_repo = BookingRepository()
        room_repo = RoomRepository()
        booking = booking_repo.find_by_id(booking_id)
        
        if not booking:
            return jsonify({'error': 'Booking not found'}), 404
        
        if booking.status != 'pending':
            return jsonify({'error': 'Only pending bookings can be approved'}), 400
        
        # Check if user owns the room
        room = room_repo.find_by_id(booking.room_id)
        if not room or room.owner_id != user.id:
            return jsonify({'error': 'You can only approve bookings for your own rooms'}), 403
        
        booking = booking_service.confirm_booking(booking_id)
        return jsonify(booking), 200
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@booking_bp.route('/<int:booking_id>/reject', methods=['POST'])
@jwt_required()
def reject_booking(booking_id):
    """Reject booking request (room owner only - for their rooms)"""
    try:
        from utils.auth_helpers import get_current_user
        from repositories.booking_repository import BookingRepository
        from repositories.room_repository import RoomRepository
        
        user = get_current_user()
        if not user or user.role != 'room_owner':
            return jsonify({'error': 'Only room owners can reject bookings'}), 403
        
        booking_repo = BookingRepository()
        room_repo = RoomRepository()
        booking = booking_repo.find_by_id(booking_id)
        
        if not booking:
            return jsonify({'error': 'Booking not found'}), 404
        
        if booking.status != 'pending':
            return jsonify({'error': 'Only pending bookings can be rejected'}), 400
        
        # Check if user owns the room
        room = room_repo.find_by_id(booking.room_id)
        if not room or room.owner_id != user.id:
            return jsonify({'error': 'You can only reject bookings for your own rooms'}), 403
        
        data = request.get_json()
        notes = data.get('notes', 'Booking rejected by room owner')
        
        booking.status = 'cancelled'
        booking_repo.update(booking)
        
        return jsonify(booking.to_dict()), 200
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@booking_bp.route('/<int:booking_id>/cancel', methods=['POST'])
@jwt_required()
def cancel_booking(booking_id):
    """Cancel booking"""
    try:
        from repositories.booking_repository import BookingRepository
        from utils.auth_helpers import get_current_user
        user = get_current_user()
        user_id = get_jwt_identity()
        booking_repo = BookingRepository()
        booking = booking_repo.find_by_id(booking_id)
        
        if not booking:
            return jsonify({'error': 'Booking not found'}), 404
        
        # Check if user owns booking
        if booking.user_id != user_id:
            return jsonify({'error': 'Access denied'}), 403
        
        booking = booking_service.cancel_booking(booking_id)
        return jsonify(booking), 200
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@booking_bp.route('', methods=['GET'])
@jwt_required()
def get_all_bookings():
    """Get bookings (room owners see bookings for their rooms, clients see their own)"""
    try:
        from utils.auth_helpers import get_current_user
        from repositories.room_repository import RoomRepository
        
        user = get_current_user()
        if not user:
            return jsonify({'error': 'Authentication required'}), 401
        
        filters = {}
        if request.args.get('status'):
            filters['status'] = request.args.get('status')
        
        # Room owners see bookings for their rooms
        if user.role == 'room_owner':
            room_repo = RoomRepository()
            user_rooms = room_repo.find_all({'owner_id': user.id})
            room_ids = [room.id for room in user_rooms]
            if room_ids:
                # Get bookings for user's rooms
                from models.booking import Booking
                bookings = Booking.query.filter(Booking.room_id.in_(room_ids)).all()
                if filters.get('status'):
                    bookings = [b for b in bookings if b.status == filters['status']]
                return jsonify([b.to_dict() for b in bookings]), 200
            else:
                return jsonify([]), 200
        # Clients see only their own bookings
        elif user.role == 'client':
            filters['user_id'] = user.id
            bookings = booking_service.get_all_bookings(filters if filters else None)
            return jsonify(bookings), 200
        else:
            return jsonify({'error': 'Access denied'}), 403
    except Exception as e:
        return jsonify({'error': str(e)}), 500

