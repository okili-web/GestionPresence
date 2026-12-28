from django.contrib import admin
from .models import Department, Member
# Register your models here.

@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ("name", "organization")
    list_filter = ("organization",)

@admin.register(Member)
class MemberAdmin(admin.ModelAdmin):
    list_display = ("first_name", "last_name", "kind", "code", "email", "department")
    list_filter = ("department",)
    search_fields =("last_name", "first_name", "code", "email")
    filter_horizontal = ("units",)