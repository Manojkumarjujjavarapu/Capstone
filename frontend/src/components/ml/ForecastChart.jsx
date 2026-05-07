import React from 'react';
import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Line
} from 'recharts';

/**
 * ForecastChart component using Recharts to visualize ML predictions
 * with shaded confidence interval regions.
 */
const ForecastChart = ({ data }) => {
  // data format expected:
  // [{ day: 'Day 1', forecast: 180, lower: 160, upper: 200 }, ...]
  
  if (!data || data.length === 0) return <div>No forecast data available.</div>;

  return (
    <div style={{ width: '100%', height: 300 }}>
      <ResponsiveContainer>
        <AreaChart
          data={data}
          margin={{ top: 10, right: 30, left: 0, bottom: 0 }}
        >
          <defs>
            <linearGradient id="colorForecast" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#d4af37" stopOpacity={0.8}/>
              <stop offset="95%" stopColor="#d4af37" stopOpacity={0.1}/>
            </linearGradient>
            <linearGradient id="colorConfidence" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#8884d8" stopOpacity={0.3}/>
              <stop offset="95%" stopColor="#8884d8" stopOpacity={0.05}/>
            </linearGradient>
          </defs>
          <CartesianGrid strokeDasharray="3 3" opacity={0.2} />
          <XAxis dataKey="day" tick={{fill: '#999'}} />
          <YAxis tick={{fill: '#999'}} />
          <Tooltip 
            contentStyle={{ backgroundColor: '#1a1a1a', borderColor: '#333', color: '#fff' }}
            itemStyle={{ color: '#d4af37' }}
          />
          
          {/* Confidence Interval Shading (Upper bounds) */}
          <Area 
            type="monotone" 
            dataKey="upper" 
            stroke="none" 
            fill="url(#colorConfidence)" 
            name="Upper Bound"
          />
          
          {/* Main Forecast Line */}
          <Area 
            type="monotone" 
            dataKey="forecast" 
            stroke="#d4af37" 
            strokeWidth={3}
            fill="url(#colorForecast)" 
            name="Forecast"
          />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
};

export default ForecastChart;
