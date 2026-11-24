from rest_framework import serializers

from .models import Attribute, Campaign, Coupon, Slider


class DateAndDiscountCheck:
    # Coupon aur Campaign dono me ye do qaide aik jaise hain, is liye aik jagah likhe
    def validate(self, data):
        start = data.get("start_date", getattr(self.instance, "start_date", None))
        end = data.get("end_date", getattr(self.instance, "end_date", None))
        if start and end and end < start:
            raise serializers.ValidationError(
                {"end_date": "End date start date se pehle nahi ho sakti"}
            )
        discount = data.get("discount", getattr(self.instance, "discount", None))
        if discount is not None and not 1 <= discount <= 100:
            raise serializers.ValidationError(
                {"discount": "Discount 1 se 100 percent ke beech hona chahiye"}
            )
        return data


class AttributeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Attribute
        fields = ["id", "name", "type", "values", "is_published"]


class CouponSerializer(DateAndDiscountCheck, serializers.ModelSerializer):
    class Meta:
        model = Coupon
        fields = ["id", "name", "code", "discount", "min_amount",
                  "start_date", "end_date", "is_published"]

    def validate_code(self, value):
        # "welcome10 " aur "WELCOME10" aik hi code ginein
        return value.strip().upper()


class CampaignSerializer(DateAndDiscountCheck, serializers.ModelSerializer):
    class Meta:
        model = Campaign
        fields = ["id", "name", "discount", "start_date", "end_date", "is_published"]


class SliderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Slider
        fields = ["id", "title", "subtitle", "link", "image", "is_published"]

    def validate_image(self, image):
        if image:
            if image.content_type not in ["image/jpeg", "image/png", "image/webp"]:
                raise serializers.ValidationError("Sirf jpeg, png ya webp image")
            if image.size > 1024 * 1024:
                raise serializers.ValidationError("Image 1MB se chhoti honi chahiye")
        return image