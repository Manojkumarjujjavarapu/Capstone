import { Link } from 'react-router-dom';
import { FiGithub, FiTwitter, FiInstagram, FiMail, FiHeart } from 'react-icons/fi';
import './Footer.css';

const Footer = () => {
  return (
    <footer className="footer">
      <div className="footer-container">
        <div className="footer-grid">
          <div className="footer-brand">
            <div className="footer-logo">
              <div className="brand-icon">S</div>
              <span>ShopNex</span>
            </div>
            <p className="footer-desc">AI-powered e-commerce platform delivering exceptional shopping experiences with intelligent customer support.</p>
            <div className="footer-socials">
              <a href="#" className="social-link"><FiGithub /></a>
              <a href="#" className="social-link"><FiTwitter /></a>
              <a href="#" className="social-link"><FiInstagram /></a>
              <a href="#" className="social-link"><FiMail /></a>
            </div>
          </div>
          
          <div className="footer-links">
            <h4>Shop</h4>
            <Link to="/products">All Products</Link>
            <Link to="/products?category=Electronics">Electronics</Link>
            <Link to="/products?category=Fashion">Fashion</Link>
            <Link to="/products?category=Home & Kitchen">Home & Kitchen</Link>
          </div>
          
          <div className="footer-links">
            <h4>Account</h4>
            <Link to="/profile">My Profile</Link>
            <Link to="/orders">My Orders</Link>
            <Link to="/cart">Shopping Cart</Link>
            <Link to="/register">Create Account</Link>
          </div>
          
          <div className="footer-links">
            <h4>Support</h4>
            <a href="#">Help Center</a>
            <a href="#">Shipping Info</a>
            <a href="#">Returns & Refunds</a>
            <a href="#">Contact Us</a>
          </div>
        </div>
        
        <div className="footer-bottom">
          <p>© 2026 ShopNex. All rights reserved.</p>
        </div>
      </div>
    </footer>
  );
};

export default Footer;
