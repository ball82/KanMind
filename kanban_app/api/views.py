from django.db.models import Q
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from kanban_app.models import Board
from .serializers import BoardListSerializer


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
