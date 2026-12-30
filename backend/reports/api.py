from datetime import timedelta

from django.utils import timezone
from rest_framework.decorators import api_view
from rest_framework.response import Response

from attendance.models import Attendance
from members.models import Member


@api_view(["GET"])
def dashboard(request):
    org = request.user.organization
    if org is None:
        return Response({"detail": "Aucune organisation."}, status=400)

    today = timezone.localdate()
    total = Member.objects.filter(organization=org, is_active=True).count()

    def entries(day):
        return Attendance.objects.filter(
            organization=org, direction=Attendance.Direction.IN, timestamp__date=day
        )

    t = entries(today)
    present = t.values("member_id").distinct().count()
    late = t.filter(status=Attendance.Status.LATE).values("member_id").distinct().count()

    days = []
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        e = entries(d)
        days.append({
            "date": d.isoformat(),
            "present": e.values("member_id").distinct().count(),
            "late": e.filter(status=Attendance.Status.LATE).values("member_id").distinct().count(),
        })

    recent = [
        {
            "id": a.id,
            "member": str(a.member),
            "direction": a.direction,
            "status": a.status,
            "time": timezone.localtime(a.timestamp).isoformat(),
        }
        for a in Attendance.objects.filter(organization=org).select_related("member")[:10]
    ]

    return Response({
        "total": total, "present": present, "late": late,
        "absent": max(total - present, 0),
        "days": days, "recent": recent,
    })