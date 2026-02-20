/**
 * Health Gauge Component
 * 
 * Displays overall system health as a radial gauge.
 */

'use client';

import React from 'react';
import { motion } from 'framer-motion';

interface HealthGaugeProps {
  healthScore: number;
  deviceId: string;
}

export function HealthGauge({ healthScore, deviceId }: HealthGaugeProps) {
  // Determine color based on health score
  const getHealthColor = (score: number): string => {
    if (score >= 0.8) return '#10b981'; // green
    if (score >= 0.5) return '#f59e0b'; // yellow
    return '#ef4444'; // red
  };

  const getHealthStatus = (score: number): string => {
    if (score >= 0.8) return 'HEALTHY';
    if (score >= 0.5) return 'DEGRADED';
    return 'CRITICAL';
  };

  const color = getHealthColor(healthScore);
  const status = getHealthStatus(healthScore);
  const percentage = Math.round(healthScore * 100);

  // SVG circle parameters
  const size = 120;
  const strokeWidth = 8;
  const radius = (size - strokeWidth) / 2;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (healthScore * circumference);

  return (
    <div className="bg-industrial-900 rounded-lg border border-industrial-700 p-4 flex flex-col items-center">
      <div className="text-industrial-400 text-xs font-semibold mb-2">{deviceId}</div>
      
      <div className="relative" style={{ width: size, height: size }}>
        {/* Background circle */}
        <svg width={size} height={size} className="transform -rotate-90">
          <circle
            cx={size / 2}
            cy={size / 2}
            r={radius}
            fill="none"
            stroke="#1e293b"
            strokeWidth={strokeWidth}
          />
          {/* Animated progress circle */}
          <motion.circle
            cx={size / 2}
            cy={size / 2}
            r={radius}
            fill="none"
            stroke={color}
            strokeWidth={strokeWidth}
            strokeLinecap="round"
            strokeDasharray={circumference}
            initial={{ strokeDashoffset: circumference }}
            animate={{ strokeDashoffset: offset }}
            transition={{ duration: 1, ease: 'easeOut' }}
          />
        </svg>
        
        {/* Center text */}
        <div className="absolute inset-0 flex flex-col items-center justify-center">
          <motion.div
            className="text-3xl font-bold"
            style={{ color }}
            initial={{ opacity: 0, scale: 0.5 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.5 }}
          >
            {percentage}%
          </motion.div>
        </div>
      </div>
      
      <div
        className="mt-2 text-xs font-semibold px-3 py-1 rounded"
        style={{
          color,
          backgroundColor: `${color}20`,
        }}
      >
        {status}
      </div>
    </div>
  );
}
