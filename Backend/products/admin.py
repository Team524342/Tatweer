from django.contrib import admin

from .models import Product


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'name',
        'brand',
        'category',
        'sku',
        'price',
        'stock',
        'is_active',
    )

    list_filter = (
        'category',
        'brand',
        'is_active',
    )

    search_fields = (
        'name',
        'brand',
        'category',
        'sku',
    )

    readonly_fields = (
        'created_at',
        'updated_at',
    )

    ordering = ('-created_at',)