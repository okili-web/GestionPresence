from rest_framework import serializers, viewsets
from rest_framework.permissions import IsAuthenticated


class TenantViewSet(viewsets.ModelViewSet):
    """Filtre automatiquement par organisation de l'utilisateur connecté."""
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if user.is_superuser:
            return qs  # le propriétaire de la plateforme voit tout
        if user.organization_id is None:
            return qs.none()
        return qs.filter(organization=user.organization)

    def perform_create(self, serializer):
        user = self.request.user
        if user.organization_id:
            serializer.save(organization=user.organization)
        else:
            serializer.save()  # superuser : doit fournir "organization"


class TenantSerializer(serializers.ModelSerializer):
    """Vérifie que les objets liés appartiennent à la même organisation."""
    tenant_fields = ()  # champs de relation à contrôler

    def _org(self):
        user = self.context["request"].user
        if user.organization_id:
            return user.organization
        if self.instance is not None:
            return self.instance.organization
        return self.initial_data and self.validated_org

    def validate(self, attrs):
        request = self.context["request"]
        org = request.user.organization or attrs.get("organization") or (
            self.instance.organization if self.instance else None
        )
        for name in self.tenant_fields:
            obj = attrs.get(name)
            if obj is not None and org is not None and obj.organization_id != org.id:
                raise serializers.ValidationError(
                    {name: "Cet élément appartient à une autre organisation."}
                )
        return attrs