import os

from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "notifications.settings")

app = Celery("notifications")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()

app.conf.beat_schedule = {
    "send-pending-notifications": {
        "task": "preferences.tasks.send_pending_notifications",
        "schedule": 300.0,  # every 5 minutes
    },
}
