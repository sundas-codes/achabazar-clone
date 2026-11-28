from rest_framework.permissions import SAFE_METHODS, BasePermission

from .models import Profile


def get_role(user):
    if not user or not user.is_authenticated:
        return None
    if user.is_staff:
        return "admin"
    role = Profile.objects.filter(user=user).values_list("role", flat=True).first()
    return role or "customer"


class IsAdminOrEmployee(BasePermission):
    # Dashboard aur orders: admin aur employee dono
    def has_permission(self, request, view):
        return get_role(request.user) in ("admin", "employee")


class IsAdminOrEmployeeNoDelete(BasePermission):
    # Products: admin sab kuch, employee delete ke ilawa sab
    def has_permission(self, request, view):
        role = get_role(request.user)
        if role == "admin":
            return True
        return role == "employee" and request.method != "DELETE"


class IsAdminOrEmployeeReadOnly(BasePermission):
    # Categories: admin sab kuch, employee sirf dekh sakta hai (product form ke dropdown ke liye)
    def has_permission(self, request, view):
        role = get_role(request.user)
        if role == "admin":
            return True
        return role == "employee" and request.method in SAFE_METHODS