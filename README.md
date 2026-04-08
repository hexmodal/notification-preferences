# Notification Preferences

A Django/DRF microservice that allows users to manage their notification preferences and delivers notifications based on those preferences via Celery background tasks.

## Features

- REST API for viewing and updating per-user notification preferences
- Preferences stored per-user with support for multiple notification channels (email, in-app, SMS, push)
- Celery task to process and send pending notifications respecting user preferences
- Admin interface for inspecting preference records

## Tech Stack

- Python 3.9+
- Django 4.2
- Django REST Framework 3.14
- Celery 5.3 (with Redis broker)
- PostgreSQL 13

## Getting Started

### Prerequisites

- Docker and Docker Compose

### Setup

```bash
# Start all services
docker compose up -d

# Run migrations
docker compose exec web python manage.py migrate

# Create a superuser
docker compose exec web python manage.py createsuperuser

# The API is now available at http://localhost:8000/api/
```

### API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/preferences/` | List all preference records |
| POST | `/api/preferences/` | Create a preference record |
| GET | `/api/preferences/{id}/` | Retrieve a preference record |
| PATCH | `/api/preferences/{id}/` | Update a preference record |
| DELETE | `/api/preferences/{id}/` | Delete a preference record |
| POST | `/api/preferences/{id}/preview/` | Preview which notifications would fire |

### Example: Setting Preferences

```bash
curl -X POST http://localhost:8000/api/preferences/ \
  -H "Content-Type: application/json" \
  -d '{
    "user": 1,
    "preferences": {
      "email_alerts": true,
      "in_app_notifications": true,
      "sms_alerts": false,
      "push_notifications": true,
      "weekly_digest": true,
      "maintenance_alerts": true
    }
  }'
```

### Example: Updating a Preference

```bash
curl -X PATCH http://localhost:8000/api/preferences/1/ \
  -H "Content-Type: application/json" \
  -d '{
    "preferences": {
      "email_alerts": false
    }
  }'
```

## Running Tests

```bash
docker compose exec web python manage.py test preferences
```

## Celery Tasks

The `send_pending_notifications` task runs every 5 minutes via Celery Beat. It checks each user's preferences and dispatches notifications through the appropriate channels.

```bash
# Trigger manually
docker compose exec web python manage.py shell -c "from preferences.tasks import send_pending_notifications; send_pending_notifications.delay()"
```

## Project Structure

```
notification-preferences/
├── notifications/          # Django project settings
│   ├── settings.py
│   ├── urls.py
│   ├── celery.py
│   └── wsgi.py
├── preferences/            # Main application
│   ├── models.py           # NotificationPreferences model
│   ├── serializers.py      # DRF serializers
│   ├── views.py            # API viewset
│   ├── tasks.py            # Celery notification tasks
│   ├── urls.py             # URL routing
│   └── tests.py            # Unit tests
├── docker-compose.yml
├── Dockerfile
└── requirements.txt
```
