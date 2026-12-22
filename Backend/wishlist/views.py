
from django.shortcuts import get_object_or_404
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated

from products.models import Product
from .models import Wishlist, WishlistItem
from .serializers import WishlistSerializer


def get_user_wishlist(user):
    wishlist, created = Wishlist.objects.get_or_create(user=user)
    return wishlist


# GET USER WISHLIST
class WishlistDetailView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        wishlist = get_user_wishlist(request.user)

        serializer = WishlistSerializer(wishlist)

        return Response(serializer.data)


# ADD PRODUCT TO WISHLIST
class AddToWishlistView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):

        product_id = request.data.get('product_id')

        if not product_id:
            return Response(
                {'error': 'product_id is required.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        product = get_object_or_404(
            Product,
            id=product_id,
            is_active=True
        )

        wishlist = get_user_wishlist(request.user)

        item, created = WishlistItem.objects.get_or_create(
            wishlist=wishlist,
            product=product
        )

        if not created:
            return Response(
                {'message': 'Product is already in your wishlist.'},
                status=status.HTTP_200_OK
            )

        return Response(
            {
                'message': 'Product added to wishlist successfully.',
                'item_id': item.id
            },
            status=status.HTTP_201_CREATED
        )


# REMOVE PRODUCT FROM WISHLIST
class RemoveWishlistItemView(APIView):

    permission_classes = [IsAuthenticated]

    def delete(self, request, pk):

        wishlist = get_user_wishlist(request.user)

        item = get_object_or_404(
            WishlistItem,
            pk=pk,
            wishlist=wishlist
        )

        item.delete()

        return Response(
            {'message': 'Product removed from wishlist.'},
            status=status.HTTP_200_OK
        )


# CLEAR WISHLIST
class ClearWishlistView(APIView):

    permission_classes = [IsAuthenticated]

    def delete(self, request):

        wishlist = get_user_wishlist(request.user)

        wishlist.items.all().delete()

        return Response(
            {'message': 'Wishlist cleared successfully.'},
            status=status.HTTP_200_OK
        )
