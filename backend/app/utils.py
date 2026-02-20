"""
Utility functions for Belden Neuro-Link system.

Provides:
- Structured logging configuration
- Common helper functions
- Performance utilities
"""

import logging
import sys
from typing import Any, Dict
from datetime import datetime
import json


class StructuredFormatter(logging.Formatter):
    """Custom JSON formatter for structured logging."""
    
    def format(self, record: logging.LogRecord) -> str:
        """Format log record as structured JSON."""
        log_data: Dict[str, Any] = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno
        }
        
        # Add exception info if present
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)
        
        # Add extra fields if present
        if hasattr(record, "extra_fields"):
            log_data.update(record.extra_fields)
        
        return json.dumps(log_data)


def setup_logger(name: str, level: str = "INFO") -> logging.Logger:
    """
    Configure structured logger for a module.
    
    Args:
        name: Logger name (typically __name__)
        level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
    
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper()))
    
    # Avoid duplicate handlers
    if logger.handlers:
        return logger
    
    # Console handler with structured formatting
    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(getattr(logging, level.upper()))
    
    # Use structured formatter for production
    formatter = StructuredFormatter()
    handler.setFormatter(formatter)
    
    logger.addHandler(handler)
    logger.propagate = False
    
    return logger


def calculate_health_score(anomaly_signals: list, total_metrics: int = 18) -> float:
    """
    Calculate overall health score based on anomaly signals.
    
    Args:
        anomaly_signals: List of AnomalySignal objects
        total_metrics: Total number of monitored metrics
    
    Returns:
        Health score between 0.0 (critical) and 1.0 (healthy)
    """
    if not anomaly_signals:
        return 1.0
    
    anomalous_count = sum(1 for signal in anomaly_signals if signal.is_anomalous)
    
    if anomalous_count == 0:
        return 1.0
    
    # Weight by severity (z-score magnitude)
    severity_sum = sum(
        abs(signal.z_score) for signal in anomaly_signals if signal.is_anomalous
    )
    
    # Normalize: more anomalies and higher z-scores reduce health score
    health_penalty = (anomalous_count / total_metrics) * 0.5
    severity_penalty = min(severity_sum / (total_metrics * 10), 0.5)
    
    health_score = max(0.0, 1.0 - health_penalty - severity_penalty)
    
    return round(health_score, 3)


def determine_severity(
    anomaly_count: int,
    max_z_score: float,
    affected_layers: int
) -> str:
    """
    Determine severity level based on anomaly characteristics.
    
    Args:
        anomaly_count: Number of anomalous metrics
        max_z_score: Maximum z-score among anomalies
        affected_layers: Number of network layers affected
    
    Returns:
        Severity level: NORMAL, WARNING, CRITICAL, EMERGENCY
    """
    if anomaly_count == 0:
        return "NORMAL"
    
    if anomaly_count >= 5 and affected_layers >= 3:
        return "EMERGENCY"
    
    if max_z_score >= 5.0 or (anomaly_count >= 3 and affected_layers >= 2):
        return "CRITICAL"
    
    if max_z_score >= 3.0 or anomaly_count >= 2:
        return "WARNING"
    
    return "NORMAL"


def format_timestamp(dt: datetime) -> str:
    """Format datetime for display."""
    return dt.strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]


def clamp(value: float, min_value: float, max_value: float) -> float:
    """Clamp value between min and max."""
    return max(min_value, min(value, max_value))
