import aiosqlite, json
from .config import get_settings

DB = get_settings().database_path

async def init_db():
    async with aiosqlite.connect(DB) as db:
        await db.execute("CREATE TABLE IF NOT EXISTS telemetry (id INTEGER PRIMARY KEY AUTOINCREMENT, vehicle_id TEXT NOT NULL, timestamp TEXT NOT NULL, payload TEXT NOT NULL, analysis TEXT NOT NULL)")
        await db.execute("CREATE INDEX IF NOT EXISTS idx_vehicle_time ON telemetry(vehicle_id, timestamp DESC)")
        await db.commit()

async def save_event(payload, analysis):
    async with aiosqlite.connect(DB) as db:
        await db.execute("INSERT INTO telemetry(vehicle_id,timestamp,payload,analysis) VALUES(?,?,?,?)",
                         (payload["vehicle_id"], payload["timestamp"], json.dumps(payload), json.dumps(analysis)))
        await db.commit()

async def get_history(limit=50, vehicle_id=None):
    async with aiosqlite.connect(DB) as db:
        db.row_factory = aiosqlite.Row
        if vehicle_id:
            cur = await db.execute("SELECT * FROM telemetry WHERE vehicle_id=? ORDER BY id DESC LIMIT ?", (vehicle_id, limit))
        else:
            cur = await db.execute("SELECT * FROM telemetry ORDER BY id DESC LIMIT ?", (limit,))
        rows = await cur.fetchall()
        return [dict(r) for r in rows]
