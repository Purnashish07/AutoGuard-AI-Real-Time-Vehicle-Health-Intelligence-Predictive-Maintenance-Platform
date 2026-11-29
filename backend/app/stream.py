import asyncio, json, logging
from aiokafka import AIOKafkaConsumer
from .config import get_settings
from .schemas import TelemetryIn
from .service import process_event

log = logging.getLogger("autoguard.kafka")

class KafkaStream:
    def __init__(self):
        self.consumer = None
        self.task = None
        self.running = False
        self.last_error = None

    async def start(self):
        cfg = get_settings()
        if not cfg.kafka_enabled:
            return
        if not cfg.kafka_bootstrap_servers:
            self.last_error = "KAFKA_BOOTSTRAP_SERVERS is empty"
            return
        kwargs = dict(bootstrap_servers=cfg.kafka_bootstrap_servers,
                      group_id=cfg.kafka_group_id,
                      value_deserializer=lambda b: json.loads(b.decode("utf-8")),
                      auto_offset_reset="latest", enable_auto_commit=True,
                      security_protocol=cfg.kafka_security_protocol)
        if cfg.kafka_sasl_mechanism:
            kwargs.update(sasl_mechanism=cfg.kafka_sasl_mechanism,
                          sasl_plain_username=cfg.kafka_sasl_username,
                          sasl_plain_password=cfg.kafka_sasl_password)
        try:
            self.consumer = AIOKafkaConsumer(cfg.kafka_output_topic, **kwargs)
            await self.consumer.start()
            self.running = True
            self.task = asyncio.create_task(self.consume())
        except Exception as exc:
            self.last_error = str(exc)
            log.exception("Kafka consumer startup failed")

    async def consume(self):
        try:
            async for msg in self.consumer:
                try:
                    # Adjust this mapping if the Condense output wraps payload in an envelope.
                    event = TelemetryIn.model_validate(msg.value)
                    await process_event(event, source="condense-kafka")
                except Exception:
                    log.exception("Invalid event received from Kafka")
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            self.last_error = str(exc)
            log.exception("Kafka consumer loop failed")

    async def stop(self):
        if self.task:
            self.task.cancel()
            try: await self.task
            except asyncio.CancelledError: pass
        if self.consumer: await self.consumer.stop()
        self.running = False

stream = KafkaStream()
