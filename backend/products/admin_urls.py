from django.urls import path

from .admin_views import AdminProductListView, AdminProductDetailView

urlpatterns = [
    path("", AdminProductListView.as_view()),
    path("<int:pk>/", AdminProductDetailView.as_view()),
]