from django.db import IntegrityError, transaction
from django.db.models import Avg, Count
from django.shortcuts import get_object_or_404

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated

from products.models import Product
from orders.models import Order, OrderItem

from .models import Review
from .serializers import (
    ReviewSerializer,
    CreateReviewSerializer
)
from .permissions import IsReviewOwner


class ProductReviewListView(APIView):

    permission_classes = [AllowAny]

    def get(self, request, product_id):

        product = get_object_or_404(
            Product,
            pk=product_id,
            is_active=True
        )

        reviews = Review.objects.filter(
            product=product
        ).select_related('user', 'product', 'order')

        serializer = ReviewSerializer(reviews, many=True)

        return Response({
            "product_id": product.id,
            "product_name": product.name,
            "total_reviews": reviews.count(),
            "average_rating": round(
                reviews.aggregate(avg=Avg('rating'))['avg'] or 0,
                2
            ),
            "reviews": serializer.data
        })


class CreateReviewView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):

        serializer = CreateReviewSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        data = serializer.validated_data

        product = get_object_or_404(
            Product,
            pk=data['product_id'],
            is_active=True
        )

        already_reviewed = Review.objects.filter(
            product=product,
            user=request.user
        ).exists()

        if already_reviewed:
            return Response(
                {"error": "You have already reviewed this product."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Only a delivered order containing this product is eligible.
        eligible_order = Order.objects.filter(
            user=request.user,
            status='delivered',
            items__product=product
        ).order_by('-created_at').first()

        if not eligible_order:
            return Response(
                {"error": "You can review a product only after its order is delivered."},
                status=status.HTTP_403_FORBIDDEN
            )

        try:
            with transaction.atomic():

                review = Review.objects.create(
                    product=product,
                    user=request.user,
                    order=eligible_order,
                    rating=data['rating'],
                    title=data['title'],
                    comment=data['comment']
                )

        except IntegrityError:
            return Response(
                {"error": "You have already reviewed this product."},
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response(
            ReviewSerializer(review).data,
            status=status.HTTP_201_CREATED
        )


class ReviewDetailView(APIView):

    permission_classes = [AllowAny]

    def get(self, request, pk):

        review = get_object_or_404(
            Review.objects.select_related('product', 'user', 'order'),
            pk=pk
        )

        return Response(ReviewSerializer(review).data)

    def patch(self, request, pk):

        if not request.user.is_authenticated:
            return Response(
                {"error": "Authentication required."},
                status=status.HTTP_401_UNAUTHORIZED
            )

        review = get_object_or_404(Review, pk=pk)

        if (
            review.user_id != request.user.id
            and not request.user.is_superuser
        ):
            return Response(
                {"error": "You cannot edit this review."},
                status=status.HTTP_403_FORBIDDEN
            )

        allowed_fields = {'rating', 'title', 'comment'}

        if not request.data or not set(request.data.keys()).issubset(allowed_fields):
            return Response(
                {"error": "Only rating, title and comment can be updated."},
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = ReviewSerializer(
            review,
            data=request.data,
            partial=True
        )

        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(serializer.data)

    def delete(self, request, pk):

        if not request.user.is_authenticated:
            return Response(
                {"error": "Authentication required."},
                status=status.HTTP_401_UNAUTHORIZED
            )

        review = get_object_or_404(Review, pk=pk)

        if (
            review.user_id != request.user.id
            and not request.user.is_superuser
        ):
            return Response(
                {"error": "You cannot delete this review."},
                status=status.HTTP_403_FORBIDDEN
            )

        review.delete()

        return Response(
            {"message": "Review deleted successfully."},
            status=status.HTTP_200_OK
        )


class MyReviewsView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        reviews = Review.objects.filter(
            user=request.user
        ).select_related('product', 'user', 'order')

        serializer = ReviewSerializer(reviews, many=True)

        return Response(serializer.data)


class ProductRatingSummaryView(APIView):

    permission_classes = [AllowAny]

    def get(self, request, product_id):

        product = get_object_or_404(
            Product,
            pk=product_id,
            is_active=True
        )

        reviews = Review.objects.filter(product=product)

        summary = reviews.aggregate(
            average_rating=Avg('rating'),
            total_reviews=Count('id')
        )

        distribution = {
            str(star): reviews.filter(rating=star).count()
            for star in range(5, 0, -1)
        }

        return Response({
            "product_id": product.id,
            "product_name": product.name,
            "average_rating": round(
                summary['average_rating'] or 0,
                2
            ),
            "total_reviews": summary['total_reviews'],
            "rating_distribution": distribution
        })