"""
Room Owner routes
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from utils.auth_helpers import get_current_user
from repositories.room_repository import RoomRepository
from repositories.booking_repository import BookingRepository
from services.booking_modification_service import BookingModificationService
from database import db
from models.room import Room
from models.booking import Booking

room_owner_bp = Blueprint('room_owner', __name__)
room_repo = RoomRepository()
booking_repo = BookingRepository()
modification_service = BookingModificationService()

@room_owner_bp.route('/my-rooms', methods=['GET'])
@jwt_required()
def get_my_rooms():
    """Get rooms owned by current user"""
    try:
        user = get_current_user()
        if not user or user.role != 'room_owner':
            return jsonify({'error': 'Room owner access required'}), 403
        
        rooms = Room.query.filter_by(owner_id=user.id).all()
        return jsonify([room.to_dict(include_bookings=True) for room in rooms]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@room_owner_bp.route('/my-rooms/<int:room_id>/reservations', methods=['GET'])
@jwt_required()
def get_room_reservations(room_id):
    """Get reservations for a specific room"""
    try:
        user = get_current_user()
        if not user or user.role != 'room_owner':
            return jsonify({'error': 'Room owner access required'}), 403
        
        room = Room.query.get(room_id)
        if not room:
            return jsonify({'error': 'Room not found'}), 404
        
        if room.owner_id != user.id:
            return jsonify({'error': 'Access denied'}), 403
        
        bookings = Booking.query.filter_by(room_id=room_id).filter(
            Booking.status.in_(['pending', 'confirmed'])
        ).order_by(Booking.check_in).all()
        
        return jsonify([booking.to_dict() for booking in bookings]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@room_owner_bp.route('/modifications', methods=['GET'])
@jwt_required()
def get_my_modifications():
    """Get modification requests for rooms owned by current user"""
    try:
        user = get_current_user()
        if not user or user.role != 'room_owner':
            return jsonify({'error': 'Room owner access required'}), 403
        
        requests = modification_service.get_room_owner_modifications(user.id)
        return jsonify(requests), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
