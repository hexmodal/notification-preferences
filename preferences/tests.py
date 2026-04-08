from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from .models import NotificationPreferences, PendingNotification
from .tasks import send_pending_notifications

User = get_user_model()


class NotificationPreferencesModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password="testpass123",
        )
        self.prefs = NotificationPreferences.objects.create(
            user=self.user,
            preferences={
                "email_alerts": True,
                "in_app_notifications": True,
                "sms_alerts": False,
                "push_notifications": True,
            },
        )

    def test_get_preference_existing(self):
        self.assertTrue(self.prefs.get_preference("email_alerts"))

    def test_get_preference_missing(self):
        self.assertFalse(self.prefs.get_preference("nonexistent_pref"))

    def test_is_channel_enabled(self):
        self.assertTrue(self.prefs.is_channel_enabled("email"))
        self.assertFalse(self.prefs.is_channel_enabled("sms"))

    def test_str_representation(self):
        self.assertEqual(
            str(self.prefs),
            "NotificationPreferences for testuser",
        )


class NotificationPreferencesAPITest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username="apiuser",
            email="api@example.com",
            password="testpass123",
        )

    def test_create_preferences(self):
        response = self.client.post(
            "/api/preferences/",
            {
                "user": self.user.id,
                "preferences": {
                    "email_alerts": True,
                    "in_app_notifications": False,
                },
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(
            response.data["preferences"]["email_alerts"],
            True,
        )

    def test_retrieve_preferences(self):
        prefs = NotificationPreferences.objects.create(
            user=self.user,
            preferences={"email_alerts": True},
        )
        response = self.client.get(f"/api/preferences/{prefs.id}/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["preferences"]["email_alerts"], True)

    def test_update_preferences(self):
        prefs = NotificationPreferences.objects.create(
            user=self.user,
            preferences={
                "email_alerts": True,
                "sms_alerts": True,
            },
        )
        response = self.client.patch(
            f"/api/preferences/{prefs.id}/",
            {"preferences": {"email_alerts": False}},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["preferences"]["email_alerts"], False)

    def test_preview_channels(self):
        prefs = NotificationPreferences.objects.create(
            user=self.user,
            preferences={
                "email_alerts": True,
                "in_app_notifications": True,
                "sms_alerts": False,
                "push_notifications": False,
            },
        )
        response = self.client.post(f"/api/preferences/{prefs.id}/preview/")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data["channels"]["email"]["enabled"])
        self.assertFalse(response.data["channels"]["sms"]["enabled"])


class SendNotificationsTaskTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="taskuser",
            email="task@example.com",
            password="testpass123",
        )
        self.prefs = NotificationPreferences.objects.create(
            user=self.user,
            preferences={
                "email_alerts": True,
                "in_app_notifications": True,
                "sms_alerts": False,
                "push_notifications": True,
            },
        )

    def test_send_enabled_notification(self):
        notification = PendingNotification.objects.create(
            user=self.user,
            channel="email",
            subject="Test Email",
            body="This is a test email notification.",
        )
        result = send_pending_notifications()
        notification.refresh_from_db()
        self.assertEqual(notification.status, "sent")
        self.assertEqual(result["sent"], 1)

    def test_skip_disabled_notification(self):
        notification = PendingNotification.objects.create(
            user=self.user,
            channel="sms",
            subject="Test SMS",
            body="This is a test SMS notification.",
        )
        result = send_pending_notifications()
        notification.refresh_from_db()
        self.assertEqual(notification.status, "skipped")
        self.assertEqual(result["skipped"], 1)

    def test_no_preferences_skips_notification(self):
        user2 = User.objects.create_user(
            username="noprefsuser",
            email="noprefs@example.com",
            password="testpass123",
        )
        notification = PendingNotification.objects.create(
            user=user2,
            channel="email",
            subject="Test Email",
            body="No prefs user notification.",
        )
        result = send_pending_notifications()
        notification.refresh_from_db()
        self.assertEqual(notification.status, "skipped")
