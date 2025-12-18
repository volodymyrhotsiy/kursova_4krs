import React from 'react';
import { Link } from 'react-router-dom';
import './Home.css';

function Home() {
  return (
    <div className="home">
      <div className="hero">
        <div className="container">
          <h1>Welcome to Hotel Management System</h1>
          <p>Book your perfect stay with ease</p>
          <Link to="/rooms" className="btn btn-primary">Browse Rooms</Link>
        </div>
      </div>
      <div className="container">
        <div className="features">
          <div className="feature-card">
            <h3>Easy Booking</h3>
            <p>Book your room online in just a few clicks</p>
          </div>
          <div className="feature-card">
            <h3>Best Prices</h3>
            <p>Competitive prices with special discounts</p>
          </div>
          <div className="feature-card">
            <h3>24/7 Support</h3>
            <p>Our team is always here to help you</p>
          </div>
        </div>
      </div>
    </div>
  );
}

export default Home;

