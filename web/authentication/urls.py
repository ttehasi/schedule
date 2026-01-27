from django.urls import path
from .views import (
    EmailLoginView, 
    EmailRegisterView,
    ChangePasswordView,
    LogoutView,
    CustomTokenRefreshView
)
from rest_framework_simplejwt.views import TokenRefreshView

urlpatterns = [
    path('login/', EmailLoginView.as_view(), name='login'),
    path('register/', EmailRegisterView.as_view(), name='register'),
    path('change-password/', ChangePasswordView.as_view(), name='change-password'),
    path('refresh/', CustomTokenRefreshView.as_view(), name='token-refresh'),
    path('logout/', LogoutView.as_view(), name='logout'),
]