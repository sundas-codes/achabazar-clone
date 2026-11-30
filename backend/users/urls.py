from django.urls import path
from rest_framework.authtoken.views import ObtainAuthToken
from .google_login import GoogleLoginView

from .views import RegisterView, LoginView, MeView, ForgotPasswordView, ResetPasswordView

urlpatterns = [
    path("register/", RegisterView.as_view()),
    path("login/", LoginView.as_view()),
    path("me/", MeView.as_view()),
    path("forgot-password/", ForgotPasswordView.as_view()),
    path("reset-password/", ResetPasswordView.as_view()),
    path("google/", GoogleLoginView.as_view()),
]