import React, { useEffect, useState, useRef } from "react";
import API from "../api/axios";
import { LineChart, Line, XAxis, YAxis, Tooltip, CartesianGrid, ResponsiveContainer } from "recharts";
import { FiSend, FiAlertOctagon } from "react-icons/fi";
import './PredictionsStyles.css';

export default function AnomalyPage() {
  const [data, setData] = useState([]);
  const [query, setQuery] = useState("");
  const [chat, setChat] = useState([{ role: "agent", text: "Hello! I am your Isolation Forest Anomaly Agent. Do you have any concerns about recent sales spikes or drops?" }]);
  const [loading, setLoading] = useState(true);
  const [typing, setTyping] = useState(false);
  const chatEndRef = useRef(null);

  useEffect(() => {
    loadData();
  }, []);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [chat, typing]);

  const loadData = async () => {
    try {
      const res = await API.get("/ml/anomalies");
      setData(res.data.data || []);
      setLoading(false);
    } catch (err) {
      console.error(err);
      setLoading(false);
    }
  };

  const askAgent = async () => {
    if (!query.trim()) return;
    const userMsg = query.trim();
    setQuery("");
    setChat(prev => [...prev, { role: "user", text: userMsg }]);
    setTyping(true);
    
    try {
      const res = await API.post("/chat", {
        message: userMsg
      });
      setTyping(false);

      setChat(prev => [...prev, { role: "agent", text: res.data.response }]);
    } catch (err) {
      setTyping(false);
      setChat(prev => [...prev, { role: "agent", text: "Error connecting to anomaly detection models." }]);
    }
  };

  const renderAnomalyDot = (props) => {
    const { cx, cy, payload } = props;
    if (payload.anomaly) {
      return (
        <circle cx={cx} cy={cy} r={8} stroke="rgba(255, 50, 50, 0.5)" strokeWidth={4} fill="#ff3333" />
      );
    }
    return <circle cx={cx} cy={cy} r={4} stroke="#444" strokeWidth={2} fill="#1a1a1a" />;
  };

  const CustomTooltip = ({ active, payload, label }) => {
    if (active && payload && payload.length) {
      const isAnomaly = payload[0].payload.anomaly;
      return (
        <div className="custom-tooltip" style={{ borderColor: isAnomaly ? '#ff3333' : 'rgba(255,255,255,0.1)' }}>
          <p style={{ margin: 0, color: '#8b92a5', fontSize: '0.9rem' }}>{label}</p>
          <p style={{ margin: '5px 0 0', color: isAnomaly ? '#ff3333' : '#fff', fontWeight: 600, fontSize: '1.1rem' }}>
            {payload[0].value} Units
          </p>
          {isAnomaly && <p style={{ margin: '5px 0 0', color: '#ff3333', fontSize: '0.8rem', fontWeight: 'bold' }}>⚠️ ANOMALY DETECTED</p>}
        </div>
      );
    }
    return null;
  };

  return (
    <div className="pred-page-container">
      <div className="pred-header">
        <h1 className="pred-title" style={{ background: 'linear-gradient(90deg, #ff6b6b, #ffb8b8)', WebkitBackgroundClip: 'text' }}>
          Anomaly Detection
        </h1>
        <p className="pred-subtitle">Isolation Forest multi-dimensional outlier detection</p>
      </div>

      <div className="pred-grid">
        <div className="pred-card">
          <h2 className="pred-card-title"><FiAlertOctagon color="#ff6b6b" /> Behavior Trajectory</h2>
          {loading ? (
            <div style={{ height: 400, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
              <p>Loading ML Models...</p>
            </div>
          ) : (
            <div className="chart-wrapper">
              <ResponsiveContainer width="100%" height={400}>
                <LineChart data={data}>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" vertical={false} />
                  <XAxis dataKey="date" stroke="#64748b" tick={{fill: '#64748b', fontSize: 12}} />
                  <YAxis stroke="#64748b" tick={{fill: '#64748b', fontSize: 12}} />
                  <Tooltip content={<CustomTooltip />} />
                  <Line type="monotone" dataKey="value" stroke="#64748b" strokeWidth={2} dot={renderAnomalyDot} activeDot={{ r: 8 }} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          )}
        </div>

        <div className="pred-card">
          <h2 className="pred-card-title">Anomaly Agent</h2>
          <div className="pred-chat-container">
            <div className="pred-chat-history">
              {chat.map((msg, i) => (
                <div key={i} className={`pred-chat-msg pred-chat-${msg.role}`} style={msg.role === 'user' ? { background: '#ff6b6b' } : {}}>
                  {msg.text}
                </div>
              ))}
              {typing && (
                <div className="pred-chat-msg pred-chat-agent">
                  <span style={{ fontStyle: 'italic', opacity: 0.7 }}>Analyzing bounds...</span>
                </div>
              )}
              <div ref={chatEndRef} />
            </div>
            
            <div className="pred-chat-input-wrapper">
              <input 
                className="pred-chat-input"
                value={query} 
                onChange={(e) => setQuery(e.target.value)} 
                placeholder="Ask about recent spikes..."
                onKeyPress={(e) => e.key === 'Enter' && askAgent()}
              />
              <button className="pred-chat-btn" style={{ background: '#ff6b6b' }} onClick={askAgent} disabled={typing || !query.trim()}>
                <FiSend />
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
