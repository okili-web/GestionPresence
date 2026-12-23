from django.contrib import admin
from .models import Schedule, Session


@admin.register(Schedule)
class ScheduleAdmin(admin.ModelAdmin):
    list_display = ("name", "start_time", "end_time", "organization", "parent")
    list_filter = ("organization",)
    filter_horizontal = ("units", "members")


@admin.register(Session)
class SessionAdmin(admin.ModelAdmin):
    list_display = ("title", "kind", "start", "end", "room", "organization")
    list_filter = ("organization", "kind")
    search_fields = ("title", "code")
    filter_horizontal = ("units", "extra_members")