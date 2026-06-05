import os
import aio_pika
from fastapi import Request

RABBITMQ_URL = os.getenv("RABBITMQ_URL", "amqp://guest:guest@localhost:5672/")

class RabbitMQConnectionManager:
    def __init__(self):
        self.connection = None

    async def connect(self):
        self.connection = await aio_pika.connect_robust(RABBITMQ_URL)
        print("RabbitMQ connection established.")

    async def close(self):
        if self.connection:
            await self.connection.close()
            print("RabbitMQ connection closed.")

rabbitmq_manager = RabbitMQConnectionManager()

async def get_rabbitmq_channel(request: Request):
    async with request.app.state.rabbitmq_connection.channel() as channel:
        yield channel
