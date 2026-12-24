from rest_framework import serializers
from .models import InventoryTransaction


class InventoryTransactionSerializer(serializers.ModelSerializer):

    product_name = serializers.CharField(
        source='product.name',
        read_only=True
    )

    performed_by_username = serializers.CharField(
        source='performed_by.username',
        read_only=True
    )

    class Meta:
        model = InventoryTransaction
        fields = [
            'id',
            'product',
            'product_name',
            'movement_type',
            'quantity',
            'previous_stock',
            'new_stock',
            'reference',
            'notes',
            'performed_by',
            'performed_by_username',
            'created_at',
        ]

        read_only_fields = fields


class StockAdjustmentSerializer(serializers.Serializer):

    product_id = serializers.IntegerField()

    operation = serializers.ChoiceField(
        choices=['add', 'remove', 'set']
    )

    quantity = serializers.IntegerField(min_value=0)

    notes = serializers.CharField(
        required=False,
        allow_blank=True
    )

    def validate(self, attrs):

        if attrs['operation'] in ['add', 'remove'] and attrs['quantity'] <= 0:
            raise serializers.ValidationError({
                'quantity': 'Quantity must be greater than zero.'
            })

        return attrs