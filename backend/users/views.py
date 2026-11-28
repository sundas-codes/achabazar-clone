import re

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import default_token_generator
from django.core.exceptions import ValidationError
from django.core.mail import send_mail
from django.core.validators import validate_email
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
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
from .permissions import get_role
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
        "is_staff": user.is_staff,
        "role": get_role(user),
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


class ForgotPasswordView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        email = (request.data.get("email") or "").strip()
        if not email:
            return Response({"message": "Email likho"}, status=400)

        User = get_user_model()
        user = User.objects.filter(email__iexact=email, is_active=True).first()
        if user:
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            token = default_token_generator.make_token(user)
            link = f"{settings.FRONTEND_URL}/reset-password?uid={uid}&token={token}"
            send_mail(
                subject="AchaBazar: password reset",
                message=(
                    "Password badalne ke liye ye link kholo:\n\n"
                    f"{link}\n\n"
                    "Agar aap ne ye nahi manga to is email ko nazar andaz kar do."
                ),
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
            )

        # Hamesha wohi jawab: koi ye pata nahi laga sakta ke email registered hai ya nahi
        return Response(
            {"message": "Agar ye email registered hai to reset ka link bhej diya gaya hai"}
        )


class ResetPasswordView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        uid = request.data.get("uid") or ""
        token = request.data.get("token") or ""
        password = request.data.get("password") or ""

        if len(password) < 6:
            return Response(
                {"message": "Password kam az kam 6 characters ka ho"}, status=400
            )

        User = get_user_model()
        try:
            user = User.objects.get(pk=urlsafe_base64_decode(uid).decode())
        except (User.DoesNotExist, ValueError, TypeError, OverflowError):
            user = None

        if user is None or not default_token_generator.check_token(user, token):
            return Response({"message": "Link galat ya purana ho chuka hai"}, status=400)

        user.set_password(password)
        user.save()
        # Purane login khatam: jis ke paas purana token tha wo ab andar nahi aa sakta
        Token.objects.filter(user=user).delete()
        return Response({"message": "Password badal gaya, ab login karo"})