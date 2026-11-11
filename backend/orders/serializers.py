from rest_framework import serializers


class CustomerSerializer(serializers.Serializer):
    fullName = serializers.CharField(max_length=100)
    phone = serializers.CharField(max_length=20)
    email = serializers.EmailField(required=False, allow_blank=True)
    address = serializers.CharField()
    city = serializers.CharField(max_length=50)


class OrderItemInputSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    quantity = serializers.IntegerField(min_value=1)


class OrderCreateSerializer(serializers.Serializer):
    customer = CustomerSerializer()
    payment = serializers.ChoiceField(choices=["cod", "card"], default="cod")
    items = OrderItemInputSerializer(many=True, allow_empty=False)