from django.db import models


class Organization(models.Model):
    class Type(models.TextChoices):
        UNIVERSITY = "university", "Établissement universitaire"
        COMPANY = "company", "Entreprise"

    name = models.CharField(max_length=200)
    org_type = models.CharField(max_length=20, choices=Type.choices)
    slug = models.SlugField(unique=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class TenantQuerySet(models.QuerySet):
    def for_org(self, organization):
        return self.filter(organization=organization)


class TenantModel(models.Model):
    """Base de toutes les tables métier : rattachée à une organisation."""
    organization = models.ForeignKey(
        Organization, on_delete=models.CASCADE, related_name="+"
    )

    objects = TenantQuerySet.as_manager()

    class Meta:
        abstract = True

class Unit(TenantModel):
    """Subdivision d'une organisation: classe/filière (université) ou service/département (entreprise)."""

    class Kind(models.TextChoices):
        FACULTY = "faculty", "Faculté/Département universitaire"
        PROGRAM = "program", "Filière"
        SERVICE = "service", "Service"
        CLASS = "class", "Classe"
        TEAM = "team", "Équipe"

    name = models.CharField(max_length=200)
    kind = models.CharField(max_length=20, choices=Kind.choices)
    parent = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="children",
    )

    def __str__(self):
        return self.name