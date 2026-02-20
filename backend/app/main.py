"""
FastAPI Server for Belden Neuro-Link system.

Provides:
- Health check endpoint
- Current metrics endpoint
- Real-time WebSocket streaming
- CORS configuration
- Async operation
"""

import asyncio
from typing import Dict, List
from datetime import datetime
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .models import (
    HealthStatus,
    KPIMetrics,
    StreamMessage,
    AnalysisResult
)
from .config import config
from .simulator import MultiDeviceSimulator
from .anomaly_detection import MultiDeviceAnomalyDetector
from .correlation_engine import CrossLayerCorrelationEngine
from .utils import setup_logger

logger = setup_logger(__name__)


class MonitoringSystem:
    """
    Central monitoring system coordinating all components.
    
    Manages:
    - KPI simulation
    - Anomaly detection
    - Cross-layer correlation
    - WebSocket broadcasting
    """
    
    def __init__(self):
        """Initialize monitoring system components."""
        self.simulator = MultiDeviceSimulator()
        self.device_ids = self.simulator.get_device_ids()
        
        self.anomaly_detector = MultiDeviceAnomalyDetector(self.device_ids)
        self.correlation_engines: Dict[str, CrossLayerCorrelationEngine] = {
            device_id: CrossLayerCorrelationEngine()
            for device_id in self.device_ids
        }
        
        self.start_time = datetime.utcnow()
        self.active_connections: List[WebSocket] = []
        
        logger.info(f"Monitoring system initialized for devices: {self.device_ids}")
    
    def get_uptime_seconds(self) -> float:
        """Get system uptime in seconds."""
        return (datetime.utcnow() - self.start_time).total_seconds()
    
    async def add_connection(self, websocket: WebSocket) -> None:
        """Add new WebSocket connection."""
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"WebSocket connected. Active connections: {len(self.active_connections)}")
    
    def remove_connection(self, websocket: WebSocket) -> None:
        """Remove WebSocket connection."""
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
            logger.info(f"WebSocket disconnected. Active connections: {len(self.active_connections)}")
    
    async def broadcast_message(self, message: StreamMessage) -> None:
        """
        Broadcast message to all connected WebSocket clients.
        
        Args:
            message: StreamMessage to broadcast
        """
        if not self.active_connections:
            return
        
        # Convert to JSON
        message_json = message.model_dump_json()
        
        # Broadcast to all connections
        disconnected = []
        for connection in self.active_connections:
            try:
                await connection.send_text(message_json)
            except Exception as e:
                logger.error(f"Error broadcasting to connection: {e}")
                disconnected.append(connection)
        
        # Clean up disconnected clients
        for connection in disconnected:
            self.remove_connection(connection)
    
    async def generate_and_analyze(self, device_id: str) -> StreamMessage:
        """
        Generate KPIs and perform complete analysis for a device.
        
        Args:
            device_id: Device to analyze
        
        Returns:
            Complete StreamMessage with KPIs and analysis
        """
        # Generate KPIs
        simulator = self.simulator.simulators[device_id]
        kpis = simulator.generate_kpis()
        
        # Detect anomalies
        anomaly_signals = self.anomaly_detector.detectors[device_id].detect_anomalies(kpis)
        
        # Perform correlation analysis
        correlation_engine = self.correlation_engines[device_id]
        analysis = correlation_engine.evaluate(device_id, kpis, anomaly_signals)
        
        # Build stream message
        message = StreamMessage(
            timestamp=datetime.utcnow(),
            device_id=device_id,
            kpis=kpis,
            analysis=analysis,
            simulation_time_seconds=simulator.get_elapsed_time()
        )
        
        return message
    
    async def monitoring_loop(self) -> None:
        """
        Main monitoring loop that generates and broadcasts data.
        
        Runs continuously at configured tick interval.
        """
        logger.info("Starting monitoring loop")
        
        try:
            while True:
                # Generate and analyze for all devices
                for device_id in self.device_ids:
                    message = await self.generate_and_analyze(device_id)
                    await self.broadcast_message(message)
                
                # Wait for next tick
                await asyncio.sleep(config.simulation.tick_interval_seconds)
                
        except asyncio.CancelledError:
            logger.info("Monitoring loop cancelled")
            raise
        except Exception as e:
            logger.error(f"Error in monitoring loop: {e}", exc_info=True)
            raise


