import secrets

from django.db import models


def generate_api_key():
    return secrets.token_urlsafe(32)


class Kiosk(models.Model):
    """Borne ou caméra de pointage (hall d'entrée, salle de cours…)."""

    organization = models.ForeignKey("organizations.Organization", on_delete=models.CASCADE, related_name="kiosks")
    name = models.CharField("nom", max_length=100)
    location = models.CharField("emplacement", max_length=150, blank=True)
    api_key = models.CharField(max_length=64, unique=True, default=generate_api_key, editable=False)
    is_active = models.BooleanField(default=True)
    last_seen = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "borne"

    def __str__(self):
        return f"{self.name} ({self.organization})"


class FaceEmbedding(models.Model):
    """Gabarit facial calculé par DeepFace. On ne stocke jamais la photo, seulement le vecteur."""

    member = models.ForeignKey("members.Member", on_delete=models.CASCADE, related_name="face_embeddings")
    model_name = models.CharField(max_length=30, default="ArcFace")
    detector_backend = models.CharField(max_length=30, default="retinaface")
    vector = models.JSONField(help_text="Liste de floats (512 pour ArcFace)")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "gabarit facial"
        indexes = [models.Index(fields=["model_name", "is_active"])]

    def __str__(self):
        return f"Gabarit {self.model_name} de {self.member}"


class UnrecognizedAttempt(models.Model):
    """Visage détecté mais non reconnu : à vérifier par un admin (sans image)."""

    kiosk = models.ForeignKey(Kiosk, on_delete=models.CASCADE, related_name="unrecognized_attempts")
    timestamp = models.DateTimeField(auto_now_add=True)
    best_distance = models.FloatField(null=True, blank=True)
    closest_member = models.ForeignKey("members.Member", on_delete=models.SET_NULL, null=True, blank=True)
    is_resolved = models.BooleanField(default=False)

    class Meta:
        verbose_name = "tentative non reconnue"
        ordering = ["-timestamp"]
