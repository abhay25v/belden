# Belden Neuro-Link - Quick Start Guide

## 🚀 Getting Started in 3 Steps

### Step 1: Install Dependencies

#### Backend (Python)
```powershell
cd backend
pip install -r requirements.txt
```

#### Frontend (Node.js)
```powershell
cd frontend
npm install
```

### Step 2: Start Backend

```powershell
cd backend/app
python main.py
```

Expected output:
```
INFO: Started server process
INFO: Uvicorn running on http://0.0.0.0:8000
```

### Step 3: Start Frontend

Open a new terminal:

```powershell
cd frontend
npm run dev
```

Expected output:
```
- ready started server on 0.0.0.0:3000
- Local:   http://localhost:3000
```

### Step 4: Open Dashboard

Open your browser: **http://localhost:3000**

---

## 🎯 What to Expect

### Timeline

1. **t=0-20s**: System operates normally (green indicators)
2. **t=20-40s**: Fault injection on Switch-B (alerts appear, metrics spike)
3. **t=40s+**: Sustained degradation (root cause analysis displayed)

### Key Observations

Watch for these events around **t=20 seconds**:

- ⚠️ **SNR drops** on Switch-B (blue chart)
- ⚠️ **CRC errors spike** (red chart)
- ⚠️ **Modbus latency increases** (orange chart)
- ⚠️ **TCP retransmissions rise** (purple chart)
- 🔴 **Health gauge turns red**
- 📊 **Root cause analysis appears** with confidence score

---

## 📝 Verification Checklist

### Backend Health Check

```powershell
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "active_devices": 4
}
```

### Current Metrics

```powershell
curl http://localhost:8000/metrics/current
```

### WebSocket Connection

Open browser console on dashboard and check for:
```
[WebSocket] Connected
```

---

## 🛠️ Troubleshooting

### Backend Issues

**Problem**: Import errors
```powershell
# Solution: Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

**Problem**: Port 8000 already in use
```powershell
# Solution: Kill process on port 8000
Get-Process -Id (Get-NetTCPConnection -LocalPort 8000).OwningProcess | Stop-Process
```

### Frontend Issues

**Problem**: Module not found
```powershell
# Solution: Clear and reinstall
rm -r node_modules
npm install
```

**Problem**: Port 3000 already in use
```powershell
# Solution: Use different port
npm run dev -- -p 3001
```

---

## 🎨 Dashboard Navigation

### Top Bar
- **Connection Status**: WebSocket connection indicator
- **Simulation Time**: Elapsed time counter

### Left Column
- **Health Gauges**: Per-device health score (0-100%)

### Center Column
- **Network Topology**: Visual device map
- **KPI Charts**: Real-time metrics (4 charts)

### Right Column
- **Alert Feed**: Chronological alert list
- **Root Cause Analysis**: Detailed fault analysis

---

## 🔍 What to Monitor

### Healthy System (t=0-20s)
- ✅ All health gauges green (≥80%)
- ✅ SNR around 38-42 dB
- ✅ CRC errors 0-2
- ✅ Modbus latency 10-20 ms
- ✅ No alerts

### Fault Injection (t=20-40s)
- ⚠️ Switch-B health drops (yellow/red)
- ⚠️ SNR drops to ~25 dB
- ⚠️ CRC errors spike to 15-35
- ⚠️ Modbus latency spikes to 100-200 ms
- ⚠️ Alerts appear with CRITICAL severity

### Root Cause Analysis
- 📊 Confidence score: ~93%
- 📊 Primary layer: L1
- 📊 Affected layers: L1, L2, L4, L7
- 📊 Recommendation: "Inspect cable shielding and verify impedance"

---

## 🧪 Testing the System

### Test Scenario 1: Watch Full Cycle
Let the system run for 60+ seconds to see:
1. Baseline operation
2. Fault injection
3. Root cause detection

### Test Scenario 2: WebSocket Resilience
1. Stop backend (Ctrl+C)
2. Watch frontend show "reconnecting"
3. Restart backend
4. Frontend automatically reconnects

### Test Scenario 3: Multi-Device Monitoring
- Observe all 4 devices: Gateway-10, Switch-A, Switch-B, PLC-301
- Notice only Switch-B has fault injection
- Other devices remain healthy

---

## 📊 API Exploration

### Interactive API Docs
Visit: **http://localhost:8000/docs**

Try endpoints:
- GET /health
- GET /metrics/current
- WS /stream (use WebSocket testing tool)

---

## 🎓 Understanding the Output

### KPI Metrics Structure
```json
{
  "device_id": "Switch-B",
  "kpis": {
    "l1_physical": { "snr_db": 25.3, "crc_errors": 28 },
    "l2_data_link": { "packet_drops": 24 },
    "l4_transport": { "tcp_retransmissions": 16 },
    "l7_application": { "modbus_response_time_ms": 185.2 }
  },
  "analysis": {
    "has_anomaly": true,
    "overall_health_score": 0.42,
    "root_cause": {
      "severity": "CRITICAL",
      "confidence_score": 0.93,
      "explanation": "Physical interference affecting cable..."
    }
  }
}
```

---

## 🎯 Next Steps

1. ✅ Run the system and observe fault injection
2. ✅ Explore the dashboard components
3. ✅ Check API documentation
4. ✅ Modify configuration in `backend/app/config.py`
5. ✅ Customize dashboard theme in `frontend/tailwind.config.js`

---

## 📚 Additional Resources

- **Backend README**: `backend/README.md`
- **Frontend README**: `frontend/README.md`
- **API Documentation**: http://localhost:8000/docs

---

## 💡 Pro Tips

- Use Chrome DevTools for WebSocket inspection
- Monitor backend logs for detailed analysis output
- Adjust fault injection timing in `config.py`
- Customize correlation rules in `correlation_engine.py`

---

**Ready to monitor your industrial network!** 🏭
