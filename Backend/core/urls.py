from django.urls import path
from . import views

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
]
