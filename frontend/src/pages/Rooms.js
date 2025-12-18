import React, { useState, useEffect } from 'react';
import { Link, Navigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import api from '../services/api';
import './Rooms.css';

function Rooms() {
  const { user } = useAuth();
  
  // Only clients can view rooms page
  if (user && user.role !== 'client') {
    return <Navigate to="/" />;
  }
  const [rooms, setRooms] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filters, setFilters] = useState({
    category: '',
    min_price: '',
    max_price: '',
    capacity: '',
    check_in: '',
    check_out: ''
  });

  useEffect(() => {
    fetchRooms();
  }, [filters.check_in, filters.check_out]);

  const fetchRooms = async () => {
    try {
      setLoading(true);
      const params = new URLSearchParams();
      
      if (filters.category) params.append('category', filters.category);
      if (filters.min_price) params.append('min_price', filters.min_price);
      if (filters.max_price) params.append('max_price', filters.max_price);
      if (filters.capacity) params.append('capacity', filters.capacity);
      if (filters.check_in && filters.check_out) {
        params.append('check_in', filters.check_in);
        params.append('check_out', filters.check_out);
      }
      
      const url = filters.check_in && filters.check_out 
        ? `/api/rooms/available?${params.toString()}`
        : `/api/rooms?${params.toString()}`;
      
      const response = await api.get(url);
      setRooms(response.data);
    } catch (error) {
      console.error('Error fetching rooms:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleFilterChange = (e) => {
    setFilters({
      ...filters,
      [e.target.name]: e.target.value
    });
  };

  const handleSearch = (e) => {
    e.preventDefault();
    fetchRooms();
  };

  if (loading) {
    return <div className="container"><p>Loading...</p></div>;
  }

  return (
    <div className="rooms-page">
      <div className="container">
        <h1>Room Catalog</h1>
        
        <div className="filters-section">
          <form onSubmit={handleSearch} className="filters-form">
            <div className="form-group">
              <label>Category</label>
              <select name="category" value={filters.category} onChange={handleFilterChange}>
                <option value="">All</option>
                <option value="economy">Economy</option>
                <option value="standard">Standard</option>
                <option value="luxury">Luxury</option>
              </select>
            </div>
            
            <div className="form-group">
              <label>Min Price</label>
              <input 
                type="number" 
                name="min_price" 
                value={filters.min_price} 
                onChange={handleFilterChange}
                placeholder="0"
              />
            </div>
            
            <div className="form-group">
              <label>Max Price</label>
              <input 
                type="number" 
                name="max_price" 
                value={filters.max_price} 
                onChange={handleFilterChange}
                placeholder="1000"
              />
            </div>
            
            <div className="form-group">
              <label>Capacity</label>
              <input 
                type="number" 
                name="capacity" 
                value={filters.capacity} 
                onChange={handleFilterChange}
                placeholder="Min guests"
                min="1"
              />
            </div>
            
            <div className="form-group">
              <label>Check-in Date</label>
              <input 
                type="date" 
                name="check_in" 
                value={filters.check_in} 
                onChange={handleFilterChange}
              />
            </div>
            
            <div className="form-group">
              <label>Check-out Date</label>
              <input 
                type="date" 
                name="check_out" 
                value={filters.check_out} 
                onChange={handleFilterChange}
              />
            </div>
            
            <button type="submit" className="btn btn-primary">Search</button>
          </form>
        </div>
        
        <div className="rooms-grid">
          {rooms.length === 0 ? (
            <p>No rooms found</p>
          ) : (
            rooms.map(room => (
              <div key={room.id} className="room-card">
                <img 
                  src={room.images && room.images.length > 0 ? room.images[0] : 'https://via.placeholder.com/400x300'} 
                  alt={room.category}
                  className="room-image"
                />
                <div className="room-info">
                  <h3>{room.category.charAt(0).toUpperCase() + room.category.slice(1)} Room</h3>
                  <p className="room-price">${room.price_per_night}/night</p>
                  <p className="room-capacity">Capacity: {room.capacity} guests</p>
                  <p className="room-description">{room.description}</p>
                  <div className="room-amenities">
                    {room.amenities && room.amenities.map((amenity, idx) => (
                      <span key={idx} className="amenity-tag">{amenity}</span>
                    ))}
                  </div>
                  <Link 
                    to={`/booking/${room.id}`} 
                    className="btn btn-primary"
                    state={{ checkIn: filters.check_in, checkOut: filters.check_out }}
                  >
                    Book Now
                  </Link>
                </div>
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
}

export default Rooms;

