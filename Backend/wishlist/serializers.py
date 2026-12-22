
from rest_framework import serializers
from products.models import Product
from .models import Wishlist, WishlistItem


class WishlistProductSerializer(serializers.ModelSerializer):

    class Meta:
        model = Product
        fields = [
            'id',
            'name',
            'brand',
            'category',
            'sku',
            'description',
            'price',
            'stock',
            'image',
            'is_active',
        ]
        read_only_fields = fields


class WishlistItemSerializer(serializers.ModelSerializer):

    product = WishlistProductSerializer(read_only=True)

    class Meta:
        model = WishlistItem
        fields = [
            'id',
            'product',
            'added_at',
        ]


class WishlistSerializer(serializers.ModelSerializer):

    items = WishlistItemSerializer(many=True, read_only=True)

    total_items = serializers.SerializerMethodField()

    class Meta:
        model = Wishlist
        fields = [
            'id',
            'items',
            'total_items',
            'created_at',
        ]

    def get_total_items(self, obj):
        return obj.items.count()
