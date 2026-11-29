# AutoGuard AI
**Real-Time Vehicle Health Intelligence & Predictive Maintenance Platform**

Hackathon MVP: simulated vehicle telemetry → Condense/Kafka streaming → FastAPI health analysis → Next.js fleet dashboard.

## Included
- Python telemetry simulator with normal, warning, critical and mixed scenarios
- FastAPI backend, REST API and WebSocket updates
- Explainable health score and anomaly rules
- SQLite persistence (zero-config local demo)
- Optional Kafka producer/consumer for Condense integration
- Next.js + TypeScript dashboard with live fleet metrics, charts, alerts and diagnostics
- Condense setup guide and demo script

## Quick start (Windows PowerShell)

### Backend terminal
```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload --port 8000
```

### Frontend terminal
```powershell
cd frontend
npm install
Copy-Item .env.local.example .env.local
npm run dev
```
Open http://localhost:3000

### Simulator terminal
```powershell
cd simulator
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python vehicle_simulator.py --mode http --vehicles 5 --interval 1.5 --scenario mixed
```

API docs: http://127.0.0.1:8000/docs

## Actual Condense topology
Simulator Kafka producer → Condense input topic → Condense pipeline (validate/transform/route) → output topic → FastAPI Kafka consumer → health engine/database/WebSocket → dashboard.

Set actual broker credentials and topics in `backend/.env` and `simulator/.env` using organizer-provided values. See `docs/CONDENSE_INTEGRATION.md`. Local HTTP mode is only a development fallback and must not be presented as the Condense integration.

## Scoring disclaimer
Health scoring is an explainable, rules-based demo indicator with illustrative thresholds. Synthetic data is simulated. It is not a validated failure-probability or remaining-useful-life model. Real use requires OEM-approved thresholds, calibrated sensors, labeled maintenance history and safety validation.

## API
- GET `/api/health`
- GET `/api/fleet/summary`
- GET `/api/vehicles`
- GET `/api/vehicles/{vehicle_id}`
- GET `/api/alerts`
- GET `/api/history`
- POST `/api/telemetry` (local simulator)
- WS `/ws/live`

Never commit `.env` secrets or connect the demo to real vehicle control systems.
