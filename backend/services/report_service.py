"""
Report Service - Business logic for reports
"""
from typing import Dict, List
from datetime import datetime, date
from database import db
from models.booking import Booking
from models.room import Room
from models.user import User

class ReportServiceLayer:
    """Service layer for report generation"""
    
    def get_occupancy_report(self, start_date: str = None, end_date: str = None, room_ids: list = None) -> Dict:
        """Get room occupancy report"""
        query = Booking.query.filter(Booking.status.in_(['pending', 'confirmed']))
        
        # Filter by room IDs if provided (for room owners)
        if room_ids:
            query = query.filter(Booking.room_id.in_(room_ids))
        
        if start_date:
            start = datetime.strptime(start_date, '%Y-%m-%d').date()
            query = query.filter(Booking.check_in >= start)
        
        if end_date:
            end = datetime.strptime(end_date, '%Y-%m-%d').date()
            query = query.filter(Booking.check_out <= end)
        
        bookings = query.all()
        
        # Calculate occupancy by category
        occupancy_by_category = {}
        if room_ids:
            total_rooms = Room.query.filter(Room.id.in_(room_ids)).count()
        else:
            total_rooms = Room.query.count()
        
        for booking in bookings:
            category = booking.room.category
            if category not in occupancy_by_category:
                if room_ids:
                    category_rooms = Room.query.filter(
                        Room.category == category,
                        Room.id.in_(room_ids)
                    ).count()
                else:
                    category_rooms = Room.query.filter_by(category=category).count()
                occupancy_by_category[category] = {
                    'booked': 0,
                    'total': category_rooms,
                    'percentage': 0
                }
            occupancy_by_category[category]['booked'] += 1
        
        # Calculate percentages
        for category, data in occupancy_by_category.items():
            if data['total'] > 0:
                data['percentage'] = round((data['booked'] / data['total']) * 100, 2)
        
        return {
            'total_bookings': len(bookings),
            'occupancy_by_category': occupancy_by_category,
            'period': {
                'start': start_date,
                'end': end_date
            }
        }
    
    def get_financial_report(self, start_date: str = None, end_date: str = None, room_ids: list = None) -> Dict:
        """Get financial report"""
        query = Booking.query.filter(Booking.status == 'confirmed')
        
        # Filter by room IDs if provided (for room owners)
        if room_ids:
            query = query.filter(Booking.room_id.in_(room_ids))
        
        if start_date:
            start = datetime.strptime(start_date, '%Y-%m-%d').date()
            query = query.filter(Booking.check_in >= start)
        
        if end_date:
            end = datetime.strptime(end_date, '%Y-%m-%d').date()
            query = query.filter(Booking.check_out <= end)
        
        bookings = query.all()
        
        # Calculate revenue by month
        revenue_by_month = {}
        revenue_by_category = {}
        total_revenue = 0
        
        for booking in bookings:
            total_revenue += booking.total_price
            
            # By month
            month_key = booking.check_in.strftime('%Y-%m')
            if month_key not in revenue_by_month:
                revenue_by_month[month_key] = 0
            revenue_by_month[month_key] += booking.total_price
            
            # By category
            category = booking.room.category
            if category not in revenue_by_category:
                revenue_by_category[category] = 0
            revenue_by_category[category] += booking.total_price
        
        return {
            'total_revenue': total_revenue,
            'total_bookings': len(bookings),
            'revenue_by_month': revenue_by_month,
            'revenue_by_category': revenue_by_category,
            'average_booking_value': total_revenue / len(bookings) if bookings else 0,
            'period': {
                'start': start_date,
                'end': end_date
            }
        }
    
    def get_customer_report(self, room_ids: list = None) -> Dict:
        """Get customer loyalty report"""
        # Get all users with bookings
        query = User.query.join(Booking).filter(Booking.status == 'confirmed')
        if room_ids:
            query = query.filter(Booking.room_id.in_(room_ids))
        users = query.all()
        
        customer_stats = []
        for user in users:
            query = Booking.query.filter_by(user_id=user.id, status='confirmed')
            if room_ids:
                query = query.filter(Booking.room_id.in_(room_ids))
            bookings = query.all()
            # Only include users who have bookings in the filtered rooms
            if not bookings:
                continue
            total_spent = sum(b.total_price for b in bookings)
            
            customer_stats.append({
                'user_id': user.id,
                'name': user.name,
                'email': user.email,
                'total_bookings': len(bookings),
                'total_spent': total_spent,
                'bonus_points': user.bonus_points,
                'is_vip': total_spent > 1000 or len(bookings) >= 5
            })
        
        # Sort by total spent
        customer_stats.sort(key=lambda x: x['total_spent'], reverse=True)
        
        return {
            'total_customers': len(customer_stats),
            'vip_customers': len([c for c in customer_stats if c['is_vip']]),
            'customers': customer_stats[:20]  # Top 20
        }

