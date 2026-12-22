
from rest_framework import serializers

from .models import Order, OrderItem


class OrderItemSerializer(serializers.ModelSerializer):

    class Meta:
        model = OrderItem
        fields = [
            'id',
            'product',
            'product_name',
            'sku',
            'unit_price',
            'quantity',
            'subtotal',
        ]


class OrderSerializer(serializers.ModelSerializer):

    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = [
            'id',
            'order_number',
            'status',
            'payment_status',
            'payment_method',
            'total_amount',
            'full_name',
            'phone_number',
            'address_line',
            'city',
            'state',
            'postal_code',
            'country',
            'items',
            'created_at',
            'updated_at',
        ]
        read_only_fields = fields


class CheckoutSerializer(serializers.Serializer):

    full_name = serializers.CharField(max_length=150)
    phone_number = serializers.CharField(max_length=15)
    address_line = serializers.CharField()
    city = serializers.CharField(max_length=100)
    state = serializers.CharField(max_length=100)
    postal_code = serializers.CharField(max_length=15)
    country = serializers.CharField(
        max_length=100,
        default='India'
    )

    payment_method = serializers.ChoiceField(
        choices=['cod', 'online']
    )
