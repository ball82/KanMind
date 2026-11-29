from rest_framework.permissions import BasePermission


class IsBoardMemberOrOwner(BasePermission):
    """Allow access only to the board owner or its members."""

    def has_object_permission(self, request, view, obj):
        """Check if the user owns the board or is a member."""
        user = request.user
        return obj.owner == user or obj.members.filter(pk=user.pk).exists()


class IsBoardOwner(BasePermission):
    """Allow access only to the board owner."""

    def has_object_permission(self, request, view, obj):
        """Check if the user owns the board."""
        return obj.owner == request.user
