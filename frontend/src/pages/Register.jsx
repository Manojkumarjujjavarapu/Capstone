import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { FiUser, FiMail, FiLock, FiArrowRight } from 'react-icons/fi';
import { useAuth } from '../context/AuthContext';
import toast from 'react-hot-toast';
import './Auth.css';

const Register = () => {
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [role, setRole] = useState('customer');
  const [loading, setLoading] = useState(false);
  const { register } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      await register(name, email, password, role);
      toast.success('Account created successfully!');
      navigate(role === 'seller' ? '/seller' : '/');
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Registration failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="page auth-page">
      <div className="auth-container animate-scale-in">
        <div className="auth-header">
          <div className="auth-logo"><div className="brand-icon">S</div></div>
          <h1>Create Account</h1>
          <p>Join ShopNex today</p>
        </div>
        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label><FiUser /> Full Name</label>
            <input type="text" className="form-input" placeholder="John Doe" value={name} onChange={e => setName(e.target.value)} required minLength={2} />
          </div>
          <div className="form-group">
            <label><FiMail /> Email</label>
            <input type="email" className="form-input" placeholder="john@example.com" value={email} onChange={e => setEmail(e.target.value)} required />
          </div>
          <div className="form-group">
            <label><FiLock /> Password</label>
            <input type="password" className="form-input" placeholder="Min 6 characters" value={password} onChange={e => setPassword(e.target.value)} required minLength={6} />
          </div>
          <div className="form-group">
  <label>Account Type</label>

  <div style={{ display: "flex", width: "100%", marginTop: "10px", gap: "10px" }}>
    
    <button
      type="button"
      onClick={() => setRole("customer")}
      style={{
        flex: 1,
        padding: "14px",
        border: role === "customer" ? "2px solid #222" : "1px solid #ccc",
        background: role === "customer" ? "#f5f5f5" : "white",
        color: "#333",
        borderRadius: "4px",
        fontSize: "16px",
        cursor: "pointer",
        outline: "none",
        boxShadow: "none",
        transition: "all 0.2s ease"
      }}
    >
      Customer
    </button>

    <button
      type="button"
      onClick={() => setRole("seller")}
      style={{
        flex: 1,
        padding: "14px",
        border: role === "seller" ? "2px solid #222" : "1px solid #ccc",
        background: role === "seller" ? "#f5f5f5" : "white",
        color: "#333",
        borderRadius: "4px",
        fontSize: "16px",
        cursor: "pointer",
        outline: "none",
        boxShadow: "none",
        transition: "all 0.2s ease"
      }}
    >
      Seller
    </button>

  </div>
</div>
          <button type="submit" className="btn btn-primary btn-lg auth-btn" disabled={loading}>
            {loading ? 'Creating...' : 'Create Account'} <FiArrowRight />
          </button>
        </form>
        <div className="auth-footer">
          <p>Already have an account? <Link to="/login">Sign In</Link></p>
        </div>
      </div>
    </div>
  );
};

export default Register;
