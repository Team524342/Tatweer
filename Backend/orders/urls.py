
from django.urls import path

from .views import (
    CheckoutView,
    OrderListView,
    OrderDetailView,
    UpdateOrderStatusView,
    CancelOrderView,
)

urlpatterns = [

    path(
        'checkout/',
        CheckoutView.as_view(),
        name='checkout'
    ),

    path(
        '',
        OrderListView.as_view(),
        name='order-list'
    ),

    path(
        '<int:pk>/',
        OrderDetailView.as_view(),
        name='order-detail'
    ),

    path(
        '<int:pk>/status/',
        UpdateOrderStatusView.as_view(),
        name='order-status'
    ),

    path(
        '<int:pk>/cancel/',
        CancelOrderView.as_view(),
        name='order-cancel'
    ),
]
