import { useState, useEffect } from 'react';
import { FiPackage, FiTruck, FiCheck, FiClock } from 'react-icons/fi';
import API from '../api/axios';
import './Orders.css';

const Orders = () => {
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => { fetchOrders(); }, []);
  const fetchOrders = async () => {
    try { const res = await API.get('/orders'); setOrders(res.data.orders || []); } catch (err) { console.error(err); } finally { setLoading(false); }
  };

  const formatPrice = (p) => new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 }).format(p);
  const formatDate = (d) => new Date(d).toLocaleDateString('en-IN', { year: 'numeric', month: 'long', day: 'numeric' });

  const statusConfig = {
    pending: { icon: <FiClock />, class: 'badge-warning', label: 'Pending' },
    confirmed: { icon: <FiCheck />, class: 'badge-info', label: 'Confirmed' },
    processing: { icon: <FiPackage />, class: 'badge-primary', label: 'Processing' },
    shipped: { icon: <FiTruck />, class: 'badge-info', label: 'Shipped' },
    delivered: { icon: <FiCheck />, class: 'badge-success', label: 'Delivered' },
    cancelled: { icon: <FiClock />, class: 'badge-danger', label: 'Cancelled' },
  };

  if (loading) return <div className="page loading-page"><div className="spinner"></div></div>;

  return (
    <div className="page">
      <div className="container">
        <h1 className="page-title">My Orders</h1>
        {orders.length === 0 ? (
          <div className="empty-state"><FiPackage style={{ fontSize: '3rem', color: 'var(--text-muted)' }} /><h3>No orders yet</h3><p style={{ color: 'var(--text-muted)' }}>Start shopping to see your orders here!</p></div>
        ) : (
          <div className="orders-list">
            {orders.map((order, idx) => {
              const sc = statusConfig[order.status] || statusConfig.pending;
              return (
                <div key={order.id} className="order-card card animate-fade-in" style={{ animationDelay: `${idx * 0.1}s` }}>
                  <div className="order-header">
                    <div>
                      <span className="order-id">Order #{order.id.slice(-8).toUpperCase()}</span>
                      <span className="order-date">{formatDate(order.created_at)}</span>
                    </div>
                    <span className={`badge ${sc.class}`}>{sc.icon} {sc.label}</span>
                  </div>
                  <div className="order-items-row">
                    {order.items.map((item, i) => (
                      <div key={i} className="order-item-mini">
                        <img src={item.image || 'https://images.unsplash.com/photo-1579601332272-4cbd42f06b3a'} alt="" />
                        <div>
                          <p>{item.title}</p>
                          <span>Qty: {item.quantity} × {formatPrice(item.price)}</span>
                        </div>
                      </div>
                    ))}
                  </div>
                  <div className="order-footer">
                    <span>Total: <strong>{formatPrice(order.total)}</strong></span>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
};

export default Orders;
