# Condense integration

## Expected event route
Simulator Kafka producer → assigned input topic → Condense pipeline → output topic → AutoGuard FastAPI Kafka consumer → scoring/persistence/WebSocket → dashboard.

## Required JSON fields
`vehicle_id`, `timestamp` (ISO-8601 UTC), `engine_temperature` (°C), `battery_voltage` (V), `engine_rpm`, `speed` (km/h), `vibration` (simulator units), `oil_pressure` (demo assumes psi).

Optional: `coolant_temperature`, `fuel_rate`, `odometer_km`, `source`.

The pipeline should preserve these fields and output JSON in this shape. If Condense wraps the event in an envelope, update mapping in `backend/app/stream.py`.

## Backend configuration
Copy `backend/.env.example` to `backend/.env`:
- `KAFKA_ENABLED=true`
- `KAFKA_BOOTSTRAP_SERVERS=<organizer-provided broker>`
- `KAFKA_OUTPUT_TOPIC=<Condense output topic>`
- Set security protocol/SASL values exactly as supplied by organizers.

## Simulator configuration
Copy `simulator/.env.example` to `simulator/.env`:
- `KAFKA_BOOTSTRAP_SERVERS=<organizer-provided broker>`
- `KAFKA_INPUT_TOPIC=<Condense input topic>`
- Set matching security settings.

Start backend first, then:
```powershell
python vehicle_simulator.py --mode kafka --vehicles 5 --interval 1.5 --scenario mixed
```

Verify `/api/health` shows `kafka_consumer_running: true`, pipeline input/output counters increase, and dashboard receives events.

## Confirm in workspace
1. Broker host and port
2. Input and output topics
3. Security protocol, SASL mechanism and credentials
4. TLS certificate requirements
5. Output message envelope/schema
6. Sample pipeline's expected payload format

Do not commit or share secrets. HTTP simulator mode is a local fallback, not proof of Condense integration.
