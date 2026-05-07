import React, { useEffect, useState, useRef } from "react";
import API from "../api/axios";
import { AreaChart, Area, XAxis, YAxis, Tooltip, CartesianGrid, ResponsiveContainer } from "recharts";
import { FiSend, FiTrendingUp } from "react-icons/fi";
import './PredictionsStyles.css';

export default function DemandForecastPage() {
  const [data, setData] = useState([]);
  const [query, setQuery] = useState("");
  const [chat, setChat] = useState([{ role: "agent", text: "Hello! I am your ML Forecast Agent. I analyze the SARIMAX outputs. How can I help you today?" }]);
  const [loading, setLoading] = useState(true);
  const [typing, setTyping] = useState(false);
  const chatEndRef = useRef(null);

  useEffect(() => {
    loadForecast();
  }, []);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [chat, typing]);

  const loadForecast = async () => {
    try {
      const res = await API.get("/ml/forecast");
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
      setChat(prev => [...prev, { role: "agent", text: "Error connecting to the ML models." }]);
    }
  };

  const CustomTooltip = ({ active, payload, label }) => {
    if (active && payload && payload.length) {
      return (
        <div className="custom-tooltip">
          <p style={{ margin: 0, color: '#8b92a5', fontSize: '0.9rem' }}>{label}</p>
          <p style={{ margin: '5px 0 0', color: '#c5a059', fontWeight: 600, fontSize: '1.1rem' }}>
            {payload[0].value} Units
          </p>
        </div>
      );
    }
    return null;
  };

  return (
    <div className="pred-page-container">
      <div className="pred-header">
        <h1 className="pred-title">Demand Forecasting</h1>
        <p className="pred-subtitle">SARIMAX predictive modeling for the next 7 days</p>
      </div>

      <div className="pred-grid">
        <div className="pred-card">
          <h2 className="pred-card-title"><FiTrendingUp color="#c5a059" /> Forecast Trajectory</h2>
          {loading ? (
            <div style={{ height: 400, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
              <p>Loading ML Models...</p>
            </div>
          ) : (
            <div className="chart-wrapper">
              <ResponsiveContainer width="100%" height={400}>
                <AreaChart data={data}>
                  <defs>
                    <linearGradient id="colorValue" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#c5a059" stopOpacity={0.8}/>
                      <stop offset="95%" stopColor="#c5a059" stopOpacity={0}/>
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" vertical={false} />
                  <XAxis dataKey="date" stroke="#64748b" tick={{fill: '#64748b', fontSize: 12}} />
                  <YAxis stroke="#64748b" tick={{fill: '#64748b', fontSize: 12}} />
                  <Tooltip content={<CustomTooltip />} />
                  <Area type="monotone" dataKey="value" stroke="#c5a059" strokeWidth={3} fillOpacity={1} fill="url(#colorValue)" />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          )}
        </div>

        <div className="pred-card">
          <h2 className="pred-card-title">Forecast Agent</h2>
          <div className="pred-chat-container">
            <div className="pred-chat-history">
              {chat.map((msg, i) => (
                <div key={i} className={`pred-chat-msg pred-chat-${msg.role}`}>
                  {msg.text}
                </div>
              ))}
              {typing && (
                <div className="pred-chat-msg pred-chat-agent">
                  <span style={{ fontStyle: 'italic', opacity: 0.7 }}>Analyzing data...</span>
                </div>
              )}
              <div ref={chatEndRef} />
            </div>
            
            <div className="pred-chat-input-wrapper">
              <input 
                className="pred-chat-input"
                value={query} 
                onChange={(e) => setQuery(e.target.value)} 
                placeholder="Ask about your forecast..."
                onKeyPress={(e) => e.key === 'Enter' && askAgent()}
              />
              <button className="pred-chat-btn" onClick={askAgent} disabled={typing || !query.trim()}>
                <FiSend />
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
