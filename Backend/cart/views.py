from django.db import transaction
from django.shortcuts import get_object_or_404

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated

from products.models import Product
from .models import Cart, CartItem
from .serializers import CartSerializer


# -------------------------
# COMMON CART FUNCTION
# -------------------------

def get_user_cart(user):

    cart, created = Cart.objects.get_or_create(
        user=user
    )

    return cart


# -------------------------
# VIEW CART
# -------------------------

class CartDetailView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        cart = get_user_cart(request.user)

        serializer = CartSerializer(
            cart,
            context={'request': request}
        )

        return Response(serializer.data)


# -------------------------
# ADD PRODUCT TO CART
# -------------------------

class AddToCartView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):

        product_id = request.data.get('product_id')
        quantity = request.data.get('quantity', 1)

        try:
            quantity = int(quantity)

            if quantity <= 0:
                raise ValueError

        except (TypeError, ValueError):
            return Response(
                {'error': 'Quantity must be a positive integer.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if not product_id:
            return Response(
                {'error': 'Product ID is required.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            with transaction.atomic():

                product = get_object_or_404(
                    Product.objects.select_for_update(),
                    id=product_id,
                    is_active=True
                )

                cart = get_user_cart(request.user)

                item = CartItem.objects.select_for_update().filter(
                    cart=cart,
                    product=product
                ).first()

                current_quantity = item.quantity if item else 0

                new_quantity = current_quantity + quantity

                if new_quantity > product.stock:
                    return Response(
                        {
                            'error': 'Insufficient stock.',
                            'available_stock': product.stock,
                            'current_cart_quantity': current_quantity,
                        },
                        status=status.HTTP_400_BAD_REQUEST
                    )

                if item:

                    item.quantity = new_quantity
                    item.save()

                else:

                    item = CartItem.objects.create(
                        cart=cart,
                        product=product,
                        quantity=quantity
                    )

            return Response(
                {
                    'message': 'Product added to cart.',
                    'item_id': item.id,
                    'quantity': item.quantity,
                },
                status=status.HTTP_201_CREATED
            )

        except Product.DoesNotExist:
            return Response(
                {'error': 'Product not found or inactive.'},
                status=status.HTTP_404_NOT_FOUND
            )


# -------------------------
# UPDATE CART ITEM
# -------------------------

class UpdateCartItemView(APIView):

    permission_classes = [IsAuthenticated]

    def patch(self, request, pk):

        quantity = request.data.get('quantity')

        try:
            quantity = int(quantity)

            if quantity <= 0:
                raise ValueError

        except (TypeError, ValueError):
            return Response(
                {'error': 'Quantity must be a positive integer.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        with transaction.atomic():

            item = get_object_or_404(
                CartItem.objects.select_for_update(),
                id=pk,
                cart__user=request.user
            )

            product = get_object_or_404(
                Product.objects.select_for_update(),
                id=item.product_id
            )

            if not product.is_active:
                return Response(
                    {'error': 'This product is no longer available.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            if quantity > product.stock:
                return Response(
                    {
                        'error': 'Insufficient stock.',
                        'available_stock': product.stock,
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )

            item.quantity = quantity
            item.save()

        return Response(
            {
                'message': 'Cart item updated.',
                'quantity': item.quantity,
            },
            status=status.HTTP_200_OK
        )


# -------------------------
# REMOVE CART ITEM
# -------------------------

class RemoveCartItemView(APIView):

    permission_classes = [IsAuthenticated]

    def delete(self, request, pk):

        item = get_object_or_404(
            CartItem,
            id=pk,
            cart__user=request.user
        )

        item.delete()

        return Response(
            {'message': 'Product removed from cart.'},
            status=status.HTTP_200_OK
        )


# -------------------------
# CLEAR CART
# -------------------------

class ClearCartView(APIView):

    permission_classes = [IsAuthenticated]

    def delete(self, request):

        cart = get_user_cart(request.user)

        cart.items.all().delete()

        return Response(
            {'message': 'Cart cleared successfully.'},
            status=status.HTTP_200_OK
        )