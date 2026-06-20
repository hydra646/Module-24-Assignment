from rest_framework.permissions import BasePermission, SAFE_METHODS


class RolePermission(BasePermission):
    allowed_roles = set()

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        return bool(user.is_staff or getattr(user, "role", None) in self.allowed_roles)


class IsAdminOrReceptionist(RolePermission):
    allowed_roles = {"admin", "receptionist"}


class IsAdminOrDoctor(RolePermission):
    allowed_roles = {"admin", "doctor"}


class IsDoctor(RolePermission):
    allowed_roles = {"doctor"}


class IsPatient(RolePermission):
    allowed_roles = {"patient"}


class ReadOnlyOrRole(RolePermission):
    allowed_roles = set()

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        return super().has_permission(request, view)


class IsOwnerOrStaff(BasePermission):
    def has_object_permission(self, request, view, obj):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        return bool(user.is_staff or getattr(obj, "user", None) == user)
