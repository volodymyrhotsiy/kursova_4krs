"""
Service routes
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from services.service_service import ServiceServiceLayer
# Removed require_admin - using get_current_user instead

service_bp = Blueprint('services', __name__)
service_service = ServiceServiceLayer()

@service_bp.route('', methods=['GET'])
def get_services():
    """Get all services"""
    try:
        filters = {}
        if request.args.get('is_active') == 'true':
            filters['is_active'] = True
        if request.args.get('service_type'):
            filters['service_type'] = request.args.get('service_type')
        
        services = service_service.get_all_services(filters if filters else None)
        return jsonify(services), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@service_bp.route('/<int:service_id>', methods=['GET'])
def get_service(service_id):
    """Get service by ID"""
    try:
        service = service_service.get_service_by_id(service_id)
        if service:
            return jsonify(service), 200
        else:
            return jsonify({'error': 'Service not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@service_bp.route('', methods=['POST'])
@jwt_required()
def create_service():
    """Create new service (room owners only)"""
    try:
        from utils.auth_helpers import get_current_user
        user = get_current_user()
        if not user or user.role != 'room_owner':
            return jsonify({'error': 'Only room owners can create services'}), 403
        data = request.get_json()
        
        if not data.get('name') or not data.get('price'):
            return jsonify({'error': 'Name and price are required'}), 400
        
        service = service_service.create_service(data)
        return jsonify(service), 201
    except PermissionError as e:
        return jsonify({'error': str(e)}), 403
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@service_bp.route('/<int:service_id>', methods=['PUT'])
@jwt_required()
def update_service(service_id):
    """Update service (room owners only)"""
    try:
        from utils.auth_helpers import get_current_user
        user = get_current_user()
        if not user or user.role != 'room_owner':
            return jsonify({'error': 'Only room owners can update services'}), 403
        data = request.get_json()
        service = service_service.update_service(service_id, data)
        return jsonify(service), 200
    except PermissionError as e:
        return jsonify({'error': str(e)}), 403
    except ValueError as e:
        return jsonify({'error': str(e)}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

