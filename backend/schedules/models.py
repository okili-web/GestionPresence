from django.core.exceptions import ValidationError
from django.db import models


class Schedule(models.Model):
    """Horaire récurrent : horaires de bureau (entreprise) ou horaires du personnel (université)."""

    organization = models.ForeignKey("organizations.Organization", on_delete=models.CASCADE, related_name="schedules")
    name = models.CharField("nom", max_length=100, help_text="Ex. Horaires bureau, Équipe de nuit")
    parent = models.ForeignKey("self", on_delete=models.CASCADE, null=True, blank=True, related_name="children")
    start_time = models.TimeField("début")
    end_time = models.TimeField("fin")
    weekdays = models.JSONField("jours", default=list, help_text="1 = lundi … 7 = dimanche, ex. [1,2,3,4,5]")
    late_tolerance_minutes = models.PositiveSmallIntegerField(
        null=True, blank=True, help_text="Vide = tolérance de l'organisation"
    )
    units = models.ManyToManyField("organizations.Unit", blank=True, related_name="schedules")
    members = models.ManyToManyField(
        "members.Member", blank=True, related_name="schedules", help_text="Exceptions individuelles"
    )
    valid_from = models.DateField(null=True, blank=True)
    valid_until = models.DateField(null=True, blank=True)

    class Meta:
        verbose_name = "horaire"

    def __str__(self):
        return f"{self.name} ({self.start_time:%H:%M}-{self.end_time:%H:%M})"


class Session(models.Model):
    """Créneau ponctuel où l'on fait l'appel : un cours (université) ou une réunion / formation (entreprise)."""

    class Kind(models.TextChoices):
        COURS = "cours", "Cours magistral"
        TD = "td", "TD"
        TP = "tp", "TP"
        EXAMEN = "examen", "Examen"
        REUNION = "reunion", "Réunion"
        FORMATION = "formation", "Formation"

    organization = models.ForeignKey("organizations.Organization", on_delete=models.CASCADE, related_name="sessions")
    kind = models.CharField("type", max_length=20, choices=Kind.choices)
    title = models.CharField("intitulé", max_length=200, help_text="Ex. Algorithmique 2, Réunion commerciale")
    code = models.CharField("code UE / matière", max_length=30, blank=True)
    units = models.ManyToManyField(
        "organizations.Unit", related_name="sessions",
        help_text="Promotions / groupes ou services concernés",
    )
    extra_members = models.ManyToManyField("members.Member", blank=True, related_name="invited_sessions")
    host = models.ForeignKey(
        "members.Member", on_delete=models.SET_NULL, null=True, blank=True,
        related_name="hosted_sessions", help_text="Enseignant ou animateur",
    )
    room = models.CharField("salle", max_length=100, blank=True)
    kiosk = models.ForeignKey(
        "recognition.Kiosk", on_delete=models.SET_NULL, null=True, blank=True,
        related_name="sessions", help_text="Borne / caméra de la salle",
    )
    start = models.DateTimeField("début")
    end = models.DateTimeField("fin")
    late_tolerance_minutes = models.PositiveSmallIntegerField(null=True, blank=True)

    class Meta:
        verbose_name = "séance"
        ordering = ["-start"]

    def __str__(self):
        return f"{self.title} – {self.start:%d/%m %H:%M}"

    def clean(self):
        if self.start and self.end and self.end <= self.start:
            raise ValidationError({"end": "La fin doit être après le début."})