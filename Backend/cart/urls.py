from django.urls import path

from .views import (
    CartDetailView,
    AddToCartView,
    UpdateCartItemView,
    RemoveCartItemView,
    ClearCartView,
)


urlpatterns = [

    path(
        '',
        CartDetailView.as_view(),
        name='cart-detail'
    ),

    path(
        'items/add/',
        AddToCartView.as_view(),
        name='cart-add'
    ),

    path(
        'items/<int:pk>/',
        UpdateCartItemView.as_view(),
        name='cart-update'
    ),

    path(
        'items/<int:pk>/remove/',
        RemoveCartItemView.as_view(),
        name='cart-remove'
    ),

    path(
        'clear/',
        ClearCartView.as_view(),
        name='cart-clear'
    ),

]