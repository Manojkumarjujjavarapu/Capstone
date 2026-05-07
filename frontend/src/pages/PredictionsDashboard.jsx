import React, { useEffect, useState } from "react";
import axios from "axios";
import {
  LineChart, Line, XAxis, YAxis, Tooltip, CartesianGrid,
  BarChart, Bar, ResponsiveContainer, ReferenceLine
} from "recharts";

export default function PredictionsDashboard() {
  const [forecast, setForecast] = useState([]);
  const [anomalies, setAnomalies] = useState([]);
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      setLoading(true);
      const f = await axios.get("http://localhost:8000/api/ml/forecast");
      const a = await axios.get("http://localhost:8000/api/ml/anomalies");
      const p = await axios.get("http://localhost:8000/api/ml/top-products");

      setForecast(f.data.data || []);
      setAnomalies(a.data.data || []);
      setProducts(p.data.data || []);
    } catch (error) {
      console.error("Error fetching ML predictions:", error);
    } finally {
      setLoading(false);
    }
  };

  // Custom dot for anomalies
  const renderAnomalyDot = (props) => {
    const { cx, cy, payload } = props;
    if (payload.anomaly) {
      return (
        <circle cx={cx} cy={cy} r={6} stroke="red" strokeWidth={2} fill="red" />
      );
    }
    return <circle cx={cx} cy={cy} r={3} stroke="#8884d8" strokeWidth={1} fill="#fff" />;
  };

  if (loading) {
    return <div style={{ padding: "40px", textAlign: "center" }}>Loading ML Predictions...</div>;
  }

  return (
    <div style={{ padding: "20px", maxWidth: "1200px", margin: "0 auto", backgroundColor: "#fff", color: "#333" }}>
      <h2 style={{ marginBottom: "30px", borderBottom: "1px solid #eee", paddingBottom: "10px" }}>
        AI Predictions Dashboard
      </h2>

      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "40px", marginBottom: "40px" }}>
        {/* Demand Forecast */}
        <div style={{ backgroundColor: "#f9f9f9", padding: "20px", borderRadius: "8px", boxShadow: "0 2px 4px rgba(0,0,0,0.05)" }}>
          <h3 style={{ marginBottom: "20px", color: "#444" }}>Demand Forecast (Next 7 Days)</h3>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={forecast}>
              <XAxis dataKey="date" tick={{fontSize: 12}} />
              <YAxis />
              <Tooltip />
              <CartesianGrid stroke="#ccc" strokeDasharray="5 5" />
              <Line type="monotone" dataKey="value" stroke="#2196f3" strokeWidth={3} />
            </LineChart>
          </ResponsiveContainer>
        </div>

        {/* Anomaly Detection */}
        <div style={{ backgroundColor: "#f9f9f9", padding: "20px", borderRadius: "8px", boxShadow: "0 2px 4px rgba(0,0,0,0.05)" }}>
          <h3 style={{ marginBottom: "20px", color: "#444" }}>Anomaly Detection (Last 30 Days)</h3>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={anomalies}>
              <XAxis dataKey="date" tick={{fontSize: 12}} />
              <YAxis />
              <Tooltip />
              <CartesianGrid stroke="#ccc" strokeDasharray="5 5" />
              <Line type="monotone" dataKey="value" stroke="#4caf50" strokeWidth={2} dot={renderAnomalyDot} activeDot={{ r: 8 }} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Top Products */}
      <div style={{ backgroundColor: "#f9f9f9", padding: "20px", borderRadius: "8px", boxShadow: "0 2px 4px rgba(0,0,0,0.05)" }}>
        <h3 style={{ marginBottom: "20px", color: "#444" }}>Top Selling Products</h3>
        <ResponsiveContainer width="100%" height={400}>
          <BarChart data={products}>
            <XAxis dataKey="product" tick={{fontSize: 12}} />
            <YAxis />
            <Tooltip />
            <CartesianGrid stroke="#ccc" strokeDasharray="5 5" />
            <Bar dataKey="quantity" fill="#ff9800" radius={[4, 4, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
