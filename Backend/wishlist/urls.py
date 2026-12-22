
from django.urls import path

from .views import (
    WishlistDetailView,
    AddToWishlistView,
    RemoveWishlistItemView,
    ClearWishlistView,
)

urlpatterns = [
    path('', WishlistDetailView.as_view(), name='wishlist-detail'),

    path('items/add/', AddToWishlistView.as_view(), name='wishlist-add'),

    path(
        'items/<int:pk>/remove/',
        RemoveWishlistItemView.as_view(),
        name='wishlist-remove'
    ),

    path('clear/', ClearWishlistView.as_view(), name='wishlist-clear'),
]
