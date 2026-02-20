"""
KPI Simulator for Belden Neuro-Link system.

Simulates realistic industrial network KPIs across L1-L7 layers with:
- Baseline healthy operation
- Fault injection at configurable time points
- Multi-device simulation
- Realistic noise and variance
"""

import random
import math
from typing import Dict, Tuple
from datetime import datetime

from .models import (
    KPIMetrics,
    PhysicalLayerMetrics,
    DataLinkMetrics,
    NetworkLayerMetrics,
    TransportLayerMetrics,
    ApplicationLayerMetrics
)
from .config import config
from .utils import setup_logger, clamp

logger = setup_logger(__name__)


class IndustrialKPISimulator:
    """
    Simulates industrial network KPIs with realistic behavior patterns.
    
    Generates time-series data for multiple devices across all network layers,
    with support for fault injection and anomaly simulation.
    """
    
    def __init__(self, device_id: str, device_type: str = "switch"):
        """
        Initialize simulator for a specific device.
        
        Args:
            device_id: Unique device identifier (e.g., "Switch-A")
            device_type: Type of device (switch, plc, firewall, gateway)
        """
        self.device_id = device_id
        self.device_type = device_type
        self.start_time = datetime.utcnow()
        self.tick_count = 0
        
        # Baseline state storage
        self.baseline_computed = False
        self.baseline_values: Dict[str, float] = {}
        
        logger.info(f"Initialized simulator for device: {device_id}, type: {device_type}")
    
    def get_elapsed_time(self) -> float:
        """Get elapsed simulation time in seconds."""
        return self.tick_count * config.simulation.tick_interval_seconds
    
    def is_fault_injection_active(self) -> bool:
        """Determine if we're in fault injection period."""
        elapsed = self.get_elapsed_time()
        fault_start = config.simulation.fault_injection_start_seconds
        fault_end = fault_start + config.simulation.fault_injection_duration_seconds
        
        return fault_start <= elapsed < fault_end
    
    def add_noise(self, value: float, noise_percent: float = 5.0) -> float:
        """
        Add realistic noise to a metric value.
        
        Args:
            value: Base value
            noise_percent: Noise percentage (default 5%)
        
        Returns:
            Value with noise added
        """
        noise_magnitude = value * (noise_percent / 100.0)
        noise = random.uniform(-noise_magnitude, noise_magnitude)
        return value + noise
    
    def generate_in_range(
        self,
        range_tuple: Tuple[float, float],
        add_noise: bool = True
    ) -> float:
        """Generate value within specified range with optional noise."""
        min_val, max_val = range_tuple
        base_val = random.uniform(min_val, max_val)
        
        if add_noise:
            return self.add_noise(base_val, noise_percent=3.0)
        
        return base_val
    
    def simulate_physical_layer(self) -> PhysicalLayerMetrics:
        """
        Simulate L1 physical layer metrics.
        
        During fault injection:
        - SNR degrades significantly
        - CRC errors spike
        - Cable impedance variance increases
        """
        is_fault = self.is_fault_injection_active()
        
        # SNR (Signal-to-Noise Ratio)
        snr_base_range = config.simulation.baseline_snr_db
        if is_fault and self.device_id == "Switch-B":
            # Inject SNR degradation on Switch-B
            snr_db = self.generate_in_range((24.0, 28.0))  # Severe degradation
        else:
            snr_db = self.generate_in_range(snr_base_range)
        
        # CRC Errors
        crc_base_range = config.simulation.baseline_crc_errors
        if is_fault and self.device_id == "Switch-B":
            # Spike CRC errors during fault
            crc_errors = int(random.randint(15, 35))
        else:
            crc_errors = random.randint(*crc_base_range)
        
        # Link flaps (rare event)
        link_flaps_range = config.simulation.baseline_link_flaps
        link_flaps = random.randint(*link_flaps_range)
        
        # Cable impedance variance
        impedance_range = config.simulation.baseline_cable_impedance
        if is_fault and self.device_id == "Switch-B":
            # Increased variance during fault
            cable_impedance_variance = self.generate_in_range((92.0, 108.0))
        else:
            cable_impedance_variance = self.generate_in_range(impedance_range)
        
        return PhysicalLayerMetrics(
            snr_db=round(snr_db, 2),
            crc_errors=crc_errors,
            link_flaps=link_flaps,
            cable_impedance_variance=round(cable_impedance_variance, 2)
        )
    
    def simulate_data_link_layer(self, l1_metrics: PhysicalLayerMetrics) -> DataLinkMetrics:
        """
        Simulate L2 data link layer metrics.
        
        Correlates with L1: CRC errors cause packet drops.
        """
        is_fault = self.is_fault_injection_active()
        
        # Packet drops (correlated with L1 CRC errors)
        packet_drop_base = config.simulation.baseline_packet_drops
        if is_fault and self.device_id == "Switch-B":
            # Packet drops spike when CRC errors are high
            correlation_factor = l1_metrics.crc_errors * 0.5
            packet_drops = int(random.randint(15, 30) + correlation_factor)
        else:
            packet_drops = random.randint(*packet_drop_base)
        
        # Broadcast storm index
        broadcast_range = config.simulation.baseline_broadcast_storm
        broadcast_storm_index = self.generate_in_range(broadcast_range)
        
        # MAC table instability
        mac_instability_range = config.simulation.baseline_mac_instability
        mac_table_instability = random.randint(*mac_instability_range)
        
        return DataLinkMetrics(
            packet_drops=packet_drops,
            broadcast_storm_index=round(broadcast_storm_index, 3),
            mac_table_instability=mac_table_instability
        )
    
    def simulate_network_layer(self) -> NetworkLayerMetrics:
        """Simulate L3 network layer metrics."""
        is_fault = self.is_fault_injection_active()
        
        # Firewall drop rate
        firewall_range = config.simulation.baseline_firewall_drop_rate
        firewall_packet_drop_rate = self.generate_in_range(firewall_range)
        
        # Routing errors
        routing_errors_range = config.simulation.baseline_routing_errors
        routing_errors = random.randint(*routing_errors_range)
        
        # Subnet transition time
        subnet_time_range = config.simulation.baseline_subnet_transition
        subnet_transition_time = self.generate_in_range(subnet_time_range)
        
        return NetworkLayerMetrics(
            firewall_packet_drop_rate=round(firewall_packet_drop_rate, 3),
            routing_errors=routing_errors,
            subnet_transition_time=round(subnet_transition_time, 2)
        )
    
    def simulate_transport_layer(self, l2_metrics: DataLinkMetrics) -> TransportLayerMetrics:
        """
        Simulate L4 transport layer metrics.
        
        Correlates with L2: Packet drops cause TCP retransmissions.
        """
        is_fault = self.is_fault_injection_active()
        
        # TCP retransmissions (correlated with L2 packet drops)
        tcp_retrans_base = config.simulation.baseline_tcp_retrans
        if is_fault and self.device_id == "Switch-B":
            # Retransmissions increase with packet drops
            correlation_factor = l2_metrics.packet_drops * 0.3
            tcp_retransmissions = int(random.randint(8, 18) + correlation_factor)
        else:
            tcp_retransmissions = random.randint(*tcp_retrans_base)
        
        # Connection timeouts
        timeout_range = config.simulation.baseline_connection_timeouts
        connection_timeouts = random.randint(*timeout_range)
        
        # UDP jitter
        jitter_range = config.simulation.baseline_udp_jitter
        udp_jitter_ms = self.generate_in_range(jitter_range)
        
        return TransportLayerMetrics(
            tcp_retransmissions=tcp_retransmissions,
            connection_timeouts=connection_timeouts,
            udp_jitter_ms=round(udp_jitter_ms, 2)
        )
    
    def simulate_application_layer(
        self,
        l1_metrics: PhysicalLayerMetrics,
        l4_metrics: TransportLayerMetrics
    ) -> ApplicationLayerMetrics:
        """
        Simulate L7 application layer metrics.
        
        Correlates with L1 and L4: Physical issues and retransmissions
        increase application latency.
        """
        is_fault = self.is_fault_injection_active()
        
        # Modbus response time (correlated with L1 SNR and L4 retransmissions)
        modbus_base = config.simulation.baseline_modbus_response
        if is_fault and self.device_id == "Switch-B":
            # Modbus latency spikes during physical layer issues
            snr_penalty = max(0, (40 - l1_metrics.snr_db) * 8)
            retrans_penalty = l4_metrics.tcp_retransmissions * 3
            base_latency = random.uniform(80, 150)
            modbus_response_time_ms = base_latency + snr_penalty + retrans_penalty
        else:
            modbus_response_time_ms = self.generate_in_range(modbus_base)
        
        # PROFINET cycle time violations
        profinet_range = config.simulation.baseline_profinet_violations
        profinet_cycle_time_violation = random.randint(*profinet_range)
        
        # SCADA keepalive failures
        scada_range = config.simulation.baseline_scada_failures
        scada_keepalive_failures = random.randint(*scada_range)
        
        return ApplicationLayerMetrics(
            modbus_response_time_ms=round(modbus_response_time_ms, 2),
            profinet_cycle_time_violation=profinet_cycle_time_violation,
            scada_keepalive_failures=scada_keepalive_failures
        )
    
    def generate_kpis(self) -> KPIMetrics:
        """
        Generate complete KPI snapshot for current time step.
        
        Returns:
            Complete KPIMetrics object with all layer metrics
        """
        # Generate L1 first (foundation)
        l1_metrics = self.simulate_physical_layer()
        
        # L2 correlates with L1
        l2_metrics = self.simulate_data_link_layer(l1_metrics)
        
        # L3 operates independently for most metrics
        l3_metrics = self.simulate_network_layer()
        
        # L4 correlates with L2
        l4_metrics = self.simulate_transport_layer(l2_metrics)
        
        # L7 correlates with L1 and L4
        l7_metrics = self.simulate_application_layer(l1_metrics, l4_metrics)
        
        # Increment tick
        self.tick_count += 1
        
        return KPIMetrics(
            timestamp=datetime.utcnow(),
            device_id=self.device_id,
            device_type=self.device_type,
            l1_physical=l1_metrics,
            l2_data_link=l2_metrics,
            l3_network=l3_metrics,
            l4_transport=l4_metrics,
            l7_application=l7_metrics
        )


class MultiDeviceSimulator:
    """Manages simulators for multiple devices."""
    
    def __init__(self):
        """Initialize simulators for all configured devices."""
        self.simulators: Dict[str, IndustrialKPISimulator] = {}
        
        # Device type mapping
        device_types = {
            "Switch-A": "switch",
            "Switch-B": "switch",
            "PLC-301": "plc",
            "Gateway-10": "gateway"
        }
        
        for device_id in config.simulation.simulated_devices:
            device_type = device_types.get(device_id, "switch")
            self.simulators[device_id] = IndustrialKPISimulator(device_id, device_type)
        
        logger.info(f"Initialized {len(self.simulators)} device simulators")
    
    def generate_all_kpis(self) -> Dict[str, KPIMetrics]:
        """Generate KPIs for all devices in current time step."""
        return {
            device_id: simulator.generate_kpis()
            for device_id, simulator in self.simulators.items()
        }
    
    def get_device_ids(self) -> list:
        """Get list of simulated device IDs."""
        return list(self.simulators.keys())
