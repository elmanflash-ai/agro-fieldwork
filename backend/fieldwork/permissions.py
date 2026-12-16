from rest_framework.permissions import SAFE_METHODS, BasePermission


def get_role(user):
    if user.is_superuser:
        return "admin"
    profile = getattr(user, "profile", None)
    return profile.role if profile else None


class AdminWriteAuthenticatedRead(BasePermission):
    """Справочники: чтение — всем авторизованным, изменение — только администратору."""

    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        return request.method in SAFE_METHODS or get_role(request.user) == "admin"
