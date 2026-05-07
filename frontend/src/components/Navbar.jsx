import { useState, useRef, useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { FiSearch, FiMenu, FiX, FiUser } from 'react-icons/fi';
import { useAuth } from '../context/AuthContext';
import { useCart } from '../context/CartContext';
import './Navbar.css';

const Navbar = () => {
  const { user, logout } = useAuth();
  const { cartCount } = useCart();
  const navigate = useNavigate();
  const [searchQuery, setSearchQuery] = useState('');
  const [mobileMenu, setMobileMenu] = useState(false);
  const [userMenu, setUserMenu] = useState(false);
  const [scrolled, setScrolled] = useState(false);
  const menuRef = useRef(null);

  useEffect(() => {
    const handleScroll = () => setScrolled(window.scrollY > 20);
    const handleClickOutside = (e) => {
      if (menuRef.current && !menuRef.current.contains(e.target)) setUserMenu(false);
    };
    window.addEventListener('scroll', handleScroll);
    document.addEventListener('mousedown', handleClickOutside);
    return () => {
      window.removeEventListener('scroll', handleScroll);
      document.removeEventListener('mousedown', handleClickOutside);
    };
  }, []);

  const handleSearch = (e) => {
    e.preventDefault();
    if (searchQuery.trim()) {
      navigate(`/products?search=${encodeURIComponent(searchQuery.trim())}`);
      setSearchQuery('');
      setMobileMenu(false);
    }
  };

  const handleLogout = () => {
    logout();
    setUserMenu(false);
    navigate('/');
  };

  return (
    <nav className={`navbar ${scrolled ? 'navbar-scrolled' : ''}`}>
      <div className="navbar-inner">
        {/* Left: Mobile Toggle & Desktop Search */}
        <div className="navbar-left">
          <button className="mobile-toggle" onClick={() => setMobileMenu(!mobileMenu)}>
            {mobileMenu ? <FiX /> : <FiMenu />}
          </button>
          
          <form className="navbar-search desktop-only" onSubmit={handleSearch}>
            <input
              type="text"
              placeholder="Search..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
            />
            <button type="submit" className="search-btn">
              <FiSearch className="search-icon" />
            </button>
          </form>
        </div>

        {/* Center: Brand Logo */}
        <div className="navbar-center">
          <Link to="/" className="navbar-brand">
            <span className="brand-text">SHOPNEX</span>
          </Link>
        </div>

        {/* Right: Navigation Links & Actions */}
        <div className="navbar-right">
          <Link to="/products" className="nav-link desktop-only">Shop</Link>
          
          {user ? (
            <div className="user-menu-wrapper" ref={menuRef}>
              <button className="user-menu-trigger desktop-only" onClick={() => setUserMenu(!userMenu)}>
                <span>Account</span>
                {/* <FiUser size={16} /> */}
              </button>
              <button className="user-menu-trigger mobile-toggle" onClick={() => setUserMenu(!userMenu)}>
                {/* <FiUser size={20} /> */}
              </button>
              
              {userMenu && (
                <div className="user-dropdown">
                  <div className="dropdown-header">
                    <p className="dropdown-name">{user.name}</p>
                    <p className="dropdown-email">{user.email}</p>
                  </div>
                  <Link to="/profile" className="dropdown-item" onClick={() => setUserMenu(false)}>Profile</Link>
                  <Link to="/orders" className="dropdown-item" onClick={() => setUserMenu(false)}>Orders</Link>
                  {user.role === 'seller' && (
                    <Link to="/seller" className="dropdown-item" onClick={() => setUserMenu(false)}>Seller Dashboard</Link>
                  )}
                  {['admin', 'seller'].includes(user.role) && (
                    <>
                      <Link to="/admin" className="dropdown-item" onClick={() => setUserMenu(false)}>Admin Dashboard</Link>
                      <Link to="/predictions" className="dropdown-item" onClick={() => setUserMenu(false)}>Demand Forecasting</Link>
                      <Link to="/anomalies" className="dropdown-item" onClick={() => setUserMenu(false)}>Anomaly Detection</Link>
                      <Link to="/admin/tickets" className="dropdown-item" onClick={() => setUserMenu(false)}>Support Tickets</Link>
                      <Link to="/admin/live-support" className="dropdown-item" onClick={() => setUserMenu(false)}>Live Support</Link>
                    </>
                  )}
                  <button className="dropdown-item logout-item" onClick={handleLogout}>Sign Out</button>
                </div>
              )}
            </div>
          ) : (
            <Link to="/login" className="nav-link">Sign In</Link>
          )}

          <Link to="/cart" className="cart-link">
            Cart ({cartCount || 0})
          </Link>
        </div>
      </div>

      {/* Mobile Menu Dropdown */}
      {mobileMenu && (
        <div className="mobile-menu">
          <form className="navbar-search" style={{ display: 'flex', width: '100%', marginBottom: '10px' }} onSubmit={handleSearch}>
            <input
              type="text"
              placeholder="Search..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              style={{ width: '100%' }}
            />
            <button type="submit" className="search-btn"><FiSearch /></button>
          </form>
          <Link to="/products" className="mobile-link" onClick={() => setMobileMenu(false)}>Shop Collection</Link>
          {user && <Link to="/orders" className="mobile-link" onClick={() => setMobileMenu(false)}>Orders</Link>}
          {user?.role === 'seller' && <Link to="/seller" className="mobile-link" onClick={() => setMobileMenu(false)}>Seller Dashboard</Link>}
          {user && ['admin', 'seller'].includes(user.role) && <Link to="/admin" className="mobile-link" onClick={() => setMobileMenu(false)}>Admin Dashboard</Link>}
          {user && ['admin', 'seller'].includes(user.role) && <Link to="/admin/live-support" className="mobile-link" onClick={() => setMobileMenu(false)}>Live Support</Link>}
        </div>
      )}
    </nav>
  );
};

export default Navbar;
