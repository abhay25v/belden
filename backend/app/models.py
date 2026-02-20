"""
Pydantic data models for Belden Neuro-Link system.

Defines structured schemas for:
- KPI metrics across L1-L7 layers
- Analysis results
- Anomaly detection outputs
- Root cause inference
"""

from typing import List, Dict, Optional, Literal
from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum


class SeverityLevel(str, Enum):
    """Alert severity levels."""
    NORMAL = "NORMAL"
    WARNING = "WARNING"
    CRITICAL = "CRITICAL"
    EMERGENCY = "EMERGENCY"


class NetworkLayer(str, Enum):
    """OSI network layers supported."""
    L1_PHYSICAL = "L1"
    L2_DATA_LINK = "L2"
    L3_NETWORK = "L3"
    L4_TRANSPORT = "L4"
    L7_APPLICATION = "L7"


class PhysicalLayerMetrics(BaseModel):
    """L1 - Physical layer KPIs."""
    snr_db: float = Field(..., description="Signal-to-Noise Ratio in dB")
    crc_errors: int = Field(..., description="Cyclic Redundancy Check errors")
    link_flaps: int = Field(..., description="Number of link state changes")
    cable_impedance_variance: float = Field(..., description="Cable impedance variance in ohms")


class DataLinkMetrics(BaseModel):
    """L2 - Data link layer KPIs."""
    packet_drops: int = Field(..., description="Dropped packets at L2")
    broadcast_storm_index: float = Field(..., description="Broadcast storm severity index 0-1")
    mac_table_instability: int = Field(..., description="MAC address table changes")


class NetworkLayerMetrics(BaseModel):
    """L3 - Network layer KPIs."""
    firewall_packet_drop_rate: float = Field(..., description="Firewall drop rate percentage")
    routing_errors: int = Field(..., description="Routing table errors")
    subnet_transition_time: float = Field(..., description="Subnet transition latency in ms")


class TransportLayerMetrics(BaseModel):
    """L4 - Transport layer KPIs."""
    tcp_retransmissions: int = Field(..., description="TCP retransmission count")
    connection_timeouts: int = Field(..., description="Connection timeout events")
    udp_jitter_ms: float = Field(..., description="UDP jitter in milliseconds")


class ApplicationLayerMetrics(BaseModel):
    """L7 - Application layer KPIs."""
    modbus_response_time_ms: float = Field(..., description="Modbus RTU/TCP response time")
    profinet_cycle_time_violation: int = Field(..., description="PROFINET cycle violations")
    scada_keepalive_failures: int = Field(..., description="SCADA keepalive failures")


class KPIMetrics(BaseModel):
    """Complete KPI snapshot for a device."""
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    device_id: str = Field(..., description="Device identifier (e.g., Switch-A, PLC-301)")
    device_type: Literal["switch", "plc", "firewall", "gateway"] = Field(...)
    
    # Layer-specific metrics
    l1_physical: PhysicalLayerMetrics
    l2_data_link: DataLinkMetrics
    l3_network: NetworkLayerMetrics
    l4_transport: TransportLayerMetrics
    l7_application: ApplicationLayerMetrics


class AnomalySignal(BaseModel):
    """Anomaly detection signal for a single metric."""
    metric_name: str = Field(..., description="Name of the anomalous metric")
    layer: NetworkLayer = Field(..., description="Network layer of the metric")
    current_value: float = Field(..., description="Current metric value")
    baseline_mean: float = Field(..., description="Historical baseline mean")
    baseline_stddev: float = Field(..., description="Historical baseline standard deviation")
    z_score: float = Field(..., description="Z-score indicating deviation magnitude")
    is_anomalous: bool = Field(..., description="Whether metric exceeds threshold")
    threshold_sigma: float = Field(default=3.0, description="Sigma threshold used")


class CrossLayerImpact(BaseModel):
    """Cross-layer correlation impact assessment."""
    affected_layers: List[NetworkLayer] = Field(..., description="Layers showing correlated anomalies")
    correlation_strength: float = Field(..., ge=0.0, le=1.0, description="Correlation strength 0-1")
    temporal_window_seconds: int = Field(..., description="Time window for correlation analysis")
    propagation_pattern: Optional[str] = Field(None, description="Detected propagation pattern")


class RootCauseAnalysis(BaseModel):
    """Structured root cause analysis result."""
    severity: SeverityLevel = Field(..., description="Overall severity assessment")
    affected_device: str = Field(..., description="Primary affected device")
    affected_port: Optional[str] = Field(None, description="Specific port if applicable")
    primary_layer: NetworkLayer = Field(..., description="Layer where root cause originated")
    cross_layer_impact: List[NetworkLayer] = Field(..., description="Layers affected downstream")
    confidence_score: float = Field(..., ge=0.0, le=1.0, description="Analysis confidence 0-1")
    recommended_action: str = Field(..., description="Actionable remediation recommendation")
    explanation: str = Field(..., description="Human-readable explanation of the analysis")
    detected_anomalies: List[AnomalySignal] = Field(..., description="All detected anomalies")
    correlation_metadata: Optional[CrossLayerImpact] = Field(None, description="Cross-layer correlation details")


class AnalysisResult(BaseModel):
    """Complete analysis output for a KPI snapshot."""
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    device_id: str = Field(..., description="Device being analyzed")
    has_anomaly: bool = Field(..., description="Whether any anomaly was detected")
    anomaly_signals: List[AnomalySignal] = Field(default_factory=list, description="Detected anomalies")
    root_cause: Optional[RootCauseAnalysis] = Field(None, description="Root cause if critical anomaly")
    overall_health_score: float = Field(..., ge=0.0, le=1.0, description="Overall device health 0-1")


class StreamMessage(BaseModel):
    """WebSocket stream message format."""
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    device_id: str = Field(..., description="Device identifier")
    kpis: KPIMetrics = Field(..., description="Current KPI snapshot")
    analysis: AnalysisResult = Field(..., description="Correlation and anomaly analysis")
    simulation_time_seconds: float = Field(..., description="Elapsed simulation time")


class HealthStatus(BaseModel):
    """System health check response."""
    status: Literal["healthy", "degraded", "unhealthy"] = "healthy"
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    version: str = "1.0.0"
    active_devices: int = 0
    uptime_seconds: float = 0.0
