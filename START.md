# 🚀 START HERE

## Belden Neuro-Link - Industrial Network Monitoring System

### Quick Start (3 Commands)

#### 1. Install Backend Dependencies
```powershell
cd backend
pip install -r requirements.txt
```

#### 2. Install Frontend Dependencies
```powershell
cd frontend
npm install
```

#### 3. Run Startup Script
```powershell
# From project root
.\start.ps1
```

**OR** run manually:

**Terminal 1 - Backend:**
```powershell
cd backend\app
python main.py
```

**Terminal 2 - Frontend:**
```powershell
cd frontend
npm run dev
```

### Access Dashboard
Open browser: **http://localhost:3000**

### System Endpoints
- Dashboard: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

---

### What You'll See

**Phase 1 (t=0-20s)**: All systems healthy ✅  
**Phase 2 (t=20-40s)**: Fault injection on Switch-B ⚠️  
**Phase 3 (t=40s+)**: Root cause analysis displayed 📊

---

### Need Help?
- Read [QUICKSTART.md](QUICKSTART.md) for detailed guide
- Read [README.md](README.md) for complete documentation

### Requirements
- Python 3.11+
- Node.js 18+
- Modern web browser

---

**Built with:** FastAPI • Next.js • TypeScript • TailwindCSS • WebSocket
