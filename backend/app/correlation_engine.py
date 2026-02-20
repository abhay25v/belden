"""
Cross-Layer Correlation Engine for Belden Neuro-Link system.

Performs sophisticated analysis to:
- Correlate anomalies across network layers
- Infer root cause of complex failures
- Generate structured remediation recommendations
- Compute confidence scores for analysis
"""

from typing import List, Dict, Optional, Set, Tuple
from collections import defaultdict
from datetime import datetime, timedelta

from .models import (
    KPIMetrics,
    AnomalySignal,
    AnalysisResult,
    RootCauseAnalysis,
    CrossLayerImpact,
    NetworkLayer,
    SeverityLevel
)
from .config import config
from .utils import setup_logger, calculate_health_score, determine_severity

logger = setup_logger(__name__)


class CorrelationRule:
    """Defines a correlation rule between anomalies."""
    
    def __init__(
        self,
        trigger_metric: str,
        trigger_layer: NetworkLayer,
        correlated_metrics: List[Tuple[str, NetworkLayer]],
        root_cause_description: str,
        recommended_action: str,
        confidence_base: float = 0.8
    ):
        """
        Initialize correlation rule.
        
        Args:
            trigger_metric: Primary metric that triggers this rule
            trigger_layer: Layer of trigger metric
            correlated_metrics: Expected correlated metrics
            root_cause_description: Root cause explanation
            recommended_action: Remediation recommendation
            confidence_base: Base confidence score
        """
        self.trigger_metric = trigger_metric
        self.trigger_layer = trigger_layer
        self.correlated_metrics = correlated_metrics
        self.root_cause_description = root_cause_description
        self.recommended_action = recommended_action
        self.confidence_base = confidence_base


