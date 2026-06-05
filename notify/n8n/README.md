# n8n Automations

This folder contains the automated workflows to be imported into your n8n instance. These workflows act as the delivery execution engine, pulling notification tasks from the RabbitMQ processing queues and relaying them to third-party services.

## Available Workflows

| File | Queue | Delivery Service |
|------|-------|------------------|
| `email-workflow.json` | `email.process` | SMTP / AWS SES |
| `sms-workflow.json` | `sms.process` | Twilio SMS |
| `push-workflow.json` | `push.process` | Firebase Cloud Messaging (FCM) via HTTP |
| `whatsapp-workflow.json` | `whatsapp.process` | Twilio WhatsApp |

## Import Instructions

1. **Access n8n**: Open your n8n web interface (typically `http://localhost:5678`).
2. **Create New Workflow**: Click "Add Workflow".
3. **Import from File**: 
   - Click the options menu in the top right (three dots `...`).
   - Select **Import from File**.
   - Upload one of the `.json` files from this folder.
4. **Configure Credentials**:
   - The workflows use generic skeleton nodes.
   - Double click the **RabbitMQ Trigger** node and select/create your RabbitMQ credential.
   - Double click the Action node (e.g. Twilio, SMTP) and select/create your credential for that specific service.
   - For Push Notifications, update the generic HTTP Request node with your specific FCM `PROJECT_ID` and `ACCESS_TOKEN`.
5. **Activate**: Toggle the workflow switch to "Active" so it begins listening to RabbitMQ.

## Message Handling

These workflows expect the RabbitMQ message payload to be JSON stringified by the backend Publisher. n8n will automatically parse JSON so you can use standard expressions (e.g., `{{ $json.data.message }}`) to extract values.
