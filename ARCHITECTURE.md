# Belden Neuro-Link - System Architecture

## Overview

Belden Neuro-Link is a production-grade industrial network monitoring platform implementing vertical correlation analysis across OSI layers L1-L7 for converged IT/OT networks.

---

## Architecture Layers

```
┌─────────────────────────────────────────────────────────────┐
│                    PRESENTATION LAYER                        │
│                    (Next.js Frontend)                        │
│                                                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │   KPI Charts │  │   Topology   │  │    Alerts    │     │
│  │   (Recharts) │  │   (Custom)   │  │   (Motion)   │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
│                                                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │ Health Gauge │  │ Root Cause   │  │   WebSocket  │     │
│  │  (Animated)  │  │    Panel     │  │     Hook     │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
└───────────────────────────┬──────────────────────────────────┘
                            │
                            │ WebSocket (JSON Stream)
                            │
┌───────────────────────────▼──────────────────────────────────┐
│                    COMMUNICATION LAYER                        │
│                    (FastAPI WebSocket)                        │
│                                                              │
│  • Real-time bidirectional streaming                         │
│  • Automatic reconnection handling                           │
│  • Message serialization (Pydantic → JSON)                   │
│  • CORS middleware                                           │
└───────────────────────────┬──────────────────────────────────┘
                            │
┌───────────────────────────▼──────────────────────────────────┐
│                    ORCHESTRATION LAYER                        │
│                   (MonitoringSystem Class)                    │
│                                                              │
│  • Multi-device coordination                                 │
│  • Async event loop management                               │
│  • WebSocket connection pool                                 │
│  • Message broadcasting                                      │
└──┬────────────────────┬────────────────────┬─────────────────┘
   │                    │                    │
   ▼                    ▼                    ▼
┌─────────────┐  ┌──────────────┐  ┌──────────────────┐
│   KPI SIM   │  │   ANOMALY    │  │   CORRELATION    │
│             │  │   DETECTION  │  │     ENGINE       │
└─────────────┘  └──────────────┘  └──────────────────┘
```

---

## Component Details

### 1. KPI Simulation Engine

**File**: `simulator.py`

**Purpose**: Generate realistic industrial network KPIs

**Classes**:
- `IndustrialKPISimulator`: Per-device simulation
- `MultiDeviceSimulator`: Multi-device orchestration

**Features**:
- L1-L7 metric generation
- Cross-layer correlation simulation
- Fault injection at configurable time
- Realistic noise and variance

**Simulation Flow**:
```
1. Generate L1 metrics (SNR, CRC, impedance)
2. Correlate L2 metrics with L1 (packet drops from CRC)
3. Generate independent L3 metrics
4. Correlate L4 with L2 (retrans from drops)
5. Correlate L7 with L1+L4 (app latency from physical+transport)
```

---

### 2. Anomaly Detection Layer

**File**: `anomaly_detection.py`

**Purpose**: Detect statistical anomalies in metrics

**Classes**:
- `MetricBaseline`: Rolling baseline tracker
- `AnomalyDetector`: Z-score based detection
- `IsolationForestDetector`: Placeholder for ML

**Algorithm**:
```python
z_score = (current_value - baseline_mean) / baseline_stddev
is_anomalous = abs(z_score) >= threshold (default: 3.0)
```

**Features**:
- Rolling window baseline (default: 10 samples)
- Per-metric thresholding
- Layer-aware detection
- Minimum samples requirement

---

### 3. Cross-Layer Correlation Engine

**File**: `correlation_engine.py`

**Purpose**: Infer root causes from multi-layer anomalies

**Classes**:
- `CorrelationRule`: Rule definition
- `CrossLayerCorrelationEngine`: Rule matching and inference

**Rule Structure**:
```python
{
  "trigger_metric": "snr_db",
  "trigger_layer": "L1",
  "correlated_metrics": [
    ("crc_errors", "L1"),
    ("packet_drops", "L2"),
    ("tcp_retransmissions", "L4"),
    ("modbus_response_time_ms", "L7")
  ],
  "root_cause_description": "Physical interference...",
  "recommended_action": "Inspect cable shielding...",
  "confidence_base": 0.92
}
```

**Confidence Scoring**:
```
confidence = base_confidence
           + (match_ratio - 0.5) * correlation_bonus
           + z_score_bonus
```

---

### 4. Data Models

**File**: `models.py`

**Purpose**: Type-safe data structures (Pydantic)

**Key Models**:
- `KPIMetrics`: Complete device snapshot
- `AnomalySignal`: Anomaly detection result
- `RootCauseAnalysis`: Structured root cause
- `AnalysisResult`: Complete analysis output
- `StreamMessage`: WebSocket message format

