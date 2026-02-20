"""
Anomaly Detection Module for Belden Neuro-Link system.

Implements statistical anomaly detection methods:
- Rolling baseline calculation
- Z-score based detection
- Per-metric threshold evaluation
- Modular design for ML algorithm integration
"""

from typing import Dict, List, Optional, Tuple
from collections import deque
import statistics
import math

from .models import (
    KPIMetrics,
    AnomalySignal,
    NetworkLayer
)
from .config import config
from .utils import setup_logger

logger = setup_logger(__name__)


class MetricBaseline:
    """Tracks baseline statistics for a single metric."""
    
    def __init__(self, metric_name: str, window_size: int = 10):
        """
        Initialize metric baseline tracker.
        
        Args:
            metric_name: Name of the metric
            window_size: Rolling window size for baseline calculation
        """
        self.metric_name = metric_name
        self.window_size = window_size
        self.values: deque = deque(maxlen=window_size)
        self.mean: float = 0.0
        self.stddev: float = 0.0
        self.is_frozen: bool = False  # NEW: Flag to freeze baseline after training
    
    def update(self, value: float) -> None:
        """Add new value and update statistics (only during training period)."""
        # Don't update baseline if frozen
        if self.is_frozen:
            return
            
        self.values.append(value)
        
        if len(self.values) >= config.anomaly_detection.min_samples_for_detection:
            self.mean = statistics.mean(self.values)
            
            if len(self.values) > 1:
                self.stddev = statistics.stdev(self.values)
            else:
                self.stddev = 0.0
                
        # Freeze baseline after collecting full window of samples
        if len(self.values) >= self.window_size and not self.is_frozen:
            self.is_frozen = True
            logger.info(f"Baseline {self.metric_name} frozen: mean={self.mean:.2f}, stddev={self.stddev:.2f}")
    
    def calculate_z_score(self, value: float) -> float:
        """
        Calculate z-score for a value.
        
        Args:
            value: Value to evaluate
        
        Returns:
            Z-score (number of standard deviations from mean)
        """
        if self.stddev == 0.0:
            return 0.0
        
        z_score = (value - self.mean) / self.stddev
        return z_score
    
    def is_sufficient_data(self) -> bool:
        """Check if we have enough data for detection."""
        return len(self.values) >= config.anomaly_detection.min_samples_for_detection


class AnomalyDetector:
    """
    Statistical anomaly detection engine.
    
    Monitors multiple metrics across network layers and detects
    deviations from learned baseline behavior using z-score analysis.
    """
    
    def __init__(self, device_id: str):
        """
        Initialize anomaly detector for a device.
        
        Args:
            device_id: Device identifier
        """
        self.device_id = device_id
        self.baselines: Dict[str, MetricBaseline] = {}
        self.detection_count = 0
        
        logger.info(f"Initialized anomaly detector for device: {device_id}")
    
    def _get_or_create_baseline(self, metric_name: str) -> MetricBaseline:
        """Get existing baseline or create new one."""
        if metric_name not in self.baselines:
            self.baselines[metric_name] = MetricBaseline(
                metric_name,
                config.anomaly_detection.rolling_window_size
            )
        return self.baselines[metric_name]
    
    def _extract_metrics_dict(self, kpis: KPIMetrics) -> Dict[str, Tuple[float, NetworkLayer]]:
        """
        Extract all metrics from KPI object into flat dictionary.
        
        Returns:
            Dict mapping metric_name -> (value, layer)
        """
        metrics = {}
        
        # L1 - Physical
        l1 = kpis.l1_physical
        metrics["snr_db"] = (l1.snr_db, NetworkLayer.L1_PHYSICAL)
        metrics["crc_errors"] = (float(l1.crc_errors), NetworkLayer.L1_PHYSICAL)
        metrics["link_flaps"] = (float(l1.link_flaps), NetworkLayer.L1_PHYSICAL)
        metrics["cable_impedance_variance"] = (l1.cable_impedance_variance, NetworkLayer.L1_PHYSICAL)
        
        # L2 - Data Link
        l2 = kpis.l2_data_link
        metrics["packet_drops"] = (float(l2.packet_drops), NetworkLayer.L2_DATA_LINK)
        metrics["broadcast_storm_index"] = (l2.broadcast_storm_index, NetworkLayer.L2_DATA_LINK)
        metrics["mac_table_instability"] = (float(l2.mac_table_instability), NetworkLayer.L2_DATA_LINK)
        
        # L3 - Network
        l3 = kpis.l3_network
        metrics["firewall_packet_drop_rate"] = (l3.firewall_packet_drop_rate, NetworkLayer.L3_NETWORK)
        metrics["routing_errors"] = (float(l3.routing_errors), NetworkLayer.L3_NETWORK)
        metrics["subnet_transition_time"] = (l3.subnet_transition_time, NetworkLayer.L3_NETWORK)
        
        # L4 - Transport
        l4 = kpis.l4_transport
        metrics["tcp_retransmissions"] = (float(l4.tcp_retransmissions), NetworkLayer.L4_TRANSPORT)
        metrics["connection_timeouts"] = (float(l4.connection_timeouts), NetworkLayer.L4_TRANSPORT)
        metrics["udp_jitter_ms"] = (l4.udp_jitter_ms, NetworkLayer.L4_TRANSPORT)
        
        # L7 - Application
        l7 = kpis.l7_application
        metrics["modbus_response_time_ms"] = (l7.modbus_response_time_ms, NetworkLayer.L7_APPLICATION)
        metrics["profinet_cycle_time_violation"] = (float(l7.profinet_cycle_time_violation), NetworkLayer.L7_APPLICATION)
        metrics["scada_keepalive_failures"] = (float(l7.scada_keepalive_failures), NetworkLayer.L7_APPLICATION)
        
        return metrics
    
    def detect_anomalies(self, kpis: KPIMetrics) -> List[AnomalySignal]:
        """
        Detect anomalies in KPI metrics.
        
        Args:
            kpis: Current KPI snapshot
        
        Returns:
            List of anomaly signals (empty if none detected)
        """
        anomaly_signals: List[AnomalySignal] = []
        
        # Extract all metrics
        metrics_dict = self._extract_metrics_dict(kpis)
        
        threshold = config.anomaly_detection.z_score_threshold
        
        logger.debug(f"Device {self.device_id}: Processing {len(metrics_dict)} metrics, baseline registry size={len(self.baselines)}")
        
        for metric_name, (value, layer) in metrics_dict.items():
            baseline = self._get_or_create_baseline(metric_name)
            
            # Update baseline with current value
            baseline.update(value)
            
            # Skip detection if insufficient data
            if not baseline.is_sufficient_data():
                logger.debug(f"  {metric_name}: SKIPPED (samples={len(baseline.values)}, need={config.anomaly_detection.min_samples_for_detection})")
                continue
            
            # Calculate z-score
            z_score = baseline.calculate_z_score(value)
            
            logger.debug(f"  {metric_name}: value={value:.2f}, z_score={z_score:.2f}, threshold={threshold}")
            
            # Special handling for SNR (lower is worse, so flip z-score)
            if metric_name == "snr_db":
                z_score = -z_score
            
            # Detect anomaly
            is_anomalous = abs(z_score) >= threshold
            
            # Create signal
            signal = AnomalySignal(
                metric_name=metric_name,
                layer=layer,
                current_value=value,
                baseline_mean=baseline.mean,
                baseline_stddev=baseline.stddev,
                z_score=round(z_score, 3),
                is_anomalous=is_anomalous,
                threshold_sigma=threshold
            )
            
            anomaly_signals.append(signal)
        
        self.detection_count += 1
        
        # Log anomalous metrics
        anomalous = [s for s in anomaly_signals if s.is_anomalous]
        if anomalous:
            logger.warning(
                f"Device {self.device_id}: Detected {len(anomalous)} anomalies - "
                f"{[s.metric_name for s in anomalous]}"
            )
        
        return anomaly_signals
    
    def get_baseline_summary(self) -> Dict[str, Dict[str, float]]:
        """Get summary of all baseline statistics."""
        return {
            name: {
                "mean": baseline.mean,
                "stddev": baseline.stddev,
                "samples": len(baseline.values)
            }
            for name, baseline in self.baselines.items()
        }


