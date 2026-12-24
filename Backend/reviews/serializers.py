from rest_framework import serializers
from .models import Review


class ReviewSerializer(serializers.ModelSerializer):

    username = serializers.CharField(
        source='user.username',
        read_only=True
    )

    product_name = serializers.CharField(
        source='product.name',
        read_only=True
    )

    class Meta:
        model = Review

        fields = [
            'id',
            'product',
            'product_name',
            'user',
            'username',
            'order',
            'rating',
            'title',
            'comment',
            'created_at',
            'updated_at',
        ]

        read_only_fields = [
            'id',
            'product_name',
            'user',
            'username',
            'order',
            'created_at',
            'updated_at',
        ]

    def validate_rating(self, value):

        if value < 1 or value > 5:
            raise serializers.ValidationError(
                "Rating must be between 1 and 5."
            )

        return value


class CreateReviewSerializer(serializers.Serializer):

    product_id = serializers.IntegerField()
    rating = serializers.IntegerField(min_value=1, max_value=5)
    title = serializers.CharField(max_length=150)
    comment = serializers.CharField()