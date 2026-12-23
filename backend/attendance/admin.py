from django.contrib import admin
from .models import Attendance


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ("member", "direction", "status", "method", "timestamp", "session", "organization")
    list_filter = ("organization", "direction", "status", "method")
    search_fields = ("member__last_name", "member__first_name", "member__code")
    date_hierarchy = "timestamp"