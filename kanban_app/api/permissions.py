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


class IsTaskBoardMember(BasePermission):
    """Allow access only to members or the owner of the task's board."""

    def has_object_permission(self, request, view, obj):
        """Check the board the task belongs to."""
        board = obj.board
        user = request.user
        return board.owner == user or board.members.filter(pk=user.pk).exists()


class IsTaskCreatorOrBoardOwner(BasePermission):
    """Allow access only to the task creator or the board owner."""

    def has_object_permission(self, request, view, obj):
        """Check if the user created the task or owns its board."""
        user = request.user
        return obj.created_by == user or obj.board.owner == user


class IsCommentAuthor(BasePermission):
    """Allow access only to the author of the comment."""

    def has_object_permission(self, request, view, obj):
        """Check if the user wrote the comment."""
        return obj.author == request.user
