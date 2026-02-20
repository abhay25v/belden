/**
 * TypeScript type definitions for Belden Neuro-Link data models.
 * Mirrors the Pydantic models from the backend.
 */

export type NetworkLayer = "L1" | "L2" | "L3" | "L4" | "L7";

export type SeverityLevel = "NORMAL" | "WARNING" | "CRITICAL" | "EMERGENCY";

export type DeviceType = "switch" | "plc" | "firewall" | "gateway";

export interface PhysicalLayerMetrics {
  snr_db: number;
  crc_errors: number;
  link_flaps: number;
  cable_impedance_variance: number;
}

export interface DataLinkMetrics {
  packet_drops: number;
  broadcast_storm_index: number;
  mac_table_instability: number;
}

export interface NetworkLayerMetrics {
  firewall_packet_drop_rate: number;
  routing_errors: number;
  subnet_transition_time: number;
}

export interface TransportLayerMetrics {
  tcp_retransmissions: number;
  connection_timeouts: number;
  udp_jitter_ms: number;
}

export interface ApplicationLayerMetrics {
  modbus_response_time_ms: number;
  profinet_cycle_time_violation: number;
  scada_keepalive_failures: number;
}

export interface KPIMetrics {
  timestamp: string;
  device_id: string;
  device_type: DeviceType;
  l1_physical: PhysicalLayerMetrics;
  l2_data_link: DataLinkMetrics;
  l3_network: NetworkLayerMetrics;
  l4_transport: TransportLayerMetrics;
  l7_application: ApplicationLayerMetrics;
}

export interface AnomalySignal {
  metric_name: string;
  layer: NetworkLayer;
  current_value: number;
  baseline_mean: number;
  baseline_stddev: number;
  z_score: number;
  is_anomalous: boolean;
  threshold_sigma: number;
}

export interface CrossLayerImpact {
  affected_layers: NetworkLayer[];
  correlation_strength: number;
  temporal_window_seconds: number;
  propagation_pattern: string | null;
}

export interface RootCauseAnalysis {
  severity: SeverityLevel;
  affected_device: string;
  affected_port: string | null;
  primary_layer: NetworkLayer;
  cross_layer_impact: NetworkLayer[];
  confidence_score: number;
  recommended_action: string;
  explanation: string;
  detected_anomalies: AnomalySignal[];
  correlation_metadata: CrossLayerImpact | null;
}

export interface AnalysisResult {
  timestamp: string;
  device_id: string;
  has_anomaly: boolean;
  anomaly_signals: AnomalySignal[];
  root_cause: RootCauseAnalysis | null;
  overall_health_score: number;
}

export interface StreamMessage {
  timestamp: string;
  device_id: string;
  kpis: KPIMetrics;
  analysis: AnalysisResult;
  simulation_time_seconds: number;
}

export interface HealthStatus {
  status: "healthy" | "degraded" | "unhealthy";
  timestamp: string;
  version: string;
  active_devices: number;
  uptime_seconds: number;
}
