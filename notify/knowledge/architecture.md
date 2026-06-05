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

## Overall Flow

### Scheduled Reminder Flow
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

## Scalability Benefits
- PostgreSQL stores millions of future notifications efficiently.
- Scheduler Service processes only due notifications.
- RabbitMQ handles queue buffering and retries.
- n8n executes only active deliveries.
- No long-running waiting workflows inside n8n.
- Supports millions of reminders and large-scale notification campaigns.
