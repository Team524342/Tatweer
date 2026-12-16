# from django.shortcuts import render
# from rest_framework.generics import CreateAPIView,ListAPIView,RetrieveAPIView,UpdateAPIView,DestroyAPIView
# from .models import Product
# from .serializer import ProductSerializer
# from rest_framework.permissions import AllowAny


# class ProductCreateView(CreateAPIView):
#     queryset = Product.objects.all()
#     serializer_class = ProductSerializer
#     permission_classes = [AllowAny]

# class ProductListView(ListAPIView):
#     queryset = Product.objects.all()
#     serializer_class = ProductSerializer
#     permission_classes = [AllowAny]

# class ProductRetriveView(RetrieveAPIView):
#     queryset = Product.objects.all()
#     serializer_class = ProductSerializer
#     permission_classes = [AllowAny]

# class ProductUpdateView(UpdateAPIView):
#     queryset = Product.objects.all()
#     serializer_class = ProductSerializer
#     permission_classes = [AllowAny]

# class ProductDestroyVIew(DestroyAPIView):
#     queryset = Product.objects.all()
#     serializer_class = ProductSerializer
#     permission_classes = [AllowAny]

from rest_framework import filters
from rest_framework.generics import (
    CreateAPIView,
    DestroyAPIView,
    ListAPIView,
    RetrieveAPIView,
    UpdateAPIView,
)
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import BasePermission, SAFE_METHODS

from .models import Product
from .serializer import ProductSerializer


class IsProductManagerOrAdmin(BasePermission):
    allowed_roles = {"admin", "product_manager"}

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True

        user = request.user
        return bool(
            user
            and user.is_authenticated
            and (
                user.is_superuser
                or user.role in self.allowed_roles
            )
        )


class ProductPagination(PageNumberPagination):
    page_size = 12
    page_size_query_param = "page_size"
    max_page_size = 100


class ProductQuerysetMixin:
    serializer_class = ProductSerializer
    permission_classes = [IsProductManagerOrAdmin]

    def get_queryset(self):
        queryset = Product.objects.all()
        user = self.request.user

        if not (
            user.is_authenticated
            and (
                user.is_superuser
                or user.role in IsProductManagerOrAdmin.allowed_roles
            )
        ):
            queryset = queryset.filter(is_active=True)

        return queryset


class ProductCreateView(ProductQuerysetMixin, CreateAPIView):
    pass


class ProductListView(ProductQuerysetMixin, ListAPIView):
    pagination_class = ProductPagination
    filter_backends = [
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
    search_fields = [
        "name", "brand", "category", "sku", "description"
    ]
    ordering_fields = ["name", "price", "created_at"]
    ordering = ["-created_at"]


class ProductRetrieveView(ProductQuerysetMixin, RetrieveAPIView):
    lookup_field = "pk"


class ProductUpdateView(ProductQuerysetMixin, UpdateAPIView):
    lookup_field = "pk"


class ProductDestroyView(ProductQuerysetMixin, DestroyAPIView):
    lookup_field = "pk"
