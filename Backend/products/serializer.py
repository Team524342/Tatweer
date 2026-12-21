from rest_framework import serializers

from .models import Product


class ProductSerializer(serializers.ModelSerializer):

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
            'created_at',
            'updated_at',
        ]

        read_only_fields = [
            'id',
            'created_at',
            'updated_at',
        ]

    def validate_name(self, value):
        if not value.strip():
            raise serializers.ValidationError(
                "Product name cannot be empty."
            )

        return value.strip()

    def validate_price(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                "Price must be greater than zero."
            )

        return value

    def validate_image(self, image):

        if image and image.size > 5 * 1024 * 1024:
            raise serializers.ValidationError(
                "Image size cannot exceed 5 MB."
            )

        if image:
            allowed_types = [
                'image/jpeg',
                'image/png',
                'image/webp',
            ]

            if image.content_type not in allowed_types:
                raise serializers.ValidationError(
                    "Only JPG, PNG and WEBP images are allowed."
                )

        return image

    def validate_sku(self, value):
        return value.strip().upper()

    def validate_category(self, value):

        if not value.strip():
            raise serializers.ValidationError(
                "Category cannot be empty."
            )

        return value.strip()


# ### Backup

# from rest_framework import serializers

# from .models import Product


# class ProductSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = Product
#         fields = "__all__"
#         read_only_fields = ("id", "created_at", "updated_at")
