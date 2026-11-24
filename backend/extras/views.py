
from django.utils import timezone
from rest_framework.authentication import TokenAuthentication
from rest_framework.generics import ListAPIView, ListCreateAPIView, RetrieveUpdateDestroyAPIView
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import IsAdminUser
from decimal import Decimal, InvalidOperation
from rest_framework.views import APIView
from rest_framework.response import Response
from .coupon_utils import check_coupon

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


class CouponApplyView(APIView):
    # Bina login ke chalta hai: cart page par customer code lagata hai
    authentication_classes = []

    def post(self, request):
        try:
            subtotal = Decimal(str(request.data.get("subtotal", 0)))
        except InvalidOperation:
            return Response({"message": "subtotal galat hai"}, status=400)

        coupon, discount, error = check_coupon(request.data.get("code"), subtotal)
        if error:
            return Response({"message": error}, status=400)

        return Response({
            "code": coupon.code,
            "percent": coupon.discount,
            "discount": float(discount),
            "total": float(subtotal - discount),
        })


class PublicCampaignView(APIView):
    # Bina login ke: home page par aaj ki chalti hui campaign
    authentication_classes = []

    def get(self, request):
        today = timezone.localdate()
        campaign = (
            Campaign.objects.filter(
                is_published=True,
                start_date__lte=today,
                end_date__gte=today,
            )
            .order_by("end_date")
            .first()
        )
        if campaign is None:
            return Response({"campaign": None})

        return Response({
            "campaign": {
                "id": campaign.id,
                "name": campaign.name,
                "discount": campaign.discount,
                "start_date": campaign.start_date,
                "end_date": campaign.end_date,
            }
        })