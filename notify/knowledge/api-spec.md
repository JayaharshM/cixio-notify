# Notify Service API Reference

Base URL:

```http
http://notify:8001/api/v1
```

---

# POST /notify/send

Create a notification.

The Notify Service automatically determines whether the notification is:

* **Immediate Notification** → Sent directly to RabbitMQ.
* **Scheduled Notification** → Stored in PostgreSQL and processed later by the Scheduler Service.

Decision Logic:

```text
scheduled_at exists?
        |
       YES
        |
        v
Store in PostgreSQL
Status = PENDING

       NO
        |
        v
Publish directly to RabbitMQ
```

---

## Common Request Schema

```json
{
  "event_type": "string",
  "channel": "email | sms | push | whatsapp",

  "recipient": {},

  "template": "string",

  "scheduled_at": "optional ISO datetime",

  "data": {},

  "priority": "low | normal | high"
}
```

## Fields

| Field      | Type   | Description                            |
| ---------- | ------ | -------------------------------------- |
| event_type | string | Business event triggering notification |
| channel    | string | email, sms, push, whatsapp             |
| recipient  | object | Destination information                |
| template   | string | Notification template name             |
| data       | object | Dynamic template variables             |
| priority   | string | low, normal, high                      |
| scheduled_at| string | Optional ISO datetime for scheduling   |

---

# Immediate Notification Example

## Welcome Email

```json
{
  "event_type": "user_registered",
  "channel": "email",
  "recipient": {
    "email": "john@example.com"
  },
  "template": "welcome_email",
  "data": {
    "name": "John Doe"
  },
  "priority": "normal"
}
```

### Processing Flow

```text
POST /notify/send
       ↓
RabbitMQ
       ↓
n8n
       ↓
Email Provider
```

### Response

```json
{
  "notification_id": "ntf_123",
  "type": "immediate",
  "status": "queued",
  "channel": "email"
}
```

---

# Scheduled Notification Example

## Todo Reminder

```json
{
  "event_type": "todo_due",
  "channel": "push",
  "recipient": {
    "user_id": "usr_123"
  },
  "template": "todo_reminder",
  "scheduled_at": "2026-06-10T10:00:00Z",
  "data": {
    "todo_title": "Submit Assignment"
  },
  "priority": "normal"
}
```

### Processing Flow

```text
POST /notify/send
       ↓
PostgreSQL

status = PENDING

       ↓
Scheduler Service
       ↓
RabbitMQ
       ↓
n8n
       ↓
AWS SNS
       ↓
User Device
```

### Response

```json
{
  "notification_id": "sch_123",
  "type": "scheduled",
  "status": "pending",
  "scheduled_at": "2026-06-10T10:00:00Z"
}
```

---

# Recipient Structures

## Email

```json
{
  "email": "john@example.com"
}
```

## SMS

```json
{
  "phone": "+919999999999"
}
```

## Push Notification

```json
{
  "user_id": "usr_123"
}
```

## WhatsApp

```json
{
  "phone": "+919999999999"
}
```

---

# Notification Status Lifecycle

Immediate Notifications:

```text
QUEUED
   ↓
PROCESSING
   ↓
SENT

or

FAILED
```

Scheduled Notifications:

```text
PENDING
   ↓
QUEUED
   ↓
PROCESSING
   ↓
SENT

or

FAILED
```

---

# POST /notifications/status

Webhook endpoint for workers (like n8n) to report delivery status back to the Notification Service. This is required because the Notification Service does not assume successful delivery upon publishing to RabbitMQ.

## Request

```json
{
  "notification_id": "ntf_123",
  "status": "sent",
  "reason": "optional error message if failed",
  "attempt": 1,
  "sent_at": "2026-06-06T12:00:00Z"
}
```

## Fields

| Field           | Type    | Description                                      |
| --------------- | ------- | ------------------------------------------------ |
| notification_id | string  | ID of the notification                           |
| status          | string  | `sent` or `failed`                               |
| reason          | string  | (Optional) Failure reason                        |
| attempt         | integer | (Optional) Retry attempt number                  |
| sent_at         | string  | (Optional) ISO datetime when the message was sent|

---

# POST /notify/bulk

Send bulk notifications.

## Request

```json
{
  "event_type": "semester_announcement",
  "channel": "email",
  "template": "announcement",
  "recipients": [
    {
      "email": "student1@tkm.ac.in"
    },
    {
      "email": "student2@tkm.ac.in"
    }
  ],
  "data": {
    "title": "Semester Begins Monday",
    "message": "Classes start from Monday morning."
  }
}
```

---

## Fields

| Field      | Type   | Description                |
| ---------- | ------ | -------------------------- |
| event_type | string | Business event             |
| channel    | string | email, sms, push, whatsapp |
| template   | string | Template name              |
| recipients | array  | List of recipients         |
| data       | object | Template variables         |

---

## SMS Bulk Example

```json
{
  "event_type": "bulk_credentials",
  "channel": "sms",
  "template": "temporary_credentials",
  "recipients": [
    {
      "phone": "+919999999999"
    },
    {
      "phone": "+918888888888"
    }
  ],
  "data": {
    "message": "Your account has been created."
  }
}
```

---

## Response

```json
{
  "job_id": "job_123",
  "status": "queued",
  "total_recipients": 2
}
```

---

# GET /notify/jobs/{job_id}

Retrieve the status of a bulk notification job.

## Path Parameter

| Parameter | Type   | Description              |
| --------- | ------ | ------------------------ |
| job_id    | string | Bulk notification job ID |

---

## Response

```json
{
  "job_id": "job_123",
  "channel": "email",
  "status": "processing",
  "total": 1000,
  "sent": 850,
  "failed": 50,
  "retrying": 25,
  "completed": false,
  "created_at": "2026-06-05T10:00:00Z",
  "updated_at": "2026-06-05T10:30:00Z"
}
```

---

## Completed Job Example

```json
{
  "job_id": "job_123",
  "channel": "email",
  "status": "completed",
  "total": 1000,
  "sent": 1000,
  "failed": 0,
  "retrying": 0,
  "completed": true,
  "created_at": "2026-06-05T10:00:00Z",
  "updated_at": "2026-06-05T10:45:00Z"
}
```

---

# GET /health

Service health check endpoint.

## Request

```http
GET /health
```

---

## Response

```json
{
  "status": "healthy",
  "service": "notify-service",
  "version": "1.0.0",
  "dependencies": {
    "postgres": "connected",
    "rabbitmq": "connected",
    "redis": "connected"
  }
}
```

---

# PostgreSQL Storage Format (Scheduled Only)

```json
{
  "id": "sch_123",
  "event_type": "todo_due",
  "channel": "push",
  "recipient": {
    "user_id": "usr_123"
  },
  "template": "todo_reminder",
  "payload": {
    "todo_title": "Submit Assignment"
  },
  "scheduled_at": "2026-06-10T10:00:00Z",
  "status": "PENDING"
}
```

---

# Internal RabbitMQ Message Format

All notifications published to RabbitMQ should follow a standard structure.

```json
{
  "notification_id": "ntf_123",
  "event_type": "todo_due",
  "channel": "push",
  "template": "todo_reminder",
  "recipient": {
    "user_id": "usr_123"
  },
  "data": {
    "title": "Submit Assignment"
  },
  "retry_count": 0,
  "created_at": "2026-06-05T12:00:00Z"
}
```

---

# Supported Channels

```text
email
sms
push
whatsapp
```

---

# Supported Priorities

```text
low
normal
high
```

---

# Queue Mapping

```text
email     -> email.process
sms       -> sms.process
push      -> push.process
whatsapp  -> whatsapp.process
```
