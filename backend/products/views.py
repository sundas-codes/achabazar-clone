from decimal import Decimal, InvalidOperation

from django.db.models import F, Q
from django.db.models.functions import Coalesce
from rest_framework.generics import ListAPIView, RetrieveAPIView

from .models import Category, Product
from .serializers import CategorySerializer, ProductSerializer


def to_decimal(value):
    # text ko number banata hai, galat ho to None
    try:
        return Decimal(value)
    except (InvalidOperation, TypeError):
        return None


class CategoryListView(ListAPIView):
    serializer_class = CategorySerializer

    def get_queryset(self):
        queryset = Category.objects.filter(parent=None).order_by("id")
        if self.request.query_params.get("featured") == "true":
            queryset = queryset.filter(is_featured=True)
        return queryset


class CategoryDetailView(RetrieveAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    lookup_field = "slug"


class ProductListView(ListAPIView):
    serializer_class = ProductSerializer

    def get_queryset(self):
        queryset = Product.objects.filter(is_published=True)

        # category: main category ho to us ki subcategories ke products bhi
        category_id = self.request.query_params.get("category")
        if category_id:
            queryset = queryset.filter(
                Q(category_id=category_id) | Q(category__parent_id=category_id)
            )

        # featured=true: sirf featured products
        featured = self.request.query_params.get("featured")
        if featured == "true":
            queryset = queryset.filter(is_featured=True)

        # search: naam, category ya description me
        search = self.request.query_params.get("search")
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search)
                | Q(category__name__icontains=search)
                | Q(description__icontains=search)
            )

        # discounted=true: sirf wo products jin par sale chal rahi hai
        if self.request.query_params.get("discounted") == "true":
            queryset = queryset.filter(
                discount_price__isnull=False,
                discount_price__lt=F("price"),
            )

        # asal (discount wali) price ki temporary column, filter aur sort dono ke liye
        queryset = queryset.annotate(
            current_price=Coalesce("discount_price", "price")
        )

        # minPrice / maxPrice
        min_price = to_decimal(self.request.query_params.get("minPrice"))
        max_price = to_decimal(self.request.query_params.get("maxPrice"))
        if min_price is not None:
            queryset = queryset.filter(current_price__gte=min_price)
        if max_price is not None:
            queryset = queryset.filter(current_price__lte=max_price)

        # min_rating: kam az kam itni rating wale (5-Star page ke liye min_rating=5)
        min_rating = to_decimal(self.request.query_params.get("min_rating"))
        if min_rating is not None:
            queryset = queryset.filter(rating__gte=min_rating)

        # sort: price-low, price-high, rating, best-selling, newest
        sort_options = {
            "price-low": ("current_price", "id"),
            "price-high": ("-current_price", "id"),
            "rating": ("-rating", "-reviews_count", "id"),
            "best-selling": ("-sold", "id"),
            "newest": ("-created_at", "id"),
        }
        sort = self.request.query_params.get("sort")
        if sort in sort_options:
            queryset = queryset.order_by(*sort_options[sort])

        # limit hamesha sab se aakhir me
        limit = self.request.query_params.get("limit")
        if limit and limit.isdigit():
            queryset = queryset[:int(limit)]
        return queryset


class ProductDetailView(RetrieveAPIView):
    queryset = Product.objects.filter(is_published=True)
    serializer_class = ProductSerializer