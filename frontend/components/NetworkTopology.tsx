/**
 * Network Topology Component
 * 
 * Displays a visual network topology map with device health status.
 */

'use client';

import React, { useMemo } from 'react';
import { StreamMessage } from '@/types';

interface NetworkTopologyProps {
  messages: Map<string, StreamMessage>;
}

interface DeviceNode {
  id: string;
  type: string;
  healthScore: number;
  hasAlert: boolean;
  x: number;
  y: number;
}

export function NetworkTopology({ messages }: NetworkTopologyProps) {
  const devices = useMemo(() => {
    const deviceMap = new Map<string, DeviceNode>();
    
    // Define device positions
    const positions: Record<string, { x: number; y: number }> = {
      'Gateway-10': { x: 50, y: 20 },
      'Switch-A': { x: 30, y: 50 },
      'Switch-B': { x: 70, y: 50 },
      'PLC-301': { x: 50, y: 80 },
    };
    
    messages.forEach((msg, deviceId) => {
      const pos = positions[deviceId] || { x: 50, y: 50 };
      deviceMap.set(deviceId, {
        id: deviceId,
        type: msg.kpis.device_type,
        healthScore: msg.analysis.overall_health_score,
        hasAlert: msg.analysis.has_anomaly,
        x: pos.x,
        y: pos.y,
      });
    });
    
    return deviceMap;
  }, [messages]);

  const getHealthColor = (score: number): string => {
    if (score >= 0.8) return '#10b981';
    if (score >= 0.5) return '#f59e0b';
    return '#ef4444';
  };

  const getDeviceIcon = (type: string): string => {
    switch (type) {
      case 'switch':
        return '🔀';
      case 'plc':
        return '⚙️';
      case 'gateway':
        return '🌐';
      case 'firewall':
        return '🛡️';
      default:
        return '📦';
    }
  };

  return (
    <div className="bg-industrial-900 rounded-lg border border-industrial-700 p-4">
      <h3 className="text-industrial-200 font-semibold text-sm mb-4">Network Topology</h3>
      
      <div className="relative w-full h-96 bg-industrial-950 rounded border border-industrial-800">
        {/* Connection lines */}
        <svg className="absolute inset-0 w-full h-full" style={{ zIndex: 1 }}>
          {/* Gateway to Switches */}
          {devices.has('Gateway-10') && devices.has('Switch-A') && (
            <line
              x1={`${devices.get('Gateway-10')!.x}%`}
              y1={`${devices.get('Gateway-10')!.y}%`}
              x2={`${devices.get('Switch-A')!.x}%`}
              y2={`${devices.get('Switch-A')!.y}%`}
              stroke="#475569"
              strokeWidth="2"
              strokeDasharray="5,5"
            />
          )}
          {devices.has('Gateway-10') && devices.has('Switch-B') && (
            <line
              x1={`${devices.get('Gateway-10')!.x}%`}
              y1={`${devices.get('Gateway-10')!.y}%`}
              x2={`${devices.get('Switch-B')!.x}%`}
              y2={`${devices.get('Switch-B')!.y}%`}
              stroke="#475569"
              strokeWidth="2"
              strokeDasharray="5,5"
            />
          )}
          {/* Switches to PLC */}
          {devices.has('Switch-A') && devices.has('PLC-301') && (
            <line
              x1={`${devices.get('Switch-A')!.x}%`}
              y1={`${devices.get('Switch-A')!.y}%`}
              x2={`${devices.get('PLC-301')!.x}%`}
              y2={`${devices.get('PLC-301')!.y}%`}
              stroke="#475569"
              strokeWidth="2"
              strokeDasharray="5,5"
            />
          )}
          {devices.has('Switch-B') && devices.has('PLC-301') && (
            <line
              x1={`${devices.get('Switch-B')!.x}%`}
              y1={`${devices.get('Switch-B')!.y}%`}
              x2={`${devices.get('PLC-301')!.x}%`}
              y2={`${devices.get('PLC-301')!.y}%`}
              stroke="#475569"
              strokeWidth="2"
              strokeDasharray="5,5"
            />
          )}
        </svg>
        
        {/* Device nodes */}
        {Array.from(devices.values()).map((device) => (
          <div
            key={device.id}
            className="absolute transform -translate-x-1/2 -translate-y-1/2"
            style={{
              left: `${device.x}%`,
              top: `${device.y}%`,
              zIndex: 2,
            }}
          >
            <div className="flex flex-col items-center cursor-pointer group">
              {/* Device circle */}
              <div
                className="w-16 h-16 rounded-full flex items-center justify-center text-2xl transition-all duration-300 group-hover:scale-110"
                style={{
                  backgroundColor: getHealthColor(device.healthScore),
                  boxShadow: device.hasAlert
                    ? `0 0 20px ${getHealthColor(device.healthScore)}`
                    : 'none',
                }}
              >
                {getDeviceIcon(device.type)}
              </div>
              
              {/* Device label */}
              <div className="mt-2 bg-industrial-800 px-2 py-1 rounded text-xs text-industrial-200 font-semibold whitespace-nowrap">
                {device.id}
              </div>
              
              {/* Health score */}
              <div className="text-xs text-industrial-400 mt-1">
                {Math.round(device.healthScore * 100)}%
              </div>
              
              {/* Alert badge */}
              {device.hasAlert && (
                <div className="absolute -top-2 -right-2 bg-red-500 text-white text-xs px-2 py-0.5 rounded-full animate-pulse">
                  ⚠️
                </div>
              )}
            </div>
          </div>
        ))}
      </div>
      
      {/* Legend */}
      <div className="mt-4 flex justify-center gap-6 text-xs">
        <div className="flex items-center gap-2">
          <div className="w-3 h-3 rounded-full bg-green-500"></div>
          <span className="text-industrial-400">Healthy (≥80%)</span>
        </div>
        <div className="flex items-center gap-2">
          <div className="w-3 h-3 rounded-full bg-yellow-500"></div>
          <span className="text-industrial-400">Degraded (50-79%)</span>
        </div>
        <div className="flex items-center gap-2">
          <div className="w-3 h-3 rounded-full bg-red-500"></div>
          <span className="text-industrial-400">Critical (&lt;50%)</span>
        </div>
      </div>
    </div>
  );
}
