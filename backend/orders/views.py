from decimal import Decimal

from django.db import transaction
from django.db.models import F, Q, Value
from django.db.models.functions import Greatest
from rest_framework import status
from rest_framework.authentication import TokenAuthentication
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.response import Response
from rest_framework.views import APIView
from users.permissions import IsAdminOrEmployee

from extras.coupon_utils import check_coupon
from products.models import Product
from .models import Order, OrderItem
from .serializers import OrderCreateSerializer


def order_to_dict(order):
    return {
        "id": f"AB-{order.id}",
        "date": order.created_at,
        "total": float(order.total),
        "discount": float(order.discount),
        "coupon": order.coupon_code,
        "status": order.status,
        "cancelled_by": order.cancelled_by,
        "payment": order.payment_method,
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


def only_digits(text):
    return "".join(ch for ch in text if ch.isdigit())


def restock_order(order):
    # Cancel hone par stock wapas barhao aur sold kam karo
    # (customer aur admin dono ke cancel me yehi kaam hota hai)
    for item in order.items.all():
        if item.product_id:  # product delete ho chuka ho to chhor do
            Product.objects.filter(id=item.product_id).update(
                stock=F("stock") + item.quantity,
                # Greatest(.., 0): sold kabhi 0 se neeche nahi jata
                sold=Greatest(F("sold") - item.quantity, Value(0)),
            )


class OrderCreateView(APIView):
    authentication_classes = [TokenAuthentication]
    permission_classes = [AllowAny]

    def get(self, request):
        if not request.user.is_authenticated:
            return Response(
                {"message": "Login required"},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        orders = (
            Order.objects.filter(user=request.user)
            .prefetch_related("items")
            .order_by("-created_at")
        )
        return Response([order_to_dict(order) for order in orders])

    def post(self, request):
        serializer = OrderCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        customer = data["customer"]
        items = data["items"]

        products = Product.objects.in_bulk([item["id"] for item in items])

        # har product ki kul mangi hui quantity yaad rakhne ke liye dabba
        needed = {}
        for item in items:
            product = products.get(item["id"])

            # 1. Product maujood nahi? to 404
            if product is None:
                return Response(
                    {"message": f"Product {item['id']} not found"},
                    status=status.HTTP_404_NOT_FOUND,
                )

            # 1b. Product chhupa hua (unpublished) hai? to customer order nahi kar sakta
            if not product.is_published:
                return Response(
                    {"message": f"{product.name} is not available"},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            # 2. Product ki price khali hai? to 400
            if (product.discount_price or product.price) is None:
                return Response(
                    {"message": f"Product {product.id} has no price"},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            # 3. Stock kafi hai? (product do baar aaye to dono quantity jod kar dekho)
            needed[product.id] = needed.get(product.id, 0) + item["quantity"]
            if needed[product.id] > product.stock:
                return Response(
                    {"message": f"Not enough stock for {product.name}"},
                    status=status.HTTP_400_BAD_REQUEST,
                )

        # Subtotal server khud nikalta hai (customer ke bheje total par bharosa nahi)
        subtotal = sum(
            (
                (products[i["id"]].discount_price or products[i["id"]].price) * i["quantity"]
                for i in items
            ),
            Decimal("0"),
        )

        # Coupon: agar customer ne diya hai to server dobara check karta hai
        discount = Decimal("0")
        coupon_code = ""
        code = request.data.get("coupon")
        if code:
            coupon, discount, error = check_coupon(code, subtotal)
            if error:
                return Response({"message": error}, status=status.HTTP_400_BAD_REQUEST)
            coupon_code = coupon.code

        with transaction.atomic():
            order = Order.objects.create(
                user=request.user if request.user.is_authenticated else None,
                full_name=customer["fullName"],
                email=customer.get("email", ""),
                phone=customer["phone"],
                address=customer["address"],
                city=customer["city"],
                payment_method=data["payment"],
                coupon_code=coupon_code,
                discount=discount,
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
                # stock ghatao aur sold badhao (database khud hisab karta hai)
                Product.objects.filter(id=product.id).update(
                    stock=F("stock") - item["quantity"],
                    sold=F("sold") + item["quantity"],
                )

                total += unit_price * item["quantity"]
            order.total = total - discount
            order.save()

        return Response(
            {
                "id": f"AB-{order.id}",
                "date": order.created_at,
                "total": float(order.total),
                "discount": float(order.discount),
                "coupon": order.coupon_code,
                "status": order.status,
                "cancelled_by": order.cancelled_by,
            },
            status=status.HTTP_201_CREATED,
        )


class OrderTrackView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request):
        # 1. URL se id aur phone nikalo
        order_id = request.query_params.get("id", "").strip().upper()
        phone = only_digits(request.query_params.get("phone", ""))

        # 2. Dono sahi shakal me hain? warna 400
        if not order_id.startswith("AB-") or not order_id[3:].isdigit() or not phone:
            return Response(
                {"message": "Order number and phone are required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # 3. Database se order dhoondo
        order = (
            Order.objects.filter(id=int(order_id[3:]))
            .prefetch_related("items")
            .first()
        )

        # 4. Mila nahi ya phone mel nahi khaya? 404
        if order is None or only_digits(order.phone) != phone:
            return Response(
                {"message": "Order not found"},
                status=status.HTTP_404_NOT_FOUND,
            )

        return Response(order_to_dict(order))


class OrderCancelView(APIView):
    # Customer apna pending order khud cancel karta hai
    authentication_classes = [TokenAuthentication]
    permission_classes = [AllowAny]

    def post(self, request, order_ref):
        if not request.user.is_authenticated:
            return Response(
                {"message": "Login required"},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        # "AB-12" se 12 nikalo
        ref = order_ref.strip().upper()
        if not ref.startswith("AB-") or not ref[3:].isdigit():
            return Response(
                {"message": "Order not found"},
                status=status.HTTP_404_NOT_FOUND,
            )

        # Sirf apna order (kisi aur ka ho to 404, taake pata na chale ke wo maujood hai)
        order = Order.objects.filter(id=int(ref[3:]), user=request.user).first()
        if order is None:
            return Response(
                {"message": "Order not found"},
                status=status.HTTP_404_NOT_FOUND,
            )

        if order.status == "cancelled":
            return Response(
                {"message": "This order is already cancelled."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if order.status != "pending":
            return Response(
                {"message": "Only pending orders can be cancelled."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        with transaction.atomic():
            # Sirf tab badlo jab abhi bhi pending ho (do baar dabane par stock do baar wapas na jaye)
            changed = Order.objects.filter(id=order.id, status="pending").update(
                status="cancelled", cancelled_by="customer"
            )
            if changed:
                restock_order(order)

        if not changed:
            return Response(
                {"message": "Only pending orders can be cancelled."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        order.refresh_from_db()
        return Response(order_to_dict(order))


def admin_order_to_dict(order):
    # Admin ko customer ki poori detail chahiye (phone, address), is liye alag function
    return {
        "id": order.id,
        "invoice": f"AB-{order.id}",
        "date": order.created_at,
        "customer": order.full_name,
        "phone": order.phone,
        "email": order.email,
        "address": order.address,
        "city": order.city,
        "payment": order.payment_method,
        "status": order.status,
        "cancelled_by": order.cancelled_by,
        "total": float(order.total),
        "discount": float(order.discount),
        "coupon": order.coupon_code,
        "items": [
            {
                "productId": i.product_id,
                "name": i.product_name,
                "price": float(i.price),
                "quantity": i.quantity,
            }
            for i in order.items.all()
        ],
    }


class AdminOrderListView(APIView):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAdminOrEmployee]  # admin aur employee

    def get(self, request):
        # prefetch_related: har order ke items aik hi baar me le aao (tez)
        orders = Order.objects.prefetch_related("items").order_by("-created_at")

        status_filter = request.query_params.get("status")
        if status_filter:
            orders = orders.filter(status=status_filter)

        payment = request.query_params.get("payment")
        if payment:
            orders = orders.filter(payment_method=payment)

        search = request.query_params.get("search", "").strip()
        if search:
            # Naam se dhoondo, ya invoice number (AB-4 ya sirf 4) se
            condition = Q(full_name__icontains=search)
            digits = only_digits(search)
            if digits:
                condition |= Q(id=int(digits))
            orders = orders.filter(condition)

        return Response([admin_order_to_dict(o) for o in orders])


class AdminOrderDetailView(APIView):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAdminOrEmployee]  # admin aur employee

    def patch(self, request, order_id):
        order = Order.objects.filter(id=order_id).first()
        if order is None:
            return Response({"message": "Order not found"}, status=404)

        new_status = request.data.get("status")
        if new_status not in ["pending", "processing", "delivered", "cancelled"]:
            return Response({"message": "Invalid status"}, status=400)

        # Cancel hone par stock wapas chala jata hai, is liye dobara active nahi ho sakta
        if order.status == "cancelled" and new_status != "cancelled":
            return Response(
                {"message": "Cancelled order dobara active nahi ho sakta"}, status=400
            )

        with transaction.atomic():
            # Pehli baar cancel ho raha hai: stock wapas karo, sold kam karo
            if new_status == "cancelled" and order.status != "cancelled":
                restock_order(order)
                order.cancelled_by = "admin"
            order.status = new_status
            order.save()

        return Response(admin_order_to_dict(order))