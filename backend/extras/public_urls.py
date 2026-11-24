from django.urls import path

from .views import PublicSliderListView

urlpatterns = [
    path("", PublicSliderListView.as_view()),
]