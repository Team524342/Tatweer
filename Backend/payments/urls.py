from django.urls import path
from .views import (
    CreatePaymentView,
    VerifyPaymentView,
    razorpay_webhook
)

urlpatterns = [
    path('create/', CreatePaymentView.as_view(), name='create-payment'),
    path('verify/', VerifyPaymentView.as_view(), name='verify-payment'),
    path('webhook/', razorpay_webhook, name='razorpay-webhook'),
]