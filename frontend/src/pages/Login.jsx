import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import toast from 'react-hot-toast';
import './Auth.css';

const Login = () => {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const { login } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      const user = await login(email, password);
      toast.success(`Welcome back, ${user.name}!`);
      navigate(user.role === 'seller' ? '/seller' : '/');
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Login failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="page auth-page">
      <div className="auth-wrapper" style={{ width: '100%', maxWidth: '400px' }}>
        {/*<div className="auth-logo">
          <Link to="/" style={{ textDecoration: 'none' }}>
            <span style={{ fontFamily: 'var(--font-display)', fontSize: '28px', color: 'var(--text-primary)', letterSpacing: '0.15em', textTransform: 'uppercase' }}>SHOPNEX</span>
          </Link>
        </div>*/}
        <span style={{ marginRight: '10px' }}></span>
        <div className="auth-container">
          <div className="auth-header">
            <h1>Sign In</h1>
            <p>Enter your details to proceed</p>
          </div>
          
          <form onSubmit={handleSubmit}>
            <div className="form-group">
              <label>Email Address</label>
              <input type="email" className="form-input" value={email} onChange={e => setEmail(e.target.value)} required placeholder="Enter your email" />
            </div>
            <div className="form-group">
              <label>Password</label>
              <input type="password" className="form-input" value={password} onChange={e => setPassword(e.target.value)} required placeholder="Enter your password" />
            </div>
            <button type="submit" className="auth-btn" disabled={loading}>
              {loading ? 'Authenticating...' : 'Sign In'}
            </button>
          </form>
          
          <div className="auth-footer">
            <p>By signing in, you agree to our <Link to="#">Terms of Service</Link> and <Link to="#">Privacy Policy</Link>.</p>
          </div>
        </div>

        <div className="auth-divider">Not Registered?</div>
        <Link to="/register" className="create-account-btn">Create an Account</Link>

        <div className="demo-accounts">
          <p className="demo-title">Demo Accounts</p>
          <div className="demo-row" onClick={() => { setEmail('john@example.com'); setPassword('customer123'); }}>
            <span>Customer:</span> john@example.com / customer123
          </div>
          <div className="demo-row" onClick={() => { setEmail('seller@shopnex.com'); setPassword('seller123'); }}>
            <span>Seller:</span> seller@shopnex.com / seller123
          </div>
        </div>
      </div>
    </div>
  );
};

export default Login;
