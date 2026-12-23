from rest_framework import serializers

from organizations.api import TenantViewSet
from .models import Schedule, Session


class OrgCheckedSerializer(serializers.ModelSerializer):
    """Vérifie que tous les objets liés appartiennent à l'organisation de l'utilisateur."""
    single_fields = ()   # ForeignKey
    multi_fields = ()    # ManyToMany

    def validate(self, attrs):
        user = self.context["request"].user
        org = user.organization or (self.instance.organization if self.instance else None)
        if org is not None:
            for name in self.single_fields:
                obj = attrs.get(name)
                if obj is not None and obj.organization_id != org.id:
                    raise serializers.ValidationError(
                        {name: "Cet élément appartient à une autre organisation."}
                    )
            for name in self.multi_fields:
                for obj in attrs.get(name, []):
                    if obj.organization_id != org.id:
                        raise serializers.ValidationError(
                            {name: "Un élément appartient à une autre organisation."}
                        )
        return attrs


class ScheduleSerializer(OrgCheckedSerializer):
    single_fields = ("parent",)
    multi_fields = ("units", "members")

    class Meta:
        model = Schedule
        fields = ["id", "name", "parent", "start_time", "end_time", "weekdays",
                  "late_tolerance_minutes", "units", "members",
                  "valid_from", "valid_until"]

    def validate_weekdays(self, value):
        if not all(isinstance(d, int) and 1 <= d <= 7 for d in value):
            raise serializers.ValidationError("Les jours doivent être des entiers de 1 à 7.")
        return value


class SessionSerializer(OrgCheckedSerializer):
    single_fields = ("host", "kiosk")
    multi_fields = ("units", "extra_members")

    class Meta:
        model = Session
        fields = ["id", "kind", "title", "code", "units", "extra_members", "host",
                  "room", "kiosk", "start", "end", "late_tolerance_minutes"]

    def validate(self, attrs):
        attrs = super().validate(attrs)
        start = attrs.get("start", getattr(self.instance, "start", None))
        end = attrs.get("end", getattr(self.instance, "end", None))
        if start and end and end <= start:
            raise serializers.ValidationError({"end": "La fin doit être après le début."})
        return attrs


class ScheduleViewSet(TenantViewSet):
    queryset = Schedule.objects.prefetch_related("units", "members")
    serializer_class = ScheduleSerializer


class SessionViewSet(TenantViewSet):
    queryset = Session.objects.prefetch_related("units", "extra_members")
    serializer_class = SessionSerializer