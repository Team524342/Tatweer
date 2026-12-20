from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):

    list_display = (
        'id',
        'username',
        'email',
        'role',
        'is_staff',
        'is_active',
    )

    list_filter = UserAdmin.list_filter + ('role',)

    search_fields = UserAdmin.search_fields + (
        'email',
        'phone_number',
    )

    readonly_fields = (
        'date_joined',
        'last_login',
        'updated_at',
    )

    fieldsets = UserAdmin.fieldsets + (
        ('Additional Information', {
            'fields': (
                'phone_number',
                'role',
                'updated_at',
            )
        }),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Additional Information', {
            'classes': ('wide',),
            'fields': (
                'email',
                'first_name',
                'last_name',
                'phone_number',
                'role',
            ),
        }),
    )