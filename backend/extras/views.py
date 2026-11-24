from rest_framework.authentication import TokenAuthentication
from rest_framework.generics import ListAPIView, ListCreateAPIView, RetrieveUpdateDestroyAPIView
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import IsAdminUser

from .models import Attribute, Campaign, Coupon, Slider
from .serializers import (
    AttributeSerializer, CampaignSerializer, CouponSerializer, SliderSerializer,
)


class AdminBase:
    # Chaaron ke liye aik jaisi: sirf staff, token se, JSON ya FormData (image)
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAdminUser]
    parser_classes = [JSONParser, MultiPartParser, FormParser]


class AttributeListView(AdminBase, ListCreateAPIView):
    queryset = Attribute.objects.order_by("-id")
    serializer_class = AttributeSerializer


class AttributeDetailView(AdminBase, RetrieveUpdateDestroyAPIView):
    queryset = Attribute.objects.all()
    serializer_class = AttributeSerializer


class CouponListView(AdminBase, ListCreateAPIView):
    queryset = Coupon.objects.order_by("-id")
    serializer_class = CouponSerializer


class CouponDetailView(AdminBase, RetrieveUpdateDestroyAPIView):
    queryset = Coupon.objects.all()
    serializer_class = CouponSerializer


class CampaignListView(AdminBase, ListCreateAPIView):
    queryset = Campaign.objects.order_by("-id")
    serializer_class = CampaignSerializer


class CampaignDetailView(AdminBase, RetrieveUpdateDestroyAPIView):
    queryset = Campaign.objects.all()
    serializer_class = CampaignSerializer


class SliderListView(AdminBase, ListCreateAPIView):
    queryset = Slider.objects.order_by("-id")
    serializer_class = SliderSerializer


class SliderDetailView(AdminBase, RetrieveUpdateDestroyAPIView):
    queryset = Slider.objects.all()
    serializer_class = SliderSerializer


class PublicSliderListView(ListAPIView):
    # Customer ke liye: sirf published sliders, bina login ke
    queryset = Slider.objects.filter(is_published=True).order_by("id")
    serializer_class = SliderSerializer