from django.db.models import Q
from rest_framework.authentication import TokenAuthentication
from rest_framework.generics import ListCreateAPIView, RetrieveUpdateDestroyAPIView
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response

from users.permissions import (
    IsAdminOrEmployeeNoDelete,
    IsAdminOrEmployeeReadOnly,
    get_role,
)

from .admin_serializers import AdminCategorySerializer, AdminProductSerializer
from .models import Category, Product


class AdminProductBase:
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAdminUser]
    # JSON aur image wala multipart (FormData) dono chalein
    parser_classes = [JSONParser, MultiPartParser, FormParser]
    serializer_class = AdminProductSerializer


class AdminProductListView(AdminProductBase, ListCreateAPIView):
    permission_classes = [IsAdminOrEmployeeNoDelete]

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
    permission_classes = [IsAdminOrEmployeeNoDelete]

    def update(self, request, *args, **kwargs):
        # Employee sirf stock badal sakta hai, price waghera nahi
        if get_role(request.user) == "employee":
            if set(request.data.keys()) - {"stock"}:
                return Response(
                    {"message": "Employee sirf stock badal sakta hai"}, status=403
                )
        return super().update(request, *args, **kwargs)


class AdminCategoryListView(AdminProductBase, ListCreateAPIView):
    serializer_class = AdminCategorySerializer
    permission_classes = [IsAdminOrEmployeeReadOnly]

    def get_queryset(self):
        queryset = Category.objects.order_by("id")

        search = self.request.query_params.get("search", "").strip()
        if search:
            queryset = queryset.filter(Q(name__icontains=search) | Q(slug__icontains=search))

        kind = self.request.query_params.get("type")
        if kind == "main":
            queryset = queryset.filter(parent=None)
        elif kind == "sub":
            queryset = queryset.filter(parent__isnull=False)

        if self.request.query_params.get("featured") == "true":
            queryset = queryset.filter(is_featured=True)

        return queryset


class AdminCategoryDetailView(AdminProductBase, RetrieveUpdateDestroyAPIView):
    serializer_class = AdminCategorySerializer
    permission_classes = [IsAdminOrEmployeeReadOnly]
    queryset = Category.objects.all()

    def destroy(self, request, *args, **kwargs):
        category = self.get_object()
        # Category ya us ki subcategories me products hon to hatane nahi dena
        has_products = Product.objects.filter(
            Q(category=category) | Q(category__parent=category)
        ).exists()
        if has_products:
            return Response(
                {"message": "Is category me products hain, pehle unhein hatao ya doosri category me daalo"},
                status=400,
            )
        return super().destroy(request, *args, **kwargs)