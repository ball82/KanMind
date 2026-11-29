from django.conf import settings
from django.db import models


class Board(models.Model):
    """A Kanban board with one owner and several members."""

    title = models.CharField(max_length=255)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='owned_boards',
    )
    members = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name='boards',
        blank=True,
    )

    class Meta:
        verbose_name = 'board'
        verbose_name_plural = 'boards'
        ordering = ['title']

    def __str__(self):
        """Return the board title for display, e.g. in the admin."""
        return self.title
