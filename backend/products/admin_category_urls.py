from django.urls import path

from .admin_views import AdminCategoryListView, AdminCategoryDetailView

urlpatterns = [
    path("", AdminCategoryListView.as_view()),
    path("<int:pk>/", AdminCategoryDetailView.as_view()),
]