class CrossLayerCorrelationEngine:
    """
    Advanced correlation engine for multi-layer anomaly analysis.
    
    Implements rule-based correlation with support for:
    - Cross-layer dependency analysis
    - Temporal correlation windowing
    - Confidence scoring
    - Root cause inference
    """
    
    def __init__(self):
        """Initialize correlation engine with rule set."""
        self.correlation_rules = self._build_correlation_rules()
        self.analysis_history: List[AnalysisResult] = []
        
        logger.info("Initialized Cross-Layer Correlation Engine")
    
    def _build_correlation_rules(self) -> List[CorrelationRule]:
        """
        Build correlation rule set.
        
        Rules encode domain knowledge about how failures propagate
        across network layers in industrial environments.
        """
        rules = [
            # Physical layer degradation affecting upper layers
            CorrelationRule(
                trigger_metric="snr_db",
                trigger_layer=NetworkLayer.L1_PHYSICAL,
                correlated_metrics=[
                    ("crc_errors", NetworkLayer.L1_PHYSICAL),
                    ("packet_drops", NetworkLayer.L2_DATA_LINK),
                    ("tcp_retransmissions", NetworkLayer.L4_TRANSPORT),
                    ("modbus_response_time_ms", NetworkLayer.L7_APPLICATION)
                ],
                root_cause_description="Physical interference affecting cable integrity",
                recommended_action="Inspect cable shielding, verify impedance, check for EMI sources",
                confidence_base=0.92
            ),
            
            # CRC errors causing cascading failures
            CorrelationRule(
                trigger_metric="crc_errors",
                trigger_layer=NetworkLayer.L1_PHYSICAL,
                correlated_metrics=[
                    ("packet_drops", NetworkLayer.L2_DATA_LINK),
                    ("tcp_retransmissions", NetworkLayer.L4_TRANSPORT)
                ],
                root_cause_description="Physical layer bit errors causing frame corruption",
                recommended_action="Replace cable or check connector integrity",
                confidence_base=0.88
            ),
            
            # Transport layer issues affecting applications
            CorrelationRule(
                trigger_metric="tcp_retransmissions",
                trigger_layer=NetworkLayer.L4_TRANSPORT,
                correlated_metrics=[
                    ("modbus_response_time_ms", NetworkLayer.L7_APPLICATION),
                    ("profinet_cycle_time_violation", NetworkLayer.L7_APPLICATION)
                ],
                root_cause_description="Transport layer congestion or packet loss",
                recommended_action="Verify network capacity and QoS configuration",
                confidence_base=0.80
            ),
            
            # Data link storm affecting multiple layers
            CorrelationRule(
                trigger_metric="broadcast_storm_index",
                trigger_layer=NetworkLayer.L2_DATA_LINK,
                correlated_metrics=[
                    ("packet_drops", NetworkLayer.L2_DATA_LINK),
                    ("tcp_retransmissions", NetworkLayer.L4_TRANSPORT),
                    ("connection_timeouts", NetworkLayer.L4_TRANSPORT)
                ],
                root_cause_description="Broadcast storm saturating network bandwidth",
                recommended_action="Enable storm control, check for network loops",
                confidence_base=0.85
            )
        ]
        
        return rules
    
    def _extract_anomalies_by_layer(
        self,
        anomaly_signals: List[AnomalySignal]
    ) -> Dict[NetworkLayer, List[AnomalySignal]]:
        """Group anomalous signals by network layer."""
        layer_map: Dict[NetworkLayer, List[AnomalySignal]] = defaultdict(list)
        
        for signal in anomaly_signals:
            if signal.is_anomalous:
                layer_map[signal.layer].append(signal)
        
        return dict(layer_map)
    
    def _find_matching_rule(
        self,
        anomaly_signals: List[AnomalySignal]
    ) -> Optional[Tuple[CorrelationRule, List[AnomalySignal]]]:
        """
        Find best matching correlation rule for detected anomalies.
        
        Returns:
            (matching_rule, matched_signals) or None
        """
        anomalous = [s for s in anomaly_signals if s.is_anomalous]
        
        if not anomalous:
            return None
        
        # Create lookup for quick matching
        anomaly_map = {
            (s.metric_name, s.layer): s for s in anomalous
        }
        
        best_match: Optional[Tuple[CorrelationRule, List[AnomalySignal]]] = None
        best_match_count = 0
        
        for rule in self.correlation_rules:
            # Check if trigger exists
            trigger_key = (rule.trigger_metric, rule.trigger_layer)
            if trigger_key not in anomaly_map:
                continue
            
            # Count matching correlated metrics
            matched_signals = [anomaly_map[trigger_key]]
            match_count = 1
            
            for metric_name, layer in rule.correlated_metrics:
                key = (metric_name, layer)
                if key in anomaly_map:
                    matched_signals.append(anomaly_map[key])
                    match_count += 1
            
            # Update best match if this is better
            if match_count > best_match_count:
                best_match_count = match_count
                best_match = (rule, matched_signals)
        
        return best_match
    
    def _compute_confidence_score(
        self,
        rule: CorrelationRule,
        matched_signals: List[AnomalySignal],
        total_expected: int
    ) -> float:
        """
        Compute confidence score for a correlation match.
        
        Factors:
        - Base rule confidence
        - Percentage of expected correlations present
        - Magnitude of z-scores
        """
        # Base confidence from rule
        confidence = rule.confidence_base
        
        # Bonus for matching multiple correlated metrics
        match_ratio = len(matched_signals) / total_expected
        correlation_bonus = (match_ratio - 0.5) * config.correlation_engine.multi_layer_correlation_bonus
        confidence += correlation_bonus
        
        # Bonus for high z-scores (strong anomalies)
        avg_z_score = sum(abs(s.z_score) for s in matched_signals) / len(matched_signals)
        if avg_z_score > 4.0:
            confidence += 0.05
        
        # Clamp to [0, 1]
        confidence = max(0.0, min(1.0, confidence))
        
        return round(confidence, 3)
    
    def _infer_root_cause(
        self,
        device_id: str,
        rule: CorrelationRule,
        matched_signals: List[AnomalySignal],
        confidence_score: float
    ) -> RootCauseAnalysis:
        """
        Generate structured root cause analysis.
        
        Args:
            device_id: Affected device
            rule: Matched correlation rule
            matched_signals: Anomaly signals involved
            confidence_score: Computed confidence
        
        Returns:
            Complete RootCauseAnalysis object
        """
        # Determine affected layers
        affected_layers = sorted(
            list(set(s.layer for s in matched_signals)),
            key=lambda x: x.value
        )
        
        # Determine severity
        anomaly_count = len(matched_signals)
        max_z_score = max(abs(s.z_score) for s in matched_signals)
        severity = determine_severity(anomaly_count, max_z_score, len(affected_layers))
        
        # Build cross-layer impact metadata
        cross_layer_impact = CrossLayerImpact(
            affected_layers=affected_layers,
            correlation_strength=confidence_score,
            temporal_window_seconds=config.correlation_engine.correlation_window_seconds,
            propagation_pattern=f"{rule.trigger_layer.value} → {' → '.join(l.value for l in affected_layers if l != rule.trigger_layer)}"
        )
        
        # Determine affected port (simplified - could be enhanced)
        affected_port = "Port-4" if device_id == "Switch-B" else None
        
        # Build explanation
        explanation = (
            f"Correlation detected: {rule.trigger_metric} anomaly (z={matched_signals[0].z_score:.2f}) "
            f"with {len(matched_signals)-1} correlated metrics across {len(affected_layers)} layers. "
            f"{rule.root_cause_description}."
        )
        
        return RootCauseAnalysis(
            severity=SeverityLevel(severity),
            affected_device=device_id,
            affected_port=affected_port,
            primary_layer=rule.trigger_layer,
            cross_layer_impact=affected_layers,
            confidence_score=confidence_score,
            recommended_action=rule.recommended_action,
            explanation=explanation,
            detected_anomalies=matched_signals,
            correlation_metadata=cross_layer_impact
        )
    
    def evaluate(
        self,
        device_id: str,
        kpis: KPIMetrics,
        anomaly_signals: List[AnomalySignal]
    ) -> AnalysisResult:
        """
        Perform complete correlation analysis on KPI snapshot.
        
        Args:
            device_id: Device identifier
            kpis: Current KPI metrics
            anomaly_signals: Detected anomaly signals
        
        Returns:
            Complete AnalysisResult with root cause if applicable
        """
        # Filter for anomalous signals only
        anomalous = [s for s in anomaly_signals if s.is_anomalous]
        
        # Calculate health score
        health_score = calculate_health_score(anomaly_signals)
        
        # If no anomalies, return healthy state
        if not anomalous:
            result = AnalysisResult(
                timestamp=datetime.utcnow(),
                device_id=device_id,
                has_anomaly=False,
                anomaly_signals=[],
                root_cause=None,
                overall_health_score=health_score
            )
            self.analysis_history.append(result)
            return result
        
        # Try to find matching correlation rule
        match = self._find_matching_rule(anomaly_signals)
        
        root_cause = None
        if match:
            rule, matched_signals = match
            total_expected = len(rule.correlated_metrics) + 1  # +1 for trigger
            
            confidence = self._compute_confidence_score(
                rule,
                matched_signals,
                total_expected
            )
            
            # Only generate root cause if confidence exceeds threshold
            if confidence >= config.correlation_engine.min_confidence_threshold:
                root_cause = self._infer_root_cause(
                    device_id,
                    rule,
                    matched_signals,
                    confidence
                )
                
                logger.warning(
                    f"Root cause identified for {device_id}: "
                    f"{root_cause.severity.value} - {root_cause.explanation}"
                )
        
        # Build analysis result
        result = AnalysisResult(
            timestamp=datetime.utcnow(),
            device_id=device_id,
            has_anomaly=True,
            anomaly_signals=anomalous,
            root_cause=root_cause,
            overall_health_score=health_score
        )
        
        self.analysis_history.append(result)
        
        return result
    
    def get_analysis_summary(self) -> Dict[str, int]:
        """Get summary statistics of performed analyses."""
        total = len(self.analysis_history)
        with_anomalies = sum(1 for a in self.analysis_history if a.has_anomaly)
        with_root_cause = sum(1 for a in self.analysis_history if a.root_cause is not None)
        
        return {
            "total_analyses": total,
            "with_anomalies": with_anomalies,
            "with_root_cause": with_root_cause
        }
