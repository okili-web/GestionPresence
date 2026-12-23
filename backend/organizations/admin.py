from django.contrib import admin
from .models import Organization, Unit

# Register your models here.
@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ("name", "org_type", "slug", "is_active", "created_at")
    prepopulated_fields = {"slug": ("name",)}

@admin.register(Unit)
class UnitAdmin(admin.ModelAdmin):
    list_display = ("name", "kind", "organization", "parent")
    list_filter = ("kind", "organization")

