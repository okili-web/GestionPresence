from rest_framework import serializers

from organizations.api import TenantViewSet
from schedules.api import OrgCheckedSerializer
from .models import Attendance


class AttendanceSerializer(OrgCheckedSerializer):
    single_fields = ("member", "session", "kiosk")
    member_name = serializers.CharField(source="member.__str__", read_only=True)

    class Meta:
        model = Attendance
        fields = ["id", "member", "member_name", "session", "kiosk", "timestamp",
                  "direction", "method", "status", "distance"]
        read_only_fields = ["distance"]


class AttendanceViewSet(TenantViewSet):
    queryset = Attendance.objects.select_related("member", "session", "kiosk")
    serializer_class = AttendanceSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        p = self.request.query_params
        if p.get("member"):
            qs = qs.filter(member_id=p["member"])
        if p.get("session"):
            qs = qs.filter(session_id=p["session"])
        if p.get("date"):  # format AAAA-MM-JJ
            qs = qs.filter(timestamp__date=p["date"])
        return qs