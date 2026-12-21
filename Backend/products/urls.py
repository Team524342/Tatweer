from django.urls import path

from .views import (
    ProductCreateView,
    ProductListView,
    ProductRetrieveView,
    ProductUpdateView,
    ProductDestroyView,
)


urlpatterns = [

    path(
        '',
        ProductListView.as_view(),
        name='product-list'
    ),

    path(
        'create/',
        ProductCreateView.as_view(),
        name='product-create'
    ),

    path(
        '<int:pk>/',
        ProductRetrieveView.as_view(),
        name='product-detail'
    ),

    path(
        'update/<int:pk>/',
        ProductUpdateView.as_view(),
        name='product-update'
    ),

    path(
        'delete/<int:pk>/',
        ProductDestroyView.as_view(),
        name='product-delete'
    ),

]

# ### Back UP

# # from django.urls import path
# # from .views import ProductCreateView,ProductListView,ProductRetriveView,ProductDestroyVIew,ProductUpdateView

# # urlpatterns = [
# #     path('create/',ProductCreateView.as_view()),
# #     path('',ProductListView.as_view()),
# #     path('update/<int:pk>/',ProductUpdateView.as_view()),
# #     path('delete/<int:pk>/',ProductDestroyVIew.as_view()),
# #     path('retrive/<int:pk>/',ProductRetriveView.as_view()),
# # ]



# from django.urls import path

# from .views import (
#     ProductCreateView,
#     ProductListView,
#     ProductRetrieveView,
#     ProductUpdateView,
#     ProductDestroyView,
# )

# urlpatterns = [
#     path("", ProductListView.as_view(), name="product-list"),
#     path("create/", ProductCreateView.as_view(), name="product-create"),
#     path("<int:pk>/", ProductRetrieveView.as_view(), name="product-detail"),
#     path("update/<int:pk>/", ProductUpdateView.as_view(), name="product-update"),
#     path("delete/<int:pk>/", ProductDestroyView.as_view(), name="product-delete"),
# ]
