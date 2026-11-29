from django.contrib import admin

from .models import Board


@admin.register(Board)
class BoardAdmin(admin.ModelAdmin):
    """Admin view for boards."""

    list_display = ['title', 'owner']
    filter_horizontal = ['members']
