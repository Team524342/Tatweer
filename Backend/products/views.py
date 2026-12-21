from decimal import Decimal, InvalidOperation

from rest_framework import filters, generics
from rest_framework.pagination import PageNumberPagination
from rest_framework.exceptions import ValidationError

from .models import Product
from .serializer import ProductSerializer
from .permissions import IsProductManagerOrAdminOrReadOnly


# -------------------------
# PAGINATION
# -------------------------

class ProductPagination(PageNumberPagination):

    page_size = 12
    page_size_query_param = 'page_size'
    max_page_size = 100


# -------------------------
# COMMON PRODUCT VIEW
# -------------------------

class ProductQuerysetMixin:

    serializer_class = ProductSerializer

    permission_classes = [
        IsProductManagerOrAdminOrReadOnly
    ]

    def get_queryset(self):

        queryset = Product.objects.all()

        user = self.request.user

        can_manage = (
            user.is_authenticated
            and (
                user.is_superuser
                or user.role in ['admin', 'product_manager']
            )
        )

        # Customers only see active products.
        if not can_manage:
            queryset = queryset.filter(is_active=True)

        # Category filter.
        category = self.request.query_params.get('category')

        if category:
            queryset = queryset.filter(
                category__iexact=category
            )

        # Brand filter.
        brand = self.request.query_params.get('brand')

        if brand:
            queryset = queryset.filter(
                brand__icontains=brand
            )

        # Minimum price filter.
        min_price = self.request.query_params.get('min_price')

        if min_price:
            queryset = queryset.filter(
                price__gte=self.get_price(min_price)
            )

        # Maximum price filter.
        max_price = self.request.query_params.get('max_price')

        if max_price:
            queryset = queryset.filter(
                price__lte=self.get_price(max_price)
            )

        if min_price and max_price:
            if self.get_price(min_price) > self.get_price(max_price):
                raise ValidationError({
                    'price': 'Minimum price cannot exceed maximum price.'
                })

        # Stock availability filter.
        in_stock = self.request.query_params.get('in_stock')

        if in_stock is not None:

            if in_stock.lower() == 'true':
                queryset = queryset.filter(stock__gt=0)

            elif in_stock.lower() == 'false':
                queryset = queryset.filter(stock=0)

            else:
                raise ValidationError({
                    'in_stock': 'Use true or false.'
                })

        # Only managers can filter by active/inactive status.
        is_active = self.request.query_params.get('is_active')

        if can_manage and is_active is not None:

            if is_active.lower() == 'true':
                queryset = queryset.filter(is_active=True)

            elif is_active.lower() == 'false':
                queryset = queryset.filter(is_active=False)

            else:
                raise ValidationError({
                    'is_active': 'Use true or false.'
                })

        return queryset

    def get_price(self, value):

        try:
            price = Decimal(value)

            if not price.is_finite() or price < 0:
                raise InvalidOperation

            return price

        except (InvalidOperation, ValueError):
            raise ValidationError({
                'price': 'Enter a valid non-negative price.'
            })


# -------------------------
# CREATE PRODUCT
# -------------------------

class ProductCreateView(
    ProductQuerysetMixin,
    generics.CreateAPIView
):
    pass


# -------------------------
# LIST PRODUCTS
# -------------------------

class ProductListView(
    ProductQuerysetMixin,
    generics.ListAPIView
):

    pagination_class = ProductPagination

    filter_backends = [
        filters.SearchFilter,
        filters.OrderingFilter,
    ]

    search_fields = [
        'name',
        'brand',
        'category',
        'sku',
        'description',
    ]

    ordering_fields = [
        'name',
        'price',
        'created_at',
        'stock',
    ]

    ordering = ['-created_at']


# -------------------------
# PRODUCT DETAILS
# -------------------------

class ProductRetrieveView(
    ProductQuerysetMixin,
    generics.RetrieveAPIView
):
    lookup_field = 'pk'


# -------------------------
# UPDATE PRODUCT
# -------------------------

