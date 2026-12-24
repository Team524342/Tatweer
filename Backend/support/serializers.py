from rest_framework import serializers

from .models import SupportTicket, TicketMessage


class TicketMessageSerializer(serializers.ModelSerializer):

    sender_username = serializers.CharField(
        source='sender.username',
        read_only=True
    )

    class Meta:
        model = TicketMessage

        fields = [
            'id',
            'ticket',
            'sender',
            'sender_username',
            'message',
            'is_staff_reply',
            'created_at',
        ]

        read_only_fields = fields


class SupportTicketSerializer(serializers.ModelSerializer):

    username = serializers.CharField(
        source='user.username',
        read_only=True
    )

    assigned_to_username = serializers.CharField(
        source='assigned_to.username',
        read_only=True,
        allow_null=True
    )

    order_number = serializers.CharField(
        source='order.order_number',
        read_only=True,
        allow_null=True
    )

    class Meta:
        model = SupportTicket

        fields = [
            'id',
            'ticket_number',
            'user',
            'username',
            'assigned_to',
            'assigned_to_username',
            'order',
            'order_number',
            'subject',
            'category',
            'description',
            'status',
            'priority',
            'created_at',
            'updated_at',
        ]

        read_only_fields = [
            'id',
            'ticket_number',
            'user',
            'username',
            'assigned_to',
            'assigned_to_username',
            'order_number',
            'status',
            'priority',
            'created_at',
            'updated_at',
        ]


class CreateTicketSerializer(serializers.ModelSerializer):

    order = serializers.IntegerField(
        required=False,
        allow_null=True
    )

    class Meta:
        model = SupportTicket

        fields = [
            'subject',
            'category',
            'description',
            'order',
        ]

    def validate_order(self, value):

        if value is None:
            return None

        from orders.models import Order

        try:
            order = Order.objects.get(
                pk=value,
                user=self.context['request'].user
            )
        except Order.DoesNotExist:
            raise serializers.ValidationError(
                "Order not found for your account."
            )

        return order


class CreateTicketMessageSerializer(serializers.Serializer):

    message = serializers.CharField(
        min_length=1
    )


class UpdateTicketSerializer(serializers.Serializer):

    status = serializers.ChoiceField(
        choices=SupportTicket.STATUS_CHOICES,
        required=False
    )

    priority = serializers.ChoiceField(
        choices=SupportTicket.PRIORITY_CHOICES,
        required=False
    )

    assigned_to = serializers.IntegerField(
        required=False,
        allow_null=True
    )