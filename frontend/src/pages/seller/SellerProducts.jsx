import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { FiPlus, FiEdit, FiTrash2, FiStar } from 'react-icons/fi';
import API from '../../api/axios';
import toast from 'react-hot-toast';
import './Seller.css';

const SellerProducts = () => {
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => { fetchProducts(); }, []);
  const fetchProducts = async () => {
    try { const res = await API.get('/seller/products'); setProducts(res.data.products || []); } catch (err) { console.error(err); } finally { setLoading(false); }
  };

  const handleDelete = async (id) => {
    if (!confirm('Delete this product?')) return;
    try { await API.delete(`/products/${id}`); toast.success('Product deleted'); fetchProducts(); } catch (err) { toast.error('Failed to delete'); }
  };

  const formatPrice = (p) => new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 }).format(p);

  if (loading) return <div className="page loading-page"><div className="spinner"></div></div>;

  return (
    <div className="page seller-page">
      <div className="container">
        <div className="seller-header">
          <h1>Product Inventory</h1>
          <Link to="/seller/products/add" className="btn btn-primary"><FiPlus /> Add Item</Link>
        </div>
        <div className="seller-nav">
          <Link to="/seller" className="seller-nav-link">Performance</Link>
          <Link to="/seller/products" className="seller-nav-link active">Inventory</Link>
          <Link to="/seller/orders" className="seller-nav-link">Logistics</Link>
        </div>
        {products.length === 0 ? (
          <div className="empty-state"><p>No items recorded</p><Link to="/seller/products/add" className="btn btn-primary">Add Exclusive Item</Link></div>
        ) : (
          <div className="products-table-wrapper">
            <table className="products-table">
              <thead><tr><th>Item Details</th><th>Price</th><th>Availability</th><th>Critique</th><th>Actions</th></tr></thead>
              <tbody>
                {products.map(p => (
                  <tr key={p.id} className="animate-fade-in">
                    <td>
                      <div className="table-product">
                        <img src={p.images?.[0] || 'https://images.unsplash.com/photo-1579601332272-4cbd42f06b3a'} alt="" />
                        <div><strong>{p.title}</strong><span>{p.category}</span></div>
                      </div>
                    </td>
                    <td>{formatPrice(p.price)}</td>
                    <td><span className={`badge ${p.stock <= 5 ? 'badge-danger' : 'badge-success'}`}>{p.stock <= 5 ? `LTD STOCK: ${p.stock}` : `IN STOCK: ${p.stock}`}</span></td>
                    <td><FiStar style={{color: 'var(--text-primary)', fill: 'var(--text-primary)', verticalAlign: 'middle'}} /> {p.avg_rating}</td>
                    <td>
                      <div className="table-actions">
                        <button className="btn btn-outline btn-sm" onClick={() => handleDelete(p.id)} title="Archive"><FiTrash2 /></button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
};

export default SellerProducts;
