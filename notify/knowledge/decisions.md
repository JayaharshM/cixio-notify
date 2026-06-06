# Architectural Decisions

## 1. Separation of Notification Scheduling and Delivery
**Decision**: Separate notification scheduling from delivery.
**Rationale**: 
- Prevents long-running waiting workflows inside tools like n8n.
- Increases scalability by allowing millions of reminders to be efficiently stored in a database until they are due.

## 2. PostgreSQL for Schedule Storage
**Decision**: Use PostgreSQL as the source of truth for scheduled notifications.
**Rationale**: The database can efficiently store high-volume future notification data and allows for quick polling of due events.

## 3. Dedicated Scheduler Service
**Decision**: Implement a dedicated FastAPI worker service (Scheduler Service) that polls PostgreSQL every minute.
**Rationale**: Optimizes resource utilization by processing only due notifications and pushing them to a queue, decoupling the timing logic from the delivery mechanism.

## 4. RabbitMQ for Queueing
**Decision**: Use RabbitMQ to manage queue buffering and automated retry mechanisms.
**Rationale**: Ensures reliable delivery and retry handling. Includes distinct queues for processing, retrying, and failed messages across different channels (email, sms, push, whatsapp).

### RabbitMQ Queues
- **Processing**: `email.process`, `sms.process`, `push.process`, `whatsapp.process`
- **Retry**: `email.retry`, `sms.retry`, `push.retry`, `whatsapp.retry`
- **Failed**: `email.failed`, `sms.failed`, `push.failed`, `whatsapp.failed`

## 5. n8n for Delivery Execution
**Decision**: n8n listens to RabbitMQ queues and executes actual delivery.
**Rationale**: n8n is well-suited for integrating with third-party delivery channels (SMTP/SES, Twilio, FCM/APNs) but should not manage notification timing.

## 6. Delivery Status Tracking and Acknowledgment
**Decision**: Use a status callback (`POST /notifications/status`) from the delivery worker (n8n) to the backend to confirm delivery, and only acknowledge RabbitMQ messages after successful processing.
**Rationale**: Publishing to RabbitMQ does not guarantee the notification reached the user (e.g. SMTP failures). The worker must explicitly report actual success/failure to the Notification Service so the database can be updated. Acknowledging RabbitMQ messages only after processing ensures that if the worker crashes midway, the message is safely requeued.
