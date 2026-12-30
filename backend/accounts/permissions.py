from rest_framework.permissions import BasePermission

ADMIN_ROLES = {"admin"}


def is_admin(user):
    return bool(
        user and user.is_authenticated
        and (user.is_superuser or getattr(user, "role", None) in ADMIN_ROLES)
    )


class IsOrgAdmin(BasePermission):
    def has_permission(self, request, view):
        return is_admin(request.user)