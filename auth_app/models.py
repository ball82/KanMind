from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    """User model that logs in with email and has a full name."""

    email = models.EmailField(unique=True)
    fullname = models.CharField(max_length=150)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'fullname']

    class Meta:
        verbose_name = 'user'
        verbose_name_plural = 'users'
        ordering = ['fullname']

    def __str__(self):
        """Return the full name for display, e.g. in the admin."""
        return self.fullname
