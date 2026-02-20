# Belden Neuro-Link

**AI-Driven Vertical Correlation Engine for Converged IT/OT Networks**

A production-style industrial network monitoring system that simulates, analyzes, and visualizes network KPIs across L1-L7 layers with real-time anomaly detection and cross-layer root cause analysis.

![Architecture](https://img.shields.io/badge/Architecture-Microservices-blue)
![Backend](https://img.shields.io/badge/Backend-FastAPI-green)
![Frontend](https://img.shields.io/badge/Frontend-Next.js-black)
![Real--Time](https://img.shields.io/badge/Real--Time-WebSocket-orange)

## 🎯 Project Overview

This is **NOT** a demo script. This is a production-quality prototype that resembles an industrial observability platform used in smart factories and converged IT/OT environments.

### Key Features

✅ **Multi-Layer KPI Simulation** - Realistic L1-L7 network metrics  
✅ **Real-Time Streaming** - WebSocket-based data pipeline  
✅ **Anomaly Detection** - Statistical Z-score analysis  
✅ **Cross-Layer Correlation** - Intelligent fault propagation analysis  
✅ **Root Cause Inference** - Structured analysis with confidence scoring  
✅ **Digital Twin Dashboard** - Real-time visualization with industrial aesthetics  

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────┐
│              Frontend (Next.js)                      │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐          │
│  │  Charts  │  │ Topology │  │  Alerts  │          │
│  └──────────┘  └──────────┘  └──────────┘          │
└─────────────────────┬───────────────────────────────┘
                      │ WebSocket
                      ↓
┌─────────────────────────────────────────────────────┐
│           Backend (FastAPI + Python)                 │
│  ┌──────────────────────────────────────────────┐  │
│  │         KPI Simulation Engine                 │  │
│  │  • L1-L7 metrics • Fault injection           │  │
│  └────────────┬─────────────────────────────────┘  │
│               ↓                                      │
│  ┌──────────────────────────────────────────────┐  │
│  │       Anomaly Detection Layer                 │  │
│  │  • Z-score • Rolling baseline                │  │
│  └────────────┬─────────────────────────────────┘  │
│               ↓                                      │
│  ┌──────────────────────────────────────────────┐  │
│  │    Cross-Layer Correlation Engine             │  │
│  │  • Rule-based • Confidence scoring           │  │
│  └────────────┬─────────────────────────────────┘  │
│               ↓                                      │
│  ┌──────────────────────────────────────────────┐  │
│  │         WebSocket Stream                      │  │
│  └──────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────┘
```

---

## 📁 Project Structure

```
belden/
├── backend/
│   ├── app/
│   │   ├── main.py                  # FastAPI server
│   │   ├── simulator.py             # KPI simulation
│   │   ├── anomaly_detection.py     # Anomaly detection
│   │   ├── correlation_engine.py    # Cross-layer correlation
│   │   ├── models.py                # Pydantic schemas
│   │   ├── config.py                # Configuration
│   │   └── utils.py                 # Utilities
│   ├── requirements.txt
│   └── README.md
│
└── frontend/
    ├── components/              # React components
    ├── hooks/                   # Custom hooks
    ├── pages/                   # Next.js pages
    ├── types/                   # TypeScript types
    ├── styles/                  # CSS styles
    ├── package.json
    └── README.md
```

---

## 🚀 Quick Start

### Prerequisites

- **Python 3.11+**
- **Node.js 18+**
- **npm or yarn**

### 1. Backend Setup

```bash
cd backend
pip install -r requirements.txt
cd app
python main.py
```

Backend runs on: `http://localhost:8000`

### 2. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Frontend runs on: `http://localhost:3000`

### 3. Access Dashboard

Open browser: **http://localhost:3000**

---

## 📊 Simulation Behavior

### Timeline

| Time (s) | Phase | Behavior |
|----------|-------|----------|
| 0-20 | **Baseline** | Healthy operation, normal metrics |
| 20-40 | **Fault Injection** | Physical layer degradation on Switch-B |
| 40+ | **Recovery/Sustained** | Continued degradation or recovery |

### Fault Injection (Switch-B)

During the fault injection phase (t=20-40s):

- **L1**: SNR drops ~15dB, CRC errors spike
- **L2**: Packet drops increase (correlated with CRC)
- **L4**: TCP retransmissions spike
- **L7**: Modbus latency increases significantly

The correlation engine detects this pattern and infers:

```json
{
  "severity": "CRITICAL",
  "affected_device": "Switch-B",
  "affected_port": "Port-4",
  "primary_layer": "L1",
  "cross_layer_impact": ["L2", "L4", "L7"],
  "confidence_score": 0.93,
  "recommended_action": "Inspect cable shielding and verify impedance."
}
```

---

## 🔧 Configuration

### Backend Configuration

Edit `backend/app/config.py`:

```python
class SimulationConfig:
    tick_interval_seconds: float = 1.0
    fault_injection_start_seconds: int = 20
    baseline_snr_db: tuple = (38.0, 42.0)
    # ... more settings
```

### Frontend Configuration

Edit `frontend/hooks/useWebSocket.ts`:

```typescript
const WS_URL = 'ws://localhost:8000/stream';
```

---

## 🧪 API Endpoints

### HTTP Endpoints

- **GET /** - API information
- **GET /health** - System health status
- **GET /metrics/current** - Current metrics snapshot

### WebSocket Endpoint

- **WS /stream** - Real-time KPI and analysis stream

Example stream message:

```json
{
  "timestamp": "2026-02-17T10:30:45.123Z",
  "device_id": "Switch-B",
  "kpis": { ... },
  "analysis": {
    "has_anomaly": true,
    "root_cause": { ... }
  },
  "simulation_time_seconds": 25.0
}
```

---

## 🎨 Dashboard Features

### 1. Real-Time KPI Charts
- SNR, CRC Errors, Modbus Latency, TCP Retransmissions
- Threshold indicators
- 30-second rolling window

### 2. Network Topology Map
- Visual device representation
- Color-coded health status
- Animated alerts

### 3. Health Gauges
- Radial gauge per device
- 0-100% health score
- Real-time updates

### 4. Alert Feed
- Chronological alert list
- Severity badges (NORMAL, WARNING, CRITICAL, EMERGENCY)
- Anomaly count

### 5. Root Cause Panel
- Detailed analysis explanation
- Confidence score visualization
- Recommended actions
- Cross-layer impact analysis

---

## 🏭 Industrial Use Cases

This system is designed for:

- **Smart Factory Monitoring** - Real-time OT network health
- **Predictive Maintenance** - Early fault detection
- **Network Operations Centers** - IT/OT convergence visibility
- **Root Cause Analysis** - Rapid troubleshooting
- **Compliance & Reporting** - Historical analysis

---

## 🧠 Technical Highlights

### Backend
- **Async/Await** - Non-blocking operations
- **Type Hints** - Full Python type annotations
- **Modular Architecture** - Clear separation of concerns
- **Structured Logging** - JSON formatted logs
- **Production-Ready** - Error handling, resource management

### Frontend
- **TypeScript** - Type safety throughout
- **WebSocket** - Real-time bidirectional communication
- **Responsive Design** - Adaptive layouts
- **Smooth Animations** - Framer Motion integration
- **Industrial Theme** - Dark, professional aesthetic

---

## 📈 Metrics Monitored

### L1 - Physical Layer
- Signal-to-Noise Ratio (SNR)
- CRC Errors
- Link Flaps
- Cable Impedance Variance

### L2 - Data Link Layer
- Packet Drops
- Broadcast Storm Index
- MAC Table Instability

### L3 - Network Layer
- Firewall Packet Drop Rate
- Routing Errors
- Subnet Transition Time

### L4 - Transport Layer
- TCP Retransmissions
- Connection Timeouts
- UDP Jitter

### L7 - Application Layer
- Modbus Response Time
- PROFINET Cycle Time Violations
- SCADA Keepalive Failures

---

## 🔮 Future Enhancements

- [ ] ML-based anomaly detection (Isolation Forest)
- [ ] Historical data storage (SQLite/PostgreSQL)
- [ ] Predictive maintenance alerts
- [ ] Multi-facility support
- [ ] Alert notification system (email/SMS)
- [ ] Custom correlation rule builder
- [ ] Export reports (PDF/CSV)
- [ ] Authentication & authorization

---

## 📝 License

This project is a prototype for demonstration and evaluation purposes.

---

## 👨‍💻 Development

### Backend Testing
```bash
cd backend
pytest
```

### Frontend Testing
```bash
cd frontend
npm run lint
npm run type-check
```

---

## 🙏 Acknowledgments

Built for industrial network monitoring using modern web technologies and industrial automation protocols (Modbus, PROFINET, SCADA).

---

**Belden Neuro-Link** - Production-Grade Industrial Observability
