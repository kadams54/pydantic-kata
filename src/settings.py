from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    client_id: str
    client_secret: str

    kafka_username: str
    kafka_password: str
    kafka_bootstrap_server: str
    kafka_security_protocol: str
