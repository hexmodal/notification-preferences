from django.contrib import admin

from .models import NotificationPreferences, PendingNotification


@admin.register(NotificationPreferences)
class NotificationPreferencesAdmin(admin.ModelAdmin):
    list_display = ["user", "created_at"]
    list_filter = ["created_at"]
    search_fields = ["user__username", "user__email"]
    readonly_fields = ["created_at"]


@admin.register(PendingNotification)
class PendingNotificationAdmin(admin.ModelAdmin):
    list_display = ["user", "channel", "subject", "status", "created_at", "sent_at"]
    list_filter = ["channel", "status", "created_at"]
    search_fields = ["user__username", "subject"]
    readonly_fields = ["created_at", "sent_at"]
