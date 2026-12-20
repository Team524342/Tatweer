from django.urls import path

from rest_framework_simplejwt.views import TokenRefreshView

from .views import (
    RegisterView,
    CustomLoginView,
    LogoutView,
    ProfileView,
    PasswordResetRequestView,
    PasswordResetConfirmView,
)


urlpatterns = [

    path('register/', RegisterView.as_view(), name='register'),

    path('login/', CustomLoginView.as_view(), name='login'),

    path('token/refresh/', TokenRefreshView.as_view(), name='token-refresh'),

    path('logout/', LogoutView.as_view(), name='logout'),

    path('profile/', ProfileView.as_view(), name='profile'),

    path(
        'password-reset/',
        PasswordResetRequestView.as_view(),
        name='password-reset'
    ),

    path(
        'password-reset/confirm/',
        PasswordResetConfirmView.as_view(),
        name='password-reset-confirm'
    ),

]



# ### back UP
# from django.urls import path
# from .views import RegisterView
# from rest_framework_simplejwt.views import TokenObtainPairView

# urlpatterns = [
#     path('register/', RegisterView.as_view(), name='register'),
#     path('login/', TokenObtainPairView.as_view(), name='login'),
# ]