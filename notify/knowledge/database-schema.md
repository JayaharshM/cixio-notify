# Database Schema

PostgreSQL acts as the source of truth for scheduled notifications.

## Table: notification_schedules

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
attempt_count INT
queued_at TIMESTAMPTZ
sent_at TIMESTAMPTZ
failure_reason TEXT
created_at TIMESTAMPTZ
updated_at TIMESTAMPTZ
```

## Example Reminder
```text
Reminder:
Meeting Tomorrow

Time:
2026-06-06 10:00:00

Status:
PENDING
```

## Scheduler Queries
The Scheduler Service polls PostgreSQL every minute to find due notifications.

### Query Example
```sql
SELECT *
FROM notification_schedules
WHERE scheduled_at <= NOW()
AND status = 'PENDING';
```
