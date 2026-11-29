import argparse, asyncio, json, random, time, os
from datetime import datetime, timezone
import requests
from dotenv import load_dotenv
load_dotenv()

def make_event(vehicle_id, scenario, tick):
    data = {"vehicle_id":vehicle_id, "timestamp":datetime.now(timezone.utc).isoformat(),
            "engine_temperature":round(random.uniform(82,94),1),
            "battery_voltage":round(random.uniform(12.2,12.8),2),
            "engine_rpm":random.randint(900,3200), "speed":round(random.uniform(15,105),1),
            "vibration":round(random.uniform(.8,2.8),2), "oil_pressure":round(random.uniform(28,48),1),
            "coolant_temperature":round(random.uniform(78,92),1), "fuel_rate":round(random.uniform(3,18),1),
            "odometer_km":round(12000+tick*random.uniform(.01,.04),2), "source":"autoguard-simulator"}
    if scenario == "warning":
        data.update(engine_temperature=round(random.uniform(101,106),1), battery_voltage=round(random.uniform(11.9,12.1),2))
    elif scenario == "critical":
        data.update(engine_temperature=round(random.uniform(111,118),1), battery_voltage=round(random.uniform(11.2,11.7),2),
                    vibration=round(random.uniform(6.2,8),2), oil_pressure=round(random.uniform(9,14),1))
    elif scenario == "mixed":
        choice = random.choices(["normal","warning","critical"],[.65,.25,.10])[0]
        if choice != "normal": return make_event(vehicle_id, choice, tick)
    return data

def run_http(args):
    session=requests.Session(); tick=0
    while True:
        for i in range(args.vehicles):
            event=make_event(f"AG-{101+i:03d}",args.scenario,tick)
            try:
                response=session.post(args.api.rstrip("/")+"/api/telemetry",json=event,timeout=5)
                response.raise_for_status()
                a=response.json()["analysis"]
                print(f"[HTTP DEMO] {event['vehicle_id']} {a['status']} score={a['health_score']} temp={event['engine_temperature']}°C")
            except requests.RequestException as exc: print("[ERROR]",exc)
        tick+=1; time.sleep(args.interval)

async def run_kafka(args):
    from aiokafka import AIOKafkaProducer
    bootstrap=os.getenv("KAFKA_BOOTSTRAP_SERVERS","")
    if not bootstrap: raise SystemExit("Set KAFKA_BOOTSTRAP_SERVERS in simulator/.env")
    kw={"bootstrap_servers":bootstrap,"value_serializer":lambda v:json.dumps(v).encode(),
        "security_protocol":os.getenv("KAFKA_SECURITY_PROTOCOL","PLAINTEXT")}
    mechanism=os.getenv("KAFKA_SASL_MECHANISM","")
    if mechanism:
        kw.update(sasl_mechanism=mechanism,sasl_plain_username=os.getenv("KAFKA_SASL_USERNAME",""),
                  sasl_plain_password=os.getenv("KAFKA_SASL_PASSWORD",""))
    producer=AIOKafkaProducer(**kw); await producer.start()
    topic=os.getenv("KAFKA_INPUT_TOPIC","autoguard.telemetry.raw"); tick=0
    try:
        while True:
            for i in range(args.vehicles):
                event=make_event(f"AG-{101+i:03d}",args.scenario,tick)
                await producer.send_and_wait(topic,event)
                print(f"[KAFKA PRODUCER] {event['vehicle_id']} -> {topic}")
            tick+=1; await asyncio.sleep(args.interval)
    finally: await producer.stop()

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--mode",choices=["http","kafka"],default="http")
    p.add_argument("--api",default="http://127.0.0.1:8000")
    p.add_argument("--vehicles",type=int,default=5)
    p.add_argument("--interval",type=float,default=1.5)
    p.add_argument("--scenario",choices=["normal","warning","critical","mixed"],default="mixed")
    a=p.parse_args()
    if a.mode=="http": run_http(a)
    else: asyncio.run(run_kafka(a))
