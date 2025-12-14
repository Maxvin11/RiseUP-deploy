from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # Auth
    path('auth/register/', views.register_user),
    path('auth/login/', views.login_user),

    # Telegram linking
    path('auth/link-telegram/', views.link_telegram),

    # Statistic uchun
    path("stats/", views.stats),
    path("stats/update/", views.update_stats),
    path('api/health/', views.health_check, name='health_check'),

    # daily bonus
    path("daily-bonus/", views.daily_bonus),

    # settings profile
    path('settings/profile/', views.get_profile, name='get_profile'),
    path('settings/name/', views.update_name, name='update_name'),
    path('settings/password/', views.change_password, name='change_password'),

    # Tasks
    path("tasks/", views.list_tasks),
    path("tasks/create/", views.create_task),
    path("tasks/<int:pk>/", views.get_task),
    path("tasks/<int:pk>/update/", views.update_task),
    path("tasks/<int:pk>/delete/", views.delete_task),  

    # Admin panel
    path('admin/dashboard/', views.admin_dashboard),
    path('admin/users/', views.admin_users),
    path('admin/tasks/', views.admin_tasks),
    path('admin/tasks/<int:pk>/', views.admin_delete_task),
    path('admin/users/<int:pk>/', views.admin_delete_user)
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)