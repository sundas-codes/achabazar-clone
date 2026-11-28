from datetime import timedelta

from django.db.models import Sum
from django.utils import timezone
from rest_framework.authentication import TokenAuthentication
from rest_framework.response import Response
from rest_framework.views import APIView

from products.models import Product
from users.permissions import IsAdminOrEmployee, get_role

from .models import Order


def money(orders):
    # In orders ke total ka jama. Koi order na ho to 0
    return float(orders.aggregate(t=Sum("total"))["t"] or 0)


def by_method(orders):
    # Cash/Card ke hisab se alag alag jama. Credit hamare paas nahi, hamesha 0
    return {
        "cash": money(orders.filter(payment_method="cod")),
        "card": money(orders.filter(payment_method="card")),
        "credit": 0,
    }


class AdminDashboardView(APIView):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAdminOrEmployee]

    def get(self, request):
        # Employee ko paise ki sales nahi dikhti, sirf orders aur stock ki ginti
        if get_role(request.user) == "employee":
            return Response({
                "counts": {
                    "total": Order.objects.count(),
                    "pending": Order.objects.filter(status="pending").count(),
                    "processing": Order.objects.filter(status="processing").count(),
                    "delivered": Order.objects.filter(status="delivered").count(),
                },
                "stock": {
                    "outOfStock": Product.objects.filter(stock=0).count(),
                    "lowStock": Product.objects.filter(stock__gt=0, stock__lt=10).count(),
                },
            })

        today = timezone.localdate()
        yesterday = today - timedelta(days=1)
        last_month_day = today.replace(day=1) - timedelta(days=1)  # pichhle mahine ka koi din

        # Cancelled orders sales me nahi ginte
        valid = Order.objects.exclude(status="cancelled")
        today_orders = valid.filter(created_at__date=today)
        yesterday_orders = valid.filter(created_at__date=yesterday)

        # Pichhle 7 din (purana pehle, aaj aakhir me), graph ke liye
        labels, sales, counts = [], [], []
        for back in range(6, -1, -1):
            day = today - timedelta(days=back)
            day_orders = valid.filter(created_at__date=day)
            labels.append(f"{day.strftime('%b')} {day.day}")   # jaise "Nov 9"
            sales.append(money(day_orders))
            counts.append(day_orders.count())

        pending = Order.objects.filter(status="pending")

        best_selling = [
            {"name": p.name, "value": p.sold}
            for p in Product.objects.filter(sold__gt=0).order_by("-sold")[:4]
        ]

        method_names = {"cod": "Cash", "card": "Card"}
        recent = [
            {
                "invoice": f"AB-{o.id}",
                "time": o.created_at,
                "customer": o.full_name,
                "method": method_names.get(o.payment_method, o.payment_method),
                "amount": float(o.total),
                "status": o.status.capitalize(),   # "pending" -> "Pending"
            }
            for o in Order.objects.order_by("-created_at")[:10]
        ]

        return Response({
            "summary": {
                "todayOrders": money(today_orders),
                "todayByMethod": by_method(today_orders),
                "yesterdayOrders": money(yesterday_orders),
                "yesterdayByMethod": by_method(yesterday_orders),
                "thisMonth": money(valid.filter(
                    created_at__year=today.year, created_at__month=today.month)),
                "lastMonth": money(valid.filter(
                    created_at__year=last_month_day.year,
                    created_at__month=last_month_day.month)),
                "allTimeSales": money(valid),
            },
            "counts": {
                "total": Order.objects.count(),
                "pending": pending.count(),
                "pendingAmount": money(pending),
                "processing": Order.objects.filter(status="processing").count(),
                "delivered": Order.objects.filter(status="delivered").count(),
            },
            "weekly": {"labels": labels, "sales": sales, "orders": counts},
            "bestSelling": best_selling,
            "recentOrders": recent,
        })