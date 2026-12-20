from rest_framework.permissions import BasePermission


class HasRole(BasePermission):

    allowed_roles = []

    def has_permission(self, request, view):

        user = request.user

        if not user or not user.is_authenticated:
            return False

        if user.is_superuser:
            return True

        return user.role in self.allowed_roles


class IsAdmin(HasRole):
    allowed_roles = ['admin']


class IsProductManager(HasRole):
    allowed_roles = ['product_manager']


class IsInventoryStaff(HasRole):
    allowed_roles = ['inventory_staff']


class IsOrderStaff(HasRole):
    allowed_roles = ['order_staff']


class IsSupportStaff(HasRole):
    allowed_roles = ['support_staff']


class IsAdminOrProductManager(HasRole):
    allowed_roles = ['admin', 'product_manager']