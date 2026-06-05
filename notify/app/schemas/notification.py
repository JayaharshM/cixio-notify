from pydantic import BaseModel, EmailStr, Field
from typing import Optional, Dict, Any, List
from enum import Enum
from datetime import datetime

class ChannelEnum(str, Enum):
    email = "email"
    sms = "sms"
    push = "push"
    whatsapp = "whatsapp"

class PriorityEnum(str, Enum):
    low = "low"
    normal = "normal"
    high = "high"

class Recipient(BaseModel):
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    user_id: Optional[str] = None

class NotificationRequest(BaseModel):
    event_type: str
    channel: ChannelEnum
    recipient: Recipient
    template: str
    data: Dict[str, Any] = Field(default_factory=dict)
    priority: PriorityEnum = PriorityEnum.normal

class NotificationResponse(BaseModel):
    notification_id: str
    status: str
    channel: ChannelEnum

class BulkNotificationRequest(BaseModel):
    event_type: str
    channel: ChannelEnum
    template: str
    recipients: List[Recipient]
    data: Dict[str, Any] = Field(default_factory=dict)

class BulkNotificationResponse(BaseModel):
    job_id: str
    status: str
    total_recipients: int

class JobStatusResponse(BaseModel):
    job_id: str
    channel: ChannelEnum
    status: str
    total: int
    sent: int
    failed: int
    retrying: int
    completed: bool
    created_at: datetime
    updated_at: datetime
