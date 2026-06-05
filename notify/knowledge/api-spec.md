# Notify Service API Reference

Base URL:

```http
http://notify:8001/api/v1
```

---

# POST /notify/send

Send an immediate notification.

## Request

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

## Fields

| Field      | Type   | Description                            |
| ---------- | ------ | -------------------------------------- |
| event_type | string | Business event triggering notification |
| channel    | string | email, sms, push, whatsapp             |
| recipient  | object | Destination information                |
| template   | string | Notification template name             |
| data       | object | Dynamic template variables             |
| priority   | string | low, normal, high                      |

---

## Email Recipient

```json
{
  "email": "john@example.com"
}
```

## SMS Recipient

```json
{
  "phone": "+919999999999"
}
```

## Push Recipient

```json
{
  "user_id": "usr_123"
}
```

## WhatsApp Recipient

```json
{
  "phone": "+919999999999"
}
```

---

## Response

```json
{
  "notification_id": "ntf_123",
  "status": "queued",
  "channel": "email"
}
```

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
