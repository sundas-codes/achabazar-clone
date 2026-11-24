from django.urls import path

from .views import PublicCampaignView

urlpatterns = [
    path("active/", PublicCampaignView.as_view()),
]