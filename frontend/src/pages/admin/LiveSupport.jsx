import { useState, useEffect, useRef } from 'react';
import { FiUser, FiMessageCircle, FiClock, FiChevronRight, FiSend } from 'react-icons/fi';
import API from '../../api/axios';
import './Admin.css';

const LiveSupport = () => {
  const [tickets, setTickets] = useState([]);
  const [selectedTicket, setSelectedTicket] = useState(null);
  const [replyText, setReplyText] = useState('');
  const [loading, setLoading] = useState(true);
  const messagesEndRef = useRef(null);
  const pollRef = useRef(null);

  useEffect(() => {
    fetchTickets();
    // Poll for new tickets every 10 seconds
    const interval = setInterval(fetchTickets, 10000);
    return () => clearInterval(interval);
  }, []);

  useEffect(() => {
    scrollToBottom();
  }, [selectedTicket?.id, selectedTicket?.messages?.length]);

  // Poll for new messages in selected ticket
  useEffect(() => {
    if (pollRef.current) clearInterval(pollRef.current);
    if (selectedTicket) {
      pollRef.current = setInterval(() => refreshTicket(selectedTicket.id), 5000);
    }
    return () => { if (pollRef.current) clearInterval(pollRef.current); };
  }, [selectedTicket?.id]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const fetchTickets = async () => {
    try {
      const res = await API.get('/admin/tickets?status=open');
      const openTickets = res.data.tickets || [];
      const inProgressRes = await API.get('/admin/tickets?status=in_progress');
      const inProgressTickets = inProgressRes.data.tickets || [];
      setTickets([...openTickets, ...inProgressTickets]);
    } catch (err) {
      console.error('Failed to fetch tickets:', err);
    } finally {
      setLoading(false);
    }
  };

  const refreshTicket = async (ticketId) => {
    try {
      const res = await API.get(`/admin/tickets/${ticketId}`);
      setSelectedTicket(res.data);
    } catch {
      // silent
    }
  };

  const selectTicket = async (ticketId) => {
    try {
      const res = await API.get(`/admin/tickets/${ticketId}`);
      setSelectedTicket(res.data);
    } catch (err) {
      console.error('Failed to load ticket:', err);
    }
  };

  const sendReply = async () => {
    if (!replyText.trim() || !selectedTicket) return;
    try {
      await API.post(`/admin/tickets/${selectedTicket.id}/message`, { message: replyText });
      setReplyText('');
      refreshTicket(selectedTicket.id);
    } catch (err) {
      console.error('Failed to send:', err);
    }
  };

  const formatTime = (dateStr) => {
    if (!dateStr) return '';
    return new Date(dateStr).toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' });
  };

  return (
    <div className="admin-page page">
      <div className="container">
        <div className="admin-header">
          <div>
            <h1>Live Support</h1>
            <p className="admin-subtitle">Respond to customer queries in real-time</p>
          </div>
        </div>

        <div className="live-support-layout">
          {/* Ticket Queue */}
          <div className="support-queue">
            <div className="queue-header">
              <h3>Active Queue</h3>
              <span className="queue-count">{tickets.length}</span>
            </div>
            
            {loading ? (
              <div className="loading-page"><div className="spinner"></div></div>
            ) : tickets.length === 0 ? (
              <div className="no-tickets">
                <FiMessageCircle className="no-tickets-icon" />
                <p>No active chats</p>
              </div>
            ) : (
              <div className="queue-list">
                {tickets.map(ticket => (
                  <div
                    key={ticket.id}
                    className={`queue-item ${selectedTicket?.id === ticket.id ? 'active' : ''}`}
                    onClick={() => selectTicket(ticket.id)}
                  >
                    <div className="queue-item-avatar">
                      <FiUser />
                    </div>
                    <div className="queue-item-info">
                      <span className="queue-item-name">{ticket.user_name}</span>
                      <span className="queue-item-subject">{ticket.subject}</span>
                      <span className="queue-item-time">
                        <FiClock /> {formatTime(ticket.created_at)}
                      </span>
                    </div>
                    <span className={`queue-status ${ticket.status}`}>
                      {ticket.status === 'open' ? 'New' : 'Active'}
                    </span>
                    <FiChevronRight className="queue-arrow" />
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Chat Panel */}
          <div className="support-chat">
            {selectedTicket ? (
              <>
                <div className="support-chat-header">
                  <div className="support-chat-user">
                    <div className="support-user-avatar"><FiUser /></div>
                    <div>
                      <h4>{selectedTicket.user_name}</h4>
                      <span>{selectedTicket.user_email}</span>
                    </div>
                  </div>
                  <span className={`ticket-status-badge ${selectedTicket.status}`}>
                    {selectedTicket.status.replace('_', ' ')}
                  </span>
                </div>

                {/* Chat History from AI */}
                {selectedTicket.chat_history && selectedTicket.chat_history.length > 0 && (
                  <div className="ai-context-banner">
                    <span>AI Chat Context ({selectedTicket.chat_history.length} messages)</span>
                    <details>
                      <summary>View</summary>
                      {selectedTicket.chat_history.map((msg, i) => (
                        <div key={i} className="ai-context-msg">
                          <strong>Customer:</strong> {msg.message}<br />
                          <strong>AI:</strong> {msg.response?.substring(0, 200)}...
                        </div>
                      ))}
                    </details>
                  </div>
                )}

                <div className="support-messages">
                  {selectedTicket.messages?.map((msg, i) => (
                    <div key={i} className={`support-msg ${msg.sender_role || 'system'}`}>
                      <span className="support-msg-sender">{msg.sender}</span>
                      <p>{msg.message}</p>
                      <span className="support-msg-time">{formatTime(msg.timestamp)}</span>
                    </div>
                  ))}
                  <div ref={messagesEndRef} />
                </div>

                <div className="support-input">
                  <input
                    type="text"
                    placeholder="Type your response..."
                    value={replyText}
                    onChange={(e) => setReplyText(e.target.value)}
                    onKeyDown={(e) => e.key === 'Enter' && sendReply()}
                  />
                  <button onClick={sendReply} disabled={!replyText.trim()}>
                    <FiSend />
                  </button>
                </div>
              </>
            ) : (
              <div className="no-chat-selected">
                <FiMessageCircle className="no-chat-icon" />
                <h3>Select a conversation</h3>
                <p>Choose a ticket from the queue to start responding</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default LiveSupport;