**Benefits**:
- Automatic validation
- JSON serialization
- API documentation generation
- Type safety across stack

---

### 5. FastAPI Server

**File**: `main.py`

**Purpose**: HTTP/WebSocket server

**Endpoints**:
```
GET  /              → API info
GET  /health        → System health
GET  /metrics/current → Current metrics
WS   /stream        → Real-time stream
```

**Lifecycle**:
```python
Startup:
  1. Initialize MonitoringSystem
  2. Start monitoring_loop() as background task
  3. Begin generating/analyzing KPIs

Runtime:
  1. Generate KPIs every 1 second
  2. Detect anomalies
  3. Perform correlation analysis
  4. Broadcast to all WebSocket clients

Shutdown:
  1. Cancel monitoring_loop
  2. Close WebSocket connections
  3. Cleanup resources
```

---

## Frontend Architecture

### Component Hierarchy

```
App (_app.tsx)
  │
  └─ Dashboard (index.tsx)
      │
      ├─ useWebSocket() hook
      │   └─ Manages WS connection & state
      │
      ├─ HealthGauge × 4
      │   └─ Radial gauge per device
      │
      ├─ NetworkTopology
      │   └─ Visual device map
      │
      ├─ KPIChart × 4
      │   └─ Time-series line charts
      │
      ├─ AlertPanel
      │   └─ Alert feed with animations
      │
      └─ RootCausePanel
          └─ Detailed analysis display
```

### State Management

**WebSocket State**:
```typescript
{
  messages: Map<deviceId, StreamMessage>,
  latestMessage: StreamMessage | null,
  connectionStatus: 'connecting' | 'connected' | 'disconnected',
  error: string | null
}
```

**Chart State** (per metric):
```typescript
Map<deviceId, DataPoint[]>  // Rolling 30-point buffer
```

---

## Data Flow

### Real-Time Pipeline

```
┌─────────────────────────────────────────────────────┐
│  1. KPI Generation (1/sec per device)               │
│     ├─ Switch-A: generate_kpis()                    │
│     ├─ Switch-B: generate_kpis()  ← Fault injection │
│     ├─ PLC-301: generate_kpis()                     │
│     └─ Gateway-10: generate_kpis()                  │
└────────────────┬────────────────────────────────────┘
                 │
┌────────────────▼────────────────────────────────────┐
│  2. Anomaly Detection                               │
│     ├─ Calculate rolling baseline                   │
│     ├─ Compute z-scores                             │
│     └─ Flag anomalous metrics                       │
└────────────────┬────────────────────────────────────┘
                 │
┌────────────────▼────────────────────────────────────┐
│  3. Cross-Layer Correlation                         │
│     ├─ Match anomaly patterns to rules              │
│     ├─ Calculate confidence score                   │
│     └─ Generate root cause analysis                 │
└────────────────┬────────────────────────────────────┘
                 │
┌────────────────▼────────────────────────────────────┐
│  4. Message Construction                            │
│     └─ StreamMessage { kpis, analysis }             │
└────────────────┬────────────────────────────────────┘
                 │
┌────────────────▼────────────────────────────────────┐
│  5. WebSocket Broadcast                             │
│     └─ Send JSON to all connected clients           │
└────────────────┬────────────────────────────────────┘
                 │
┌────────────────▼────────────────────────────────────┐
│  6. Frontend Rendering                              │
│     ├─ Update time-series buffers                   │
│     ├─ Re-render charts                             │
│     ├─ Update topology colors                       │
│     ├─ Add alerts to feed                           │
│     └─ Display root cause panel                     │
└─────────────────────────────────────────────────────┘
```

---

## Fault Injection Scenario

### Timeline Analysis

**t = 0-20s: Baseline Phase**
```
Device: Switch-B
├─ L1: SNR = 38-42 dB (NORMAL)
├─ L1: CRC = 0-2 errors (NORMAL)
├─ L2: Packet Drops = 0-3 (NORMAL)
├─ L4: TCP Retrans = 0-2 (NORMAL)
└─ L7: Modbus = 10-20 ms (NORMAL)

Analysis: No anomalies detected
```

**t = 20-40s: Fault Injection**
```
Device: Switch-B
├─ L1: SNR = 24-28 dB (CRITICAL) ← Root cause
├─ L1: CRC = 15-35 errors (CRITICAL)
├─ L2: Packet Drops = 15-30 (CRITICAL) ← Correlated
├─ L4: TCP Retrans = 8-18 (WARNING) ← Correlated
└─ L7: Modbus = 100-200 ms (CRITICAL) ← Correlated

Analysis:
  Severity: CRITICAL
  Primary Layer: L1
  Affected Layers: [L1, L2, L4, L7]
  Confidence: 0.93
  Root Cause: "Physical interference affecting cable"
  Action: "Inspect cable shielding and verify impedance"
```

