from decimal import Decimal, ROUND_HALF_UP

from django.utils import timezone

from .models import Coupon


def check_coupon(code, subtotal):
    """Coupon theek hai to (coupon, discount, None) deta hai.
    Ghalat ho to (None, 0, "wajah") deta hai."""
    zero = Decimal("0")
    code = (code or "").strip().upper()
    if not code:
        return None, zero, "Coupon code likho"

    coupon = Coupon.objects.filter(code=code, is_published=True).first()
    if coupon is None:
        return None, zero, "Coupon galat hai"

    today = timezone.localdate()
    if today < coupon.start_date or today > coupon.end_date:
        return None, zero, "Ye coupon abhi active nahi ya expire ho chuka hai"

    if subtotal < coupon.min_amount:
        return None, zero, f"Is coupon ke liye kam az kam Rs {coupon.min_amount} ka order chahiye"

    discount = (subtotal * coupon.discount / Decimal(100)).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )
    return coupon, discount, None