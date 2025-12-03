from django.contrib import admin
from .models import Task, Option


class OptionInline(admin.TabularInline):
    model = Option
    extra = 1

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('title', 'type', 'category', 'user', 'created_at')
    list_filter = ('type', 'category', 'created_at')
    search_fields = ('title', 'category', 'user__username')
    inlines = [OptionInline]


@admin.register(Option)
class OptionAdmin(admin.ModelAdmin):
    list_display = ('text', 'task', 'correct')
    list_filter = ('correct',)
    search_fields = ('text', 'task__title')
