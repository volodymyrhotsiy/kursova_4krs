"""
Routes package initialization
"""
from routes.auth_routes import auth_bp
from routes.room_routes import room_bp
from routes.booking_routes import booking_bp
from routes.service_routes import service_bp
from routes.admin_routes import admin_bp
from routes.booking_modification_routes import modification_bp
from routes.room_owner_routes import room_owner_bp

def register_routes(app):
    """Register all routes"""
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(room_bp, url_prefix='/api/rooms')
    app.register_blueprint(booking_bp, url_prefix='/api/bookings')
    app.register_blueprint(service_bp, url_prefix='/api/services')
    app.register_blueprint(admin_bp, url_prefix='/api/admin')
    app.register_blueprint(modification_bp, url_prefix='/api/modifications')
    app.register_blueprint(room_owner_bp, url_prefix='/api/room-owner')

