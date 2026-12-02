from django.urls import path
from .views import OrderCancelView, OrderCreateView, OrderTrackView

urlpatterns = [
    path("", OrderCreateView.as_view()),
    path("track/", OrderTrackView.as_view()),
    path("<str:order_ref>/cancel/", OrderCancelView.as_view()),
]