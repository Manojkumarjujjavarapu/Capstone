import { useState, useEffect } from 'react';
import { FiAlertCircle, FiClock, FiCheckCircle, FiUser, FiChevronRight, FiMessageCircle } from 'react-icons/fi';
import API from '../../api/axios';
import './Admin.css';

const AdminTickets = () => {
  const [tickets, setTickets] = useState([]);
  const [selectedTicket, setSelectedTicket] = useState(null);
  const [filter, setFilter] = useState('all');
  const [loading, setLoading] = useState(true);
  const [replyText, setReplyText] = useState('');

  useEffect(() => {
    fetchTickets();
  }, [filter]);

  const fetchTickets = async () => {
    try {
      const params = filter !== 'all' ? `?status=${filter}` : '';
      const res = await API.get(`/admin/tickets${params}`);
      setTickets(res.data.tickets || []);
    } catch (err) {
      console.error('Failed to fetch tickets:', err);
    } finally {
      setLoading(false);
    }
  };

  const loadTicketDetail = async (ticketId) => {
    try {
      const res = await API.get(`/admin/tickets/${ticketId}`);
      setSelectedTicket(res.data);
    } catch (err) {
      console.error('Failed to load ticket:', err);
    }
  };

  const updateTicketStatus = async (ticketId, status) => {
    try {
      await API.put(`/admin/tickets/${ticketId}`, { status });
      fetchTickets();
      if (selectedTicket?.id === ticketId) {
        loadTicketDetail(ticketId);
      }
    } catch (err) {
      console.error('Failed to update ticket:', err);
    }
  };

  const sendReply = async () => {
    if (!replyText.trim() || !selectedTicket) return;
    try {
      await API.post(`/admin/tickets/${selectedTicket.id}/message`, { message: replyText });
      setReplyText('');
      loadTicketDetail(selectedTicket.id);
    } catch (err) {
      console.error('Failed to send reply:', err);
    }
  };

  const getPriorityClass = (priority) => {
    const classes = { urgent: 'priority-urgent', high: 'priority-high', medium: 'priority-medium', low: 'priority-low' };
    return classes[priority] || 'priority-medium';
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'open': return <FiAlertCircle />;
      case 'in_progress': return <FiClock />;
      case 'resolved': case 'closed': return <FiCheckCircle />;
      default: return <FiAlertCircle />;
    }
  };

  const formatDate = (dateStr) => {
    return new Date(dateStr).toLocaleDateString('en-US', { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' });
  };

  return (
    <div className="admin-page page">
      <div className="container">
        <div className="admin-header">
          <div>
            <h1>Support Tickets</h1>
            <p className="admin-subtitle">{tickets.length} ticket{tickets.length !== 1 ? 's' : ''}</p>
          </div>
        </div>

        {/* Filters */}
        <div className="ticket-filters">
          {['all', 'open', 'in_progress', 'resolved', 'closed'].map(f => (
            <button
              key={f}
              className={`filter-btn ${filter === f ? 'active' : ''}`}
              onClick={() => setFilter(f)}
            >
              {f === 'all' ? 'All' : f.replace('_', ' ')}
            </button>
          ))}
        </div>

        <div className="tickets-layout">
          {/* Ticket List */}
          <div className="tickets-list">
            {loading ? (
              <div className="loading-page"><div className="spinner"></div></div>
            ) : tickets.length === 0 ? (
              <div className="no-tickets">
                <FiCheckCircle className="no-tickets-icon" />
                <p>No tickets found</p>
              </div>
            ) : (
              tickets.map(ticket => (
                <div
                  key={ticket.id}
                  className={`ticket-card ${selectedTicket?.id === ticket.id ? 'active' : ''}`}
                  onClick={() => loadTicketDetail(ticket.id)}
                >
                  <div className="ticket-card-header">
                    <span className={`ticket-status-badge ${ticket.status}`}>
                      {getStatusIcon(ticket.status)} {ticket.status.replace('_', ' ')}
                    </span>
                    <span className={`ticket-priority ${getPriorityClass(ticket.priority)}`}>
                      {ticket.priority}
                    </span>
                  </div>
                  <h4 className="ticket-subject">{ticket.subject}</h4>
                  <div className="ticket-meta">
                    <span><FiUser /> {ticket.user_name}</span>
                    <span>{formatDate(ticket.created_at)}</span>
                  </div>
                  <FiChevronRight className="ticket-arrow" />
                </div>
              ))
            )}
          </div>

          {/* Ticket Detail */}
          <div className="ticket-detail">
            {selectedTicket ? (
              <>
                <div className="ticket-detail-header">
                  <h3>{selectedTicket.subject}</h3>
                  <div className="ticket-detail-meta">
                    <span className={`ticket-status-badge ${selectedTicket.status}`}>
                      {selectedTicket.status.replace('_', ' ')}
                    </span>
                    <span className={`ticket-priority ${getPriorityClass(selectedTicket.priority)}`}>
                      {selectedTicket.priority}
                    </span>
                  </div>
                </div>

                <div className="ticket-info-bar">
                  <span><FiUser /> {selectedTicket.user_name} ({selectedTicket.user_email})</span>
                  <span>Created: {formatDate(selectedTicket.created_at)}</span>
                </div>

                {selectedTicket.description && (
                  <div className="ticket-description">
                    <p>{selectedTicket.description}</p>
                  </div>
                )}

                {/* Chat History Context */}
                {selectedTicket.chat_history && selectedTicket.chat_history.length > 0 && (
                  <div className="ticket-chat-history">
                    <h4>Previous Chat Context</h4>
                    {selectedTicket.chat_history.map((msg, i) => (
                      <div key={i} className="history-msg">
                        <span className="history-user">Customer:</span> {msg.message}
                        <br />
                        <span className="history-bot">AI:</span> {msg.response?.substring(0, 150)}...
                      </div>
                    ))}
                  </div>
                )}

                {/* Messages */}
                <div className="ticket-messages">
                  <h4>Conversation</h4>
                  {selectedTicket.messages?.map((msg, i) => (
                    <div key={i} className={`ticket-msg ${msg.sender_role || 'system'}`}>
                      <div className="ticket-msg-header">
                        <span className="ticket-msg-sender">{msg.sender}</span>
                        <span className="ticket-msg-time">{msg.timestamp ? formatDate(msg.timestamp) : ''}</span>
                      </div>
                      <p>{msg.message}</p>
                    </div>
                  ))}
                </div>

                {/* Reply */}
                <div className="ticket-reply">
                  <input
                    type="text"
                    placeholder="Type your reply..."
                    value={replyText}
                    onChange={(e) => setReplyText(e.target.value)}
                    onKeyDown={(e) => e.key === 'Enter' && sendReply()}
                  />
                  <button onClick={sendReply} disabled={!replyText.trim()}>Send</button>
                </div>

                {/* Actions */}
                <div className="ticket-actions">
                  {selectedTicket.status !== 'resolved' && (
                    <button className="btn btn-primary btn-sm" onClick={() => updateTicketStatus(selectedTicket.id, 'resolved')}>
                      Mark Resolved
                    </button>
                  )}
                  {selectedTicket.status !== 'closed' && (
                    <button className="btn btn-outline btn-sm" onClick={() => updateTicketStatus(selectedTicket.id, 'closed')}>
                      Close Ticket
                    </button>
                  )}
                  {selectedTicket.status === 'open' && (
                    <button className="btn btn-outline btn-sm" onClick={() => updateTicketStatus(selectedTicket.id, 'in_progress')}>
                      Mark In Progress
                    </button>
                  )}
                </div>
              </>
            ) : (
              <div className="no-ticket-selected">
                <FiMessageCircle className="no-ticket-icon" />
                <p>Select a ticket to view details</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default AdminTickets;
