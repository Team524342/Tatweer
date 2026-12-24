from django.urls import path

from .views import (
    ProductReviewListView,
    CreateReviewView,
    ReviewDetailView,
    MyReviewsView,
    ProductRatingSummaryView
)

urlpatterns = [
    path('create/', CreateReviewView.as_view(), name='create-review'),

    path('my/', MyReviewsView.as_view(), name='my-reviews'),

    path(
        'products/<int:product_id>/',
        ProductReviewListView.as_view(),
        name='product-reviews'
    ),

    path(
        'products/<int:product_id>/summary/',
        ProductRatingSummaryView.as_view(),
        name='product-rating-summary'
    ),

    path('<int:pk>/', ReviewDetailView.as_view(), name='review-detail'),
]