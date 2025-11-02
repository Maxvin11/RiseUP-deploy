from django.urls import path
from .views import register_user, login_user, user_profile

urlpatterns = [
    path('auth/register/', register_user),
    path('auth/login/', login_user),
    path('user/profile/', user_profile),
]
