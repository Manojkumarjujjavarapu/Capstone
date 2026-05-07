import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { FiPackage, FiDollarSign, FiShoppingBag, FiAlertTriangle, FiPlus, FiArrowRight } from 'react-icons/fi';
import API from '../../api/axios';
import './Seller.css';

const SellerDashboard = () => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchDashboard = async () => {
      try { const res = await API.get('/seller/dashboard'); setData(res.data); } catch (err) { console.error(err); } finally { setLoading(false); }
    };
    fetchDashboard();
  }, []);

  const formatPrice = (p) => new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 }).format(p);

  if (loading) return <div className="page loading-page"><div className="spinner"></div></div>;

  return (
    <div className="page seller-page">
      <div className="container">
        <div className="seller-header">
          <div>
            <h1>Store Performance</h1>
            <p>Analytical overview of your commerce activity</p>
          </div>
          <Link to="/seller/products/add" className="btn btn-primary"><FiPlus /> Add Item</Link>
        </div>

        <div className="seller-nav">
          <Link to="/seller" className="seller-nav-link active">Performance</Link>
          <Link to="/seller/products" className="seller-nav-link">Inventory</Link>
          <Link to="/seller/orders" className="seller-nav-link">Logistics</Link>
        </div>

        <div className="stats-grid">
          <div className="stat-card animate-fade-in-up delay-1">
            <div className="stat-icon"><FiDollarSign /></div>
            <div><p className="stat-label">Net Sales</p><h3>{formatPrice(data?.total_revenue || 0)}</h3></div>
          </div>
          <div className="stat-card animate-fade-in-up delay-2">
            <div className="stat-icon"><FiShoppingBag /></div>
            <div><p className="stat-label">Transactions</p><h3>{data?.total_orders || 0}</h3></div>
          </div>
          <div className="stat-card animate-fade-in-up delay-3">
            <div className="stat-icon"><FiPackage /></div>
            <div><p className="stat-label">Total SKUs</p><h3>{data?.total_products || 0}</h3></div>
          </div>
        </div>

        <div className="dashboard-grid">
          <div className="card animate-fade-in">
            <h3>Recent Transactions</h3>
            {data?.recent_orders?.length > 0 ? (
              <div className="recent-orders-list">
                {data.recent_orders.map(order => (
                  <div key={order.id} className="recent-order-row">
                    <span className="order-id-mini">ID: {order.id.slice(-6).toUpperCase()}</span>
                    <span>{formatPrice(order.total)}</span>
                    <span className={`badge badge-${order.status === 'delivered' ? 'success' : order.status === 'shipped' ? 'info' : 'warning'}`}>{order.status}</span>
                  </div>
                ))}
              </div>
            ) : <p className="no-data">No recorded activity</p>}
            <Link to="/seller/orders" className="see-all-link">View Logistics <FiArrowRight /></Link>
          </div>

          <div className="card animate-fade-in delay-1">
            <h3>Inventory Notifications</h3>
            {data?.low_stock_products?.length > 0 ? (
              <div className="low-stock-list">
                {data.low_stock_products.map(p => (
                  <div key={p.id} className="low-stock-row">
                    <FiAlertTriangle className="alert-icon" />
                    <span>{p.title}</span>
                    <span className="badge badge-danger">LTD STOCK: {p.stock}</span>
                  </div>
                ))}
              </div>
            ) : <p className="no-data">Inventory levels established</p>}
          </div>
        </div>
      </div>
    </div>
  );
};

export default SellerDashboard;
