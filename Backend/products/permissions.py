from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsProductManagerOrAdminOrReadOnly(BasePermission):

    allowed_roles = ['admin', 'product_manager']

    def has_permission(self, request, view):

        # Anyone can read products.
        if request.method in SAFE_METHODS:
            return True

        user = request.user

        # Only admins and product managers can modify products.
        return bool(
            user
            and user.is_authenticated
            and (
                user.is_superuser
                or user.role in self.allowed_roles
            )
        )