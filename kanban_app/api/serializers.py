from django.contrib.auth import get_user_model
from rest_framework import serializers

from auth_app.api.serializers import UserSerializer
from kanban_app.models import Board, Comment, Task


class BoardListSerializer(serializers.ModelSerializer):
    """Board with counters for the board overview."""

    owner_id = serializers.ReadOnlyField(source='owner.id')
    member_count = serializers.SerializerMethodField()
    ticket_count = serializers.SerializerMethodField()
    tasks_to_do_count = serializers.SerializerMethodField()
    tasks_high_prio_count = serializers.SerializerMethodField()

    class Meta:
        model = Board
        fields = [
            'id', 'title', 'members', 'member_count', 'ticket_count',
            'tasks_to_do_count', 'tasks_high_prio_count', 'owner_id',
        ]
        extra_kwargs = {'members': {'write_only': True}}

    def get_member_count(self, obj):
        """Return the number of board members."""
        return obj.members.count()

    def get_ticket_count(self, obj):
        """Return the number of all tasks on the board."""
        return obj.tasks.count()

    def get_tasks_to_do_count(self, obj):
        """Return the number of tasks with status 'to-do'."""
        return obj.tasks.filter(status='to-do').count()

    def get_tasks_high_prio_count(self, obj):
        """Return the number of tasks with priority 'high'."""
        return obj.tasks.filter(priority='high').count()


class TaskSerializer(serializers.ModelSerializer):
    """Task with nested assignee and reviewer data."""

    assignee = UserSerializer(read_only=True)
    reviewer = UserSerializer(read_only=True)
    comments_count = serializers.SerializerMethodField()

    class Meta:
        model = Task
        fields = [
            'id', 'title', 'description', 'status', 'priority',
            'assignee', 'reviewer', 'due_date', 'comments_count',
        ]

    def get_comments_count(self, obj):
        """Return the number of comments on the task."""
        return obj.comments.count()


class BoardDetailSerializer(serializers.ModelSerializer):
    """Board with full member data and all its tasks."""

    owner_id = serializers.ReadOnlyField(source='owner.id')
    members = UserSerializer(many=True, read_only=True)
    tasks = TaskSerializer(many=True, read_only=True)

    class Meta:
        model = Board
        fields = ['id', 'title', 'owner_id', 'members', 'tasks']


class BoardUpdateSerializer(serializers.ModelSerializer):
    """Update title and members, respond with full user data."""

    owner_data = UserSerializer(source='owner', read_only=True)
    members_data = UserSerializer(
        source='members', many=True, read_only=True
    )

    class Meta:
        model = Board
        fields = ['id', 'title', 'members', 'owner_data', 'members_data']
        extra_kwargs = {'members': {'write_only': True}}


class BoardIdSerializer(serializers.Serializer):
    """Check that a task request contains a board id as a number."""

    board = serializers.IntegerField()


class TaskCreateSerializer(TaskSerializer):
    """Create a task, assignee and reviewer are given by id."""

    assignee_id = serializers.PrimaryKeyRelatedField(
        queryset=get_user_model().objects.all(), source='assignee',
        write_only=True, required=False, allow_null=True,
    )
    reviewer_id = serializers.PrimaryKeyRelatedField(
        queryset=get_user_model().objects.all(), source='reviewer',
        write_only=True, required=False, allow_null=True,
    )

    class Meta(TaskSerializer.Meta):
        fields = [
            'id', 'board', 'title', 'description', 'status', 'priority',
            'assignee', 'reviewer', 'assignee_id', 'reviewer_id',
            'due_date', 'comments_count',
        ]

    def validate(self, attrs):
        """Check that assignee and reviewer are members of the board."""
        board = attrs.get('board') or self.instance.board
        for field in ['assignee', 'reviewer']:
            user = attrs.get(field)
            if user and not self.is_board_member(board, user):
                raise serializers.ValidationError(
                    {field: 'User must be a member of the board.'}
                )
        return attrs

    def is_board_member(self, board, user):
        """Return True if the user owns the board or is a member."""
        return board.owner == user or board.members.filter(
            pk=user.pk
        ).exists()


class TaskUpdateSerializer(TaskCreateSerializer):
    """Update a task, the board can not be changed."""

    class Meta(TaskCreateSerializer.Meta):
        fields = [
            'id', 'title', 'description', 'status', 'priority',
            'assignee', 'reviewer', 'assignee_id', 'reviewer_id',
            'due_date',
        ]


class CommentSerializer(serializers.ModelSerializer):
    """Comment with the author's full name."""

    author = serializers.ReadOnlyField(source='author.fullname')

    class Meta:
        model = Comment
        fields = ['id', 'created_at', 'author', 'content']
