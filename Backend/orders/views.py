from django.shortcuts import render

from decimal import Decimal

from django.db import transaction
# from django.db.models import F
from django.shortcuts import get_object_or_404

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated

from products.models import Product
from cart.models import Cart, CartItem

from .models import Order, OrderItem
from .serializers import OrderSerializer, CheckoutSerializer
from inventory.models import InventoryTransaction

def is_order_staff(user):
    return (
        user.is_superuser
        or user.role in ['admin', 'order_staff']
    )


# CHECKOUT - CREATE ORDER FROM CART
class CheckoutView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):

        serializer = CheckoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        with transaction.atomic():

            try:
                cart = Cart.objects.select_for_update().get(
                    user=request.user
                )
            except Cart.DoesNotExist:
                return Response(
                    {'error': 'Your cart is empty.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            cart_items = list(
                CartItem.objects.filter(cart=cart)
            )

            if not cart_items:
                return Response(
                    {'error': 'Your cart is empty.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            checked_items = []
            total_amount = Decimal('0.00')

            # Validate every product before creating the order.
            for cart_item in cart_items:

                try:
                    product = Product.objects.select_for_update().get(
                        id=cart_item.product_id
                    )
                except Product.DoesNotExist:
                    return Response(
                        {'error': 'A product in your cart no longer exists.'},
                        status=status.HTTP_400_BAD_REQUEST
                    )

                if not product.is_active:
                    return Response(
                        {
                            'error': f'{product.name} is no longer available.'
                        },
                        status=status.HTTP_400_BAD_REQUEST
                    )

                if cart_item.quantity > product.stock:
                    return Response(
                        {
                            'error': f'Insufficient stock for {product.name}.',
                            'available_stock': product.stock
                        },
                        status=status.HTTP_400_BAD_REQUEST
                    )

                subtotal = product.price * cart_item.quantity
                total_amount += subtotal

                checked_items.append(
                    (product, cart_item.quantity, subtotal)
                )

            # Create order.
            order = Order.objects.create(
                user=request.user,
                total_amount=total_amount,
                **serializer.validated_data
            )

            # Create order items and reduce stock.
            for product, quantity, subtotal in checked_items:

                OrderItem.objects.create(
                    order=order,
                    product=product,
                    product_name=product.name,
                    sku=product.sku,
                    unit_price=product.price,
                    quantity=quantity,
                    subtotal=subtotal
                )

                previous_stock = product.stock

                if quantity > previous_stock:
                    raise serializers.ValidationError(
                        "Insufficient stock."
                    )

                product.stock = previous_stock - quantity
                product.save(update_fields=['stock', 'updated_at'])

                InventoryTransaction.objects.create(
                    product=product,
                    movement_type='order_deduction',
                    quantity=quantity,
                    previous_stock=previous_stock,
                    new_stock=product.stock,
                    reference=str(order.order_number),
                    notes='Stock deducted for customer order',
                    performed_by=request.user
                )

            # Empty the cart only after successful order creation.
            CartItem.objects.filter(cart=cart).delete()

        return Response(
            {
                'message': 'Order placed successfully.',
                'order': OrderSerializer(order).data
            },
            status=status.HTTP_201_CREATED
        )


# LIST CUSTOMER ORDERS
class OrderListView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        if is_order_staff(request.user):
            orders = Order.objects.all()
        else:
            orders = Order.objects.filter(user=request.user)

        orders = orders.prefetch_related('items').order_by('-created_at')

        serializer = OrderSerializer(orders, many=True)

        return Response(serializer.data)


# ORDER DETAILS
class OrderDetailView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request, pk):

        if is_order_staff(request.user):
            orders = Order.objects.all()
        else:
            orders = Order.objects.filter(user=request.user)

        order = get_object_or_404(
            orders.prefetch_related('items'),
            pk=pk
        )

        serializer = OrderSerializer(order)

        return Response(serializer.data)


# UPDATE ORDER STATUS - STAFF ONLY
class UpdateOrderStatusView(APIView):

    permission_classes = [IsAuthenticated]

    def patch(self, request, pk):

        if not is_order_staff(request.user):
            return Response(
                {'error': 'You do not have permission to update orders.'},
                status=status.HTTP_403_FORBIDDEN
            )

        new_status = request.data.get('status')

        allowed_transitions = {
            'pending': ['confirmed', 'processing'],
            'confirmed': ['processing'],
            'processing': ['shipped'],
            'shipped': ['delivered'],
        }

        with transaction.atomic():

            order = get_object_or_404(
                Order.objects.select_for_update(),
                pk=pk
            )

            allowed = allowed_transitions.get(order.status, [])

            if new_status not in allowed:
                return Response(
                    {
                        'error': 'Invalid order status transition.',
                        'current_status': order.status,
                        'allowed_statuses': allowed
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )

            order.status = new_status
            order.save(update_fields=['status', 'updated_at'])

        return Response(
            {
                'message': 'Order status updated successfully.',
                'order': OrderSerializer(order).data
            }
        )


# CUSTOMER CANCEL ORDER
class CancelOrderView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request, pk):

        with transaction.atomic():

            order = get_object_or_404(
                Order.objects.select_for_update(),
                pk=pk,
                user=request.user
            )

            if order.status != 'pending':
                return Response(
                    {
                        'error': 'Only pending orders can be cancelled.'
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )

            for item in order.items.all():

                product = Product.objects.select_for_update().get(
                    pk=item.product_id
                )

                previous_stock = product.stock

                product.stock = previous_stock + item.quantity
                product.save(update_fields=['stock', 'updated_at'])

                InventoryTransaction.objects.create(
                    product=product,
                    movement_type='order_return',
                    quantity=item.quantity,
                    previous_stock=previous_stock,
                    new_stock=product.stock,
                    reference=str(order.order_number),
                    notes='Stock restored after order cancellation',
                    performed_by=request.user
                )


            order.status = 'cancelled'
            order.save(update_fields=['status', 'updated_at'])

        return Response(
            {
                'message': 'Order cancelled successfully.',
                'order': OrderSerializer(order).data
            }
        )

