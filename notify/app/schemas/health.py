from pydantic import BaseModel
from typing import Dict

class HealthDependencies(BaseModel):
    postgres: str
    rabbitmq: str
    redis: str

class HealthResponse(BaseModel):
    status: str
    service: str
    version: str
    dependencies: HealthDependencies
