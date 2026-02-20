/**
 * Alert Panel Component
 * 
 * Displays chronological list of system alerts with severity badges.
 */

'use client';

import React, { useMemo } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { StreamMessage, SeverityLevel } from '@/types';

interface AlertPanelProps {
  messages: Map<string, StreamMessage>;
}

interface Alert {
  id: string;
  timestamp: string;
  deviceId: string;
  severity: SeverityLevel;
  message: string;
  anomalyCount: number;
}

export function AlertPanel({ messages }: AlertPanelProps) {
  const alerts = useMemo(() => {
    const alertList: Alert[] = [];
    
    messages.forEach((msg, deviceId) => {
      if (msg.analysis.has_anomaly) {
        const anomalyCount = msg.analysis.anomaly_signals.length;
        const severity = msg.analysis.root_cause?.severity || 'WARNING';
        
        const primaryAnomaly = msg.analysis.anomaly_signals[0];
        const message = msg.analysis.root_cause
          ? `${msg.analysis.root_cause.primary_layer} issue: ${primaryAnomaly.metric_name}`
          : `${anomalyCount} anomalies detected`;
        
        alertList.push({
          id: `${deviceId}-${msg.timestamp}`,
          timestamp: msg.timestamp,
          deviceId: msg.device_id,
          severity,
          message,
          anomalyCount,
        });
      }
    });
    
    // Sort by timestamp (most recent first)
    return alertList.sort((a, b) => 
      new Date(b.timestamp).getTime() - new Date(a.timestamp).getTime()
    ).slice(0, 10); // Show last 10 alerts
  }, [messages]);

  const getSeverityColor = (severity: SeverityLevel): string => {
    switch (severity) {
      case 'EMERGENCY':
        return 'bg-red-600 text-white';
      case 'CRITICAL':
        return 'bg-red-500 text-white';
      case 'WARNING':
        return 'bg-yellow-500 text-black';
      case 'NORMAL':
      default:
        return 'bg-green-500 text-white';
    }
  };

  const formatTime = (timestamp: string): string => {
    const date = new Date(timestamp);
    return date.toLocaleTimeString('en-US', { hour12: false });
  };

  return (
    <div className="bg-industrial-900 rounded-lg border border-industrial-700 p-4 h-full flex flex-col">
      <div className="flex justify-between items-center mb-3">
        <h3 className="text-industrial-200 font-semibold text-sm">Active Alerts</h3>
        <span className="text-industrial-400 text-xs">
          {alerts.length} alert{alerts.length !== 1 ? 's' : ''}
        </span>
      </div>
      
      <div className="flex-1 overflow-y-auto space-y-2">
        <AnimatePresence>
          {alerts.length === 0 ? (
            <div className="text-center py-8 text-industrial-500 text-sm">
              No active alerts
            </div>
          ) : (
            alerts.map((alert) => (
              <motion.div
                key={alert.id}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: 20 }}
                className="bg-industrial-800 rounded p-3 border border-industrial-700 hover:border-industrial-600 transition-colors"
              >
                <div className="flex items-start justify-between gap-3">
                  <div className="flex-1">
                    <div className="flex items-center gap-2 mb-1">
                      <span
                        className={`text-xs font-bold px-2 py-0.5 rounded ${getSeverityColor(alert.severity)}`}
                      >
                        {alert.severity}
                      </span>
                      <span className="text-industrial-400 text-xs">
                        {alert.deviceId}
                      </span>
                    </div>
                    <p className="text-industrial-200 text-sm">{alert.message}</p>
                    <p className="text-industrial-500 text-xs mt-1">
                      {formatTime(alert.timestamp)} • {alert.anomalyCount} metric{alert.anomalyCount !== 1 ? 's' : ''}
                    </p>
                  </div>
                </div>
              </motion.div>
            ))
          )}
        </AnimatePresence>
      </div>
    </div>
  );
}
