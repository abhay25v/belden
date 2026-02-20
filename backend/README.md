# Belden Neuro-Link Backend

AI-Driven Vertical Correlation Engine for Converged IT/OT Networks

## Architecture

```
backend/
├── app/
│   ├── main.py                  # FastAPI server & WebSocket
│   ├── simulator.py             # KPI simulation engine
│   ├── anomaly_detection.py     # Statistical anomaly detection
│   ├── correlation_engine.py    # Cross-layer correlation
│   ├── models.py                # Pydantic data models
│   ├── config.py                # Configuration management
│   └── utils.py                 # Utilities & logging
└── requirements.txt
```

## Setup

### Prerequisites
- Python 3.11+
- pip

### Installation

```bash
cd backend
pip install -r requirements.txt
```

### Running the Server

```bash
cd backend/app
python main.py
```

Or with uvicorn directly:

```bash
cd backend/app
uvicorn main:app --host 0.0.0.0 --port 8000
```

## API Endpoints

### HTTP Endpoints

- **GET /** - API information
- **GET /health** - Health check with system status
- **GET /metrics/current** - Current metrics snapshot for all devices

### WebSocket Endpoint

- **WS /stream** - Real-time streaming of KPIs and analysis

## Features

### KPI Simulation
- Simulates L1-L7 network metrics
- Multiple device support (Switch-A, Switch-B, PLC-301, Gateway-10)
- Realistic fault injection
- Cross-layer correlation

### Anomaly Detection
- Rolling baseline calculation
- Z-score based detection
- Per-metric threshold evaluation
- Modular design for ML integration

### Cross-Layer Correlation
- Rule-based correlation engine
- Root cause inference
- Confidence scoring
- Structured remediation recommendations

## Configuration

Edit `config.py` to modify:
- Simulation parameters
- Anomaly detection thresholds
- Correlation rules
- Server settings

## Data Flow

```
KPI Simulator
    ↓
Anomaly Detector
    ↓
Correlation Engine
    ↓
WebSocket Stream
    ↓
Dashboard
```

## Development

### Running Tests
```bash
pytest
```

### Code Structure
- **Modular architecture** - Clear separation of concerns
- **Type hints** - Full type annotations
- **Async/await** - Non-blocking operations
- **Structured logging** - JSON formatted logs
- **Production-ready** - Error handling and resource management
