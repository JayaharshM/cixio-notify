import json
from datetime import datetime, timezone
import asyncpg
from typing import List, Dict, Any

async def save_scheduled_notification(
    connection: asyncpg.Connection,
    notification_id: str,
    channel: str,
    recipient: dict,
    template: str,
    payload: dict,
    scheduled_at: datetime
):
    user_id = recipient.get("user_id")
    now = datetime.now(timezone.utc)
    
    await connection.execute('''
        INSERT INTO notification_schedules (
            id, user_id, channel, recipient, template, payload, scheduled_at, status, created_at, updated_at
        ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10)
    ''', 
    notification_id, user_id, channel, json.dumps(recipient), template, json.dumps(payload), scheduled_at, 'PENDING', now, now)

async def save_bulk_scheduled_notifications(
    connection: asyncpg.Connection,
    notifications: List[Dict[str, Any]]
):
    now = datetime.now(timezone.utc)
    
    records = [
        (
            n["notification_id"],
            n["recipient"].get("user_id"),
            n["channel"],
            json.dumps(n["recipient"]),
            n["template"],
            json.dumps(n["payload"]),
            n["scheduled_at"],
            'PENDING',
            now,
            now
        ) for n in notifications
    ]
    
    await connection.executemany('''
        INSERT INTO notification_schedules (
            id, user_id, channel, recipient, template, payload, scheduled_at, status, created_at, updated_at
        ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10)
    ''', records)

async def fetch_and_mark_due_notifications(connection: asyncpg.Connection) -> List[asyncpg.Record]:
    now = datetime.now(timezone.utc)
    records = await connection.fetch('''
        UPDATE notification_schedules
        SET status = 'QUEUED', updated_at = $1
        WHERE status = 'PENDING' AND scheduled_at <= $1
        RETURNING *;
    ''', now)
    return records
