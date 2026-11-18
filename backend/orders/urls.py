from django.urls import path
from .views import OrderCreateView,  OrderTrackView

urlpatterns = [
    path("", OrderCreateView.as_view()),
    path("track/", OrderTrackView.as_view()),
]