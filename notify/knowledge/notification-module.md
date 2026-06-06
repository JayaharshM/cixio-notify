# Notification Module

## Components

### Backend Service (Port 8000)
The main FastAPI backend handles:
- User registration
- Authentication
- Chat
- Documents
- Todos
- Reminder creation
- Notification API integration

When a user creates a notification or reminder, the backend stores it in PostgreSQL instead of sending it immediately.

### Notify Service (Port 8001)
The Notify Service handles:
- Immediate notifications
- Bulk notifications
- RabbitMQ publishing
- Job tracking

### n8n
n8n listens to RabbitMQ queues and performs actual delivery.

#### Workflows
- **Email**: `email.process` -> SMTP / AWS SES
- **SMS**: `sms.process` -> Twilio SMS
- **Push**: `push.process` -> Firebase FCM / APNs
- **WhatsApp**: `whatsapp.process` -> Twilio WhatsApp

n8n is responsible only for delivery and does not manage notification timing. It is also required to:
- Acknowledge (ACK) the RabbitMQ message *only after* a successful delivery (or explicit failure handling), so crashes trigger a requeue.
- Report the final delivery status back to the backend via a callback (e.g., `POST /notifications/status`).

## Flows

### Immediate Notification Flow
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
n8n (does not ACK until done)
    │
    ▼
Delivery Channel
    │
    ▼
Callback to Backend (`POST /notifications/status`)
```

### Scheduled Notification Flow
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
n8n (does not ACK until done)
    │
    ▼
Delivery Channel
    │
    ▼
Callback to Backend (`POST /notifications/status`)
```
