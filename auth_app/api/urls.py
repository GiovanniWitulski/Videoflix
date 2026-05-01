from django.urls import path
from .views import (
    CookieTokenRefreshView, 
    PasswordResetView, 
    RegisterView, 
    LoginView, 
    LogoutView, 
    ActivateView, 
    PasswordResetConfirmView
)
urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('activate/<str:uidb64>/<str:token>/', ActivateView.as_view(), name='activate'),
    path('password_reset/', PasswordResetView.as_view(), name='password_reset_request'),
    path('password_confirm/<str:uidb64>/<str:token>/', PasswordResetConfirmView.as_view(), name='password_reset_confirm'),
    path('password_reset_confirm/', PasswordResetConfirmView.as_view(), name='password_reset_confirm'),
    path('token/refresh/', CookieTokenRefreshView.as_view(), name='token_refresh'),
]