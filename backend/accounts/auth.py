from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.views import TokenObtainPairView

from .permissions import is_admin


class AdminTokenSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        data = super().validate(attrs)
        if not is_admin(self.user):
            raise serializers.ValidationError("Accès réservé aux administrateurs.")
        return data


class AdminTokenView(TokenObtainPairView):
    serializer_class = AdminTokenSerializer