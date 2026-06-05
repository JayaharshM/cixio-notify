# Notification Module Architecture

## Overview

The notification system is designed by separating notification scheduling from notification delivery.

### Key Design Principles

- PostgreSQL facilitates efficient storage of high-volume future notification data.
- Scheduler Service optimizes resource utilization by processing only due notifications.
- RabbitMQ manages queue buffering and automated retry mechanisms.
- n8n executes only active delivery tasks and does not manage notification timing.
- Supports large-scale notification campaigns and millions of user reminders.

### Separation of Concerns

The architecture cleanly separates:

- Notification Creation
- Notification Scheduling
- Notification Queueing
- Notification Delivery

This design is highly scalable and production-ready.

---

# Components

## Backend Service (Port 8000)

The main FastAPI backend handles:

- User registration
- Authentication
- Chat
- Documents
- Todos
- Reminder creation
- Notification API integration

When a user creates a notification or reminder, the backend stores it in PostgreSQL instead of sending it immediately.

---

## PostgreSQL

PostgreSQL acts as the source of truth for scheduled notifications.

### Example Reminder

```text
Reminder:
Meeting Tomorrow

Time:
2026-06-06 10:00:00

Status:
PENDING
```

The database can efficiently store millions of future notifications.

### Table: notification_schedules

```sql
notification_schedules
-----------------------
id UUID
user_id UUID
channel VARCHAR(20)
recipient TEXT
template VARCHAR(100)
payload JSONB
scheduled_at TIMESTAMPTZ
status VARCHAR(20)
created_at TIMESTAMPTZ
updated_at TIMESTAMPTZ
```

---

## Scheduler Service

A dedicated FastAPI worker service runs continuously.

### Responsibilities

- Poll PostgreSQL every minute
- Find due notifications
- Publish notification messages to RabbitMQ
- Mark records as QUEUED

### Query Example

```sql
SELECT *
FROM notification_schedules
WHERE scheduled_at <= NOW()
AND status = 'PENDING';
```

This service decides when notifications should be sent.

---

## Notify Service (Port 8001)

The Notify Service handles:

- Immediate notifications
- Bulk notifications
- RabbitMQ publishing
- Job tracking

### APIs

```http
POST /notify/send
POST /notify/bulk
GET  /notify/jobs/{job_id}
GET  /health
```

---

## RabbitMQ

RabbitMQ acts as the delivery queue.

### Processing Queues

```text
email.process
sms.process
push.process
whatsapp.process
```

### Retry Queues

```text
email.retry
sms.retry
push.retry
whatsapp.retry
```

### Failed Queues

```text
email.failed
sms.failed
push.failed
whatsapp.failed
```

RabbitMQ ensures reliable delivery and retry handling.

---

## n8n

n8n listens to RabbitMQ queues and performs actual delivery.

### Workflows

#### Email

```text
email.process
      ↓
SMTP / AWS SES
```

#### SMS

```text
sms.process
      ↓
Twilio SMS
```

#### Push

```text
push.process
      ↓
Firebase FCM / APNs
```

#### WhatsApp

```text
whatsapp.process
      ↓
Twilio WhatsApp
```

n8n is responsible only for delivery and does not manage notification timing.

---

# Overall Flow

## Scheduled Reminder Flow

```text
User Creates Reminder
        │
        ▼
Backend
        │
        ▼
PostgreSQL
(Store Reminder)
        │
        ▼
Scheduler Service
(Check Due Reminders)
        │
        ▼
RabbitMQ
        │
        ▼
n8n
        │
 ┌──────┼───────┬────────┐
 ▼      ▼       ▼        ▼
Email   SMS    Push   WhatsApp
```

---

# Immediate Notification Flow

```text
Backend
    │
POST /notify/send
    │
    ▼
Notify Service
    │
    ▼
RabbitMQ
    │
    ▼
n8n
    │
    ▼
Delivery Channel
```

---

# Scheduled Notification Flow

```text
Backend
    │
Create Reminder
    │
    ▼
PostgreSQL
(Wait until scheduled time)
    │
    ▼
Scheduler Service
    │
    ▼
RabbitMQ
    │
    ▼
n8n
    │
    ▼
Delivery Channel
```

---

# Scalability Benefits

- PostgreSQL stores millions of future notifications efficiently.
- Scheduler Service processes only due notifications.
- RabbitMQ handles queue buffering and retries.
- n8n executes only active deliveries.
- No long-running waiting workflows inside n8n.
- Supports millions of reminders and large-scale notification campaigns.

### Architecture Separation

- Notification Creation
- Notification Scheduling
- Notification Queueing
- Notification Delivery

This architecture is scalable, maintainable, and production-ready.
