from contextlib import asynccontextmanager
import json
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from .config import get_settings
from .schemas import TelemetryIn
from .store import init_db, get_history
from . import service
from .service import clients, latest_by_vehicle, alerts, process_event
from .stream import stream

cfg = get_settings()

@asynccontextmanager
async def lifespan(app):
    await init_db()
    await stream.start()
    yield
    await stream.stop()

app = FastAPI(title="AutoGuard AI API", version="1.0.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=cfg.origins, allow_credentials=True,
                   allow_methods=["*"], allow_headers=["*"])

@app.get("/")
async def root():
    return {"name": "AutoGuard AI", "status": "running", "docs": "/docs"}

@app.get("/api/health")
async def health():
    return {"status": "ok", "kafka_enabled": cfg.kafka_enabled,
            "kafka_consumer_running": stream.running, "kafka_error": stream.last_error}

@app.post("/api/telemetry")
async def ingest(event: TelemetryIn):
    return await process_event(event, source="http-simulator")

@app.get("/api/fleet/summary")
async def summary():
    items = list(latest_by_vehicle.values())
    counts = {s: sum(x["analysis"]["status"] == s for x in items) for s in ["HEALTHY","WARNING","CRITICAL"]}
    avg = round(sum(x["analysis"]["health_score"] for x in items)/len(items)) if items else 0
    return {"total_vehicles":len(items), "healthy":counts["HEALTHY"], "warning":counts["WARNING"],
            "critical":counts["CRITICAL"], "average_health":avg, "events_processed":service.event_count}

@app.get("/api/vehicles")
async def vehicles():
    return sorted(latest_by_vehicle.values(), key=lambda x:x["telemetry"]["vehicle_id"])

@app.get("/api/vehicles/{vehicle_id}")
async def vehicle(vehicle_id: str):
    if vehicle_id not in latest_by_vehicle: raise HTTPException(404, "Vehicle not found")
    rows = await get_history(50, vehicle_id)
    return {"latest":latest_by_vehicle[vehicle_id], "history":[{"telemetry":json.loads(x["payload"]), "analysis":json.loads(x["analysis"])} for x in rows]}

@app.get("/api/alerts")
async def get_alerts():
    return alerts[:50]

@app.get("/api/history")
async def history(limit: int = 50):
    rows = await get_history(max(1,min(limit,500)))
    return [{"telemetry":json.loads(x["payload"]), "analysis":json.loads(x["analysis"])} for x in rows]

@app.websocket("/ws/live")
async def live(ws: WebSocket):
    await ws.accept()
    clients.add(ws)
    try:
        await ws.send_json({"type":"connected","data":{"message":"AutoGuard live stream connected"}})
        while True: await ws.receive_text()
    except WebSocketDisconnect:
        clients.discard(ws)
