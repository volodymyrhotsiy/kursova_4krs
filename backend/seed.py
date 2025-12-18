"""
Seed database with initial data

Creates fresh database with sample data for testing and development
"""
from database import db
from models.user import User
from models.room import Room
from models.room_image import RoomImage
from models.service import Service
from models.booking import Booking
from models.booking_service import BookingService
from patterns.factory import RoomFactory, ServiceFactory
from datetime import datetime, timedelta


def seed_database():
    """
    Seed database with sample data
    
    Creates:
    - Test users (clients and room owners)
    - Sample rooms (economy, standard, luxury)
    - Additional services (food, transfer, spa)
    - Sample bookings
    """
    # Drop all tables and recreate (fresh start)
    db.drop_all()
    db.create_all()
    
    print("Creating fresh database...")
    
    # Create room owner user
    room_owner = User(
        email='owner@hotel.com',
        name='Room Owner',
        role='room_owner'
    )
    room_owner.set_password('owner123')
    db.session.add(room_owner)
    db.session.flush()  # Flush to get room_owner.id without committing
    
    # Create test clients
    client1 = User(
        email='client@test.com',
        name='Test Client',
        role='client',
        bonus_points=100
    )
    client1.set_password('client123')
    db.session.add(client1)
    
    client2 = User(
        email='john.doe@example.com',
        name='John Doe',
        role='client',
        bonus_points=250
    )
    client2.set_password('john123')
    db.session.add(client2)
    
    client3 = User(
        email='jane.smith@example.com',
        name='Jane Smith',
        role='client',
        bonus_points=500
    )
    client3.set_password('jane123')
    db.session.add(client3)
    
    # Create rooms using Factory Pattern
    economy_room1 = RoomFactory.create_economy(50.0, 2)
    economy_room2 = RoomFactory.create_economy(55.0, 2)
    standard_room1 = RoomFactory.create_standard(100.0, 2)
    standard_room2 = RoomFactory.create_standard(120.0, 3)
    luxury_room1 = RoomFactory.create_luxury(200.0, 2)
    luxury_room2 = RoomFactory.create_luxury(250.0, 4)
    
    # Assign some rooms to the room owner
    economy_room1.owner_id = room_owner.id
    standard_room1.owner_id = room_owner.id
    luxury_room1.owner_id = room_owner.id
    
    db.session.add_all([economy_room1, economy_room2, standard_room1, standard_room2, luxury_room1, luxury_room2])
    db.session.flush()
    
    # Add room images (placeholder URLs)
    rooms = [economy_room1, economy_room2, standard_room1, standard_room2, luxury_room1, luxury_room2]
    for room in rooms:
        image = RoomImage(
            room_id=room.id,
            image_url=f'https://via.placeholder.com/800x600?text={room.category.title()}+Room',
            is_primary=True
        )
        db.session.add(image)
    
    # Create services using Factory Pattern
    breakfast = ServiceFactory.create_food_service('Breakfast', 15.0, 'Continental breakfast')
    lunch = ServiceFactory.create_food_service('Lunch', 25.0, 'Full lunch menu')
    dinner = ServiceFactory.create_food_service('Dinner', 35.0, 'Three-course dinner')
    airport_transfer = ServiceFactory.create_transfer_service('Airport Transfer', 30.0, 'Round trip airport transfer')
    spa_massage = ServiceFactory.create_spa_service('Spa Massage', 80.0, '60-minute relaxing massage')
    spa_facial = ServiceFactory.create_spa_service('Facial Treatment', 60.0, 'Professional facial treatment')
    
    db.session.add_all([breakfast, lunch, dinner, airport_transfer, spa_massage, spa_facial])
    db.session.flush()
    
    # Create sample bookings for testing
    today = datetime.now().date()
    
    # Past booking (completed)
    booking1 = Booking(
        user_id=client1.id,
        room_id=economy_room1.id,
        check_in=today - timedelta(days=30),
        check_out=today - timedelta(days=27),
        status='completed',
        total_price=150.0,
        bonus_points_earned=15,
        bonus_points_used=0
    )
    db.session.add(booking1)
    
    # Current booking (confirmed)
    booking2 = Booking(
        user_id=client1.id,
        room_id=standard_room1.id,
        check_in=today - timedelta(days=2),
        check_out=today + timedelta(days=3),
        status='confirmed',
        total_price=500.0,
        bonus_points_earned=50,
        bonus_points_used=20
    )
    db.session.add(booking2)
    db.session.flush()
    
    # Add service to booking2
    booking_service1 = BookingService(
        booking_id=booking2.id,
        service_id=breakfast.id,
        quantity=1,
        price_at_booking=breakfast.price
    )
    db.session.add(booking_service1)
    
    # Future booking (pending)
    booking3 = Booking(
        user_id=client2.id,
        room_id=luxury_room1.id,
        check_in=today + timedelta(days=14),
        check_out=today + timedelta(days=18),
        status='pending',
        total_price=800.0,
        bonus_points_earned=80,
        bonus_points_used=0
    )
    db.session.add(booking3)
    db.session.flush()
    
    # Add services to booking3
    booking_service2 = BookingService(
        booking_id=booking3.id,
        service_id=spa_massage.id,
        quantity=1,
        price_at_booking=spa_massage.price
    )
    booking_service3 = BookingService(
        booking_id=booking3.id,
        service_id=dinner.id,
        quantity=2,
        price_at_booking=dinner.price
    )
    db.session.add_all([booking_service2, booking_service3])
    
    # Another confirmed booking for client3
    booking4 = Booking(
        user_id=client3.id,
        room_id=standard_room2.id,
        check_in=today + timedelta(days=7),
        check_out=today + timedelta(days=10),
        status='confirmed',
        total_price=360.0,
        bonus_points_earned=36,
        bonus_points_used=50
    )
    db.session.add(booking4)
    
    db.session.commit()
    print("✓ Database seeded successfully!")
    print(f"  - Users: {User.query.count()} (1 room owner, {User.query.filter_by(role='client').count()} clients)")
    print(f"  - Rooms: {Room.query.count()} ({Room.query.filter_by(category='economy').count()} economy, "
          f"{Room.query.filter_by(category='standard').count()} standard, "
          f"{Room.query.filter_by(category='luxury').count()} luxury)")
    print(f"  - Services: {Service.query.count()}")
    print(f"  - Bookings: {Booking.query.count()}")

