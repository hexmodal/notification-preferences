from rest_framework import serializers

from .models import NotificationPreferences, PendingNotification


class NotificationPreferencesSerializer(serializers.ModelSerializer):
    class Meta:
        model = NotificationPreferences
        fields = ["id", "user", "preferences", "created_at"]
        read_only_fields = ["id", "created_at"]

    def update(self, instance, validated_data):
        """Update preference record with the provided data."""
        # Apply the incoming preferences to the instance
        if "preferences" in validated_data:
            instance.preferences = validated_data["preferences"]

        if "user" in validated_data:
            instance.user = validated_data["user"]

        instance.save()
        return instance


class PendingNotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = PendingNotification
        fields = ["id", "user", "channel", "subject", "body", "status", "created_at", "sent_at"]
        read_only_fields = ["id", "created_at", "sent_at"]
