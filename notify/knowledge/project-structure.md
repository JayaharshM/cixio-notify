# Project Structure

The project follows a modular layout for the Notification Service. Here is the directory structure:

```text
notify/
│
├── app/
│   │
│   ├── main.py
│   ├── config.py
│   ├── dependencies.py
│   │
│   ├── api/
│   │   ├── notify.py
│   │   ├── jobs.py
│   │   └── health.py
│   │
│   ├── schemas/
│   │   ├── notification.py
│   │   ├── schedule.py
│   │   └── job.py
│   │
│   ├── models/
│   │   ├── notification_schedule.py
│   │   ├── notification_job.py
│   │   └── user_device.py
│   │
│   ├── services/
│   │   ├── notification_service.py
│   │   ├── schedule_service.py
│   │   ├── job_service.py
│   │   └── device_service.py
│   │
│   ├── rabbitmq/
│   │   ├── connection.py
│   │   ├── publisher.py
│   │   ├── exchanges.py
│   │   └── queues.py
│   │
│   ├── scheduler/
│   │   ├── scheduler.py
│   │   ├── lock.py
│   │   └── due_notification_processor.py
│   │
│   ├── database/
│   │   ├── session.py
│   │   ├── base.py
│   │   └── migrations/
│   │
│   ├── repositories/
│   │   ├── notification_repository.py
│   │   ├── schedule_repository.py
│   │   ├── job_repository.py
│   │   └── device_repository.py
│   │
│   ├── security/
│   │   ├── api_key.py
│   │   └── service_auth.py
│   │
│   └── utils/
│       ├── logger.py
│       ├── constants.py
│       └── exceptions.py
│
├── workers/
│   ├── email_worker.py
│   ├── sms_worker.py
│   ├── push_worker.py
│   └── whatsapp_worker.py
│
├── n8n/
│   ├── workflows/
│   │   ├── email-workflow.json
│   │   ├── sms-workflow.json
│   │   ├── push-workflow.json
│   │   └── whatsapp-workflow.json
│   │
│   └── README.md
│
├── tests/
│   ├── test_notify_api.py
│   ├── test_scheduler.py
│   ├── test_rabbitmq.py
│   └── test_jobs.py
│
├── scripts/
│   ├── create_queues.py
│   ├── seed_templates.py
│   └── start_scheduler.sh
│
├── .env
├── .env.example
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── README.md
```
