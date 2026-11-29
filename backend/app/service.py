from datetime import datetime, timezone
from .health_engine import analyze_telemetry
from .store import save_event

clients = set()
latest_by_vehicle = {}
alerts = []
event_count = 0

async def broadcast(message):
    dead = []
    for ws in list(clients):
        try:
            await ws.send_json(message)
        except Exception:
            dead.append(ws)
    for ws in dead:
        clients.discard(ws)

async def process_event(event, source=None):
    global event_count
    data = event.model_dump(mode="json")
    if source:
        data["source"] = source
    analysis = analyze_telemetry(event)
    record = {"telemetry": data, "analysis": analysis,
              "received_at": datetime.now(timezone.utc).isoformat()}
    await save_event(data, analysis)
    latest_by_vehicle[event.vehicle_id] = record
    event_count += 1
    if analysis["status"] != "HEALTHY":
        alerts.insert(0, {"vehicle_id": event.vehicle_id, "timestamp": data["timestamp"], **analysis})
        del alerts[100:]
    await broadcast({"type": "telemetry", "data": record})
    return record
