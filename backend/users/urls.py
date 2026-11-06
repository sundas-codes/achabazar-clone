from django.urls import path
from rest_framework.authtoken.views import ObtainAuthToken

from .views import RegisterView, LoginView

urlpatterns = [
    path("register/", RegisterView.as_view()),
    path("login/", LoginView.as_view()),
]