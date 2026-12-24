from django.conf import settings
from django.db import models


class InventoryTransaction(models.Model):

    MOVEMENT_CHOICES = [
        ('stock_in', 'Stock Added'),
        ('stock_out', 'Stock Removed'),
        ('adjustment', 'Stock Adjusted'),
        ('order_deduction', 'Order Deduction'),
        ('order_return', 'Order Return'),
    ]

    product = models.ForeignKey(
        'products.Product',
        on_delete=models.PROTECT,
        related_name='inventory_transactions'
    )

    movement_type = models.CharField(
        max_length=30,
        choices=MOVEMENT_CHOICES
    )

    quantity = models.PositiveIntegerField()

    previous_stock = models.PositiveIntegerField()
    new_stock = models.PositiveIntegerField()

    reference = models.CharField(
        max_length=150,
        blank=True
    )

    notes = models.TextField(blank=True)

    performed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='inventory_transactions'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.product.name} - {self.movement_type} ({self.quantity})"