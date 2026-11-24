from rest_framework.authentication import TokenAuthentication
from rest_framework.generics import ListCreateAPIView, RetrieveUpdateDestroyAPIView
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import IsAdminUser

from .admin_serializers import AdminProductSerializer
from .models import Product


class AdminProductBase:
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAdminUser]
    # JSON aur image wala multipart (FormData) dono chalein
    parser_classes = [JSONParser, MultiPartParser, FormParser]
    serializer_class = AdminProductSerializer


class AdminProductListView(AdminProductBase, ListCreateAPIView):
    def get_queryset(self):
        # Admin ko saare products dikhte hain (unpublished bhi)
        queryset = Product.objects.select_related("category").order_by("-id")

        search = self.request.query_params.get("search", "").strip()
        if search:
            queryset = queryset.filter(name__icontains=search)

        category = self.request.query_params.get("category")
        if category:
            queryset = queryset.filter(category_id=category)

        stock = self.request.query_params.get("stock")
        if stock == "in":
            queryset = queryset.filter(stock__gt=0)
        elif stock == "out":
            queryset = queryset.filter(stock=0)

        return queryset


class AdminProductDetailView(AdminProductBase, RetrieveUpdateDestroyAPIView):
    queryset = Product.objects.select_related("category")