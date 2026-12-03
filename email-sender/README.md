# email-notification-sender
FastAPI microservice that sends email alerts, with optional text-file attachments, via Gmail SMTP.

## Setup

1. Make a `.env` file in this folder with the burner Gmail credentials from the team chat. Copy `.env.example` and fill it in (no quotes, no spaces):
   ```
   GMAIL_USER=burner-address@gmail.com
   GMAIL_APP_PASSWORD=16charapppassword
   ```
   Without it, the service can't send emails.
2. Run:
   ```
   docker build -t email-notification-sender .
   docker run --rm --env-file .env -p 127.0.0.1:4004:8000 email-notification-sender
   ```

Service URL: `http://127.0.0.1:4004`

## How to REQUEST

`POST /send` with JSON. `recipient`, `subject` and `message` are required. `attachment` is optional.

```python
import requests

response = requests.post("http://127.0.0.1:4004/send", json={
    "recipient": "user@example.com",
    "subject": "New device found",
    "message": "Report attached.",
    "attachment": {"filename": "scan.csv", "content": "ip,mac\n192.168.1.42,aa:bb:cc:dd:ee:ff\n"}
})
```

## How to RECEIVE

Success (200):
```json
{"status": "sent", "recipient": "user@example.com"}
```

Error (400, 500, 502):
```json
{"error": "ERROR_CODE", "message": "explanation"}
```

```python
data = response.json()
if response.status_code == 200:
    print("Sent to", data["recipient"])
else:
    print("Failed:", data["error"], data["message"])
```

## UML Sequence Diagram

```mermaid
sequenceDiagram
    participant Client
    participant Service as Email Notification Sender
    participant Gmail

    Client->>Service: POST /send (recipient, subject, message)
    Service->>Gmail: send email
    Gmail-->>Service: OK
    Service-->>Client: 200 {"status": "sent"}
```

## Examples

| Request | Status | Response |
|---|---|---|
| recipient, subject, message | 200 | `{"status": "sent", "recipient": "..."}` |
| same plus attachment | 200 | `{"status": "sent", ...}`, email has the file attached |
| missing a field | 400 | `{"error": "INVALID_REQUEST", ...}` |
| `.env` not filled in | 500 | `{"error": "MISSING_CREDENTIALS", ...}` |
| wrong App Password | 502 | `{"error": "AUTH_FAILED", ...}` |
| network or send failure | 502 | `{"error": "SEND_FAILED", ...}` |

## Testing

With the service running: `python3 test_client.py` (set `RECIPIENT` to your email first).