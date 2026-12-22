from django.contrib import admin

from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = [
        'product',
        'product_name',
        'sku',
        'unit_price',
        'quantity',
        'subtotal',
    ]


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):

    list_display = [
        'id',
        'order_number',
        'user',
        'total_amount',
        'status',
        'payment_status',
        'created_at',
    ]

    list_filter = [
        'status',
        'payment_status',
        'payment_method',
        'created_at',
    ]

    search_fields = [
        'order_number',
        'user__username',
        'user__email',
        'phone_number',
    ]

    readonly_fields = [
        'order_number',
        'total_amount',
        'created_at',
        'updated_at',
    ]

    inlines = [OrderItemInline]


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):

    list_display = [
        'id',
        'order',
        'product_name',
        'quantity',
        'unit_price',
        'subtotal',
    ]

    search_fields = [
        'product_name',
        'sku',
        'order__order_number',
    ]
