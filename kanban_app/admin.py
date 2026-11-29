from django.contrib import admin

from .models import Board, Comment, Task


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


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    """Admin view for comments."""

    list_display = ['task', 'author', 'created_at']
