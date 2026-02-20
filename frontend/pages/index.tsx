/**
 * Main Dashboard Page
 * 
 * Belden Neuro-Link - Industrial Network Monitoring Dashboard
 */

'use client';

import React, { useState, useEffect, useMemo } from 'react';
import { useWebSocket } from '@/hooks/useWebSocket';
import { KPIChart } from '@/components/KPIChart';
import { HealthGauge } from '@/components/HealthGauge';
import { NetworkTopology } from '@/components/NetworkTopology';
import { AlertPanel } from '@/components/AlertPanel';
import { RootCausePanel } from '@/components/RootCausePanel';
import { StreamMessage } from '@/types';

interface DataPoint {
  timestamp: string;
  value: number;
}

export default function Dashboard() {
  const { messages, latestMessage, connectionStatus, error } = useWebSocket();
  
  // Time-series data for charts (keep last 30 points)
  const [snrData, setSnrData] = useState<Map<string, DataPoint[]>>(new Map());
  const [crcData, setCrcData] = useState<Map<string, DataPoint[]>>(new Map());
  const [modbusData, setModbusData] = useState<Map<string, DataPoint[]>>(new Map());
  const [tcpRetransData, setTcpRetransData] = useState<Map<string, DataPoint[]>>(new Map());
  
  const MAX_POINTS = 30;

  // Update time-series data when new message arrives
  useEffect(() => {
    if (!latestMessage) return;

    const deviceId = latestMessage.device_id;
    const timestamp = latestMessage.timestamp;

    // Update SNR data
    setSnrData((prev) => {
      const updated = new Map(prev);
      const current = updated.get(deviceId) || [];
      const newData = [
        ...current,
        { timestamp, value: latestMessage.kpis.l1_physical.snr_db }
      ].slice(-MAX_POINTS);
      updated.set(deviceId, newData);
      return updated;
    });

    // Update CRC errors data
    setCrcData((prev) => {
      const updated = new Map(prev);
      const current = updated.get(deviceId) || [];
      const newData = [
        ...current,
        { timestamp, value: latestMessage.kpis.l1_physical.crc_errors }
      ].slice(-MAX_POINTS);
      updated.set(deviceId, newData);
      return updated;
    });

    // Update Modbus latency data
    setModbusData((prev) => {
      const updated = new Map(prev);
      const current = updated.get(deviceId) || [];
      const newData = [
        ...current,
        { timestamp, value: latestMessage.kpis.l7_application.modbus_response_time_ms }
      ].slice(-MAX_POINTS);
      updated.set(deviceId, newData);
      return updated;
    });

    // Update TCP retransmissions data
    setTcpRetransData((prev) => {
      const updated = new Map(prev);
      const current = updated.get(deviceId) || [];
      const newData = [
        ...current,
        { timestamp, value: latestMessage.kpis.l4_transport.tcp_retransmissions }
      ].slice(-MAX_POINTS);
      updated.set(deviceId, newData);
      return updated;
    });
  }, [latestMessage]);

  // Get primary device for detailed view (Switch-B as it has the fault injection)
  const primaryDevice = useMemo(() => {
    return messages.get('Switch-B') || Array.from(messages.values())[0] || null;
  }, [messages]);

  const getConnectionStatusColor = (): string => {
    switch (connectionStatus) {
      case 'connected':
        return 'bg-green-500';
      case 'connecting':
        return 'bg-yellow-500 animate-pulse';
      case 'disconnected':
        return 'bg-red-500';
      case 'error':
        return 'bg-red-600';
      default:
        return 'bg-gray-500';
    }
  };

  return (
    <div className="min-h-screen bg-industrial-950 p-6">
      {/* Header */}
      <div className="mb-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-industrial-100 mb-1">
              Belden Neuro-Link
            </h1>
            <p className="text-industrial-400 text-sm">
              AI-Driven Vertical Correlation Engine for Converged IT/OT Networks
            </p>
          </div>
          <div className="flex items-center gap-3">
            <div className="flex items-center gap-2 bg-industrial-900 px-4 py-2 rounded border border-industrial-700">
              <div className={`w-2 h-2 rounded-full ${getConnectionStatusColor()}`}></div>
              <span className="text-industrial-300 text-sm font-semibold capitalize">
                {connectionStatus}
              </span>
            </div>
            {primaryDevice && (
              <div className="bg-industrial-900 px-4 py-2 rounded border border-industrial-700">
                <span className="text-industrial-500 text-xs">Simulation Time:</span>
                <span className="text-industrial-200 text-sm font-semibold ml-2">
                  {Math.floor(primaryDevice.simulation_time_seconds)}s
                </span>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Error Display */}
      {error && (
        <div className="mb-6 bg-red-900/30 border border-red-800 rounded-lg p-4">
          <p className="text-red-400 text-sm">⚠️ {error}</p>
        </div>
      )}

      {/* Main Grid Layout */}
      <div className="grid grid-cols-12 gap-6">
        {/* Left Column - Health Gauges */}
        <div className="col-span-2 space-y-4">
          {Array.from(messages.values()).map((msg) => (
            <HealthGauge
              key={msg.device_id}
              healthScore={msg.analysis.overall_health_score}
              deviceId={msg.device_id}
            />
          ))}
        </div>

        {/* Center Column - Charts and Topology */}
        <div className="col-span-7 space-y-6">
          {/* Network Topology */}
          <NetworkTopology messages={messages} />

          {/* KPI Charts Grid */}
          {primaryDevice && (
            <div className="grid grid-cols-2 gap-4">
              <KPIChart
                title="Signal-to-Noise Ratio (SNR)"
                data={snrData.get(primaryDevice.device_id) || []}
                color="#3b82f6"
                unit="dB"
                threshold={35}
              />
              <KPIChart
                title="CRC Errors"
                data={crcData.get(primaryDevice.device_id) || []}
                color="#ef4444"
                unit="errors"
                threshold={10}
              />
              <KPIChart
                title="Modbus Response Time"
                data={modbusData.get(primaryDevice.device_id) || []}
                color="#f59e0b"
                unit="ms"
                threshold={100}
              />
              <KPIChart
                title="TCP Retransmissions"
                data={tcpRetransData.get(primaryDevice.device_id) || []}
                color="#8b5cf6"
                unit="packets"
                threshold={5}
              />
            </div>
          )}
        </div>

        {/* Right Column - Alerts and Root Cause */}
        <div className="col-span-3 space-y-6">
          {/* Alert Feed */}
          <div className="h-80">
            <AlertPanel messages={messages} />
          </div>

          {/* Root Cause Analysis */}
          {primaryDevice && (
            <RootCausePanel
              rootCause={primaryDevice.analysis.root_cause}
              deviceId={primaryDevice.device_id}
            />
          )}
        </div>
      </div>

      {/* Footer Info */}
      <div className="mt-6 text-center text-industrial-600 text-xs">
        <p>
          Production-Grade Industrial Observability Platform • Real-Time Cross-Layer Correlation
        </p>
      </div>
    </div>
  );
}
