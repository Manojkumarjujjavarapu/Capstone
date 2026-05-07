import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { FiUsers, FiShoppingBag, FiDollarSign, FiMessageCircle, FiAlertCircle, FiPackage, FiTrendingUp, FiThumbsUp, FiThumbsDown } from 'react-icons/fi';
import API from '../../api/axios';
import './Admin.css';

const AdminDashboard = () => {
  const navigate = useNavigate();
  const [analytics, setAnalytics] = useState(null);
  const [chatAnalytics, setChatAnalytics] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const [analyticsRes, chatRes] = await Promise.all([
        API.get('/admin/analytics'),
        API.get('/admin/chat-analytics')
      ]);
      setAnalytics(analyticsRes.data);
      setChatAnalytics(chatRes.data);
    } catch (err) {
      console.error('Failed to fetch analytics:', err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="admin-page page">
        <div className="container">
          <div className="loading-page"><div className="spinner"></div></div>
        </div>
      </div>
    );
  }

  const stats = [
    { icon: <FiUsers />, label: 'Total Users', value: analytics?.total_users || 0, color: '#000' },
    { icon: <FiPackage />, label: 'Total Products', value: analytics?.total_products || 0, color: '#333' },
    { icon: <FiShoppingBag />, label: 'Total Orders', value: analytics?.total_orders || 0, color: '#555' },
    { icon: <FiDollarSign />, label: 'Revenue', value: `$${(analytics?.total_revenue || 0).toLocaleString()}`, color: '#000' },
    { icon: <FiMessageCircle />, label: 'Chat Sessions', value: chatAnalytics?.total_chats || 0, color: '#333' },
    { icon: <FiAlertCircle />, label: 'Open Tickets', value: analytics?.total_tickets || 0, color: '#555' },
  ];

  const sentimentData = chatAnalytics?.sentiment || { positive: 0, neutral: 0, negative: 0 };
  const totalSentiment = sentimentData.positive + sentimentData.neutral + sentimentData.negative;

  return (
    <div className="admin-page page">
      <div className="container">
        {/* Header */}
        <div className="admin-header">
          <div>
            <h1>Admin Dashboard</h1>
            <p className="admin-subtitle">Platform overview and analytics</p>
          </div>
          <div className="admin-header-actions">
            <button className="btn btn-outline btn-sm" onClick={() => navigate('/admin/tickets')}>
              View Tickets
            </button>
            <button className="btn btn-outline btn-sm" onClick={() => navigate('/admin/live-support')}>
              Live Support
            </button>
          </div>
        </div>

        {/* Stats Grid */}
        <div className="admin-stats-grid">
          {stats.map((stat, i) => (
            <div key={i} className="admin-stat-card animate-fade-in" style={{ animationDelay: `${i * 0.1}s` }}>
              <div className="stat-icon" style={{ background: stat.color }}>{stat.icon}</div>
              <div className="stat-info">
                <span className="stat-value">{stat.value}</span>
                <span className="stat-label">{stat.label}</span>
              </div>
            </div>
          ))}
        </div>

        {/* Two Column Layout */}
        <div className="admin-grid-2">
          {/* Chatbot Analytics */}
          <div className="admin-card">
            <h3>Chatbot Analytics</h3>
            
            {/* Intent Breakdown */}
            <div className="analytics-section">
              <h4>Top Intents</h4>
              <div className="intent-bars">
                {Object.entries(chatAnalytics?.intents || {}).map(([intent, count]) => (
                  <div key={intent} className="intent-bar-item">
                    <div className="intent-bar-header">
                      <span className="intent-name">{intent.replace('_', ' ')}</span>
                      <span className="intent-count">{count}</span>
                    </div>
                    <div className="intent-bar-track">
                      <div 
                        className="intent-bar-fill" 
                        style={{ width: `${(count / (chatAnalytics?.total_chats || 1)) * 100}%` }}
                      />
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Sentiment */}
            <div className="analytics-section">
              <h4>Sentiment Analysis</h4>
              <div className="sentiment-grid">
                <div className="sentiment-item positive">
                  <FiThumbsUp />
                  <span className="sentiment-value">{sentimentData.positive}</span>
                  <span className="sentiment-label">Positive</span>
                  <span className="sentiment-pct">
                    {totalSentiment > 0 ? Math.round((sentimentData.positive / totalSentiment) * 100) : 0}%
                  </span>
                </div>
                <div className="sentiment-item neutral">
                  <FiTrendingUp />
                  <span className="sentiment-value">{sentimentData.neutral}</span>
                  <span className="sentiment-label">Neutral</span>
                  <span className="sentiment-pct">
                    {totalSentiment > 0 ? Math.round((sentimentData.neutral / totalSentiment) * 100) : 0}%
                  </span>
                </div>
                <div className="sentiment-item negative">
                  <FiThumbsDown />
                  <span className="sentiment-value">{sentimentData.negative}</span>
                  <span className="sentiment-label">Negative</span>
                  <span className="sentiment-pct">
                    {totalSentiment > 0 ? Math.round((sentimentData.negative / totalSentiment) * 100) : 0}%
                  </span>
                </div>
              </div>
            </div>

            {/* Resolution Rate */}
            <div className="analytics-section">
              <h4>Resolution Rate</h4>
              <div className="resolution-bar-container">
                <div className="resolution-bar">
                  <div 
                    className="resolution-fill" 
                    style={{ width: `${chatAnalytics?.feedback?.resolution_rate || 0}%` }}
                  />
                </div>
                <span className="resolution-text">{chatAnalytics?.feedback?.resolution_rate || 0}%</span>
              </div>
            </div>
          </div>

          {/* Order Status & Users */}
          <div className="admin-card">
            <h3>Order Status Breakdown</h3>
            <div className="analytics-section">
              <div className="status-list">
                {Object.entries(analytics?.order_statuses || {}).map(([status, count]) => (
                  <div key={status} className="status-item">
                    <span className={`status-dot ${status}`}></span>
                    <span className="status-name">{status}</span>
                    <span className="status-count">{count}</span>
                  </div>
                ))}
                {Object.keys(analytics?.order_statuses || {}).length === 0 && (
                  <p className="no-data">No orders yet</p>
                )}
              </div>
            </div>

            <div className="analytics-section" style={{ marginTop: '32px' }}>
              <h4>User Breakdown</h4>
              <div className="user-breakdown">
                <div className="user-type">
                  <span className="user-type-label">Customers</span>
                  <span className="user-type-value">{analytics?.user_breakdown?.customers || 0}</span>
                </div>
                <div className="user-type">
                  <span className="user-type-label">Sellers</span>
                  <span className="user-type-value">{analytics?.user_breakdown?.sellers || 0}</span>
                </div>
                <div className="user-type">
                  <span className="user-type-label">Admins</span>
                  <span className="user-type-value">{analytics?.user_breakdown?.admins || 0}</span>
                </div>
              </div>
            </div>

            <div className="analytics-section" style={{ marginTop: '32px' }}>
              <h4>Quick Stats</h4>
              <div className="quick-stats">
                <div className="quick-stat">
                  <span className="qs-label">Unique Chatters</span>
                  <span className="qs-value">{chatAnalytics?.unique_chatters || 0}</span>
                </div>
                <div className="quick-stat">
                  <span className="qs-label">Chats (7 days)</span>
                  <span className="qs-value">{chatAnalytics?.recent_chats || 0}</span>
                </div>
                <div className="quick-stat">
                  <span className="qs-label">Orders (7 days)</span>
                  <span className="qs-value">{analytics?.recent_orders_count || 0}</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default AdminDashboard;
