from django.urls import path
from . import views
from .models import UserStats
urlpatterns = [
    # Auth
    path('auth/register/', views.register_user),
    path('auth/login/', views.login_user),

        # Telegram linking
    path('auth/link-telegram/', views.link_telegram),

    # Tasks
    path("tasks/", views.list_tasks),
    path("tasks/create/", views.create_task),
    path("tasks/<int:pk>/", views.get_task),
    path("tasks/<int:pk>/update/", views.update_task),
    path("tasks/<int:pk>/delete/", views.delete_task),  

    path("stats/", views.stats),
    path("stats/update/", views.update_stats),
    path('api/health/', views.health_check, name='health_check'),

    # daily bonus
    path("daily-bonus/", views.daily_bonus),



]
