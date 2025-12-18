import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import './Navbar.css';

function Navbar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/');
  };

  return (
    <nav className="navbar">
      <div className="container">
        <Link to="/" className="navbar-brand">
          Hotel Management
        </Link>
        <div className="navbar-menu">
          <Link to="/" className="navbar-item">Home</Link>
          {user && user.role === 'client' && (
            <Link to="/rooms" className="navbar-item">Rooms</Link>
          )}
          {user ? (
            <>
              <Link to="/dashboard" className="navbar-item">Dashboard</Link>
              {user.role === 'room_owner' && (
                <Link to="/admin" className="navbar-item">Room Owner Panel</Link>
              )}
              <span className="navbar-item">Hello, {user.name}</span>
              <button onClick={handleLogout} className="btn btn-secondary">
                Logout
              </button>
            </>
          ) : (
            <>
              <Link to="/login" className="navbar-item">Login</Link>
              <Link to="/register" className="navbar-item">Register</Link>
            </>
          )}
        </div>
      </div>
    </nav>
  );
}

export default Navbar;

