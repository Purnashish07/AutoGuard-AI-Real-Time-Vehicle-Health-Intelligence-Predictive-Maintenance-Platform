from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    database_path: str = "./autoguard.db"
    cors_origins: str = "http://localhost:3000"
    kafka_enabled: bool = False
    kafka_bootstrap_servers: str = ""
    kafka_output_topic: str = "autoguard.telemetry.processed"
    kafka_group_id: str = "autoguard-api"
    kafka_security_protocol: str = "PLAINTEXT"
    kafka_sasl_mechanism: str = ""
    kafka_sasl_username: str = ""
    kafka_sasl_password: str = ""
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    @property
    def origins(self):
        return [x.strip() for x in self.cors_origins.split(",") if x.strip()]

@lru_cache
def get_settings():
    return Settings()
