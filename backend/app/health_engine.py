from .schemas import TelemetryIn

def analyze_telemetry(t: TelemetryIn) -> dict:
    """Transparent demo rules; thresholds are illustrative, not OEM specifications."""
    penalties, anomalies, actions = {}, [], []
    if t.engine_temperature >= 110:
        penalties["engine_temperature"] = 35
        anomalies.append("Critical engine temperature")
        actions.append("Safely stop when possible; arrange cooling-system inspection.")
    elif t.engine_temperature >= 100:
        penalties["engine_temperature"] = 18
        anomalies.append("Engine temperature elevated")
        actions.append("Inspect coolant level, radiator airflow and cooling system.")
    elif t.engine_temperature >= 95:
        penalties["engine_temperature"] = 7
        anomalies.append("Engine temperature above demo baseline")
        actions.append("Monitor the engine temperature trend.")
    if t.battery_voltage < 11.8:
        penalties["battery_voltage"] = 22
        anomalies.append("Battery voltage critically low")
        actions.append("Inspect battery condition, terminals and charging system.")
    elif t.battery_voltage < 12.2:
        penalties["battery_voltage"] = 10
        anomalies.append("Battery voltage below demo baseline")
        actions.append("Schedule a battery and alternator check.")
    if t.vibration >= 6:
        penalties["vibration"] = 22
        anomalies.append("Abnormal vibration level")
        actions.append("Inspect mounts, rotating components and wheel/tyre condition.")
    elif t.vibration >= 3.5:
        penalties["vibration"] = 10
        anomalies.append("Vibration elevated")
        actions.append("Monitor vibration and inspect if the trend persists.")
    if t.oil_pressure < 15 and t.engine_rpm > 700:
        penalties["oil_pressure"] = 35
        anomalies.append("Oil pressure critically low while engine running")
        actions.append("Stop operation safely and arrange immediate oil-system inspection.")
    elif t.oil_pressure < 22 and t.engine_rpm > 700:
        penalties["oil_pressure"] = 15
        anomalies.append("Oil pressure below demo baseline")
        actions.append("Check oil level and arrange inspection.")
    score = max(0, 100 - sum(penalties.values()))
    status = "HEALTHY" if score >= 80 else ("WARNING" if score >= 55 else "CRITICAL")
    if not actions:
        actions.append("No rule-based anomaly detected; continue routine monitoring.")
    return {"health_score": score, "status": status,
            "risk_level": "LOW" if score >= 80 else ("MEDIUM" if score >= 55 else "HIGH"),
            "anomalies": anomalies, "recommendations": actions, "penalties": penalties}
