import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import API from '../../api/axios';
import toast from 'react-hot-toast';
import './Seller.css';

const SellerOrders = () => {
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => { fetchOrders(); }, []);
  const fetchOrders = async () => {
    try { const res = await API.get('/seller/orders'); setOrders(res.data.orders || []); } catch (err) { console.error(err); } finally { setLoading(false); }
  };

  const updateStatus = async (orderId, status) => {
    try {
      await API.put(`/orders/${orderId}/status`, { status });
      toast.success(`Order status updated to ${status}`);
      fetchOrders();
    } catch (err) {
      toast.error('Failed to update status');
    }
  };

  const formatPrice = (p) => new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 }).format(p);
  const formatDate = (d) => new Date(d).toLocaleDateString('en-IN', { year: 'numeric', month: 'short', day: 'numeric' });

  if (loading) return <div className="page loading-page"><div className="spinner"></div></div>;

  return (
    <div className="page seller-page">
      <div className="container">
        <h1>Logistics Management</h1>
        <div className="seller-nav">
          <Link to="/seller" className="seller-nav-link">Performance</Link>
          <Link to="/seller/products" className="seller-nav-link">Inventory</Link>
          <Link to="/seller/orders" className="seller-nav-link active">Logistics</Link>
        </div>
        {orders.length === 0 ? (
          <div className="empty-state"><p>No orders in queue</p></div>
        ) : (
          <div className="orders-manage-list">
            {orders.map((order, idx) => (
              <div key={order.id} className="order-manage-card card animate-fade-in" style={{ animationDelay: `${idx * 0.05}s` }}>
                <div className="order-manage-header">
                  <div>
                    <strong style={{ fontFamily: 'var(--font-display)', letterSpacing: '0.05em' }}>LOGISTICS #{order.id.slice(-8).toUpperCase()}</strong>
                    <span className="order-date">{formatDate(order.created_at)}</span>
                  </div>
                  <span className="order-total">{formatPrice(order.total)}</span>
                </div>
                <div className="order-manage-items">
                  {order.items.map((item, i) => (
                    <div key={i} className="order-manage-item">
                      <img src={item.image || 'https://images.unsplash.com/photo-1579601332272-4cbd42f06b3a'} alt="" />
                      <span style={{ fontWeight: 500 }}>{item.title}</span>
                      <span className="item-qty">QUANTITY: {item.quantity}</span>
                    </div>
                  ))}
                </div>
                <div className="order-manage-footer">
                  <span className={`badge badge-${order.status === 'delivered' ? 'success' : order.status === 'cancelled' ? 'danger' : 'primary'}`}>{order.status.toUpperCase()}</span>
                  <select className="status-select" value={order.status} onChange={e => updateStatus(order.id, e.target.value)}>
                    <option value="pending">PENDING</option>
                    <option value="confirmed">CONFIRMED</option>
                    <option value="processing">PROCESSING</option>
                    <option value="shipped">SHIPPED</option>
                    <option value="delivered">DELIVERED</option>
                    <option value="cancelled">CANCELLED</option>
                  </select>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default SellerOrders;