class ProductUpdateView(
    ProductQuerysetMixin,
    generics.UpdateAPIView
):
    lookup_field = 'pk'


# -------------------------
# DELETE PRODUCT
# -------------------------

class ProductDestroyView(
    ProductQuerysetMixin,
    generics.DestroyAPIView
):

    lookup_field = 'pk'

    def perform_destroy(self, instance):

        # Soft delete instead of permanent deletion.
        instance.is_active = False

        instance.save(
            update_fields=['is_active', 'updated_at']
        )

# #### Backup

# # from django.shortcuts import render
# # from rest_framework.generics import CreateAPIView,ListAPIView,RetrieveAPIView,UpdateAPIView,DestroyAPIView
# # from .models import Product
# # from .serializer import ProductSerializer
# # from rest_framework.permissions import AllowAny


# # class ProductCreateView(CreateAPIView):
# #     queryset = Product.objects.all()
# #     serializer_class = ProductSerializer
# #     permission_classes = [AllowAny]

# # class ProductListView(ListAPIView):
# #     queryset = Product.objects.all()
# #     serializer_class = ProductSerializer
# #     permission_classes = [AllowAny]

# # class ProductRetriveView(RetrieveAPIView):
# #     queryset = Product.objects.all()
# #     serializer_class = ProductSerializer
# #     permission_classes = [AllowAny]

# # class ProductUpdateView(UpdateAPIView):
# #     queryset = Product.objects.all()
# #     serializer_class = ProductSerializer
# #     permission_classes = [AllowAny]

# # class ProductDestroyVIew(DestroyAPIView):
# #     queryset = Product.objects.all()
# #     serializer_class = ProductSerializer
# #     permission_classes = [AllowAny]

# from rest_framework import filters
# from rest_framework.generics import (
#     CreateAPIView,
#     DestroyAPIView,
#     ListAPIView,
#     RetrieveAPIView,
#     UpdateAPIView,
# )
# from rest_framework.pagination import PageNumberPagination
# from rest_framework.permissions import BasePermission, SAFE_METHODS

# from .models import Product
# from .serializer import ProductSerializer


# class IsProductManagerOrAdmin(BasePermission):
#     allowed_roles = {"admin", "product_manager"}

#     def has_permission(self, request, view):
#         if request.method in SAFE_METHODS:
#             return True

#         user = request.user
#         return bool(
#             user
#             and user.is_authenticated
#             and (
#                 user.is_superuser
#                 or user.role in self.allowed_roles
#             )
#         )


# class ProductPagination(PageNumberPagination):
#     page_size = 12
#     page_size_query_param = "page_size"
#     max_page_size = 100


# class ProductQuerysetMixin:
#     serializer_class = ProductSerializer
#     permission_classes = [IsProductManagerOrAdmin]

#     def get_queryset(self):
#         queryset = Product.objects.all()
#         user = self.request.user

#         if not (
#             user.is_authenticated
#             and (
#                 user.is_superuser
#                 or user.role in IsProductManagerOrAdmin.allowed_roles
#             )
#         ):
#             queryset = queryset.filter(is_active=True)

#         return queryset


# class ProductCreateView(ProductQuerysetMixin, CreateAPIView):
#     pass


# class ProductListView(ProductQuerysetMixin, ListAPIView):
#     pagination_class = ProductPagination
#     filter_backends = [
#         filters.SearchFilter,
#         filters.OrderingFilter,
#     ]
#     search_fields = [
#         "name", "brand", "category", "sku", "description"
#     ]
#     ordering_fields = ["name", "price", "created_at"]
#     ordering = ["-created_at"]


# class ProductRetrieveView(ProductQuerysetMixin, RetrieveAPIView):
#     lookup_field = "pk"


# class ProductUpdateView(ProductQuerysetMixin, UpdateAPIView):
#     lookup_field = "pk"


# class ProductDestroyView(ProductQuerysetMixin, DestroyAPIView):
#     lookup_field = "pk"
