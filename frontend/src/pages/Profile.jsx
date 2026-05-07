import { useState } from 'react';
import { FiUser, FiMail, FiPhone, FiMapPin, FiSave } from 'react-icons/fi';
import API from '../api/axios';
import { useAuth } from '../context/AuthContext';
import toast from 'react-hot-toast';
import './Profile.css';

const Profile = () => {
  const { user, updateUser } = useAuth();
  const [formData, setFormData] = useState({
    name: user?.name || '',
    phone: user?.phone || '',
    street: user?.address?.street || '',
    city: user?.address?.city || '',
    state: user?.address?.state || '',
    zip_code: user?.address?.zip_code || '',
    country: user?.address?.country || 'India',
  });
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      const res = await API.put('/auth/me', {
        name: formData.name,
        phone: formData.phone,
        address: { street: formData.street, city: formData.city, state: formData.state, zip_code: formData.zip_code, country: formData.country }
      });
      updateUser(res.data);
      toast.success('Profile updated!');
    } catch (err) {
      toast.error('Failed to update profile');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="page">
      <div className="container" style={{ maxWidth: 700 }}>
        <h1 className="page-title">My Profile</h1>
        <div className="profile-card card animate-fade-in">
          <div className="profile-header">
            <div className="profile-avatar">{user?.name?.charAt(0).toUpperCase()}</div>
            <div>
              <h2>{user?.name}</h2>
              <p>{user?.email}</p>
              <span className={`badge ${user?.role === 'seller' ? 'badge-primary' : 'badge-success'}`}>{user?.role}</span>
            </div>
          </div>
          <form onSubmit={handleSubmit}>
            <div className="form-row" style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16 }}>
              <div className="form-group"><label><FiUser /> Name</label><input className="form-input" value={formData.name} onChange={e => setFormData({...formData, name: e.target.value})} /></div>
              <div className="form-group"><label><FiPhone /> Phone</label><input className="form-input" value={formData.phone} onChange={e => setFormData({...formData, phone: e.target.value})} /></div>
            </div>
            <h3 style={{ margin: '24px 0 16px', display: 'flex', alignItems: 'center', gap: 8 }}><FiMapPin /> Address</h3>
            <div className="form-group"><label>Street</label><input className="form-input" value={formData.street} onChange={e => setFormData({...formData, street: e.target.value})} /></div>
            <div className="form-row" style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16 }}>
              <div className="form-group"><label>City</label><input className="form-input" value={formData.city} onChange={e => setFormData({...formData, city: e.target.value})} /></div>
              <div className="form-group"><label>State</label><input className="form-input" value={formData.state} onChange={e => setFormData({...formData, state: e.target.value})} /></div>
            </div>
            <div className="form-row" style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16 }}>
              <div className="form-group"><label>ZIP Code</label><input className="form-input" value={formData.zip_code} onChange={e => setFormData({...formData, zip_code: e.target.value})} /></div>
              <div className="form-group"><label>Country</label><input className="form-input" value={formData.country} onChange={e => setFormData({...formData, country: e.target.value})} /></div>
            </div>
            <button type="submit" className="btn btn-primary btn-lg" style={{ width: '100%' }} disabled={loading}>
              <FiSave /> {loading ? 'Saving...' : 'Save Changes'}
            </button>
          </form>
        </div>
      </div>
    </div>
  );
};

export default Profile;
