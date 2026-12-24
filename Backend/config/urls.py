from django.contrib import admin
from django.urls import path, include

from django.conf import settings
from django.conf.urls.static import static


urlpatterns = [

    path('admin/', admin.site.urls),

    path('accounts/', include('accounts.urls')),

    path('product/', include('products.urls')),

    path('cart/', include('cart.urls')),

    path('wishlist/', include('wishlist.urls')),

    path('orders/', include('orders.urls')),

    path('payments/', include('payments.urls')),

    path('inventory/', include('inventory.urls')),

    path('reviews/', include('reviews.urls')),

    path('support/', include('support.urls')),

]


if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )


# ### Back UP

# from django.contrib import admin
# from django.urls import path, include

# urlpatterns = [
#     path('admin/', admin.site.urls),
#     path('accounts/', include('accounts.urls')),
#     path('product/', include('products.urls'))
# ]
