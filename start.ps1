# Belden Neuro-Link Startup Script
# Launches both backend and frontend servers

Write-Host "================================================" -ForegroundColor Cyan
Write-Host "   Belden Neuro-Link - System Startup" -ForegroundColor Cyan
Write-Host "================================================" -ForegroundColor Cyan
Write-Host ""

# Check Python
Write-Host "[1/4] Checking Python..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "  ✓ $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "  ✗ Python not found. Please install Python 3.11+" -ForegroundColor Red
    exit 1
}

# Check Node.js
Write-Host "[2/4] Checking Node.js..." -ForegroundColor Yellow
try {
    $nodeVersion = node --version 2>&1
    Write-Host "  ✓ Node.js $nodeVersion" -ForegroundColor Green
} catch {
    Write-Host "  ✗ Node.js not found. Please install Node.js 18+" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "================================================" -ForegroundColor Cyan
Write-Host "   Starting Backend Server..." -ForegroundColor Cyan
Write-Host "================================================" -ForegroundColor Cyan

# Start Backend
$backendPath = Join-Path $PSScriptRoot "backend"
$backendAppPath = Join-Path $backendPath "app"

Write-Host "[3/4] Installing backend dependencies..." -ForegroundColor Yellow
Set-Location $backendPath
pip install -r requirements.txt -q

Write-Host "[3/4] Launching FastAPI server..." -ForegroundColor Yellow
Set-Location $backendAppPath
$backendJob = Start-Job -ScriptBlock {
    param($path)
    Set-Location $path
    python main.py
} -ArgumentList $backendAppPath

Start-Sleep -Seconds 3
Write-Host "  ✓ Backend running on http://localhost:8000" -ForegroundColor Green

Write-Host ""
Write-Host "================================================" -ForegroundColor Cyan
Write-Host "   Starting Frontend Server..." -ForegroundColor Cyan
Write-Host "================================================" -ForegroundColor Cyan

# Start Frontend
$frontendPath = Join-Path $PSScriptRoot "frontend"

Write-Host "[4/4] Installing frontend dependencies..." -ForegroundColor Yellow
Set-Location $frontendPath

if (-not (Test-Path "node_modules")) {
    npm install
} else {
    Write-Host "  ✓ Dependencies already installed" -ForegroundColor Green
}

Write-Host "[4/4] Launching Next.js server..." -ForegroundColor Yellow
$frontendJob = Start-Job -ScriptBlock {
    param($path)
    Set-Location $path
    npm run dev
} -ArgumentList $frontendPath

Start-Sleep -Seconds 3
Write-Host "  ✓ Frontend running on http://localhost:3000" -ForegroundColor Green

Write-Host ""
Write-Host "================================================" -ForegroundColor Green
Write-Host "   🚀 System Ready!" -ForegroundColor Green
Write-Host "================================================" -ForegroundColor Green
Write-Host ""
Write-Host "Backend:  http://localhost:8000" -ForegroundColor White
Write-Host "Frontend: http://localhost:3000" -ForegroundColor White
Write-Host "API Docs: http://localhost:8000/docs" -ForegroundColor White
Write-Host ""
Write-Host "Press Ctrl+C to stop all services" -ForegroundColor Yellow
Write-Host ""

# Keep script running
try {
    while ($true) {
        Start-Sleep -Seconds 1
    }
} finally {
    Write-Host ""
    Write-Host "Stopping services..." -ForegroundColor Yellow
    Stop-Job $backendJob
    Stop-Job $frontendJob
    Remove-Job $backendJob
    Remove-Job $frontendJob
    Write-Host "Services stopped." -ForegroundColor Green
}
