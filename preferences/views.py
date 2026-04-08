import logging

from django.conf import settings
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import NotificationPreferences, PendingNotification
from .serializers import NotificationPreferencesSerializer, PendingNotificationSerializer

logger = logging.getLogger(__name__)


def should_notify_user(preferences_record, channel):
    """Determine whether a notification should be sent for a given channel.

    Checks both the global channel config and the user's preferences.
    """
    channel_config = settings.NOTIFICATION_CHANNELS.get(channel, {})
    if not channel_config.get("enabled", False):
        return False

    # Check user-level preference
    channel_pref_map = {
        "email": "email_alerts",
        "sms": "sms_alerts",
        "push": "push_notifications",
        "in_app": "in_app_notifications",
    }
    pref_key = channel_pref_map.get(channel)
    if pref_key and not preferences_record.preferences.get(pref_key, False):
        return False

    return True


class NotificationPreferencesViewSet(viewsets.ModelViewSet):
    """
    API endpoint for managing user notification preferences.

    Supports CRUD operations on notification preference records.
    """

    queryset = NotificationPreferences.objects.all()
    serializer_class = NotificationPreferencesSerializer

    @action(detail=True, methods=["post"])
    def preview(self, request, pk=None):
        """Preview which notification channels are active for this user.

        Returns a summary of which channels would receive notifications
        based on the user's current preferences and system configuration.
        """
        prefs = self.get_object()
        preview_data = {}

        for channel in ["email", "in_app", "sms", "push"]:
            preview_data[channel] = {
                "enabled": should_notify_user(prefs, channel),
                "preference_key": {
                    "email": "email_alerts",
                    "sms": "sms_alerts",
                    "push": "push_notifications",
                    "in_app": "in_app_notifications",
                }.get(channel),
            }

        return Response(
            {
                "user": prefs.user_id,
                "channels": preview_data,
            }
        )


class PendingNotificationViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint for viewing pending notifications.

    Read-only: notifications are created by the system, not by API clients.
    """

    queryset = PendingNotification.objects.all()
    serializer_class = PendingNotificationSerializer
    filterset_fields = ["user", "channel", "status"]
