from django.urls import path

from . import views
from orders.admin_dashboard import AdminDashboardView

urlpatterns = [
    path("attributes/", views.AttributeListView.as_view()),
    path("attributes/<int:pk>/", views.AttributeDetailView.as_view()),
    path("coupons/", views.CouponListView.as_view()),
    path("coupons/<int:pk>/", views.CouponDetailView.as_view()),
    path("campaigns/", views.CampaignListView.as_view()),
    path("campaigns/<int:pk>/", views.CampaignDetailView.as_view()),
    path("product-sliders/", views.SliderListView.as_view()),
    path("product-sliders/<int:pk>/", views.SliderDetailView.as_view()),
    path("dashboard/", AdminDashboardView.as_view()),
]