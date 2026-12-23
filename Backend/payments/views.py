import json
import hmac
import hashlib

import razorpay
import logging

logger = logging.getLogger(__name__)
from decimal import Decimal

from django.conf import settings
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.views.decorators.csrf import csrf_exempt

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.decorators import api_view, permission_classes

from orders.models import Order
from .models import Payment
from .serializers import (
    CreatePaymentSerializer,
    VerifyPaymentSerializer
)


def get_razorpay_client():

    if not settings.RAZORPAY_KEY_ID or not settings.RAZORPAY_KEY_SECRET:
        raise ValueError("Razorpay API keys are not configured.")

    return razorpay.Client(
        auth=(
            settings.RAZORPAY_KEY_ID,
            settings.RAZORPAY_KEY_SECRET
        )
    )


class CreatePaymentView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):

        serializer = CreatePaymentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        order = get_object_or_404(
            Order,
            pk=serializer.validated_data['order_id'],
            user=request.user
        )

        if order.payment_method != 'online':
            return Response(
                {"error": "This order is not an online payment order."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if order.status == 'cancelled':
            return Response(
                {"error": "Cannot pay for a cancelled order."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if order.payment_status == 'paid':
            return Response(
                {"error": "This order is already paid."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Reuse an existing, unattempted Razorpay order.
        existing_payment = Payment.objects.filter(
            order=order,
            status='created'
        ).order_by('-created_at').first()

        if existing_payment:
            return Response({
                "key_id": settings.RAZORPAY_KEY_ID,
                "gateway_order_id": existing_payment.gateway_order_id,
                "amount": int(existing_payment.amount * 100),
                "currency": existing_payment.currency,
                "local_order_id": order.id
            })

        # Do not create another gateway order while a payment is authorized.
        if Payment.objects.filter(
            order=order,
            status='authorized'
        ).exists():
            return Response(
                {"error": "A payment is already authorized. Please wait for confirmation."},
                status=status.HTTP_400_BAD_REQUEST
            )

        amount_in_paise = int(order.total_amount * 100)

        if amount_in_paise <= 0:
            return Response(
                {"error": "Invalid order amount."},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            client = get_razorpay_client()

            razorpay_order = client.order.create(data={
                "amount": amount_in_paise,
                "currency": "INR",
                "receipt": str(order.order_number),
                "notes": {
                    "local_order_id": str(order.id),
                    "customer_id": str(request.user.id)
                }
            })

            payment = Payment.objects.create(
                order=order,
                gateway_order_id=razorpay_order['id'],
                amount=order.total_amount,
                currency='INR',
                status='created'
            )

            return Response({
                "key_id": settings.RAZORPAY_KEY_ID,
                "gateway_order_id": payment.gateway_order_id,
                "amount": amount_in_paise,
                "currency": "INR",
                "local_order_id": order.id
            }, status=status.HTTP_201_CREATED)

        # except Exception:
        #     return Response(
        #         {"error": "Unable to create payment. Check Razorpay configuration and try again."},
        #         status=status.HTTP_502_BAD_GATEWAY
        #     )
        except Exception as e:
            logger.exception("Razorpay payment order creation failed")

            return Response(
                {"error": str(e)},
                status=status.HTTP_502_BAD_GATEWAY
            )


class VerifyPaymentView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):

        serializer = VerifyPaymentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        data = serializer.validated_data

        payment = get_object_or_404(
            Payment.objects.select_related('order'),
            gateway_order_id=data['razorpay_order_id'],
            order__user=request.user
        )

        if payment.status == 'captured':
            return Response(
                {"message": "Payment has already been verified."},
                status=status.HTTP_200_OK
            )

        try:
            client = get_razorpay_client()

            # Verify the signature against our stored gateway order ID.
            client.utility.verify_payment_signature({
                'razorpay_order_id': payment.gateway_order_id,
                'razorpay_payment_id': data['razorpay_payment_id'],
                'razorpay_signature': data['razorpay_signature']
            })

            # Confirm the actual payment status with Razorpay.
            gateway_payment = client.payment.fetch(
                data['razorpay_payment_id']
            )

            if gateway_payment.get('order_id') != payment.gateway_order_id:
                return Response(
                    {"error": "Payment does not belong to this order."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            expected_amount = int(payment.amount * 100)

            if (
                gateway_payment.get('amount') != expected_amount
                or gateway_payment.get('currency') != payment.currency
            ):
                return Response(
                    {"error": "Payment amount or currency mismatch."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            gateway_status = gateway_payment.get('status')

            with transaction.atomic():

                payment.gateway_payment_id = data['razorpay_payment_id']

                if gateway_status == 'captured':
                    payment.status = 'captured'
                    payment.save()

                    payment.order.payment_status = 'paid'
                    payment.order.save(update_fields=[
                        'payment_status',
                        'updated_at'
                    ])

                    return Response({
                        "message": "Payment successful.",
                        "payment_status": "paid",
                        "order_id": payment.order.id
                    }, status=status.HTTP_200_OK)

                elif gateway_status == 'authorized':
                    payment.status = 'authorized'
                    payment.save()

                    return Response({
                        "message": "Payment authorized but not yet captured.",
                        "payment_status": "pending"
                    }, status=status.HTTP_202_ACCEPTED)

                elif gateway_status == 'failed':
                    payment.status = 'failed'
                    payment.save()

                    payment.order.payment_status = 'failed'
                    payment.order.save(update_fields=[
                        'payment_status',
                        'updated_at'
                    ])

                    return Response({
                        "message": "Payment failed.",
                        "payment_status": "failed"
                    }, status=status.HTTP_400_BAD_REQUEST)

                return Response({
                    "message": "Payment is not captured yet.",
                    "gateway_status": gateway_status
                }, status=status.HTTP_202_ACCEPTED)

        except Exception:
            return Response(
                {"error": "Payment verification failed."},
                status=status.HTTP_400_BAD_REQUEST
            )


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def razorpay_webhook(request):

    webhook_secret = settings.RAZORPAY_WEBHOOK_SECRET

    if not webhook_secret:
        return Response(
            {"error": "Webhook secret is not configured."},
            status=status.HTTP_503_SERVICE_UNAVAILABLE
        )

    signature = request.headers.get('X-Razorpay-Signature', '')

    expected_signature = hmac.new(
        webhook_secret.encode('utf-8'),
        request.body,
        hashlib.sha256
    ).hexdigest()

    if not hmac.compare_digest(expected_signature, signature):
        return Response(
            {"error": "Invalid webhook signature."},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        event_data = json.loads(request.body)
        event = event_data.get('event')

        if event not in ['payment.captured', 'payment.failed']:
            return Response({"message": "Event ignored."})

        entity = event_data['payload']['payment']['entity']

        gateway_order_id = entity.get('order_id')
        gateway_payment_id = entity.get('id')

        with transaction.atomic():

            payment = Payment.objects.select_for_update().filter(
                gateway_order_id=gateway_order_id
            ).first()

            if not payment:
                return Response(
                    {"error": "Payment record not found."},
                    status=status.HTTP_404_NOT_FOUND
                )

            if (
                entity.get('amount') != int(payment.amount * 100)
                or entity.get('currency') != payment.currency
            ):
                return Response(
                    {"error": "Webhook amount or currency mismatch."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            if event == 'payment.captured':

                if payment.status != 'captured':
                    payment.status = 'captured'
                    payment.gateway_payment_id = gateway_payment_id
                    payment.save()

                    payment.order.payment_status = 'paid'
                    payment.order.save(update_fields=[
                        'payment_status',
                        'updated_at'
                    ])

            elif event == 'payment.failed':

                if payment.status != 'captured':
                    payment.status = 'failed'
                    payment.gateway_payment_id = gateway_payment_id
                    payment.save()

                    payment.order.payment_status = 'failed'
                    payment.order.save(update_fields=[
                        'payment_status',
                        'updated_at'
                    ])

        return Response({"message": "Webhook processed."})

    except (KeyError, ValueError, TypeError):
        return Response(
            {"error": "Invalid webhook payload."},
            status=status.HTTP_400_BAD_REQUEST
        )