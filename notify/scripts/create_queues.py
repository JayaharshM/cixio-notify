import pika
import os
import sys
from dotenv import load_dotenv

load_dotenv()


# RabbitMQ connection string using guest credentials
# Format: amqp://username:password@host:port/virtual_host
RABBITMQ_URL = os.getenv("RABBITMQ_URL", "amqp://guest:guest@localhost:5672/")

# Necessary queues defined in the architecture
QUEUES = [
    # Processing
    "email.process",
    "sms.process",
    "push.process",
    "whatsapp.process",
    
    # Retry
    "email.retry",
    "sms.retry",
    "push.retry",
    "whatsapp.retry",
    
    # Failed
    "email.failed",
    "sms.failed",
    "push.failed",
    "whatsapp.failed"
]

def setup_queues():
    print(f"Connecting to RabbitMQ at {RABBITMQ_URL}...")
    try:
        parameters = pika.URLParameters(RABBITMQ_URL)
        connection = pika.BlockingConnection(parameters)
        channel = connection.channel()

        print("Connection successful. Setting up queues...")

        for queue_name in QUEUES:
            # Declare the queue. 
            # durable=True ensures the queue survives RabbitMQ restarts
            channel.queue_declare(queue=queue_name, durable=True)
            print(f"✅ Queue '{queue_name}' is ready.")

        connection.close()
        print("All necessary queues have been created/verified successfully.")
        
    except pika.exceptions.AMQPConnectionError as e:
        print(f"❌ Failed to connect to RabbitMQ: {e}")
        print("Make sure RabbitMQ is running and accessible.")
        sys.exit(1)
    except Exception as e:
        print(f"❌ An error occurred: {e}")
        sys.exit(1)

if __name__ == "__main__":
    setup_queues()
