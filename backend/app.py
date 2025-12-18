"""
Hotel Management System - Flask Backend
Main application entry point
"""
from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from config import Config
from database import db
from routes import register_routes

def create_app():
    """Application factory pattern"""
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Enable CORS
    CORS(app, resources={r"/api/*": {"origins": ["http://localhost:3000", "http://127.0.0.1:3000"]}}, supports_credentials=True)
    
    # Initialize JWT
    jwt = JWTManager(app)
    
    # Initialize database
    db.init_app(app)
    
    # Register routes
    register_routes(app)
    
    # Create tables and seed database
    with app.app_context():
        from seed import seed_database
        seed_database()  # This will drop and recreate all tables
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, port=5001, host='127.0.0.1')

