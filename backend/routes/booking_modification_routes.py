"""
Booking Modification routes - Simple modification requests
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from services.booking_modification_service import BookingModificationService
from utils.auth_helpers import get_current_user

modification_bp = Blueprint('modifications', __name__)
modification_service = BookingModificationService()

@modification_bp.route('', methods=['POST'])
@jwt_required()
def create_modification_request():
    """Create a modification request (clients only)"""
    try:
        user_id = get_jwt_identity()
        user = get_current_user()
        
        if not user or user.role != 'client':
            return jsonify({'error': 'Only clients can request modifications'}), 403
        
        data = request.get_json()
        booking_id = data.get('booking_id')
        requested_check_in = data.get('requested_check_in')
        requested_check_out = data.get('requested_check_out')
        requested_service_ids = data.get('requested_service_ids', [])
        
        if not booking_id:
            return jsonify({'error': 'Booking ID is required'}), 400
        
        if not requested_check_in and not requested_check_out and not requested_service_ids:
            return jsonify({'error': 'Please specify at least one change'}), 400
        
        modification = modification_service.create_modification_request(
            booking_id=booking_id,
            user_id=user_id,
            requested_check_in=requested_check_in,
            requested_check_out=requested_check_out,
            requested_service_ids=requested_service_ids
        )
        
        return jsonify(modification), 201
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@modification_bp.route('/my-requests', methods=['GET'])
@jwt_required()
def get_my_modifications():
    """Get current user's modification requests"""
    try:
        user_id = get_jwt_identity()
        requests = modification_service.get_user_modifications(user_id)
        return jsonify(requests), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@modification_bp.route('/pending', methods=['GET'])
@jwt_required()
def get_pending_modifications():
    """Get pending modification requests (room owners only)"""
    try:
        user = get_current_user()
        if not user or user.role != 'room_owner':
            return jsonify({'error': 'Only room owners can view modification requests'}), 403
        
        requests = modification_service.get_room_owner_modifications(user.id)
        return jsonify(requests), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@modification_bp.route('/<int:request_id>/approve', methods=['POST'])
@jwt_required()
def approve_modification(request_id):
    """Approve a modification request (room owners only)"""
    try:
        reviewer_id = get_jwt_identity()
        data = request.get_json()
        notes = data.get('notes')
        
        modification = modification_service.approve_modification(
            request_id=request_id,
            reviewer_id=reviewer_id,
            notes=notes
        )
        
        return jsonify(modification), 200
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@modification_bp.route('/<int:request_id>/reject', methods=['POST'])
@jwt_required()
def reject_modification(request_id):
    """Reject a modification request (room owners only)"""
    try:
        reviewer_id = get_jwt_identity()
        data = request.get_json()
        notes = data.get('notes', '')
        
        if not notes:
            return jsonify({'error': 'Rejection notes are required'}), 400
        
        modification = modification_service.reject_modification(
            request_id=request_id,
            reviewer_id=reviewer_id,
            notes=notes
        )
        
        return jsonify(modification), 200
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500
