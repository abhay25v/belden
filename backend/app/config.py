"""
Configuration management for Belden Neuro-Link system.

Centralized configuration for:
- Simulation parameters
- Anomaly detection thresholds
- Correlation engine settings
- API server settings
"""

from typing import Dict, List
from pydantic_settings import BaseSettings
from pydantic import Field


class SimulationConfig(BaseSettings):
    """KPI simulation configuration."""
    
    # Timing
    tick_interval_seconds: float = 1.0
    baseline_duration_seconds: int = 15
    fault_injection_start_seconds: int = 25
    fault_injection_duration_seconds: int = 300
    
    # Device configuration
    simulated_devices: List[str] = Field(
        default_factory=lambda: ["Switch-A", "Switch-B", "PLC-301", "Gateway-10"]
    )
    
    # Baseline ranges (healthy operation)
    baseline_snr_db: tuple[float, float] = (38.0, 42.0)
    baseline_crc_errors: tuple[int, int] = (0, 2)
    baseline_link_flaps: tuple[int, int] = (0, 0)
    baseline_cable_impedance: tuple[float, float] = (98.0, 102.0)
    
    baseline_packet_drops: tuple[int, int] = (0, 3)
    baseline_broadcast_storm: tuple[float, float] = (0.0, 0.1)
    baseline_mac_instability: tuple[int, int] = (0, 1)
    
    baseline_firewall_drop_rate: tuple[float, float] = (0.0, 0.5)
    baseline_routing_errors: tuple[int, int] = (0, 0)
    baseline_subnet_transition: tuple[float, float] = (1.0, 3.0)
    
    baseline_tcp_retrans: tuple[int, int] = (0, 2)
    baseline_connection_timeouts: tuple[int, int] = (0, 0)
    baseline_udp_jitter: tuple[float, float] = (0.5, 2.0)
    
    baseline_modbus_response: tuple[float, float] = (10.0, 20.0)
    baseline_profinet_violations: tuple[int, int] = (0, 0)
    baseline_scada_failures: tuple[int, int] = (0, 0)
    
    # Fault injection parameters
    fault_snr_degradation: float = -15.0  # Drop SNR by 15dB
    fault_crc_spike_multiplier: float = 10.0
    fault_packet_drop_multiplier: float = 8.0
    fault_modbus_latency_spike: float = 150.0  # Add 150ms latency
    fault_tcp_retrans_multiplier: float = 6.0


class AnomalyDetectionConfig(BaseSettings):
    """Anomaly detection configuration."""
    
    # Statistical thresholds
    z_score_threshold: float = 3.0
    rolling_window_size: int = 10
    min_samples_for_detection: int = 5
    
    # Metric-specific sensitivity
    critical_metrics: List[str] = Field(
        default_factory=lambda: [
            "snr_db",
            "crc_errors",
            "modbus_response_time_ms",
            "tcp_retransmissions"
        ]
    )
    
    # Anomaly scoring weights
    layer_weights: Dict[str, float] = Field(
        default_factory=lambda: {
            "L1": 1.0,
            "L2": 0.9,
            "L3": 0.7,
            "L4": 0.85,
            "L7": 0.95
        }
    )


class CorrelationEngineConfig(BaseSettings):
    """Cross-layer correlation configuration."""
    
    # Temporal correlation window
    correlation_window_seconds: int = 5
    
    # Confidence scoring
    min_confidence_threshold: float = 0.7
    multi_layer_correlation_bonus: float = 0.15
    
    # Layer dependency weights
    layer_dependencies: Dict[str, List[str]] = Field(
        default_factory=lambda: {
            "L1": ["L2", "L4", "L7"],
            "L2": ["L4", "L7"],
            "L3": ["L4", "L7"],
            "L4": ["L7"],
            "L7": []
        }
    )
    
    # Root cause inference rules
    critical_severity_threshold: float = 0.8
    warning_severity_threshold: float = 0.5


class APIConfig(BaseSettings):
    """FastAPI server configuration."""
    
    host: str = "0.0.0.0"
    port: int = 8000
    reload: bool = False
    log_level: str = "info"
    
    # CORS
    cors_origins: List[str] = Field(
        default_factory=lambda: [
            "http://localhost:3000",
            "http://127.0.0.1:3000"
        ]
    )
    
    # WebSocket
    websocket_heartbeat_interval: int = 30
    max_websocket_connections: int = 100


class Config:
    """Global configuration aggregator."""
    
    simulation: SimulationConfig = SimulationConfig()
    anomaly_detection: AnomalyDetectionConfig = AnomalyDetectionConfig()
    correlation_engine: CorrelationEngineConfig = CorrelationEngineConfig()
    api: APIConfig = APIConfig()


# Global config instance
config = Config()
