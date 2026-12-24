from django.urls import path

from .views import (
    TicketListCreateView,
    TicketDetailView,
    TicketUpdateView,
    TicketMessageListCreateView,
    AssignTicketToMeView,
)

urlpatterns = [
    path('', TicketListCreateView.as_view(), name='ticket-list-create'),

    path('<int:pk>/', TicketDetailView.as_view(), name='ticket-detail'),

    path('<int:pk>/update/', TicketUpdateView.as_view(), name='ticket-update'),

    path(
        '<int:pk>/messages/',
        TicketMessageListCreateView.as_view(),
        name='ticket-messages'
    ),

    path(
        '<int:pk>/assign-me/',
        AssignTicketToMeView.as_view(),
        name='assign-ticket-to-me'
    ),
]