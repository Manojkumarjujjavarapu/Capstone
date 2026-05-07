import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { FiSave, FiPlus, FiX } from 'react-icons/fi';
import API from '../../api/axios';
import toast from 'react-hot-toast';
import './Seller.css';

const AddProduct = () => {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [form, setForm] = useState({
    title: '', description: '', price: '', compare_price: '', category: 'Electronics', subcategory: '', brand: '', stock: '', tags: '', images: ''
  });

  const categories = ['Electronics', 'Fashion', 'Home & Kitchen', 'Gaming', 'Books', 'Sports', 'Beauty', 'Automotive'];

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      const productData = {
        title: form.title,
        description: form.description,
        price: parseFloat(form.price),
        compare_price: form.compare_price ? parseFloat(form.compare_price) : null,
        category: form.category,
        subcategory: form.subcategory || null,
        brand: form.brand || null,
        stock: parseInt(form.stock) || 0,
        tags: form.tags ? form.tags.split(',').map(t => t.trim()) : [],
        images: form.images ? form.images.split(',').map(u => u.trim()) : [],
      };
      await API.post('/products', productData);
      toast.success('Product created!');
      navigate('/seller/products');
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Failed to create product');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="page seller-page">
      <div className="container" style={{ maxWidth: 800 }}>
        <div className="seller-header">
          <h1>Curate Item</h1>
          <Link to="/seller/products" className="btn btn-outline"><FiX /> Discard</Link>
        </div>
        <div className="seller-nav">
          <Link to="/seller" className="seller-nav-link">Performance</Link>
          <Link to="/seller/products" className="seller-nav-link active">Inventory</Link>
          <Link to="/seller/orders" className="seller-nav-link">Logistics</Link>
        </div>
        <form className="card animate-fade-in" onSubmit={handleSubmit}>
          <div className="form-group"><label>Product Title</label><input className="form-input" value={form.title} onChange={e => setForm({...form, title: e.target.value})} required minLength={2} placeholder="e.g. MONOGRAM EMBOSSED LEATHER" /></div>
          <div className="form-group"><label>Descriptive Context</label><textarea className="form-input" rows="4" value={form.description} onChange={e => setForm({...form, description: e.target.value})} required minLength={10} placeholder="Provide an elegant description of the item..." /></div>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 32 }}>
            <div className="form-group"><label>Price (₹)</label><input type="number" className="form-input" value={form.price} onChange={e => setForm({...form, price: e.target.value})} required min="1" placeholder="Valuation" /></div>
            <div className="form-group"><label>Original Price (₹)</label><input type="number" className="form-input" value={form.compare_price} onChange={e => setForm({...form, compare_price: e.target.value})} placeholder="Market value" /></div>
          </div>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 32 }}>
            <div className="form-group"><label>Collection category</label><select className="form-input" value={form.category} onChange={e => setForm({...form, category: e.target.value})}>{categories.map(c => <option key={c} value={c}>{c}</option>)}</select></div>
            <div className="form-group"><label>House / Brand</label><input className="form-input" value={form.brand} onChange={e => setForm({...form, brand: e.target.value})} placeholder="e.g. LOUIS VUITTON" /></div>
          </div>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 32 }}>
            <div className="form-group"><label>Stock Unit (SKU)</label><input type="number" className="form-input" value={form.stock} onChange={e => setForm({...form, stock: e.target.value})} required min="0" placeholder="Available units" /></div>
            <div className="form-group"><label>Sub-section</label><input className="form-input" value={form.subcategory} onChange={e => setForm({...form, subcategory: e.target.value})} placeholder="Sub-collection" /></div>
          </div>
          <div className="form-group"><label>Media Assets (URLs)</label><input className="form-input" value={form.images} onChange={e => setForm({...form, images: e.target.value})} placeholder="High-resolution URLs, comma-separated" /></div>
          <div className="form-group"><label>Metadata Tags</label><input className="form-input" value={form.tags} onChange={e => setForm({...form, tags: e.target.value})} placeholder="silk, leather, handmade" /></div>
          <button type="submit" className="btn btn-primary btn-lg" style={{ width: '100%', marginTop: 'var(--space-md)' }} disabled={loading}>
            <FiSave /> {loading ? 'SAVING...' : 'PUBLISH PRODUCT'}
          </button>
        </form>
      </div>
    </div>
  );
};

export default AddProduct;
