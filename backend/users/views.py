import re

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from rest_framework import status
from rest_framework.authentication import TokenAuthentication
from rest_framework.authtoken.models import Token
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.generics import CreateAPIView
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.settings import api_settings
from rest_framework.views import APIView

from .models import Profile
from .serializers import RegisterSerializer

User = get_user_model()


class RegisterView(CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        token, _ = Token.objects.get_or_create(user=user)
        return Response(
            {"user": serializer.data, "token": token.key},
            status=status.HTTP_201_CREATED,
        )


class LoginView(ObtainAuthToken):
    renderer_classes = api_settings.DEFAULT_RENDERER_CLASSES

    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(
            data=request.data, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        token, _ = Token.objects.get_or_create(user=user)
        return Response(
            {
                "token": token.key,
                "user": {
                    "id": user.id,
                    "username": user.username,
                    "email": user.email,
                },
            }
        )


def user_to_dict(user, request):
    # Purane users ka profile nahi hota, is liye get_or_create (nahi hai to bana do)
    profile, _ = Profile.objects.get_or_create(user=user)
    # build_absolute_uri: image ka poora link banata hai (http://127.0.0.1:8000/media/...)
    image = request.build_absolute_uri(profile.image.url) if profile.image else None
    return {
        "id": user.id,
        "username": user.username,
        "name": user.first_name or user.username,  # naam khali ho to username
        "email": user.email,
        "phone": profile.phone,
        "image": image,
    }


class MeView(APIView):
    authentication_classes = [TokenAuthentication]
    permission_classes = [AllowAny]
    # JSON (name/email/phone) aur multipart (image file) dono chalein
    parser_classes = [JSONParser, MultiPartParser, FormParser]

    def get(self, request):
        if not request.user.is_authenticated:
            return Response({"message": "Login required"}, status=401)
        return Response(user_to_dict(request.user, request))

    def patch(self, request):
        if not request.user.is_authenticated:
            return Response({"message": "Login required"}, status=401)

        user = request.user
        profile, _ = Profile.objects.get_or_create(user=user)
        data = request.data

        # Sirf wohi badlo jo bheja gaya ho
        if "name" in data:
            user.first_name = str(data["name"]).strip()[:150]

        if "email" in data:
            email = str(data["email"]).strip()
            try:
                validate_email(email)
            except ValidationError:
                return Response({"message": "Sahi email likhein"}, status=400)
            # Kisi dusre user ke paas ye email na ho (exclude = apna aap chhor do)
            if User.objects.filter(email__iexact=email).exclude(id=user.id).exists():
                return Response({"message": "This email is already registered"}, status=400)
            user.email = email

        if "phone" in data:
            phone = str(data["phone"]).strip()
            if phone and not re.fullmatch(r"[0-9+\-\s]{10,15}", phone):
                return Response({"message": "Sahi phone number likhein"}, status=400)
            profile.phone = phone

        image = request.FILES.get("image")
        if image:
            if image.content_type not in ["image/jpeg", "image/png", "image/webp"]:
                return Response({"message": "Sirf jpeg, png ya webp image"}, status=400)
            if image.size > 1024 * 1024:
                return Response({"message": "Image 1MB se chhoti honi chahiye"}, status=400)
            profile.image = image
        elif str(data.get("remove_image", "")).lower() == "true":
            profile.image = None

        user.save()
        profile.save()
        return Response(user_to_dict(user, request))