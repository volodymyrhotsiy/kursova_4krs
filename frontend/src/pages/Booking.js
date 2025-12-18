import React, { useState, useEffect } from 'react';
import { useParams, useNavigate, useLocation } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import api from '../services/api';
import './Booking.css';

function Booking() {
  const { roomId } = useParams();
  const navigate = useNavigate();
  const location = useLocation();
  const { user } = useAuth();
  const [room, setRoom] = useState(null);
  const [services, setServices] = useState([]);
  const [selectedServices, setSelectedServices] = useState([]);
  const [formData, setFormData] = useState({
    check_in: location.state?.checkIn || '',
    check_out: location.state?.checkOut || '',
    bonus_points_used: 0
  });
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    fetchRoom();
    fetchServices();
  }, [roomId]);

  const fetchRoom = async () => {
    try {
      const response = await api.get(`/api/rooms/${roomId}`);
      setRoom(response.data);
    } catch (error) {
      console.error('Error fetching room:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchServices = async () => {
    try {
      const response = await api.get('/api/services');
      setServices(response.data);
    } catch (error) {
      console.error('Error fetching services:', error);
    }
  };

  const handleInputChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  const toggleService = (serviceId) => {
    if (selectedServices.includes(serviceId)) {
      setSelectedServices(selectedServices.filter(id => id !== serviceId));
    } else {
      setSelectedServices([...selectedServices, serviceId]);
    }
  };

  const calculateTotal = () => {
    if (!room || !formData.check_in || !formData.check_out) return 0;
    
    const checkIn = new Date(formData.check_in);
    const checkOut = new Date(formData.check_out);
    const nights = Math.ceil((checkOut - checkIn) / (1000 * 60 * 60 * 24));
    
    if (nights <= 0) return 0;
    
    let total = room.price_per_night * nights;
    
    selectedServices.forEach(serviceId => {
      const service = services.find(s => s.id === serviceId);
      if (service) {
        total += service.price;
      }
    });
    
    const bonusDiscount = Math.min(formData.bonus_points_used * 0.01, total * 0.5);
    total -= bonusDiscount;
    
    return Math.max(0, total);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!user) {
      navigate('/login');
      return;
    }
    
    if (!formData.check_in || !formData.check_out) {
      alert('Please select check-in and check-out dates');
      return;
    }
    
    setSubmitting(true);
    try {
      const response = await api.post('/api/bookings', {
        room_id: parseInt(roomId),
        check_in: formData.check_in,
        check_out: formData.check_out,
        service_ids: selectedServices,
        bonus_points_used: parseInt(formData.bonus_points_used) || 0
      });
      
      alert('Booking created successfully!');
      navigate('/dashboard');
    } catch (error) {
      alert(error.response?.data?.error || 'Error creating booking');
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) {
    return <div className="container"><p>Loading...</p></div>;
  }

  if (!room) {
    return <div className="container"><p>Room not found</p></div>;
  }

  const nights = formData.check_in && formData.check_out 
    ? Math.ceil((new Date(formData.check_out) - new Date(formData.check_in)) / (1000 * 60 * 60 * 24))
    : 0;

  return (
    <div className="booking-page">
      <div className="container">
        <h1>Book Room</h1>
        
        <div className="booking-content">
          <div className="room-summary">
            <h2>{room.category.charAt(0).toUpperCase() + room.category.slice(1)} Room</h2>
            {room.images && room.images.length > 0 && (
              <img src={room.images[0]} alt={room.category} className="room-image-large" />
            )}
            <p><strong>Price per night:</strong> ${room.price_per_night}</p>
            <p><strong>Capacity:</strong> {room.capacity} guests</p>
            <p><strong>Description:</strong> {room.description}</p>
          </div>
          
          <div className="booking-form-section">
            <form onSubmit={handleSubmit} className="booking-form">
              <div className="form-group">
                <label>Check-in Date</label>
                <input 
                  type="date" 
                  name="check_in" 
                  value={formData.check_in} 
                  onChange={handleInputChange}
                  min={new Date().toISOString().split('T')[0]}
                  required
                />
              </div>
              
              <div className="form-group">
                <label>Check-out Date</label>
                <input 
                  type="date" 
                  name="check_out" 
                  value={formData.check_out} 
                  onChange={handleInputChange}
                  min={formData.check_in || new Date().toISOString().split('T')[0]}
                  required
                />
              </div>
              
              {user && (
                <div className="form-group">
                  <label>Use Bonus Points (Available: {user.bonus_points})</label>
                  <input 
                    type="number" 
                    name="bonus_points_used" 
                    value={formData.bonus_points_used} 
                    onChange={handleInputChange}
                    min="0"
                    max={user.bonus_points}
                  />
                </div>
              )}
              
              <div className="services-section">
                <h3>Additional Services</h3>
                {services.map(service => (
                  <label key={service.id} className="service-checkbox">
                    <input 
                      type="checkbox" 
                      checked={selectedServices.includes(service.id)}
                      onChange={() => toggleService(service.id)}
                    />
                    <span>
                      {service.name} - ${service.price}
                      {service.description && <small> ({service.description})</small>}
                    </span>
                  </label>
                ))}
              </div>
              
              <div className="booking-summary">
                <h3>Booking Summary</h3>
                <p>Nights: {nights}</p>
                <p>Room: ${room.price_per_night} × {nights} = ${(room.price_per_night * nights).toFixed(2)}</p>
                {selectedServices.length > 0 && (
                  <div>
                    <p>Services:</p>
                    <ul>
                      {selectedServices.map(serviceId => {
                        const service = services.find(s => s.id === serviceId);
                        return service ? <li key={serviceId}>{service.name}: ${service.price}</li> : null;
                      })}
                    </ul>
                  </div>
                )}
                {formData.bonus_points_used > 0 && (
                  <p>Bonus Points Discount: -${(formData.bonus_points_used * 0.01).toFixed(2)} ({formData.bonus_points_used} points)</p>
                )}
                {nights > 0 && (() => {
                  const total = calculateTotal();
                  return (
                    <p className="bonus-earned-info">
                      💰 You will earn {Math.floor(total * 10)} bonus points (${(total * 0.1).toFixed(2)}) after confirmation
                    </p>
                  );
                })()}
                <p className="total-price"><strong>Total: ${calculateTotal().toFixed(2)}</strong></p>
              </div>
              
              {!user ? (
                <p>Please <a href="/login">login</a> to make a booking</p>
              ) : (
                <button type="submit" className="btn btn-primary" disabled={submitting}>
                  {submitting ? 'Booking...' : 'Confirm Booking'}
                </button>
              )}
            </form>
          </div>
        </div>
      </div>
    </div>
  );
}

export default Booking;

