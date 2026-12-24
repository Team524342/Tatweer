from django.contrib import admin
from .models import Review


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'product',
        'user',
        'rating',
        'title',
        'order',
        'created_at',
    )

    list_filter = (
        'rating',
        'created_at',
    )

    search_fields = (
        'product__name',
        'user__username',
        'title',
        'comment',
    )

    readonly_fields = (
        'product',
        'user',
        'order',
        'created_at',
        'updated_at',
    )