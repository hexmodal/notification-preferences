from django.conf import settings
from django.db import models


class NotificationPreferences(models.Model):
    """Stores per-user notification preferences as a flexible JSON document."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notification_preferences",
    )

    # All preferences stored as a single JSON blob for flexibility.
    # Typical keys: email_alerts, in_app_notifications, sms_alerts,
    # push_notifications, weekly_digest, maintenance_alerts
    preferences = models.JSONField(default=dict)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "notification preferences"
        verbose_name_plural = "notification preferences"

    def __str__(self):
        return f"NotificationPreferences for {self.user.username}"

    def get_preference(self, key, default=False):
        """Return a single preference value, defaulting to False."""
        return self.preferences.get(key, default)

    def is_channel_enabled(self, channel):
        """Check if a notification channel is enabled for this user."""
        channel_key_map = {
            "email": "email_alerts",
            "in_app": "in_app_notifications",
            "sms": "sms_alerts",
            "push": "push_notifications",
        }
        pref_key = channel_key_map.get(channel, channel)
        return self.preferences.get(pref_key, False)


class PendingNotification(models.Model):
    """A notification waiting to be sent."""

    CHANNEL_CHOICES = [
        ("email", "Email"),
        ("in_app", "In-App"),
        ("sms", "SMS"),
        ("push", "Push"),
    ]

    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("sent", "Sent"),
        ("failed", "Failed"),
        ("skipped", "Skipped"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="pending_notifications",
    )
    channel = models.CharField(max_length=20, choices=CHANNEL_CHOICES)
    subject = models.CharField(max_length=255)
    body = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)
    sent_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.channel} notification to {self.user.username}: {self.subject}"
