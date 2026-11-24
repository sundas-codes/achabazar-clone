from rest_framework import serializers

from .models import Product, Category


class AdminProductSerializer(serializers.ModelSerializer):
    # category ka naam bhi saath bhejo (table me dikhane ke liye), sirf parhne ke liye
    category_name = serializers.CharField(source="category.name", read_only=True)

    class Meta:
        model = Product
        fields = [
            "id", "name", "category", "category_name", "description",
            "price", "discount_price", "stock", "image",
            "is_featured", "is_published", "sold",
        ]
        read_only_fields = ["sold"]   # sold sirf orders se badhta hai, admin nahi badal sakta

    def validate_image(self, image):
        # Frontend jaisa hi qaida: jpeg/png/webp aur 1MB se chhoti
        if image:
            if image.content_type not in ["image/jpeg", "image/png", "image/webp"]:
                raise serializers.ValidationError("Sirf jpeg, png ya webp image")
            if image.size > 1024 * 1024:
                raise serializers.ValidationError("Image 1MB se chhoti honi chahiye")
        return image

    def validate(self, data):
        # Edit me sirf kuch fields aati hain, baqi purani value se lo
        price = data.get("price", getattr(self.instance, "price", None))
        sale = data.get("discount_price", getattr(self.instance, "discount_price", None))
        if sale is not None and price is not None and sale >= price:
            raise serializers.ValidationError(
                {"discount_price": "Sale price asli price se kam honi chahiye"}
            )
        return data


class AdminCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "slug", "parent", "image", "is_featured"]

    def validate_image(self, image):
        if image:
            if image.content_type not in ["image/jpeg", "image/png", "image/webp"]:
                raise serializers.ValidationError("Sirf jpeg, png ya webp image")
            if image.size > 1024 * 1024:
                raise serializers.ValidationError("Image 1MB se chhoti honi chahiye")
        return image

    def validate(self, data):
        parent = data.get("parent", getattr(self.instance, "parent", None))
        if parent is not None:
            # Parent sirf main category ho sakti hai (do level hi chalte hain)
            if parent.parent_id is not None:
                raise serializers.ValidationError(
                    {"parent": "Parent sirf main category ho sakti hai"}
                )
            if self.instance:
                if parent.id == self.instance.id:
                    raise serializers.ValidationError(
                        {"parent": "Category apni hi parent nahi ho sakti"}
                    )
                # Jis ki apni subcategories hain wo khud sub nahi ban sakti
                if Category.objects.filter(parent=self.instance).exists():
                    raise serializers.ValidationError(
                        {"parent": "Is ki subcategories hain, ye main hi rahegi"}
                    )
        return data