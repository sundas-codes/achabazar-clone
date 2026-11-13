from django.shortcuts import render

# Create your views here.
from decimal import Decimal

from django.db import transaction
from rest_framework import status
from rest_framework.authentication import TokenAuthentication
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from products.models import Product
from .models import Order, OrderItem
from .serializers import OrderCreateSerializer


class OrderCreateView(APIView):
    authentication_classes = [TokenAuthentication]
    permission_classes = [AllowAny]

    def get(self, request):
        if not request.user.is_authenticated:
            return Response(
                {"message": "Login required"},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        orders = Order.objects.filter(user=request.user).order_by("-created_at")
        result = []
        for order in orders:
            result.append(
                {
                    "id": f"AB-{order.id}",
                    "date": order.created_at,
                    "total": float(order.total),
                    "status": order.status,
                    "items": [
                        {
                            "productId": item.product_id,
                            "name": item.product_name,
                            "price": float(item.price),
                            "quantity": item.quantity,
                        }
                        for item in order.items.all()
                    ],
                }
            )
        return Response(result)

    def post(self, request):
        serializer = OrderCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        customer = data["customer"]
        items = data["items"]

        products = Product.objects.in_bulk([item["id"] for item in items])
        for item in items:
            product = products.get(item["id"])
            if product is None:
                return Response(
                    {"message": f"Product {item['id']} not found"},
                    status=status.HTTP_404_NOT_FOUND,
                )
            if (product.discount_price or product.price) is None:
                return Response(
                    {"message": f"Product {product.id} has no price"},
                    status=status.HTTP_400_BAD_REQUEST,
                )

        with transaction.atomic():
            order = Order.objects.create(
                user=request.user if request.user.is_authenticated else None,
                full_name=customer["fullName"],
                email=customer.get("email", ""),
                phone=customer["phone"],
                address=customer["address"],
                city=customer["city"],
                payment_method=data["payment"],
            )
            total = Decimal("0")
            for item in items:
                product = products[item["id"]]
                unit_price = product.discount_price or product.price
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    product_name=product.name,
                    price=unit_price,
                    quantity=item["quantity"],
                )
                total += unit_price * item["quantity"]
            order.total = total
            order.save()

        return Response(
            {
                "id": f"AB-{order.id}",
                "date": order.created_at,
                "total": float(order.total),
                "status": order.status,
            },
            status=status.HTTP_201_CREATED,
        )