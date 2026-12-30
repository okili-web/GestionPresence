from datetime import datetime, timedelta

from django.conf import settings
from django.db.models import Q
from django.utils import timezone

from schedules.models import Schedule
from .models import Attendance

DEFAULT_TOLERANCE = getattr(settings, "DEFAULT_LATE_TOLERANCE_MINUTES", 10)


def schedule_for(member, local_dt):
    """Horaire applicable : exception individuelle d'abord, puis horaire du service."""
    day = local_dt.date()
    qs = Schedule.objects.filter(organization=member.organization).filter(
        Q(valid_from__isnull=True) | Q(valid_from__lte=day),
        Q(valid_until__isnull=True) | Q(valid_until__gte=day),
    )
    candidates = [s for s in qs if local_dt.isoweekday() in (s.weekdays or [])]

    for s in candidates:
        if s.members.filter(pk=member.pk).exists():
            return s
    unit_ids = set(member.units.values_list("id", flat=True))
    for s in candidates:
        if unit_ids & set(s.units.values_list("id", flat=True)):
            return s
    return None


def compute_status(member, now, direction, session=None):
    S = Attendance.Status

    if session:  # université / réunion : le retard se calcule sur la séance
        if direction != Attendance.Direction.IN:
            return S.NONE
        tol = session.late_tolerance_minutes
        if tol is None:
            tol = DEFAULT_TOLERANCE
        return S.LATE if now > session.start + timedelta(minutes=tol) else S.ON_TIME

    local = timezone.localtime(now)
    schedule = schedule_for(member, local)
    if schedule is None:
        return S.NONE

    if direction == Attendance.Direction.IN:
        tol = schedule.late_tolerance_minutes
        if tol is None:
            tol = DEFAULT_TOLERANCE
        limit = (datetime.combine(local.date(), schedule.start_time)
                 + timedelta(minutes=tol)).time()
        return S.LATE if local.time() > limit else S.ON_TIME

    return S.EARLY_LEAVE if local.time() < schedule.end_time else S.ON_TIME