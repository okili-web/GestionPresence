from rest_framework import serializers
from organizations.api import TenantViewSet, TenantSerializer
from organizations.models import Unit
from .models import Department, Member


class UnitSerializer(TenantSerializer):
    tenant_fields = ("parent",)

    class Meta:
        model = Unit
        fields = ["id", "name", "kind", "parent"]


class DepartmentSerializer(TenantSerializer):
    class Meta:
        model = Department
        fields = ["id", "name"]


class MemberSerializer(TenantSerializer):
    tenant_fields = ("department",)

    class Meta:
        model = Member
        fields = ["id", "code", "first_name", "last_name", "email",
                  "kind", "department", "is_active"]

    def validate(self, attrs):
        attrs = super().validate(attrs)
        user = self.context["request"].user
        org = user.organization or (self.instance.organization if self.instance else None)
        kind = attrs.get("kind", getattr(self.instance, "kind", None))
        if org and kind:
            probe = Member(organization=org, kind=kind)
            try:
                probe.clean()
            except Exception as e:
                raise serializers.ValidationError({"kind": e.messages})
        return attrs


class UnitViewSet(TenantViewSet):
    queryset = Unit.objects.all()
    serializer_class = UnitSerializer


class DepartmentViewSet(TenantViewSet):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer


class MemberViewSet(TenantViewSet):
    queryset = Member.objects.select_related("department")
    serializer_class = MemberSerializer
    search_fields = ["first_name", "last_name", "code"]