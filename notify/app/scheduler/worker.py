import asyncio
import json
from datetime import datetime, timezone
import asyncpg
from app.rabbitmq.publisher import publish_message
from app.repositories.notification_repo import fetch_and_mark_due_notifications
import aio_pika

async def start_scheduler(db_pool: asyncpg.Pool, rabbitmq_connection: aio_pika.RobustConnection):
    print("Background scheduler started.")
    
    async with rabbitmq_connection.channel() as channel:
        while True:
            try:
                # Poll the database
                async with db_pool.acquire() as connection:
                    due_notifications = await fetch_and_mark_due_notifications(connection)
                
                if due_notifications:
                    print(f"Scheduler picked up {len(due_notifications)} notifications.")
                    for record in due_notifications:
                        queue_name = f"{record['channel']}.process"
                        
                        message = {
                            "notification_id": record["id"],
                            "event_type": "scheduled_event", # Default event type since it's not a direct schema column
                            "channel": record["channel"],
                            "template": record["template"],
                            "recipient": json.loads(record["recipient"]),
                            "data": json.loads(record["payload"]),
                            "retry_count": 0,
                            "created_at": datetime.now(timezone.utc).isoformat()
                        }
                        
                        await publish_message(channel, queue_name, message)
                        
            except asyncio.CancelledError:
                print("Scheduler task cancelled.")
                break
            except Exception as e:
                print(f"Error in background scheduler: {e}")
            
            await asyncio.sleep(60)
