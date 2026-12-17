import { useState } from "react";
import { Link, NavLink, useNavigate } from "react-router-dom";
import { useAuth } from "../services/authContext";

export default function Navbar() {
  const { user, isAuthenticated, logout } = useAuth();
  const [menuOpen, setMenuOpen] = useState(false);
  const navigate = useNavigate();

  const handleLogout = async () => {
    setMenuOpen(false);
    await logout();
    navigate("/login");
  };

  const closeMenu = () => setMenuOpen(false);

  return (
    <header className="navbar">
      <div className="navbar-inner">
        <Link to="/" className="brand" onClick={closeMenu}>
          <span className="brand-badge" aria-hidden="true">
            ✈
          </span>
          <span>AI Travel Agent</span>
        </Link>

        <button
          type="button"
          className="nav-toggle"
          onClick={() => setMenuOpen((prev) => !prev)}
          aria-expanded={menuOpen}
          aria-label="Toggle navigation menu"
        >
          {menuOpen ? "Close" : "Menu"}
        </button>

        <nav className={`nav-links ${menuOpen ? "open" : ""}`} aria-label="Main navigation">
          <NavLink to="/" end className="nav-link" onClick={closeMenu}>
            Home
          </NavLink>
          <NavLink to="/search" className="nav-link" onClick={closeMenu}>
            Travel Search
          </NavLink>
          <NavLink to="/hotels" className="nav-link" onClick={closeMenu}>
            Hotels
          </NavLink>
          <NavLink to="/transport" className="nav-link" onClick={closeMenu}>
            Transport
          </NavLink>
          {isAuthenticated && (
            <>
              <NavLink to="/itinerary" className="nav-link" onClick={closeMenu}>
                AI Itinerary
              </NavLink>
              <NavLink to="/trips" className="nav-link" onClick={closeMenu}>
                Saved Trips
              </NavLink>
              <NavLink to="/bookings" className="nav-link" onClick={closeMenu}>
                Bookings
              </NavLink>
              <NavLink to="/dashboard" className="nav-link" onClick={closeMenu}>
                Dashboard
              </NavLink>
            </>
          )}
        </nav>

        <div className="nav-actions">
          {isAuthenticated ? (
            <>
              <span className="user-pill" title={user?.email}>
                {user?.name}
              </span>
              <button type="button" className="btn btn-secondary btn-sm" onClick={handleLogout}>
                Logout
              </button>
            </>
          ) : (
            <>
              <Link to="/login" className="btn btn-secondary btn-sm" onClick={closeMenu}>
                Login
              </Link>
              <Link to="/register" className="btn btn-primary btn-sm" onClick={closeMenu}>
                Register
              </Link>
            </>
          )}
        </div>
      </div>
    </header>
  );
}
