# Belden Neuro-Link Frontend

Real-time industrial network monitoring dashboard built with Next.js.

## Architecture

```
frontend/
├── components/
│   ├── KPIChart.tsx           # Time-series KPI visualization
│   ├── HealthGauge.tsx        # Radial health gauge
│   ├── NetworkTopology.tsx    # Network map visualization
│   ├── AlertPanel.tsx         # Alert feed
│   └── RootCausePanel.tsx     # Root cause analysis display
├── hooks/
│   └── useWebSocket.ts        # WebSocket connection hook
├── pages/
│   ├── index.tsx              # Main dashboard page
│   ├── _app.tsx               # App wrapper
│   └── _document.tsx          # Document structure
├── types/
│   └── index.ts               # TypeScript type definitions
├── styles/
│   └── globals.css            # Global styles
└── package.json
```

## Tech Stack

- **Next.js 14** - React framework
- **TypeScript** - Type safety
- **TailwindCSS** - Styling
- **Recharts** - Chart library
- **Framer Motion** - Animations
- **WebSocket** - Real-time data streaming

## Setup

### Prerequisites
- Node.js 18+
- npm or yarn

### Installation

```bash
cd frontend
npm install
```

### Running the Development Server

```bash
npm run dev
```

Open [http://localhost:3000](http://localhost:3000) in your browser.

### Building for Production

```bash
npm run build
npm start
```

## Features

### Real-Time Dashboard
- Live WebSocket streaming from backend
- Automatic reconnection on disconnect
- Multi-device monitoring

### Visualizations
- **KPI Charts** - Real-time time-series graphs with threshold indicators
- **Health Gauges** - Radial gauges showing device health
- **Network Topology** - Interactive network map with status indicators
- **Alert Feed** - Chronological alert list with severity badges
- **Root Cause Analysis** - Detailed analysis with confidence scores

### UI/UX
- Dark industrial theme
- Smooth animations
- Responsive layout
- Control-room aesthetic

## Configuration

### Backend Connection

Edit WebSocket URL in [hooks/useWebSocket.ts](hooks/useWebSocket.ts):

```typescript
const WS_URL = 'ws://localhost:8000/stream';
```

### Theme Customization

Edit Tailwind config in [tailwind.config.js](tailwind.config.js).

## Data Flow

```
WebSocket Connection
    ↓
useWebSocket Hook
    ↓
State Management (React)
    ↓
Component Rendering
```

## Components

### KPIChart
Renders time-series line charts for metrics with optional threshold lines.

### HealthGauge
Displays device health as animated radial gauge (0-100%).

### NetworkTopology
Shows network topology map with device status color-coding:
- Green: Healthy (≥80%)
- Yellow: Degraded (50-79%)
- Red: Critical (<50%)

### AlertPanel
Displays active alerts in chronological order with severity badges.

### RootCausePanel
Shows detailed root cause analysis including:
- Severity level
- Affected device/port
- Confidence score
- Cross-layer impact
- Recommended actions
- Correlation metadata

## Development

### Type Checking
```bash
npm run type-check
```

### Linting
```bash
npm run lint
```
