from django.urls import path

from .views import AdminOrderListView, AdminOrderDetailView

urlpatterns = [
    path("", AdminOrderListView.as_view()),
    path("<int:order_id>/", AdminOrderDetailView.as_view()),
]