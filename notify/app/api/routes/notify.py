from fastapi import APIRouter, HTTPException, Path, Depends
from app.schemas.notification import (
    NotificationRequest,
    NotificationResponse,
    BulkNotificationRequest,
    BulkNotificationResponse,
    JobStatusResponse,
    ChannelEnum
)
import uuid
from datetime import datetime, timezone
import aio_pika
from app.rabbitmq.connection import get_rabbitmq_channel
from app.rabbitmq.publisher import publish_message
from app.db.connection import get_db_connection
from app.repositories.notification_repo import save_scheduled_notification, save_bulk_scheduled_notifications
import asyncpg

router = APIRouter(prefix="/notify", tags=["notify"])

@router.post("/send", response_model=NotificationResponse)
async def send_notification(
    request: NotificationRequest,
    channel: aio_pika.abc.AbstractChannel = Depends(get_rabbitmq_channel),
    db: asyncpg.Connection = Depends(get_db_connection)
):
    notification_id = f"ntf_{uuid.uuid4().hex[:8]}"
    queue_name = f"{request.channel.value}.process"
    now_utc = datetime.now(timezone.utc)
    
    if request.scheduled_at and request.scheduled_at > now_utc:
        await save_scheduled_notification(
            connection=db,
            notification_id=notification_id,
            channel=request.channel.value,
            recipient=request.recipient.model_dump(exclude_none=True),
            template=request.template,
            payload=request.data,
            scheduled_at=request.scheduled_at
        )
        return NotificationResponse(
            notification_id=notification_id,
            status="scheduled",
            channel=request.channel
        )
    
    message = {
        "notification_id": notification_id,
        "event_type": request.event_type,
        "channel": request.channel.value,
        "template": request.template,
        "recipient": request.recipient.model_dump(exclude_none=True),
        "data": request.data,
        "retry_count": 0,
        "created_at": now_utc.isoformat()
    }
    
    await publish_message(channel, queue_name, message)

    return NotificationResponse(
        notification_id=notification_id,
        status="queued",
        channel=request.channel
    )

@router.post("/bulk", response_model=BulkNotificationResponse)
async def send_bulk_notification(
    request: BulkNotificationRequest,
    channel: aio_pika.abc.AbstractChannel = Depends(get_rabbitmq_channel),
    db: asyncpg.Connection = Depends(get_db_connection)
):
    job_id = f"job_{uuid.uuid4().hex[:8]}"
    queue_name = f"{request.channel.value}.process"
    now_utc = datetime.now(timezone.utc)
    
    if request.scheduled_at and request.scheduled_at > now_utc:
        notifications_to_save = []
        for recipient in request.recipients:
            notification_id = f"ntf_{uuid.uuid4().hex[:8]}"
            notifications_to_save.append({
                "notification_id": notification_id,
                "channel": request.channel.value,
                "recipient": recipient.model_dump(exclude_none=True),
                "template": request.template,
                "payload": request.data,
                "scheduled_at": request.scheduled_at
            })
        await save_bulk_scheduled_notifications(db, notifications_to_save)
        return BulkNotificationResponse(
            job_id=job_id,
            status="scheduled",
            total_recipients=len(request.recipients)
        )
    
    for recipient in request.recipients:
        notification_id = f"ntf_{uuid.uuid4().hex[:8]}"
        message = {
            "notification_id": notification_id,
            "event_type": request.event_type,
            "channel": request.channel.value,
            "template": request.template,
            "recipient": recipient.model_dump(exclude_none=True),
            "data": request.data,
            "retry_count": 0,
            "created_at": now_utc.isoformat()
        }
        await publish_message(channel, queue_name, message)

    return BulkNotificationResponse(
        job_id=job_id,
        status="queued",
        total_recipients=len(request.recipients)
    )

@router.get("/jobs/{job_id}", response_model=JobStatusResponse)
async def get_job_status(job_id: str = Path(..., description="Bulk notification job ID")):
    # TODO: Implement actual logic to retrieve job status from DB/Cache
    return JobStatusResponse(
        job_id=job_id,
        channel=ChannelEnum.email,  # Mock data
        status="processing",
        total=1000,
        sent=850,
        failed=50,
        retrying=25,
        completed=False,
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc)
    )
