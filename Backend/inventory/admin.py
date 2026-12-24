from django.contrib import admin
from .models import InventoryTransaction


@admin.register(InventoryTransaction)
class InventoryTransactionAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'product',
        'movement_type',
        'quantity',
        'previous_stock',
        'new_stock',
        'performed_by',
        'created_at',
    )

    list_filter = (
        'movement_type',
        'created_at',
    )

    search_fields = (
        'product__name',
        'product__sku',
        'reference',
        'performed_by__username',
    )

    readonly_fields = (
        'product',
        'movement_type',
        'quantity',
        'previous_stock',
        'new_stock',
        'reference',
        'notes',
        'performed_by',
        'created_at',
    )