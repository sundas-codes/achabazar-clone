from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.authentication import TokenAuthentication
from rest_framework.permissions import BasePermission
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Profile
from .permissions import get_role

User = get_user_model()


class IsAdminRole(BasePermission):
    # Sirf admin (is_staff). Employee ko yahan ijazat nahi
    def has_permission(self, request, view):
        return get_role(request.user) == "admin"


def user_row(user):
    profile = getattr(user, "profile", None)
    if user.is_staff:
        role = "admin"
    elif profile:
        role = profile.role
    else:
        role = "customer"
    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "phone": profile.phone if profile else "",
        "role": role,
        "joined": user.date_joined.isoformat(),
    }


class AdminUserListView(APIView):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAdminRole]

    def get(self, request):
        users = User.objects.select_related("profile").order_by("-date_joined")
        rows = [user_row(u) for u in users]

        # Ginti hamesha sab users ki (filter se pehle)
        counts = {"customer": 0, "employee": 0, "admin": 0}
        for r in rows:
            counts[r["role"]] += 1

        role = request.query_params.get("role", "").strip().lower()
        search = request.query_params.get("search", "").strip().lower()

        if role in counts:
            rows = [r for r in rows if r["role"] == role]
        if search:
            rows = [
                r for r in rows
                if search in r["username"].lower() or search in r["email"].lower()
            ]

        return Response({"counts": counts, "users": rows})


class AdminUserDetailView(APIView):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAdminRole]

    def patch(self, request, pk):
        try:
            user = User.objects.select_related("profile").get(pk=pk)
        except User.DoesNotExist:
            return Response(
                {"message": "User not found."}, status=status.HTTP_404_NOT_FOUND
            )

        if user.pk == request.user.pk:
            return Response(
                {"message": "You cannot change your own role."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if user.is_staff:
            return Response(
                {"message": "Admin role cannot be changed here."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        role = request.data.get("role")
        if role not in ("customer", "employee"):
            return Response(
                {"message": "Role must be 'customer' or 'employee'."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        profile, _ = Profile.objects.get_or_create(user=user)
        profile.role = role
        profile.save(update_fields=["role"])

        user = User.objects.select_related("profile").get(pk=pk)
        return Response(user_row(user))