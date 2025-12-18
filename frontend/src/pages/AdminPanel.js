import React, { useState, useEffect } from 'react';
import api from '../services/api';
import './AdminPanel.css';

function AdminPanel() {
  const [activeTab, setActiveTab] = useState('bookings');
  const [bookings, setBookings] = useState([]);
  const [myRooms, setMyRooms] = useState([]);
  const [services, setServices] = useState([]);
  const [reports, setReports] = useState({});
  const [modifications, setModifications] = useState([]);
  const [loading, setLoading] = useState(false);
  
  // Forms
  const [newRoom, setNewRoom] = useState({
    category: 'economy',
    price_per_night: '',
    capacity: '',
    description: '',
    amenities: []
  });
  const [newService, setNewService] = useState({
    name: '',
    price: '',
    description: '',
    service_type: 'food'
  });

  useEffect(() => {
    if (activeTab === 'bookings') {
      fetchBookings();
    } else if (activeTab === 'rooms') {
      fetchMyRooms();
    } else if (activeTab === 'services') {
      fetchServices();
    } else if (activeTab === 'reports') {
      fetchReports();
    } else if (activeTab === 'modifications') {
      fetchModifications();
    }
  }, [activeTab]);

  const fetchBookings = async () => {
    try {
      setLoading(true);
      const response = await api.get('/api/bookings');
      setBookings(response.data);
    } catch (error) {
      console.error('Error fetching bookings:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchMyRooms = async () => {
    try {
      setLoading(true);
      const response = await api.get('/api/room-owner/my-rooms');
      setMyRooms(response.data);
    } catch (error) {
      console.error('Error fetching rooms:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchServices = async () => {
    try {
      setLoading(true);
      const response = await api.get('/api/services');
      setServices(response.data);
    } catch (error) {
      console.error('Error fetching services:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchReports = async () => {
    try {
      setLoading(true);
      const [occupancy, financial, customers] = await Promise.all([
        api.get('/api/admin/reports/occupancy'),
        api.get('/api/admin/reports/financial'),
        api.get('/api/admin/reports/customers')
      ]);
      setReports({
        occupancy: occupancy.data,
        financial: financial.data,
        customers: customers.data
      });
    } catch (error) {
      console.error('Error fetching reports:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchModifications = async () => {
    try {
      setLoading(true);
      const response = await api.get('/api/modifications/pending');
      setModifications(response.data);
    } catch (error) {
      console.error('Error fetching modifications:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleApproveBooking = async (bookingId) => {
    try {
      await api.post(`/api/bookings/${bookingId}/approve`);
      fetchBookings();
      alert('Booking approved');
    } catch (error) {
      alert(error.response?.data?.error || 'Error approving booking');
    }
  };

  const handleRejectBooking = async (bookingId) => {
    const notes = window.prompt('Enter rejection reason:');
    if (!notes) return;
    
    try {
      await api.post(`/api/bookings/${bookingId}/reject`, { notes });
      fetchBookings();
      alert('Booking rejected');
    } catch (error) {
      alert(error.response?.data?.error || 'Error rejecting booking');
    }
  };

  const handleApproveModification = async (requestId) => {
    try {
      await api.post(`/api/modifications/${requestId}/approve`, { notes: 'Approved' });
      fetchModifications();
      fetchBookings();
      alert('Modification approved');
    } catch (error) {
      alert(error.response?.data?.error || 'Error approving modification');
    }
  };

  const handleRejectModification = async (requestId) => {
    const notes = window.prompt('Enter rejection reason:');
    if (!notes) return;
    
    try {
      await api.post(`/api/modifications/${requestId}/reject`, { notes });
      fetchModifications();
      alert('Modification rejected');
    } catch (error) {
      alert(error.response?.data?.error || 'Error rejecting modification');
    }
  };

  const handleCreateRoom = async (e) => {
    e.preventDefault();
    try {
      await api.post('/api/rooms', newRoom);
      alert('Room created successfully');
      setNewRoom({ category: 'economy', price_per_night: '', capacity: '', description: '', amenities: [] });
      fetchMyRooms();
    } catch (error) {
      alert(error.response?.data?.error || 'Error creating room');
    }
  };

  const handleCreateService = async (e) => {
    e.preventDefault();
    try {
      await api.post('/api/services', newService);
      alert('Service created successfully');
      setNewService({ name: '', price: '', description: '', service_type: 'food' });
      fetchServices();
    } catch (error) {
      alert(error.response?.data?.error || 'Error creating service');
    }
  };

  return (
    <div className="admin-panel">
      <div className="container">
        <h1>Room Owner Panel</h1>
        
        <div className="admin-tabs">
          <button 
            className={activeTab === 'bookings' ? 'active' : ''}
            onClick={() => setActiveTab('bookings')}
          >
            Bookings
          </button>
          <button 
            className={activeTab === 'rooms' ? 'active' : ''}
            onClick={() => setActiveTab('rooms')}
          >
            My Rooms
          </button>
          <button 
            className={activeTab === 'services' ? 'active' : ''}
            onClick={() => setActiveTab('services')}
          >
            Services
          </button>
          <button 
            className={activeTab === 'modifications' ? 'active' : ''}
            onClick={() => setActiveTab('modifications')}
          >
            Modifications
          </button>
          <button 
            className={activeTab === 'reports' ? 'active' : ''}
            onClick={() => setActiveTab('reports')}
          >
            Reports
          </button>
        </div>
        
        {loading && <p>Loading...</p>}
        
        {activeTab === 'bookings' && !loading && (
          <div className="bookings-section">
            <h2>Booking Requests</h2>
            {bookings.length === 0 ? (
              <p>No bookings for your rooms</p>
            ) : (
              <div className="bookings-list">
                {bookings.map(booking => (
                  <div key={booking.id} className="booking-card card">
                    <div className="booking-header">
                      <h3>Booking #{booking.id}</h3>
                      <span className={`status-badge status-${booking.status}`}>
                        {booking.status}
                      </span>
                    </div>
                    <div className="booking-details">
                      <p><strong>Client:</strong> {booking.user?.name} ({booking.user?.email})</p>
                      <p><strong>Room:</strong> {booking.room?.category}</p>
                      <p><strong>Check-in:</strong> {booking.check_in}</p>
                      <p><strong>Check-out:</strong> {booking.check_out}</p>
                      <p><strong>Nights:</strong> {booking.nights}</p>
                      <p><strong>Total:</strong> ${booking.total_price?.toFixed(2)}</p>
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
                      {booking.status === 'pending' && (
                        <>
                          <button 
                            onClick={() => handleApproveBooking(booking.id)}
                            className="btn btn-primary"
                          >
                            Approve
                          </button>
                          <button 
                            onClick={() => handleRejectBooking(booking.id)}
                            className="btn btn-danger"
                          >
                            Reject
                          </button>
                        </>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
        
        {activeTab === 'rooms' && !loading && (
          <div className="rooms-section">
            <div className="create-room-form card" style={{ marginBottom: '30px' }}>
              <h2>Add New Room</h2>
              <form onSubmit={handleCreateRoom}>
                <div className="form-group">
                  <label>Category</label>
                  <select 
                    value={newRoom.category} 
                    onChange={(e) => setNewRoom({...newRoom, category: e.target.value})}
                    required
                  >
                    <option value="economy">Economy</option>
                    <option value="standard">Standard</option>
                    <option value="luxury">Luxury</option>
                  </select>
                </div>
                <div className="form-group">
                  <label>Price per Night</label>
                  <input 
                    type="number" 
                    step="0.01"
                    value={newRoom.price_per_night} 
                    onChange={(e) => setNewRoom({...newRoom, price_per_night: e.target.value})}
                    required
                  />
                </div>
                <div className="form-group">
                  <label>Capacity</label>
                  <input 
                    type="number" 
                    min="1"
                    value={newRoom.capacity} 
                    onChange={(e) => setNewRoom({...newRoom, capacity: e.target.value})}
                    required
                  />
                </div>
                <div className="form-group">
                  <label>Description</label>
                  <textarea 
                    value={newRoom.description} 
                    onChange={(e) => setNewRoom({...newRoom, description: e.target.value})}
                  />
                </div>
                <button type="submit" className="btn btn-primary">Create Room</button>
              </form>
            </div>
            
            <h2>My Rooms</h2>
            {myRooms.length === 0 ? (
              <p>You have no rooms yet. Create one above.</p>
            ) : (
              <div className="rooms-list">
                {myRooms.map(room => {
                  const activeBookings = bookings.filter(b => 
                    b.room_id === room.id && ['pending', 'confirmed'].includes(b.status)
                  );
                  return (
                    <div key={room.id} className="room-card card">
                      <h3>{room.category.charAt(0).toUpperCase() + room.category.slice(1)} Room</h3>
                      <p><strong>Price:</strong> ${room.price_per_night}/night</p>
                      <p><strong>Capacity:</strong> {room.capacity} guests</p>
                      <p><strong>Available:</strong> {room.is_available ? 'Yes' : 'No'}</p>
                      <p><strong>Active Reservations:</strong> {activeBookings.length}</p>
                      {activeBookings.length > 0 && (
                        <div className="room-reservations">
                          <h4>Reservations:</h4>
                          {activeBookings.map(booking => (
                            <div key={booking.id} className="reservation-item">
                              <p>Check-in: {booking.check_in} | Check-out: {booking.check_out}</p>
                              <p>Status: {booking.status}</p>
                            </div>
                          ))}
                        </div>
                      )}
                    </div>
                  );
                })}
              </div>
            )}
          </div>
        )}
        
        {activeTab === 'services' && !loading && (
          <div className="services-section">
            <div className="create-service-form card" style={{ marginBottom: '30px' }}>
              <h2>Add New Service</h2>
              <form onSubmit={handleCreateService}>
                <div className="form-group">
                  <label>Name</label>
                  <input 
                    type="text" 
                    value={newService.name} 
                    onChange={(e) => setNewService({...newService, name: e.target.value})}
                    required
                  />
                </div>
                <div className="form-group">
                  <label>Price</label>
                  <input 
                    type="number" 
                    step="0.01"
                    value={newService.price} 
                    onChange={(e) => setNewService({...newService, price: e.target.value})}
                    required
                  />
                </div>
                <div className="form-group">
                  <label>Type</label>
                  <select 
                    value={newService.service_type} 
                    onChange={(e) => setNewService({...newService, service_type: e.target.value})}
                    required
                  >
                    <option value="food">Food</option>
                    <option value="transfer">Transfer</option>
                    <option value="spa">Spa</option>
                    <option value="other">Other</option>
                  </select>
                </div>
                <div className="form-group">
                  <label>Description</label>
                  <textarea 
                    value={newService.description} 
                    onChange={(e) => setNewService({...newService, description: e.target.value})}
                  />
                </div>
                <button type="submit" className="btn btn-primary">Create Service</button>
              </form>
            </div>
            
            <h2>All Services</h2>
            <div className="services-list">
              {services.map(service => (
                <div key={service.id} className="service-card card">
                  <h3>{service.name}</h3>
                  <p><strong>Price:</strong> ${service.price}</p>
                  <p><strong>Type:</strong> {service.service_type}</p>
                  <p><strong>Active:</strong> {service.is_active ? 'Yes' : 'No'}</p>
                </div>
              ))}
            </div>
          </div>
        )}
        
        {activeTab === 'modifications' && !loading && (
          <div className="modifications-section">
            <h2>Modification Requests</h2>
            {modifications.length === 0 ? (
              <p>No pending modification requests</p>
            ) : (
              <div className="modifications-list">
                {modifications.map(request => (
                  <div key={request.id} className="modification-card card">
                    <div className="modification-header">
                      <h3>Modification Request #{request.id}</h3>
                      <span className={`status-badge status-${request.status}`}>
                        {request.status}
                      </span>
                    </div>
                    <div className="modification-details">
                      <p><strong>Booking ID:</strong> {request.booking_id}</p>
                      {request.requested_check_in && (
                        <p><strong>Requested Check-in:</strong> {request.requested_check_in}</p>
                      )}
                      {request.requested_check_out && (
                        <p><strong>Requested Check-out:</strong> {request.requested_check_out}</p>
                      )}
                      {request.requested_service_ids && request.requested_service_ids.length > 0 && (
                        <p><strong>Requested Services:</strong> {request.requested_service_ids.join(', ')}</p>
                      )}
                      <p><strong>Created:</strong> {new Date(request.created_at).toLocaleString()}</p>
                    </div>
                    {request.status === 'pending' && (
                      <div className="modification-actions">
                        <button 
                          onClick={() => handleApproveModification(request.id)}
                          className="btn btn-primary"
                        >
                          Approve
                        </button>
                        <button 
                          onClick={() => handleRejectModification(request.id)}
                          className="btn btn-danger"
                        >
                          Reject
                        </button>
                      </div>
                    )}
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
        
        {activeTab === 'reports' && !loading && (
          <div className="reports-section">
            <div className="report-card card">
              <h2>Occupancy Report</h2>
              {reports.occupancy && (
                <div>
                  <p><strong>Total Bookings:</strong> {reports.occupancy.total_bookings}</p>
                  <div className="occupancy-by-category">
                    <h3>By Category:</h3>
                    {Object.entries(reports.occupancy.occupancy_by_category || {}).map(([category, data]) => (
                      <div key={category} className="category-stats">
                        <strong>{category}:</strong> {data.booked}/{data.total} ({data.percentage}%)
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
            
            <div className="report-card card">
              <h2>Financial Report</h2>
              {reports.financial && (
                <div>
                  <p><strong>Total Revenue:</strong> ${reports.financial.total_revenue?.toFixed(2)}</p>
                  <p><strong>Total Bookings:</strong> {reports.financial.total_bookings}</p>
                  <p><strong>Average Booking Value:</strong> ${reports.financial.average_booking_value?.toFixed(2)}</p>
                  <div className="revenue-by-category">
                    <h3>Revenue by Category:</h3>
                    {Object.entries(reports.financial.revenue_by_category || {}).map(([category, revenue]) => (
                      <div key={category}>
                        <strong>{category}:</strong> ${revenue.toFixed(2)}
                      </div>
                    ))}
                  </div>
                  <div className="revenue-by-month">
                    <h3>Revenue by Month:</h3>
                    {Object.entries(reports.financial.revenue_by_month || {}).map(([month, revenue]) => (
                      <div key={month}>
                        <strong>{month}:</strong> ${revenue.toFixed(2)}
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
            
            <div className="report-card card">
              <h2>Customer Report</h2>
              {reports.customers && (
                <div>
                  <p><strong>Total Customers:</strong> {reports.customers.total_customers}</p>
                  <p><strong>VIP Customers:</strong> {reports.customers.vip_customers}</p>
                  <div className="top-customers">
                    <h3>Top Customers:</h3>
                    {reports.customers.customers?.slice(0, 10).map((customer, idx) => (
                      <div key={customer.user_id} className="customer-item">
                        <strong>{idx + 1}. {customer.name}</strong> - 
                        ${customer.total_spent?.toFixed(2)} ({customer.total_bookings} bookings)
                        {customer.is_vip && <span className="vip-badge">VIP</span>}
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default AdminPanel;
