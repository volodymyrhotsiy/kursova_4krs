import React, { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import api from '../services/api';
import './Dashboard.css';

function Dashboard() {
  const { user } = useAuth();
  const [bookings, setBookings] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (user) {
      fetchBookings();
    }
  }, [user]);

  const fetchBookings = async () => {
    try {
      const response = await api.get('/api/bookings/my-bookings');
      setBookings(response.data);
    } catch (error) {
      console.error('Error fetching bookings:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleCancel = async (bookingId) => {
    if (!window.confirm('Are you sure you want to cancel this booking?')) {
      return;
    }
    
    try {
      await api.post(`/api/bookings/${bookingId}/cancel`);
      fetchBookings();
      alert('Booking cancelled successfully');
    } catch (error) {
      alert(error.response?.data?.error || 'Error cancelling booking');
    }
  };

  const handleRequestModification = async (bookingId) => {
    const booking = bookings.find(b => b.id === bookingId);
    if (!booking) return;
    
    if (booking.status !== 'pending' && booking.status !== 'confirmed') {
      alert('You can only modify pending or confirmed bookings');
      return;
    }
    
    const newCheckIn = prompt('Enter new check-in date (YYYY-MM-DD) or leave empty:', booking.check_in);
    const newCheckOut = prompt('Enter new check-out date (YYYY-MM-DD) or leave empty:', booking.check_out);
    
    if (!newCheckIn && !newCheckOut) {
      alert('Please specify at least one change');
      return;
    }
    
    try {
      await api.post('/api/modifications', {
        booking_id: bookingId,
        requested_check_in: newCheckIn || null,
        requested_check_out: newCheckOut || null,
        requested_service_ids: [] // Can be extended to allow service changes
      });
      alert('Modification request submitted successfully');
      fetchBookings();
    } catch (error) {
      alert(error.response?.data?.error || 'Error submitting modification request');
    }
  };

  if (loading) {
    return <div className="container"><p>Loading...</p></div>;
  }

  return (
    <div className="dashboard-page">
      <div className="container">
        <h1>My Dashboard</h1>
        
        <div className="user-info card">
          <h2>Welcome, {user?.name}!</h2>
          <p><strong>Email:</strong> {user?.email}</p>
          <p><strong>Bonus Points:</strong> {user?.bonus_points || 0}</p>
          <p><strong>Bonus Value:</strong> ${((user?.bonus_points || 0) * 0.01).toFixed(2)}</p>
          <p className="bonus-info">💡 You earn 10% of each booking as bonus points (1 point = $0.01)</p>
        </div>
        
        <div className="bookings-section">
          <h2>My Bookings</h2>
          {bookings.length === 0 ? (
            <p>You have no bookings yet.</p>
          ) : (
            <div className="bookings-list">
              {bookings.map(booking => (
                <div key={booking.id} className="booking-card card">
                  <div className="booking-header">
                    <h3>{booking.room?.category?.charAt(0).toUpperCase() + booking.room?.category?.slice(1)} Room</h3>
                    <span className={`status-badge status-${booking.status}`}>
                      {booking.status}
                    </span>
                  </div>
                  <div className="booking-details">
                    <p><strong>Check-in:</strong> {booking.check_in}</p>
                    <p><strong>Check-out:</strong> {booking.check_out}</p>
                    <p><strong>Nights:</strong> {booking.nights}</p>
                    <p><strong>Total Price:</strong> ${booking.total_price?.toFixed(2)}</p>
                    {booking.bonus_points_earned > 0 && (
                      <p><strong>Bonus Points Earned:</strong> {booking.bonus_points_earned} (${(booking.bonus_points_earned * 0.01).toFixed(2)})</p>
                    )}
                    {booking.bonus_points_used > 0 && (
                      <p><strong>Bonus Points Used:</strong> {booking.bonus_points_used} (${(booking.bonus_points_used * 0.01).toFixed(2)})</p>
                    )}
                    {booking.services && booking.services.length > 0 && (
                      <div>
                        <strong>Services:</strong>
                        <ul>
                          {booking.services.map(service => (
                            <li key={service.id}>
                              {service.service?.name} - ${service.price_at_booking}
                            </li>
                          ))}
                        </ul>
                      </div>
                    )}
                  </div>
                  <div className="booking-actions">
                    {(booking.status === 'pending' || booking.status === 'confirmed') && (
                      <>
                        {booking.status === 'pending' && (
                          <button 
                            onClick={() => handleCancel(booking.id)}
                            className="btn btn-danger"
                          >
                            Cancel Booking
                          </button>
                        )}
                        <button 
                          onClick={() => handleRequestModification(booking.id)}
                          className="btn btn-secondary"
                        >
                          Request Modification
                        </button>
                      </>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default Dashboard;

