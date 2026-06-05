import json
import aio_pika
from typing import Dict, Any

async def publish_message(channel: aio_pika.abc.AbstractChannel, queue_name: str, message: Dict[str, Any]):
    """
    Publish a JSON message to a RabbitMQ queue.
    """
    await channel.default_exchange.publish(
        aio_pika.Message(
            body=json.dumps(message).encode(),
            delivery_mode=aio_pika.DeliveryMode.PERSISTENT
        ),
        routing_key=queue_name
    )
