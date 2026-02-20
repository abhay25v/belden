/**
 * KPI Chart Component
 * 
 * Renders real-time line charts for key performance indicators.
 */

'use client';

import React, { useState, useEffect } from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend } from 'recharts';

interface DataPoint {
  timestamp: string;
  value: number;
}

interface KPIChartProps {
  title: string;
  data: DataPoint[];
  color?: string;
  unit?: string;
  height?: number;
  showGrid?: boolean;
  threshold?: number;
}

export function KPIChart({
  title,
  data,
  color = '#3b82f6',
  unit = '',
  height = 200,
  showGrid = true,
  threshold
}: KPIChartProps) {
  const formatTimestamp = (timestamp: string) => {
    const date = new Date(timestamp);
    return date.toLocaleTimeString('en-US', { hour12: false });
  };

  const formatValue = (value: number) => {
    return value.toFixed(2);
  };

  // Custom tooltip
  const CustomTooltip = ({ active, payload }: any) => {
    if (active && payload && payload.length) {
      return (
        <div className="bg-industrial-900 border border-industrial-700 rounded px-3 py-2 shadow-lg">
          <p className="text-industrial-300 text-sm">
            {formatTimestamp(payload[0].payload.timestamp)}
          </p>
          <p className="text-white font-semibold">
            {formatValue(payload[0].value)} {unit}
          </p>
        </div>
      );
    }
    return null;
  };

  // Determine if value exceeds threshold
  const latestValue = data.length > 0 ? data[data.length - 1].value : 0;
  const isThresholdExceeded = threshold !== undefined && latestValue > threshold;

  return (
    <div className="bg-industrial-900 rounded-lg border border-industrial-700 p-4">
      <div className="flex justify-between items-center mb-3">
        <h3 className="text-industrial-200 font-semibold text-sm">{title}</h3>
        <div className="flex items-center gap-2">
          <span className={`text-lg font-bold ${isThresholdExceeded ? 'text-red-400' : 'text-industrial-100'}`}>
            {formatValue(latestValue)} {unit}
          </span>
          {isThresholdExceeded && (
            <span className="text-red-400 text-xs bg-red-900/30 px-2 py-1 rounded">
              ALERT
            </span>
          )}
        </div>
      </div>
      
      <ResponsiveContainer width="100%" height={height}>
        <LineChart data={data} margin={{ top: 5, right: 5, left: 0, bottom: 5 }}>
          {showGrid && (
            <CartesianGrid strokeDasharray="3 3" stroke="#334155" opacity={0.3} />
          )}
          <XAxis
            dataKey="timestamp"
            tickFormatter={formatTimestamp}
            stroke="#64748b"
            style={{ fontSize: '10px' }}
            tick={{ fill: '#64748b' }}
          />
          <YAxis
            stroke="#64748b"
            style={{ fontSize: '10px' }}
            tick={{ fill: '#64748b' }}
            tickFormatter={formatValue}
          />
          <Tooltip content={<CustomTooltip />} />
          <Line
            type="monotone"
            dataKey="value"
            stroke={color}
            strokeWidth={2}
            dot={false}
            activeDot={{ r: 4 }}
          />
          {threshold !== undefined && (
            <Line
              type="monotone"
              dataKey={() => threshold}
              stroke="#ef4444"
              strokeWidth={1}
              strokeDasharray="5 5"
              dot={false}
            />
          )}
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