class IsolationForestDetector:
    """
    Placeholder for ML-based anomaly detection using Isolation Forest.
    
    This class provides the interface for future ML integration without
    implementing the full sklearn dependency in the prototype.
    """
    
    def __init__(self, device_id: str, contamination: float = 0.1):
        """
        Initialize Isolation Forest detector.
        
        Args:
            device_id: Device identifier
            contamination: Expected proportion of anomalies
        """
        self.device_id = device_id
        self.contamination = contamination
        self.is_trained = False
        
        logger.info(
            f"Initialized Isolation Forest detector for device: {device_id} "
            f"(placeholder - not yet trained)"
        )
    
    def fit(self, training_data: List[Dict[str, float]]) -> None:
        """
        Train the model on historical data.
        
        Args:
            training_data: List of metric dictionaries
        """
        # Placeholder for sklearn IsolationForest training
        logger.info(f"Training Isolation Forest on {len(training_data)} samples (placeholder)")
        self.is_trained = True
    
    def predict(self, metrics: Dict[str, float]) -> Tuple[bool, float]:
        """
        Predict if metrics contain anomaly.
        
        Args:
            metrics: Current metric values
        
        Returns:
            (is_anomaly, anomaly_score)
        """
        # Placeholder implementation
        # In production, this would use sklearn's IsolationForest.predict()
        return False, 0.0


class MultiDeviceAnomalyDetector:
    """Manages anomaly detectors for multiple devices."""
    
    def __init__(self, device_ids: List[str]):
        """
        Initialize detectors for all devices.
        
        Args:
            device_ids: List of device identifiers
        """
        self.detectors: Dict[str, AnomalyDetector] = {
            device_id: AnomalyDetector(device_id)
            for device_id in device_ids
        }
        
        logger.info(f"Initialized anomaly detectors for {len(self.detectors)} devices")
    
    def detect_all(self, kpis_dict: Dict[str, KPIMetrics]) -> Dict[str, List[AnomalySignal]]:
        """
        Detect anomalies for all devices.
        
        Args:
            kpis_dict: Dict mapping device_id -> KPIMetrics
        
        Returns:
            Dict mapping device_id -> List[AnomalySignal]
        """
        results = {}
        
        for device_id, kpis in kpis_dict.items():
            if device_id in self.detectors:
                results[device_id] = self.detectors[device_id].detect_anomalies(kpis)
        
        return results
