from django.contrib import admin

from .models import Board, Task


@admin.register(Board)
class BoardAdmin(admin.ModelAdmin):
    """Admin view for boards."""

    list_display = ['title', 'owner']
    filter_horizontal = ['members']


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    """Admin view for tasks."""

    list_display = ['title', 'board', 'status', 'priority', 'assignee']
    list_filter = ['status', 'priority', 'board']
