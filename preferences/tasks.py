import logging

from celery import shared_task
from django.conf import settings
from django.contrib.auth import get_user_model
from django.utils import timezone

from .models import PendingNotification

logger = logging.getLogger(__name__)

User = get_user_model()


def _check_should_send(user, channel):
    """Check whether we should send a notification to this user on this channel.

    Verifies both system-level channel configuration and user preferences.
    """
    # Check system-level channel config
    channel_config = settings.NOTIFICATION_CHANNELS.get(channel, {})
    if not channel_config.get("enabled", False):
        return False

    # Check user preferences
    try:
        prefs = user.notification_preferences
    except User.notification_preferences.RelatedObjectDoesNotExist:
        # No preferences record — default to not sending
        return False

    pref_key_map = {
        "email": "email_alerts",
        "in_app": "in_app_notifications",
        "sms": "sms_alerts",
        "push": "push_notifications",
    }
    pref_key = pref_key_map.get(channel)
    if pref_key is None:
        return False

    return prefs.preferences.get(pref_key, True)


def _dispatch_email(notification):
    """Send an email notification."""
    logger.info(
        "Sending email to user %s: %s",
        notification.user.username,
        notification.subject,
    )
    # In production, this would integrate with an email service
    # (SendGrid, SES, etc.)
    return True


def _dispatch_in_app(notification):
    """Create an in-app notification."""
    logger.info(
        "Creating in-app notification for user %s: %s",
        notification.user.username,
        notification.subject,
    )
    return True


def _dispatch_sms(notification):
    """Send an SMS notification."""
    logger.info(
        "Sending SMS to user %s: %s",
        notification.user.username,
        notification.subject,
    )
    return True


def _dispatch_push(notification):
    """Send a push notification."""
    logger.info(
        "Sending push notification to user %s: %s",
        notification.user.username,
        notification.subject,
    )
    return True


DISPATCHERS = {
    "email": _dispatch_email,
    "in_app": _dispatch_in_app,
    "sms": _dispatch_sms,
    "push": _dispatch_push,
}


@shared_task
def send_pending_notifications():
    """Process all pending notifications and dispatch them through
    the appropriate channels.

    For each pending notification, checks the user's preferences to
    determine if the notification should be sent, skipped, or deferred.
    """
    pending = PendingNotification.objects.filter(status="pending")
    sent_count = 0
    skipped_count = 0
    failed_count = 0

    for notification in pending:
        user = notification.user

        # Check if this user wants notifications on this channel
        if not _check_should_send(user, notification.channel):
            notification.status = "skipped"
            notification.save()
            skipped_count += 1
            continue

        # Dispatch the notification
        dispatcher = DISPATCHERS.get(notification.channel)
        if dispatcher is None:
            logger.warning("No dispatcher for channel: %s", notification.channel)
            notification.status = "failed"
            notification.save()
            failed_count += 1
            continue

        try:
            success = dispatcher(notification)
            if success:
                notification.status = "sent"
                notification.sent_at = timezone.now()
                sent_count += 1
            else:
                notification.status = "failed"
                failed_count += 1
        except Exception:
            logger.exception(
                "Failed to send %s notification to %s",
                notification.channel,
                user.username,
            )
            notification.status = "failed"
            failed_count += 1

        notification.save()

    logger.info(
        "Notification run complete: %d sent, %d skipped, %d failed",
        sent_count,
        skipped_count,
        failed_count,
    )

    return {
        "sent": sent_count,
        "skipped": skipped_count,
        "failed": failed_count,
    }
