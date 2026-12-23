from django.conf import settings
from django.db import models

from organizations.models import TenantModel


class Report(TenantModel):
    class Type(models.TextChoices):
        BY_MEMBER = "by_member", "Par membre (étudiant / employé)"
        BY_GROUP = "by_group", "Par classe / service"
        BY_SCHEDULE = "by_schedule", "Par séance / horaire"
        LATENESS = "lateness", "Retards"
        ABSENCES = "absences", "Absences"
        OVERTIME = "overtime", "Heures supplémentaires"  # mode entreprise
        SUMMARY = "summary", "Synthèse globale"

    class Format(models.TextChoices):
        PDF = "pdf", "PDF"
        XLSX = "xlsx", "Excel"
        CSV = "csv", "CSV"

    class Status(models.TextChoices):
        PENDING = "pending", "En attente"
        PROCESSING = "processing", "En cours"
        DONE = "done", "Terminé"
        FAILED = "failed", "Échec"

    title = models.CharField(max_length=200)
    report_type = models.CharField(max_length=20, choices=Type.choices)
    file_format = models.CharField(
        max_length=10, choices=Format.choices, default=Format.PDF
    )

    # Période couverte
    date_from = models.DateField()
    date_to = models.DateField()

    # Filtres optionnels
    member = models.ForeignKey(
        "members.Member", null=True, blank=True,
        on_delete=models.SET_NULL, related_name="+",
    )
    department = models.ForeignKey(
        "members.Department", null=True, blank=True,
        on_delete=models.SET_NULL, related_name="+",
    )
    extra_filters = models.JSONField(default=dict, blank=True)

    # Résultat
    status = models.CharField(
        max_length=12, choices=Status.choices, default=Status.PENDING
    )
    file = models.FileField(upload_to="reports/%Y/%m/", null=True, blank=True)
    error_message = models.TextField(blank=True)

    generated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True,
        on_delete=models.SET_NULL, related_name="generated_reports",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["organization", "report_type", "-created_at"]),
        ]

    def __str__(self):
        return f"{self.title} ({self.date_from} → {self.date_to})"


class ScheduledReport(TenantModel):
    """Rapport généré automatiquement à intervalle régulier."""

    class Frequency(models.TextChoices):
        DAILY = "daily", "Quotidien"
        WEEKLY = "weekly", "Hebdomadaire"
        MONTHLY = "monthly", "Mensuel"

    title = models.CharField(max_length=200)
    report_type = models.CharField(max_length=20, choices=Report.Type.choices)
    file_format = models.CharField(
        max_length=10, choices=Report.Format.choices, default=Report.Format.PDF
    )
    frequency = models.CharField(max_length=10, choices=Frequency.choices)
    department = models.ForeignKey(
        "members.Department", null=True, blank=True,
        on_delete=models.SET_NULL, related_name="+",
    )
    recipients = models.ManyToManyField(
        settings.AUTH_USER_MODEL, blank=True, related_name="+"
    )
    is_active = models.BooleanField(default=True)
    last_run_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.title} ({self.get_frequency_display()})"