from django.conf import settings
from django.contrib.auth import get_user_model
from google.auth.transport import requests as google_requests
from google.oauth2 import id_token
from rest_framework import status
from rest_framework.authentication import TokenAuthentication
from rest_framework.authtoken.models import Token
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Profile

User = get_user_model()


def unique_username(email):
    # email ke @ se pehle wale hisse se username, agar liya hua ho to number lagao
    base = "".join(c for c in email.split("@")[0] if c.isalnum() or c in "._-")
    base = (base or "user")[:120]
    username = base
    n = 1
    while User.objects.filter(username__iexact=username).exists():
        n += 1
        username = f"{base}{n}"
    return username


class GoogleLoginView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        client_id = settings.GOOGLE_CLIENT_ID
        if not client_id:
            return Response(
                {"message": "Google login is not set up"},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        credential = request.data.get("credential", "")
        if not credential:
            return Response(
                {"message": "Google credential is required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Google se pucho ke ye credential asli hai aur hamari app ke liye hai
        try:
            info = id_token.verify_oauth2_token(
                credential, google_requests.Request(), client_id
            )
        except ValueError:
            return Response(
                {"message": "Google login failed"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        email = (info.get("email") or "").strip().lower()
        if not email or not info.get("email_verified"):
            return Response(
                {"message": "Google email is not verified"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user = User.objects.filter(email__iexact=email).first()
        if user is None:
            # Naya account: hamesha customer, password nahi (sirf Google se login)
            user = User.objects.create_user(
                username=unique_username(email),
                email=email,
            )
            user.first_name = (info.get("name") or "")[:150]
            user.save(update_fields=["first_name"])
            Profile.objects.get_or_create(user=user)

        if not user.is_active:
            return Response(
                {"message": "Account is disabled"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        token, _ = Token.objects.get_or_create(user=user)
        return Response(
            {
                "token": token.key,
                "user": {"id": user.id, "username": user.username, "email": user.email},
            }
        )