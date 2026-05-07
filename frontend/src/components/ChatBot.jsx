import { useState, useEffect, useRef, useCallback } from 'react';
import { FiMessageCircle, FiX, FiSend, FiThumbsUp, FiThumbsDown, FiHeadphones, FiChevronRight, FiRefreshCw, FiClock, FiMic, FiMicOff, FiVolume2 } from 'react-icons/fi';
import { useAuth } from '../context/AuthContext';
import { useCart } from '../context/CartContext';
import { useNavigate } from 'react-router-dom';
import API from '../api/axios';
import './ChatBot.css';

const QUICK_ACTIONS_CUSTOMER = [
  { label: 'Show Products', message: 'Show me your best luxury products' },
  { label: 'Track Order', message: 'Where is my order?' },
  { label: 'Shipping Info', message: 'What are your shipping options?' },
  { label: 'Return Policy', message: 'What is your return policy?' },
];

const QUICK_ACTIONS_SELLER = [
  { label: 'My Revenue', message: 'What is my total revenue?' },
  { label: 'Low Stock', message: 'Which products are low on stock?' },
  { label: 'Recent Orders', message: 'Show me my recent orders' },
  { label: 'Performance', message: 'How is my store performing?' },
];

const ChatBot = () => {
  const { user } = useAuth();
  const { addToCart } = useCart();
  const navigate = useNavigate();
  const [isOpen, setIsOpen] = useState(false);
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [showQuickActions, setShowQuickActions] = useState(true);
  const [liveChatMode, setLiveChatMode] = useState(false);
  const [liveChatTicketId, setLiveChatTicketId] = useState(null);
  const [pollingInterval, setPollingInterval] = useState(null);
  const [isListening, setIsListening] = useState(false);
  const [audioLoading, setAudioLoading] = useState(null);
  const messagesEndRef = useRef(null);
  const inputRef = useRef(null);
  const recognitionRef = useRef(null);
  const inputBaseRef = useRef('');

  const quickActions = user?.role === 'seller' ? QUICK_ACTIONS_SELLER : QUICK_ACTIONS_CUSTOMER;

  const getWelcomeMessage = () => {
    if (!user) return "Welcome to **ShopNex**. I'm your AI Concierge. I can help you discover luxury products and answer any questions about our collection.";
    if (user.role === 'seller') {
      return `Welcome back, **${user.name}**. I'm your ShopNex Business Assistant. I can help you with sales analytics, inventory management, and order tracking.`;
    }
    return `Welcome, **${user.name}**. I'm your ShopNex AI Concierge. I can help you discover luxury products, track orders, and answer any questions about our collection.`;
  };

  const loadChatHistory = async () => {
    if (!user) {
      setMessages([{
        id: 'welcome',
        type: 'bot',
        text: getWelcomeMessage(),
        timestamp: new Date().toISOString()
      }]);
      return;
    }
    
    try {
      const res = await API.get('/chat/history');
      const history = res.data.messages || [];
      
      if (history.length > 0) {
        const formattedMessages = [];
        history.forEach(msg => {
          formattedMessages.push({
            id: msg.id + '_user',
            type: 'user',
            text: msg.message,
            timestamp: msg.created_at
          });
          formattedMessages.push({
            id: msg.id + '_bot',
            type: 'bot',
            text: msg.response,
            products: msg.products || [],
            intent: msg.intent,
            sentiment: msg.sentiment,
            feedback: msg.feedback,
            messageId: msg.id,
            timestamp: msg.created_at
          });
        });
        setMessages(formattedMessages);
        setShowQuickActions(false);
      } else {
        // Show welcome message
        setMessages([{
          id: 'welcome',
          type: 'bot',
          text: getWelcomeMessage(),
          timestamp: new Date().toISOString()
        }]);
      }
    } catch {
      setMessages([{
        id: 'welcome',
        type: 'bot',
        text: getWelcomeMessage(),
        timestamp: new Date().toISOString()
      }]);
    }
  };

  // Scroll to bottom on new messages
  const scrollToBottom = useCallback(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, []);

  useEffect(() => {
    scrollToBottom();
  }, [messages, scrollToBottom]);

  // Show welcome message when opened if no messages exist
  useEffect(() => {
    if (isOpen && messages.length === 0) {
      setMessages([{
        id: 'welcome',
        type: 'bot',
        text: getWelcomeMessage(),
        timestamp: new Date().toISOString()
      }]);
    }
  }, [isOpen]); // only on open

  // Focus input when opened
  useEffect(() => {
    if (isOpen) {
      setTimeout(() => inputRef.current?.focus(), 300);
    }
  }, [isOpen]);

  // Polling for live chat messages
  useEffect(() => {
    let interval = null;
    if (liveChatMode && liveChatTicketId) {
      interval = setInterval(() => {
        pollLiveChatRef.current();
      }, 5000);
    }
    return () => {
      if (interval) clearInterval(interval);
    };
  }, [liveChatMode, liveChatTicketId]);

  const handleSend = async (messageText = null) => {
    const text = messageText || input.trim();
    if (!text || isLoading) return;

    // Add user message
    const userMsg = { id: Date.now(), type: 'user', text, timestamp: new Date().toISOString() };
    setMessages(prev => [...prev, userMsg]);
    setInput('');
    setShowQuickActions(false);
    setIsLoading(true);

    // If in live chat mode, send to ticket
    if (liveChatMode && liveChatTicketId) {
      try {
        await API.post(`/live-chat/${liveChatTicketId}/message`, { message: text });
        // Poll immediately after sending
        await pollLiveChatRef.current();
      } catch {
        setMessages(prev => [...prev, {
          id: Date.now() + 1,
          type: 'bot',
          text: 'Failed to send message. Please try again.',
          isError: true
        }]);
      }
      setIsLoading(false);
      return;
    }

    try {
      const res = await API.post('/chat', { message: text });
      let responseText = res.data.response;
      
      // Handle automatic Add to Cart action
      const addToCartMatch = responseText.match(/\[ACTION:\s*ADD_TO_CART:\s*([a-fA-F0-9]{24})\]/i);
      if (addToCartMatch) {
        const productId = addToCartMatch[1];
        if (user) {
          const success = await addToCart(productId, 1);
          if (success) {
            responseText = responseText.replace(addToCartMatch[0], "\n\n**✅ Automatically added to your cart.**").trim();
          } else {
            responseText = responseText.replace(addToCartMatch[0], "\n\n*(Failed to automatically act.)*").trim();
          }
        } else {
          responseText = responseText.replace(addToCartMatch[0], "\n\n*(Please log in to add items to your cart.)*").trim();
        }
      }

      const botMsg = {
        id: res.data.id + '_bot',
        type: 'bot',
        text: responseText,
        products: res.data.products || [],
        intent: res.data.intent,
        sentiment: res.data.sentiment,
        needsEscalation: res.data.needs_escalation,
        messageId: res.data.id,
        feedback: null,
        timestamp: res.data.timestamp
      };

      setMessages(prev => [...prev, botMsg]);
    } catch (err) {
      setMessages(prev => [...prev, {
        id: Date.now() + 1,
        type: 'bot',
        text: 'I apologize for the inconvenience. Please try again or connect with a live agent.',
        isError: true
      }]);
    }

    setIsLoading(false);
  };

  const handleFeedback = async (messageId, feedback) => {
    try {
      await API.post('/chat/feedback', { message_id: messageId, feedback });
      setMessages(prev => prev.map(msg => 
        msg.messageId === messageId ? { ...msg, feedback } : msg
      ));
    } catch {
      // Silent fail 
    }
  };

  const handleEscalate = async () => {
    setIsLoading(true);
    try {
      const res = await API.post('/chat/ticket', {
        subject: 'Live Support Request',
        description: 'Customer requested live agent from chatbot',
        priority: 'medium'
      });
      
      const ticketId = res.data.id;
      setLiveChatTicketId(ticketId);
      setLiveChatMode(true);

      setMessages(prev => [...prev, {
        id: Date.now(),
        type: 'system',
        text: `🎫 **Support Ticket Created** (Ref: #${res.data.ticket_number})\n\nYou're now connected to our support queue. An agent will join shortly. You can continue typing your messages here.`
      }]);
    } catch {
      setMessages(prev => [...prev, {
        id: Date.now(),
        type: 'bot',
        text: 'Unable to create support ticket. Please try again or contact us at support@shopnex.com'
      }]);
    }
    setIsLoading(false);
  };

  const pollLiveChat = async () => {
    if (!liveChatTicketId) return;
    try {
      const res = await API.get(`/live-chat/${liveChatTicketId}`);
      const ticketMessages = res.data.messages || [];
      
      const agentMessages = ticketMessages.filter(m => m.sender_role === 'agent');
      if (agentMessages.length > 0) {
        setMessages(prev => {
          const newMessages = agentMessages
            .filter(am => !prev.some(m => m.liveMessageTimestamp === am.timestamp))
            .map(am => ({
              id: Date.now() + Math.random(),
              type: 'agent',
              text: am.message,
              senderName: am.sender,
              liveMessageTimestamp: am.timestamp
            }));
          
          return newMessages.length > 0 ? [...prev, ...newMessages] : prev;
        });
      }
    } catch {
      // Silent fail
    }
  };

  const pollLiveChatRef = useRef(pollLiveChat);
  useEffect(() => {
    pollLiveChatRef.current = pollLiveChat;
  }, [pollLiveChat]);

  const exitLiveChat = () => {
    setLiveChatMode(false);
    setLiveChatTicketId(null);
    setMessages(prev => [...prev, {
      id: Date.now(),
      type: 'system',
      text: 'You\'ve exited live chat. I\'m ShopNex AI, ready to assist you again.'
    }]);
  };

  const handleNewChat = () => {
    setMessages([{
      id: 'welcome',
      type: 'bot',
      text: getWelcomeMessage(),
      timestamp: new Date().toISOString()
    }]);
    setShowQuickActions(true);
    setLiveChatMode(false);
    setLiveChatTicketId(null);
  };

  const playAudio = async (text, messageId) => {
    if (audioLoading) return;
    setAudioLoading(messageId);
    try {
      // Strip markdown for TTS
      const cleanText = text.replace(/[\*\_\~]/g, '').replace(/\[PRODUCT_CARD\][\s\S]*?\[\/PRODUCT_CARD\]/g, '').trim();
      
      if (!cleanText) {
        console.warn("No playable text remains after stripping markdown.");
        return;
      }

      const res = await API.post('/chat/tts', { text: cleanText }, { responseType: 'blob' });
      const url = window.URL.createObjectURL(new Blob([res.data]));
      const audio = new Audio(url);
      audio.play().catch(e => {
        console.error('Audio playback was blocked:', e);
        alert('Audio playback blocked by the browser. Please ensure you allow audio for this site.');
      });
    } catch (err) {
      console.error('TTS error:', err);
      const detail = err.response?.data ? 'Backend returned status ' + err.response.status : err.message;
      alert(`Error playing audio (${detail}). If the API key is correct, there may be a network or text formatting issue.`);
    } finally {
      setAudioLoading(null);
    }
  };

  const toggleListening = () => {
    if (isListening) {
      if (recognitionRef.current) {
        recognitionRef.current.stop();
      }
      setIsListening(false);
      return;
    }
    
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      alert("Speech recognition is not supported in your browser. Please try Google Chrome.");
      return;
    }
    
    const recognition = new SpeechRecognition();
    recognitionRef.current = recognition;
    recognition.continuous = false;
    recognition.interimResults = false;
    
    inputBaseRef.current = input;
    
    recognition.onstart = () => setIsListening(true);
    
    recognition.onresult = (event) => {
      const transcript = event.results[0][0].transcript.trim();
      const base = inputBaseRef.current.trim();
      const newText = base ? base + ' ' + transcript : transcript;
      setInput(newText);
      setIsListening(false);
    };
    
    recognition.onerror = () => setIsListening(false);
    recognition.onend = () => setIsListening(false);
    
    recognition.start();
  };

  // Render markdown-like text (bold, links)
  const renderText = (text) => {
    if (!text) return '';
    
    // Remove [PRODUCT_CARD]...[/PRODUCT_CARD] blocks along with any leading list markers (*, +, -) and trailing newlines
    let html = text.replace(/[\*\+\-]?\s*\[PRODUCT_CARD\][\s\S]*?\[\/PRODUCT_CARD\]\s*/g, '');
    
    // Convert **bold** to <strong>
    html = html.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
    // Convert *italic* to <em>
    html = html.replace(/\*(.*?)\*/g, '<em>$1</em>');
    // Convert newlines to <br>
    html = html.replace(/\n/g, '<br/>');
    // Convert markdown lists
    html = html.replace(/^- (.*?)(<br\/>|$)/gm, '<span class="chat-list-item">• $1</span><br/>');
    
    return html;
  };

  const renderProductCard = (product) => (
    <div key={product.id} className="chat-product-card" onClick={() => { navigate(`/products/${product.id}`); setIsOpen(false); }}>
      {product.image && (
        <div className="chat-product-img">
          <img src={product.image} alt={product.title} onError={e => { e.target.style.display = 'none'; }} />
        </div>
      )}
      <div className="chat-product-info">
        <span className="chat-product-brand">{product.brand}</span>
        <span className="chat-product-title">{product.title}</span>
        <span className="chat-product-price">₹{product.price?.toLocaleString()}</span>
      </div>
      <FiChevronRight className="chat-product-arrow" />
    </div>
  );

  return (
    <>
      <button className={`chatbot-fab ${isOpen ? 'hidden' : ''}`} onClick={() => setIsOpen(true)} id="chatbot-open-btn">
        <FiMessageCircle />
      </button>

      {isOpen && (
        <div className="chatbot-window animate-scale-in" id="chatbot-window">
          {/* Header */}
          <div className={`chatbot-header ${liveChatMode ? 'live-mode' : ''}`}>
            <div className="chatbot-header-info">
              <div className="chatbot-avatar">{liveChatMode ? '🎧' : 'AI'}</div>
              <div>
                <h4>{liveChatMode ? 'Live Support' : 'ShopNex AI'}</h4>
                <span className="chatbot-status">
                  {liveChatMode ? '● Connected' : isLoading ? '● Thinking...' : '● Online'}
                </span>
              </div>
            </div>
            <div className="chatbot-header-actions">
              {!liveChatMode && (
                <button className="chatbot-action-btn" onClick={handleEscalate} title="Live Support">
                  <FiHeadphones />
                </button>
              )}
              <button className="chatbot-action-btn" onClick={loadChatHistory} title="Chat History">
                <FiClock />
              </button>
              <button className="chatbot-action-btn" onClick={handleNewChat} title="New Chat">
                <FiRefreshCw />
              </button>
              <button className="chatbot-close" onClick={() => setIsOpen(false)} title="Close">
                <FiX />
              </button>
            </div>
          </div>

          {/* Messages */}
          <div className="chatbot-messages" id="chatbot-messages">
            {messages.map(msg => (
              <div key={msg.id} className={`chatbot-msg ${msg.type} ${msg.isError ? 'error' : ''}`}>
                {msg.type === 'system' ? (
                  <div className="system-msg" dangerouslySetInnerHTML={{ __html: renderText(msg.text) }} />
                ) : msg.type === 'agent' ? (
                  <div className="agent-msg">
                    <span className="agent-name">{msg.senderName || 'Agent'}</span>
                    <div dangerouslySetInnerHTML={{ __html: renderText(msg.text) }} />
                  </div>
                ) : (
                  <div dangerouslySetInnerHTML={{ __html: renderText(msg.text) }} />
                )}

                {/* Product Cards */}
                {msg.products && msg.products.length > 0 && (
                  <div className="chat-products-container">
                    {msg.products.map(p => renderProductCard(p))}
                  </div>
                )}

                {/* Feedback buttons for bot messages */}
                {msg.type === 'bot' && msg.messageId && (
                  <div className="chat-feedback">
                    <button 
                      className="feedback-btn"
                      onClick={() => playAudio(msg.text, msg.messageId)}
                      disabled={audioLoading === msg.messageId}
                      title="Play Audio"
                    >
                      <FiVolume2 className={audioLoading === msg.messageId ? 'pulse-anim' : ''} />
                    </button>
                    <button 
                      className={`feedback-btn ${msg.feedback === 'positive' ? 'active' : ''}`}
                      onClick={() => handleFeedback(msg.messageId, 'positive')}
                      disabled={msg.feedback !== null}
                    >
                      <FiThumbsUp />
                    </button>
                    <button 
                      className={`feedback-btn ${msg.feedback === 'negative' ? 'active' : ''}`}
                      onClick={() => handleFeedback(msg.messageId, 'negative')}
                      disabled={msg.feedback !== null}
                    >
                      <FiThumbsDown />
                    </button>
                  </div>
                )}

                {/* Escalation button */}
                {msg.needsEscalation && !liveChatMode && (
                  <button className="escalate-btn" onClick={handleEscalate}>
                    <FiHeadphones /> Connect to Live Agent
                  </button>
                )}
              </div>
            ))}

            {/* Typing indicator */}
            {isLoading && (
              <div className="chatbot-msg bot typing-indicator">
                <span className="dot"></span>
                <span className="dot"></span>
                <span className="dot"></span>
              </div>
            )}

            <div ref={messagesEndRef} />
          </div>

          {/* Quick Actions */}
          {showQuickActions && user && (
            <div className="quick-actions">
              {quickActions.map((action, i) => (
                <button key={i} className="quick-action-chip" onClick={() => handleSend(action.message)}>
                  {action.label}
                </button>
              ))}
            </div>
          )}

          {/* Live chat exit */}
          {liveChatMode && (
            <div className="live-chat-bar">
              <span>Live chat active</span>
              <button onClick={exitLiveChat}>End Chat</button>
            </div>
          )}

          {/* Input */}
          <div className="chatbot-input">
            <button 
              className={`chatbot-mic-btn ${isListening ? 'listening' : ''}`} 
              onClick={toggleListening}
              title={isListening ? "Stop Listening" : "Start Voice Input"}
            >
              {isListening ? <FiMicOff /> : <FiMic />}
            </button>
            <input
              ref={inputRef}
              type="text"
              placeholder={liveChatMode ? "Type your message to agent..." : isListening ? "Listening..." : "Ask me anything..."}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && handleSend()}
              disabled={isLoading || isListening}
              id="chatbot-input"
            />
            <button className="chatbot-send-btn" onClick={() => handleSend()} disabled={!input.trim() || isLoading} id="chatbot-send-btn">
              <FiSend />
            </button>
          </div>
        </div>
      )}
    </>
  );
};

export default ChatBot;
