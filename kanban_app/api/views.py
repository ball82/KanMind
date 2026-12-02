from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from kanban_app.models import Board, Comment, Task
from .permissions import (
    IsBoardMemberOrOwner, IsBoardOwner, IsCommentAuthor,
    IsTaskBoardMember, IsTaskCreatorOrBoardOwner,
)
from .serializers import (
    BoardDetailSerializer, BoardIdSerializer, BoardListSerializer,
    BoardUpdateSerializer, CommentSerializer, TaskCreateSerializer,
    TaskUpdateSerializer,
)


class BoardListCreateView(generics.ListCreateAPIView):
    """List the user's boards or create a new board."""

    queryset = Board.objects.all()
    serializer_class = BoardListSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """Return only boards the user owns or is a member of."""
        user = self.request.user
        return Board.objects.filter(
            Q(owner=user) | Q(members=user)
        ).distinct()

    def perform_create(self, serializer):
        """Save the new board with the current user as owner."""
        serializer.save(owner=self.request.user)


class BoardDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Show, update or delete a single board."""

    queryset = Board.objects.all()
    serializer_class = BoardDetailSerializer
    permission_classes = [IsAuthenticated, IsBoardMemberOrOwner]
    http_method_names = ['get', 'patch', 'delete']

    def get_permissions(self):
        """Allow deleting only for the board owner."""
        if self.request.method == 'DELETE':
            return [IsAuthenticated(), IsBoardOwner()]
        return super().get_permissions()

    def get_serializer_class(self):
        """Use the update serializer for PATCH requests."""
        if self.request.method == 'PATCH':
            return BoardUpdateSerializer
        return super().get_serializer_class()


class TaskCreateView(generics.CreateAPIView):
    """Create a new task on a board the user belongs to."""

    queryset = Task.objects.all()
    serializer_class = TaskCreateSerializer
    permission_classes = [IsAuthenticated, IsBoardMemberOrOwner]

    def create(self, request, *args, **kwargs):
        """Check the board id, then that the board exists and is allowed."""
        board_check = BoardIdSerializer(data=request.data)
        board_check.is_valid(raise_exception=True)
        board_id = board_check.validated_data['board']
        board = get_object_or_404(Board, pk=board_id)
        self.check_object_permissions(request, board)
        return super().create(request, *args, **kwargs)

    def perform_create(self, serializer):
        """Save the task with the current user as creator."""
        serializer.save(created_by=self.request.user)


class TaskDetailView(generics.UpdateAPIView, generics.DestroyAPIView):
    """Update or delete a single task of a board the user belongs to."""

    queryset = Task.objects.all()
    serializer_class = TaskUpdateSerializer
    permission_classes = [IsAuthenticated, IsTaskBoardMember]
    http_method_names = ['patch', 'delete']

    def get_permissions(self):
        """Allow deleting only for the task creator or board owner."""
        if self.request.method == 'DELETE':
            return [IsAuthenticated(), IsTaskCreatorOrBoardOwner()]
        return super().get_permissions()


class AssignedTasksView(generics.ListAPIView):
    """List all tasks assigned to the current user."""

    queryset = Task.objects.all()
    serializer_class = TaskCreateSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """Return only tasks where the user is the assignee."""
        return Task.objects.filter(assignee=self.request.user)


class ReviewingTasksView(generics.ListAPIView):
    """List all tasks the current user has to review."""

    queryset = Task.objects.all()
    serializer_class = TaskCreateSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """Return only tasks where the user is the reviewer."""
        return Task.objects.filter(reviewer=self.request.user)


class CommentListCreateView(generics.ListCreateAPIView):
    """List or create comments of a task on a board the user belongs to."""

    queryset = Comment.objects.all()
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticated, IsTaskBoardMember]

    def get_task(self):
        """Return the task from the URL and check the user's access."""
        task = get_object_or_404(Task, pk=self.kwargs['task_id'])
        self.check_object_permissions(self.request, task)
        return task

    def get_queryset(self):
        """Return only the comments of the task, oldest first."""
        return self.get_task().comments.all()

    def perform_create(self, serializer):
        """Save the comment with its task and the current user as author."""
        serializer.save(task=self.get_task(), author=self.request.user)


class CommentDeleteView(generics.DestroyAPIView):
    """Delete a comment, only allowed for its author."""

    queryset = Comment.objects.all()
    permission_classes = [IsAuthenticated, IsCommentAuthor]
    lookup_url_kwarg = 'comment_id'

    def get_queryset(self):
        """Return only the comments of the task from the URL."""
        return Comment.objects.filter(task_id=self.kwargs['task_id'])
