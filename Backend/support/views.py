from django.db import transaction
from django.shortcuts import get_object_or_404

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated

from .models import SupportTicket, TicketMessage
from .serializers import (
    SupportTicketSerializer,
    TicketMessageSerializer,
    CreateTicketSerializer,
    CreateTicketMessageSerializer,
    UpdateTicketSerializer
)
from .permissions import IsSupportStaff


def is_support_staff(user):

    return (
        user.is_authenticated
        and (
            user.is_superuser
            or user.role in ['admin', 'support_staff']
        )
    )


class TicketListCreateView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        tickets = SupportTicket.objects.select_related(
            'user',
            'assigned_to',
            'order'
        ).order_by('-created_at')

        if not is_support_staff(request.user):
            tickets = tickets.filter(user=request.user)

        ticket_status = request.query_params.get('status')
        priority = request.query_params.get('priority')

        if ticket_status:
            tickets = tickets.filter(status=ticket_status)

        if priority:
            tickets = tickets.filter(priority=priority)

        return Response(
            SupportTicketSerializer(tickets, many=True).data
        )

    def post(self, request):

        serializer = CreateTicketSerializer(
            data=request.data,
            context={'request': request}
        )

        serializer.is_valid(raise_exception=True)

        ticket = serializer.save(user=request.user)

        return Response(
            SupportTicketSerializer(ticket).data,
            status=status.HTTP_201_CREATED
        )


class TicketDetailView(APIView):

    permission_classes = [IsAuthenticated]

    def get_ticket(self, request, pk):

        tickets = SupportTicket.objects.select_related(
            'user',
            'assigned_to',
            'order'
        )

        if is_support_staff(request.user):
            return get_object_or_404(tickets, pk=pk)

        return get_object_or_404(
            tickets,
            pk=pk,
            user=request.user
        )

    def get(self, request, pk):

        ticket = self.get_ticket(request, pk)

        return Response(SupportTicketSerializer(ticket).data)


class TicketUpdateView(APIView):

    permission_classes = [IsAuthenticated, IsSupportStaff]

    def patch(self, request, pk):

        ticket = get_object_or_404(
            SupportTicket,
            pk=pk
        )

        serializer = UpdateTicketSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        data = serializer.validated_data

        if not data:
            return Response(
                {"error": "Provide at least one field to update."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if 'assigned_to' in data:

            assigned_user_id = data['assigned_to']

            if assigned_user_id is None:
                ticket.assigned_to = None

            else:
                from django.contrib.auth import get_user_model

                User = get_user_model()

                assigned_user = get_object_or_404(
                    User,
                    pk=assigned_user_id
                )

                if not (
                    assigned_user.is_superuser
                    or assigned_user.role in ['admin', 'support_staff']
                ):
                    return Response(
                        {"error": "Assigned user must be support staff or admin."},
                        status=status.HTTP_400_BAD_REQUEST
                    )

                ticket.assigned_to = assigned_user

        if 'status' in data:
            ticket.status = data['status']

        if 'priority' in data:
            ticket.priority = data['priority']

        ticket.save()

        return Response({
            "message": "Ticket updated successfully.",
            "ticket": SupportTicketSerializer(ticket).data
        })


class TicketMessageListCreateView(APIView):

    permission_classes = [IsAuthenticated]

    def get_ticket(self, request, pk):

        tickets = SupportTicket.objects.all()

        if is_support_staff(request.user):
            return get_object_or_404(tickets, pk=pk)

        return get_object_or_404(
            tickets,
            pk=pk,
            user=request.user
        )

    def get(self, request, pk):

        ticket = self.get_ticket(request, pk)

        messages = ticket.messages.select_related(
            'sender'
        ).order_by('created_at')

        return Response(
            TicketMessageSerializer(messages, many=True).data
        )

    def post(self, request, pk):

        with transaction.atomic():

            ticket = get_object_or_404(
                SupportTicket.objects.select_for_update(),
                pk=pk
            )

            staff = is_support_staff(request.user)

            if not staff and ticket.user_id != request.user.id:
                return Response(
                    {"error": "You cannot reply to this ticket."},
                    status=status.HTTP_403_FORBIDDEN
                )

            if ticket.status == 'closed':
                return Response(
                    {"error": "This ticket is closed."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            serializer = CreateTicketMessageSerializer(
                data=request.data
            )

            serializer.is_valid(raise_exception=True)

            message = TicketMessage.objects.create(
                ticket=ticket,
                sender=request.user,
                message=serializer.validated_data['message'],
                is_staff_reply=staff
            )

            if staff:
                ticket.status = 'in_progress'
            else:
                ticket.status = 'open'

            ticket.save(update_fields=['status', 'updated_at'])

        return Response(
            TicketMessageSerializer(message).data,
            status=status.HTTP_201_CREATED
        )


class AssignTicketToMeView(APIView):

    permission_classes = [IsAuthenticated, IsSupportStaff]

    def post(self, request, pk):

        ticket = get_object_or_404(
            SupportTicket,
            pk=pk
        )

        if ticket.status == 'closed':
            return Response(
                {"error": "Cannot assign a closed ticket."},
                status=status.HTTP_400_BAD_REQUEST
            )

        ticket.assigned_to = request.user

        if ticket.status == 'open':
            ticket.status = 'in_progress'

        ticket.save()

        return Response({
            "message": "Ticket assigned successfully.",
            "ticket": SupportTicketSerializer(ticket).data
        })