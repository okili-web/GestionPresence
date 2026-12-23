from rest_framework.decorators import api_view
from rest_framework.response import Response


@api_view(["GET"])
def me(request):
    u = request.user
    return Response({
        "id": u.id,
        "username": u.username,
        "email": u.email,
        "role": u.role,
        "organization": (
            {"id": u.organization.id, "name": u.organization.name,
             "type": u.organization.org_type}
            if u.organization else None
        ),
    })