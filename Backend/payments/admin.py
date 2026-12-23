from django.contrib import admin
from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'order',
        'gateway_order_id',
        'gateway_payment_id',
        'amount',
        'currency',
        'status',
        'created_at',
    )

    list_filter = (
        'status',
        'currency',
        'created_at',
    )

    search_fields = (
        'gateway_order_id',
        'gateway_payment_id',
        'order__order_number',
    )

    readonly_fields = (
        'gateway_order_id',
        'gateway_payment_id',
        'amount',
        'currency',
        'created_at',
        'updated_at',
    )