from django.db import transaction
from django.db.models import F
from django.shortcuts import get_object_or_404

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated

from products.models import Product

from .models import InventoryTransaction
from .serializers import (
    InventoryTransactionSerializer,
    StockAdjustmentSerializer
)
from .permissions import IsInventoryStaff


class InventoryListView(APIView):

    permission_classes = [IsAuthenticated, IsInventoryStaff]

    def get(self, request):

        products = Product.objects.all().order_by('name')

        category = request.query_params.get('category')
        search = request.query_params.get('search')

        if category:
            products = products.filter(category__icontains=category)

        if search:
            products = products.filter(name__icontains=search)

        data = []

        for product in products:

            data.append({
                'product_id': product.id,
                'name': product.name,
                'sku': product.sku,
                'category': product.category,
                'stock': product.stock,
                'price': product.price,
                'is_active': product.is_active,
            })

        return Response(data)


class StockAdjustmentView(APIView):

    permission_classes = [IsAuthenticated, IsInventoryStaff]

    def post(self, request):

        serializer = StockAdjustmentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        data = serializer.validated_data

        with transaction.atomic():

            product = get_object_or_404(
                Product.objects.select_for_update(),
                pk=data['product_id']
            )

            previous_stock = product.stock
            quantity = data['quantity']
            operation = data['operation']

            if operation == 'add':

                new_stock = previous_stock + quantity
                movement_type = 'stock_in'

            elif operation == 'remove':

                if quantity > previous_stock:
                    return Response(
                        {"error": "Insufficient stock."},
                        status=status.HTTP_400_BAD_REQUEST
                    )

                new_stock = previous_stock - quantity
                movement_type = 'stock_out'

            else:

                new_stock = quantity
                movement_type = 'adjustment'

            product.stock = new_stock
            product.save(update_fields=['stock', 'updated_at'])

            movement_quantity = abs(new_stock - previous_stock)

            inventory_transaction = InventoryTransaction.objects.create(
                product=product,
                movement_type=movement_type,
                quantity=movement_quantity,
                previous_stock=previous_stock,
                new_stock=new_stock,
                notes=data.get('notes', ''),
                performed_by=request.user
            )

        return Response({
            "message": "Stock updated successfully.",
            "product_id": product.id,
            "previous_stock": previous_stock,
            "new_stock": new_stock,
            "transaction": InventoryTransactionSerializer(
                inventory_transaction
            ).data
        }, status=status.HTTP_200_OK)


class InventoryHistoryView(APIView):

    permission_classes = [IsAuthenticated, IsInventoryStaff]

    def get(self, request):

        transactions = InventoryTransaction.objects.select_related(
            'product',
            'performed_by'
        ).order_by('-created_at')

        product_id = request.query_params.get('product_id')
        movement_type = request.query_params.get('movement_type')

        if product_id:
            transactions = transactions.filter(product_id=product_id)

        if movement_type:
            transactions = transactions.filter(
                movement_type=movement_type
            )

        serializer = InventoryTransactionSerializer(
            transactions,
            many=True
        )

        return Response(serializer.data)


class LowStockView(APIView):

    permission_classes = [IsAuthenticated, IsInventoryStaff]

    def get(self, request):

        try:
            threshold = int(request.query_params.get('threshold', 5))

            if threshold < 0:
                raise ValueError

        except (ValueError, TypeError):

            return Response(
                {"error": "Threshold must be a non-negative integer."},
                status=status.HTTP_400_BAD_REQUEST
            )

        products = Product.objects.filter(
            stock__lte=threshold,
            is_active=True
        ).order_by('stock')

        data = [
            {
                'product_id': product.id,
                'name': product.name,
                'sku': product.sku,
                'stock': product.stock,
                'threshold': threshold,
            }
            for product in products
        ]

        return Response({
            "threshold": threshold,
            "total_low_stock_products": len(data),
            "products": data
        })