# Global monitoring system instance
monitoring_system: MonitoringSystem = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    FastAPI lifespan context manager.
    
    Handles startup and shutdown of monitoring system.
    """
    global monitoring_system
    
    logger.info("Starting Belden Neuro-Link system")
    
    # Initialize monitoring system
    monitoring_system = MonitoringSystem()
    
    # Start monitoring loop as background task
    monitoring_task = asyncio.create_task(monitoring_system.monitoring_loop())
    
    yield
    
    # Cleanup on shutdown
    logger.info("Shutting down Belden Neuro-Link system")
    monitoring_task.cancel()
    try:
        await monitoring_task
    except asyncio.CancelledError:
        pass


# Initialize FastAPI application
app = FastAPI(
    title="Belden Neuro-Link",
    description="AI-Driven Vertical Correlation Engine for Converged IT/OT Networks",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.api.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", response_model=HealthStatus)
async def health_check() -> HealthStatus:
    """
    Health check endpoint.
    
    Returns:
        System health status
    """
    return HealthStatus(
        status="healthy",
        timestamp=datetime.utcnow(),
        version="1.0.0",
        active_devices=len(monitoring_system.device_ids),
        uptime_seconds=monitoring_system.get_uptime_seconds()
    )


@app.get("/metrics/current")
async def get_current_metrics():
    """
    Get current metrics snapshot for all devices.
    
    Returns:
        Current KPIs and analysis for all devices
    """
    results = {}
    
    for device_id in monitoring_system.device_ids:
        message = await monitoring_system.generate_and_analyze(device_id)
        results[device_id] = {
            "kpis": message.kpis.model_dump(mode='json'),
            "analysis": message.analysis.model_dump(mode='json'),
            "simulation_time_seconds": message.simulation_time_seconds
        }
    
    return results


@app.websocket("/stream")
async def websocket_endpoint(websocket: WebSocket) -> None:
    """
    WebSocket endpoint for real-time KPI and analysis streaming.
    
    Clients connect to this endpoint to receive continuous updates
    for all monitored devices.
    
    Args:
        websocket: WebSocket connection
    """
    await monitoring_system.add_connection(websocket)
    
    try:
        # Keep connection alive and handle incoming messages
        while True:
            # Wait for client messages (heartbeat, etc.)
            try:
                data = await asyncio.wait_for(
                    websocket.receive_text(),
                    timeout=config.api.websocket_heartbeat_interval
                )
                # Echo heartbeat if needed
                if data == "ping":
                    await websocket.send_text("pong")
            except asyncio.TimeoutError:
                # No message received, continue
                pass
            
    except WebSocketDisconnect:
        logger.info("WebSocket disconnected normally")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
    finally:
        monitoring_system.remove_connection(websocket)


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "name": "Belden Neuro-Link",
        "version": "1.0.0",
        "description": "AI-Driven Vertical Correlation Engine for Converged IT/OT Networks",
        "endpoints": {
            "health": "/health",
            "current_metrics": "/metrics/current",
            "websocket_stream": "/stream"
        }
    }


if __name__ == "__main__":
    import uvicorn
    
    logger.info(
        f"Starting Belden Neuro-Link on "
        f"{config.api.host}:{config.api.port}"
    )
    
    uvicorn.run(
        "app.main:app",
        host=config.api.host,
        port=config.api.port,
        reload=config.api.reload,
        log_level=config.api.log_level
    )
