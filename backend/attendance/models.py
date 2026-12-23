from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from organizations.models import TenantModel


class Attendance(TenantModel):
    """Un pointage lié à une séance (université) ou à une journée de travail (entreprise)."""

    class Direction(models.TextChoices):
        IN = "in", "Entrée"
        OUT = "out", "Sortie"

    class Method(models.TextChoices):
        FACE = "face", "Reconnaissance faciale"
        MANUAL = "manual", "Manuel"
        BADGE = "badge", "Badge"

    class Status(models.TextChoices):
        ON_TIME = "on_time", "À l'heure"
        LATE = "late", "En retard"
        EARLY_LEAVE = "early_leave", "Départ anticipé"
        NONE = "none", "-"

    member = models.ForeignKey(
        "members.Member", on_delete=models.CASCADE, related_name="attendances_records"
    )
    session = models.ForeignKey(
        "schedules.Session", on_delete=models.CASCADE,
        null=True, blank=True, related_name="attendances",
    )
    kiosk = models.ForeignKey(
        "recognition.Kiosk", on_delete=models.SET_NULL,
        null=True, blank=True, related_name="attendances",
    )
    timestamp = models.DateTimeField(default=timezone.now)
    direction = models.CharField(max_length=3, choices=Direction.choices, default=Direction.IN)
    method = models.CharField(max_length=10, choices=Method.choices, default=Method.FACE)
    status = models.CharField(max_length=15, choices=Status.choices, default=Status.NONE)
    distance = models.FloatField(
        null=True, blank=True, help_text="Distance faciale du meilleur match (plus bas = plus sûr)"
    )

    class Meta:
        verbose_name = "pointage"
        ordering = ["-timestamp"]
        indexes = [
            models.Index(fields=["organization", "-timestamp"]),
            models.Index(fields=["member", "-timestamp"]),
        ]

    def __str__(self):
        return f"{self.member} - {self.get_direction_display()} - {self.timestamp:%d/%m %H:%M}"

    def clean(self):
        org_id = self.organization_id
        if org_id and self.member_id and self.member.organization_id != org_id:
            raise ValidationError({"member": "Ce membre appartient à une autre organisation."})
        if org_id and self.session_id and self.session.organization_id != org_id:
            raise ValidationError({"session": "Cette séance appartient à une autre organisation."})