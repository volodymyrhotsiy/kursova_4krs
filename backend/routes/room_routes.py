"""
Room routes
"""
from flask import Blueprint, request, jsonify
from services.room_service import RoomServiceLayer
from flask_jwt_extended import jwt_required, get_jwt_identity

room_bp = Blueprint('rooms', __name__)
room_service = RoomServiceLayer()

@room_bp.route('', methods=['GET'])
def get_rooms():
    """Get all rooms with optional filters"""
    try:
        filters = {}
        
        # Parse query parameters
        if request.args.get('category'):
            filters['category'] = request.args.get('category')
        if request.args.get('min_price'):
            filters['min_price'] = float(request.args.get('min_price'))
        if request.args.get('max_price'):
            filters['max_price'] = float(request.args.get('max_price'))
        if request.args.get('capacity'):
            filters['capacity'] = int(request.args.get('capacity'))
        if request.args.get('available') == 'true':
            filters['is_available'] = True
        
        # Check for availability dates
        check_in = request.args.get('check_in')
        check_out = request.args.get('check_out')
        
        if check_in and check_out:
            rooms = room_service.get_available_rooms(check_in, check_out)
        else:
            rooms = room_service.get_all_rooms(filters if filters else None)
        
        return jsonify(rooms), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@room_bp.route('/<int:room_id>', methods=['GET'])
def get_room(room_id):
    """Get room by ID"""
    try:
        room = room_service.get_room_by_id(room_id)
        if room:
            return jsonify(room), 200
        else:
            return jsonify({'error': 'Room not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@room_bp.route('/available', methods=['GET'])
def get_available_rooms():
    """Get available rooms for dates"""
    try:
        check_in = request.args.get('check_in')
        check_out = request.args.get('check_out')
        
        if not check_in or not check_out:
            return jsonify({'error': 'check_in and check_out dates required'}), 400
        
        rooms = room_service.get_available_rooms(check_in, check_out)
        return jsonify(rooms), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@room_bp.route('', methods=['POST'])
@jwt_required()
def create_room():
    """Create new room (room owners only)"""
    try:
        from utils.auth_helpers import get_current_user
        user = get_current_user()
        
        if not user or user.role != 'room_owner':
            return jsonify({'error': 'Only room owners can create rooms'}), 403
        
        data = request.get_json()
        # Set owner_id to current user
        data['owner_id'] = user.id
        room = room_service.create_room(data)
        return jsonify(room), 201
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@room_bp.route('/<int:room_id>', methods=['PUT'])
@jwt_required()
def update_room(room_id):
    """Update room (room owner only - for their own rooms)"""
    try:
        from utils.auth_helpers import get_current_user
        from repositories.room_repository import RoomRepository
        
        user = get_current_user()
        if not user or user.role != 'room_owner':
            return jsonify({'error': 'Only room owners can update rooms'}), 403
        
        room_repo = RoomRepository()
        room = room_repo.find_by_id(room_id)
        if not room:
            return jsonify({'error': 'Room not found'}), 404
        
        if room.owner_id != user.id:
            return jsonify({'error': 'You can only update your own rooms'}), 403
        
        data = request.get_json()
        room = room_service.update_room(room_id, data)
        return jsonify(room), 200
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@room_bp.route('/<int:room_id>', methods=['DELETE'])
@jwt_required()
def delete_room(room_id):
    """Delete room (room owner only - for their own rooms)"""
    try:
        from utils.auth_helpers import get_current_user
        from repositories.room_repository import RoomRepository
        
        user = get_current_user()
        if not user or user.role != 'room_owner':
            return jsonify({'error': 'Only room owners can delete rooms'}), 403
        
        room_repo = RoomRepository()
        room = room_repo.find_by_id(room_id)
        if not room:
            return jsonify({'error': 'Room not found'}), 404
        
        if room.owner_id != user.id:
            return jsonify({'error': 'You can only delete your own rooms'}), 403
        
        success = room_service.delete_room(room_id)
        if success:
            return jsonify({'message': 'Room deleted'}), 200
        else:
            return jsonify({'error': 'Room not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

