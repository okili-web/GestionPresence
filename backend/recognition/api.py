from datetime import timedelta

from django.conf import settings
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.parsers import MultiPartParser
from rest_framework.permissions import BasePermission
from rest_framework.response import Response
from rest_framework.views import APIView

from attendance.models import Attendance
from attendance.rules import compute_status
from members.models import Member
from schedules.models import Session
from . import services
from .models import FaceEmbedding, Kiosk, UnrecognizedAttempt


class KioskAuthentication(BaseAuthentication):
    """La borne s'identifie avec l'en-tête X-Kiosk-Key."""

    def authenticate(self, request):
        key = request.headers.get("X-Kiosk-Key")
        if not key:
            return None
        try:
            kiosk = Kiosk.objects.select_related("organization").get(api_key=key, is_active=True)
        except Kiosk.DoesNotExist:
            raise AuthenticationFailed("Clé de borne invalide.")
        return (None, kiosk)


class IsKiosk(BasePermission):
    def has_permission(self, request, view):
        return isinstance(request.auth, Kiosk)


class RecognizeView(APIView):
    authentication_classes = [KioskAuthentication]
    permission_classes = [IsKiosk]
    parser_classes = [MultiPartParser]

    def post(self, request):
        kiosk = request.auth
        file = request.FILES.get("image")
        if not file:
            return Response({"detail": "Champ 'image' manquant."}, status=400)

        kiosk.last_seen = timezone.now()
        kiosk.save(update_fields=["last_seen"])

        try:
            embedding = services.compute_embedding(services.image_to_array(file))
        except ValueError:
            return Response({"recognized": False, "reason": "no_face"})

        member, distance = services.best_match(embedding, kiosk.organization)
        threshold = getattr(settings, "FACE_MATCH_THRESHOLD", 0.5)
        if member is None or distance > threshold:
            UnrecognizedAttempt.objects.create(
                kiosk=kiosk, best_distance=distance, closest_member=member
            )
            return Response({"recognized": False, "reason": "unknown"})

        now = timezone.now()
        name = f"{member.first_name} {member.last_name}"

        # Anti-doublon : on ignore un second passage dans la minute
        last = Attendance.objects.filter(member=member).order_by("-timestamp").first()
        if last and (now - last.timestamp).total_seconds() < 60:
            return Response({"recognized": True, "duplicate": True, "member": name})

        session = Session.objects.filter(kiosk=kiosk, start__lte=now, end__gte=now).first()

        if session:
            direction=Attendance.Direction.IN
        else:
            today=Attendance.objects.filter(
                member=member, timestamp__date=timezone.localdate()
            ).order_by("-timestamp").first()
            direction=(
                Attendance.Direction.OUT
                if today and today.direction==Attendance.Direction.IN
                else Attendance.Direction.IN
            )
        status=compute_status(member, now, direction, session)

        Attendance.objects.create(
            organization=kiosk.organization, member=member, session=session,
            kiosk=kiosk, timestamp=now, direction=direction,
            method=Attendance.Method.FACE, status=status, distance=distance,
        )
        return Response({
            "recognized": True, "member": name,
            "direction": direction, "status": status,
            "session": session.title if session else None,
        })


class EnrollFaceView(APIView):
    """Enregistre le visage d'un membre (utilisateur connecté de la même organisation)."""
    parser_classes = [MultiPartParser]

    def post(self, request, pk):
        qs = Member.objects.all()
        if not request.user.is_superuser:
            qs = qs.filter(organization_id=request.user.organization_id)
        member = get_object_or_404(qs, pk=pk)

        file = request.FILES.get("image")
        if not file:
            return Response({"detail": "Champ 'image' manquant."}, status=400)
        try:
            embedding = services.compute_embedding(services.image_to_array(file))
        except ValueError as e:
            print("DEBUG reconnaissance :", e, flush=True)
            return Response({"recognized": False, "reason": "no_face"})

        FaceEmbedding.objects.create(
            member=member, model_name=services.MODEL_NAME,
            detector_backend=services.DETECTOR, vector=embedding,
        )
        count = member.face_embeddings.filter(is_active=True).count()
        return Response({"member": member.id, "templates": count}, status=201)