from rest_framework import serializers
from .models import Cart, CartItem


class CartProductSerializer(serializers.ModelSerializer):

    class Meta:
        from products.models import Product

        model = Product

        fields = [
            'id',
            'name',
            'brand',
            'category',
            'sku',
            'price',
            'image',
        ]

        read_only_fields = fields


class CartItemSerializer(serializers.ModelSerializer):

    product = CartProductSerializer(read_only=True)

    subtotal = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        read_only=True
    )

    class Meta:
        model = CartItem

        fields = [
            'id',
            'product',
            'quantity',
            'subtotal',
        ]


class CartSerializer(serializers.ModelSerializer):

    items = CartItemSerializer(many=True, read_only=True)

    total_items = serializers.SerializerMethodField()

    total_price = serializers.SerializerMethodField()

    class Meta:
        model = Cart

        fields = [
            'id',
            'items',
            'total_items',
            'total_price',
            'created_at',
            'updated_at',
        ]

    def get_total_items(self, obj):

        return sum(
            item.quantity for item in obj.items.all()
        )

    def get_total_price(self, obj):

        total = sum(
            (item.subtotal for item in obj.items.all()),
            start=0
        )

        return total