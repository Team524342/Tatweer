from django.contrib import admin

from .models import SupportTicket, TicketMessage


class TicketMessageInline(admin.TabularInline):

    model = TicketMessage
    extra = 0
    readonly_fields = (
        'sender',
        'message',
        'is_staff_reply',
        'created_at',
    )


@admin.register(SupportTicket)
class SupportTicketAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'ticket_number',
        'subject',
        'user',
        'assigned_to',
        'category',
        'priority',
        'status',
        'created_at',
    )

    list_filter = (
        'status',
        'priority',
        'category',
        'created_at',
    )

    search_fields = (
        'ticket_number',
        'subject',
        'user__username',
        'user__email',
    )

    readonly_fields = (
        'ticket_number',
        'user',
        'created_at',
        'updated_at',
    )

    inlines = [TicketMessageInline]


@admin.register(TicketMessage)
class TicketMessageAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'ticket',
        'sender',
        'is_staff_reply',
        'created_at',
    )

    list_filter = (
        'is_staff_reply',
        'created_at',
    )

    search_fields = (
        'ticket__subject',
        'sender__username',
        'message',
    )

    readonly_fields = (
        'ticket',
        'sender',
        'message',
        'is_staff_reply',
        'created_at',
    )