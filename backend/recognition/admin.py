from django.contrib import admin
from .models import FaceEmbedding, Kiosk, UnrecognizedAttempt


@admin.register(Kiosk)
class KioskAdmin(admin.ModelAdmin):
    list_display = ("name", "location", "organization", "is_active", "last_seen")
    list_filter = ("organization", "is_active")
    readonly_fields = ("api_key",)  # visible pour la démo, non modifiable


@admin.register(FaceEmbedding)
class FaceEmbeddingAdmin(admin.ModelAdmin):
    list_display = ("member", "model_name", "detector_backend", "is_active", "created_at")
    list_filter = ("model_name", "is_active")
    exclude = ("vector",)  # inutile à afficher : 512 nombres

# les gabarits se créent via l'API d'inscription
    def has_add_permission(self, request):
        return False


@admin.register(UnrecognizedAttempt)
class UnrecognizedAttemptAdmin(admin.ModelAdmin):
    list_display = ("kiosk", "timestamp", "best_distance", "closest_member", "is_resolved")
    list_filter = ("is_resolved", "kiosk")