**t = 40s+: Sustained State**
```
Fault continues or recovery begins (configurable)
```

---

## Configuration Architecture

### Backend Configuration

**File**: `config.py`

**Structure**:
```python
Config
├─ SimulationConfig
│  ├─ Timing parameters
│  ├─ Baseline ranges
│  └─ Fault injection parameters
│
├─ AnomalyDetectionConfig
│  ├─ Z-score threshold
│  ├─ Rolling window size
│  └─ Layer weights
│
├─ CorrelationEngineConfig
│  ├─ Correlation window
│  ├─ Confidence thresholds
│  └─ Layer dependencies
│
└─ APIConfig
   ├─ Host/port
   ├─ CORS origins
   └─ WebSocket settings
```

### Frontend Configuration

**Files**:
- `tailwind.config.js`: Theme colors, animations
- `hooks/useWebSocket.ts`: WS_URL, reconnect delay
- `pages/index.tsx`: Chart parameters, device selection

---

## Performance Characteristics

### Backend Performance

- **Tick Rate**: 1 sample/second/device (configurable)
- **Devices**: 4 concurrent (scales linearly)
- **WebSocket Latency**: <10ms (local)
- **Memory**: ~50MB (Python process)
- **CPU**: <5% on modern hardware

### Frontend Performance

- **Render Rate**: 60 FPS (smooth animations)
- **Chart Updates**: Real-time (<100ms latency)
- **Memory**: ~100MB (browser tab)
- **WebSocket**: Auto-reconnect on disconnect

---

## Security Considerations

### Production Hardening (Future)

- [ ] Authentication (JWT tokens)
- [ ] Authorization (role-based access)
- [ ] HTTPS/WSS encryption
- [ ] Rate limiting
- [ ] Input validation (already done via Pydantic)
- [ ] SQL injection prevention (N/A - no SQL)
- [ ] XSS prevention (React auto-escaping)

---

## Extensibility Points

### Adding New Metrics

1. Add to Pydantic model in `models.py`
2. Update simulation in `simulator.py`
3. Add baseline config in `config.py`
4. Update anomaly detection logic
5. Create chart component

### Adding New Correlation Rules

1. Define rule in `correlation_engine.py`
2. Add to `_build_correlation_rules()`
3. Test with simulated data

### Adding ML-Based Detection

1. Implement `IsolationForestDetector` in `anomaly_detection.py`
2. Train model on historical data
3. Replace Z-score detection with ML prediction
4. Update confidence scoring

---

## Testing Strategy

### Backend Testing
```python
# Unit tests
pytest backend/tests/

# Integration tests
pytest backend/tests/integration/

# Load testing
locust -f backend/tests/load/
```

### Frontend Testing
```bash
# Type checking
npm run type-check

# Linting
npm run lint

# E2E tests (future)
npm run test:e2e
```

---

## Deployment Architecture

### Production Deployment (Recommended)

```
┌─────────────────────────────────────────────┐
│           Load Balancer (Nginx)             │
└──────┬──────────────────────┬───────────────┘
       │                      │
       ▼                      ▼
┌─────────────┐      ┌─────────────────┐
│   Frontend  │      │     Backend     │
│  (Next.js)  │      │    (FastAPI)    │
│   Docker    │      │     Docker      │
└─────────────┘      └────────┬────────┘
                              │
                              ▼
                     ┌─────────────────┐
                     │   PostgreSQL    │
                     │  (Time-series)  │
                     └─────────────────┘
```

---

## Monitoring & Observability

### System Metrics to Monitor

- WebSocket connection count
- Message throughput (msg/sec)
- Anomaly detection rate
- Correlation engine performance
- Memory usage
- CPU usage

### Logging

**Backend**: Structured JSON logs
```json
{
  "timestamp": "2026-02-17T10:30:45.123Z",
  "level": "WARNING",
  "logger": "correlation_engine",
  "message": "Root cause identified...",
  "device_id": "Switch-B"
}
```

---

## Documentation

- **README.md**: Project overview
- **QUICKSTART.md**: Getting started guide
- **ARCHITECTURE.md**: This file
- **backend/README.md**: Backend documentation
- **frontend/README.md**: Frontend documentation

---

**Belden Neuro-Link** - Production-Grade Industrial Observability Platform
