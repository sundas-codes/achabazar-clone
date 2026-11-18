from rest_framework import serializers
from .models import Category, Product

class SubcategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "slug", "image"]

class CategorySerializer(serializers.ModelSerializer):
    subcategories = SubcategorySerializer(many=True, read_only=True)

    class Meta:
        model = Category
        fields = ["id", "name", "slug", "parent", "image", "is_featured", "subcategories"]


class ProductSerializer(serializers.ModelSerializer):
    final_price = serializers.SerializerMethodField()
    discount_percent = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            "id", "name", "category", "description",
            "price", "discount_price", "final_price", "discount_percent",
            "stock", "image", "is_featured", 
            "rating", "reviews_count", "sold",
        ]

    def get_final_price(self, obj):
        if obj.price is None:
            return None
        return float(obj.discount_price or obj.price)

    def get_discount_percent(self, obj):
        if obj.price and obj.discount_price and obj.discount_price < obj.price:
            return round((obj.price - obj.discount_price) / obj.price * 100)
        return 0