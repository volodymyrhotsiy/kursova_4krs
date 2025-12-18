"""
Room Owner routes for reports and management
"""
from flask import Blueprint, request, jsonify
from services.report_service import ReportServiceLayer
from flask_jwt_extended import jwt_required, get_jwt_identity
from utils.auth_helpers import get_current_user

admin_bp = Blueprint('admin', __name__)  # Keep name for backward compatibility
report_service = ReportServiceLayer()

def require_room_owner():
    """Require room owner role"""
    user = get_current_user()
    if not user or user.role != 'room_owner':
        raise PermissionError('Room owner access required')
    return user

@admin_bp.route('/reports/occupancy', methods=['GET'])
@jwt_required()
def get_occupancy_report():
    """Get occupancy report (room owners only - for their rooms)"""
    try:
        user = require_room_owner()
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        # Filter by room owner's rooms
        from models.room import Room
        user_rooms = Room.query.filter_by(owner_id=user.id).all()
        room_ids = [room.id for room in user_rooms]
        report = report_service.get_occupancy_report(start_date, end_date, room_ids)
        return jsonify(report), 200
    except PermissionError as e:
        return jsonify({'error': str(e)}), 403
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/reports/financial', methods=['GET'])
@jwt_required()
def get_financial_report():
    """Get financial report (room owners only - for their rooms)"""
    try:
        user = require_room_owner()
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        # Filter by room owner's rooms
        from models.room import Room
        user_rooms = Room.query.filter_by(owner_id=user.id).all()
        room_ids = [room.id for room in user_rooms]
        report = report_service.get_financial_report(start_date, end_date, room_ids)
        return jsonify(report), 200
    except PermissionError as e:
        return jsonify({'error': str(e)}), 403
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/reports/customers', methods=['GET'])
@jwt_required()
def get_customer_report():
    """Get customer loyalty report (room owners only)"""
    try:
        user = require_room_owner()
        # Filter by room owner's rooms
        from models.room import Room
        user_rooms = Room.query.filter_by(owner_id=user.id).all()
        room_ids = [room.id for room in user_rooms]
        report = report_service.get_customer_report(room_ids)
        return jsonify(report), 200
    except PermissionError as e:
        return jsonify({'error': str(e)}), 403
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/modifications', methods=['GET'])
@jwt_required()
def get_modifications():
    """Get modification requests (room owners only - for their rooms)"""
    try:
        user = require_room_owner()
        from services.booking_modification_service import BookingModificationService
        modification_service = BookingModificationService()
        requests = modification_service.get_room_owner_modifications(user.id)
        return jsonify(requests), 200
    except PermissionError as e:
        return jsonify({'error': str(e)}), 403
    except Exception as e:
        return jsonify({'error': str(e)}), 500

