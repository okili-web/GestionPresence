from django.core.exceptions import ValidationError
from django.db import models

from organizations.models import Organization, TenantModel


class Department(TenantModel):
    name = models.CharField(max_length=150)

    class Meta:
        unique_together = ("organization", "name")

    def __str__(self):
        return self.name


class Member(TenantModel):
    class Kind(models.TextChoices):
        STUDENT = "student", "Étudiant"
        TEACHER = "teacher", "Enseignant"
        EMPLOYEE = "employee", "Employé"
        MANAGER = "manager", "Responsable"

    # Rôles réservés à chaque type d'organisation
    UNIVERSITY_ONLY = {Kind.STUDENT, Kind.TEACHER}
    COMPANY_ONLY = {Kind.EMPLOYEE, Kind.MANAGER}

    code = models.CharField(max_length=50)  # matricule
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    kind = models.CharField(max_length=20, choices=Kind.choices)
    email = models.EmailField(blank=True)
    department = models.ForeignKey(
        Department, null=True, blank=True, on_delete=models.SET_NULL
    )
    is_active = models.BooleanField(default=True)
    units = models.ManyToManyField(
        "organizations.Unit", blank=True, related_name="members"
    )
    class Meta:
        unique_together = ("organization", "code")

    def clean(self):
        org_type = self.organization.org_type
        if org_type == Organization.Type.COMPANY and self.kind in self.UNIVERSITY_ONLY:
            raise ValidationError("Ce type de membre n'existe pas en entreprise.")
        if org_type == Organization.Type.UNIVERSITY and self.kind in self.COMPANY_ONLY:
            raise ValidationError("Ce type de membre n'existe pas en université.")

    def __str__(self):
        return f"{self.last_name} {self.first_name}"