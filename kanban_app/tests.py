from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from auth_app.models import CustomUser
from kanban_app.models import Board, Comment, Task


def create_user(email):
    """Create and return a user with a default password and name."""
    return CustomUser.objects.create_user(
        username=email, email=email, password='test1234',
        fullname='Test User',
    )


class KanbanTestCase(APITestCase):
    """Shared setup for all kanban tests: three users and one board."""

    def setUp(self):
        """Create owner, member, outsider and one board."""
        self.owner = create_user('owner@example.com')
        self.member = create_user('member@example.com')
        self.outsider = create_user('outsider@example.com')
        self.board = Board.objects.create(title='Board', owner=self.owner)
        self.board.members.add(self.owner, self.member)
        self.client.force_authenticate(user=self.owner)


class BoardTests(KanbanTestCase):
    """Tests for the board endpoints."""

    def setUp(self):
        """Use the shared setup and add the board URLs."""
        super().setUp()
        self.list_url = reverse('board-list-create')
        self.detail_url = reverse('board-detail', args=[self.board.id])

    def test_list_boards(self):
        """The owner sees their board in the list."""
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_list_boards_outsider_sees_nothing(self):
        """A user who is not on the board gets an empty list."""
        self.client.force_authenticate(user=self.outsider)
        response = self.client.get(self.list_url)
        self.assertEqual(response.data, [])

    def test_list_boards_not_logged_in(self):
        """Without login the request returns status 401."""
        self.client.force_authenticate(user=None)
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_board(self):
        """A logged in user can create a board and becomes the owner."""
        data = {'title': 'New', 'members': [self.member.id]}
        response = self.client.post(self.list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['owner_id'], self.owner.id)

    def test_board_detail(self):
        """A member can see the board with its members and tasks."""
        self.client.force_authenticate(user=self.member)
        response = self.client.get(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['members']), 2)

    def test_board_detail_outsider_forbidden(self):
        """A user who is not on the board gets status 403."""
        self.client.force_authenticate(user=self.outsider)
        response = self.client.get(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_board_detail_not_found(self):
        """An unknown board id returns status 404."""
        url = reverse('board-detail', args=[999])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_update_board(self):
        """A member can change the title of the board."""
        data = {'title': 'Changed'}
        response = self.client.patch(self.detail_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], 'Changed')

    def test_delete_board_member_forbidden(self):
        """A member who is not the owner can not delete the board."""
        self.client.force_authenticate(user=self.member)
        response = self.client.delete(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_delete_board_owner(self):
        """The owner can delete the board."""
        response = self.client.delete(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Board.objects.exists())


class TaskCreateTests(KanbanTestCase):
    """Tests for POST /api/tasks/."""

    def setUp(self):
        """Use the shared setup and prepare valid task data."""
        super().setUp()
        self.url = reverse('task-create')
        self.data = {
            'board': self.board.id, 'title': 'Task',
            'status': 'to-do', 'priority': 'high',
            'assignee_id': self.member.id,
        }

    def test_create_task(self):
        """A member can create a task, the creator is saved."""
        response = self.client.post(self.url, self.data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Task.objects.get().created_by, self.owner)

    def test_create_task_outsider_forbidden(self):
        """A user who is not on the board gets status 403."""
        self.client.force_authenticate(user=self.outsider)
        response = self.client.post(self.url, self.data, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_create_task_board_not_found(self):
        """An unknown board id returns status 404."""
        self.data['board'] = 999
        response = self.client.post(self.url, self.data, format='json')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_create_task_board_missing(self):
        """A request without a board returns status 400."""
        del self.data['board']
        response = self.client.post(self.url, self.data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_task_board_not_a_number(self):
        """A board id that is not a number returns status 400."""
        self.data['board'] = 'abc'
        response = self.client.post(self.url, self.data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_task_assignee_not_member(self):
        """An assignee who is not on the board returns status 400."""
        self.data['assignee_id'] = self.outsider.id
        response = self.client.post(self.url, self.data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class TaskDetailTests(KanbanTestCase):
    """Tests for PATCH and DELETE /api/tasks/{id}/."""

    def setUp(self):
        """Use the shared setup and create one task by the owner."""
        super().setUp()
        self.task = Task.objects.create(
            board=self.board, title='Task', created_by=self.owner,
        )
        self.url = reverse('task-detail', args=[self.task.id])

    def test_update_task(self):
        """A member can change the task."""
        self.client.force_authenticate(user=self.member)
        data = {'title': 'Changed', 'reviewer_id': self.owner.id}
        response = self.client.patch(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['reviewer']['id'], self.owner.id)

    def test_update_task_outsider_forbidden(self):
        """A user who is not on the board gets status 403."""
        self.client.force_authenticate(user=self.outsider)
        response = self.client.patch(self.url, {'title': 'X'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_update_task_not_found(self):
        """An unknown task id returns status 404."""
        url = reverse('task-detail', args=[999])
        response = self.client.patch(url, {'title': 'X'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_delete_task_member_forbidden(self):
        """A member who did not create the task can not delete it."""
        self.client.force_authenticate(user=self.member)
        response = self.client.delete(self.url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_delete_task_owner(self):
        """The board owner can delete the task."""
        response = self.client.delete(self.url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Task.objects.exists())


class TaskListTests(KanbanTestCase):
    """Tests for the assigned-to-me and reviewing task lists."""

    def setUp(self):
        """Create one task assigned to the member, reviewed by the owner."""
        super().setUp()
        Task.objects.create(
            board=self.board, title='Task',
            assignee=self.member, reviewer=self.owner,
        )

    def test_assigned_to_me(self):
        """The member sees the task assigned to them."""
        self.client.force_authenticate(user=self.member)
        response = self.client.get(reverse('tasks-assigned-to-me'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_assigned_to_me_empty(self):
        """The owner has no tasks assigned and gets an empty list."""
        response = self.client.get(reverse('tasks-assigned-to-me'))
        self.assertEqual(response.data, [])

    def test_reviewing(self):
        """The owner sees the task they have to review."""
        response = self.client.get(reverse('tasks-reviewing'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_reviewing_not_logged_in(self):
        """Without login the request returns status 401."""
        self.client.force_authenticate(user=None)
        response = self.client.get(reverse('tasks-reviewing'))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class CommentTests(KanbanTestCase):
    """Tests for the comment endpoints of a task."""

    def setUp(self):
        """Create a task with one comment written by the member."""
        super().setUp()
        self.task = Task.objects.create(board=self.board, title='Task')
        self.comment = Comment.objects.create(
            task=self.task, author=self.member, content='Hello',
        )
        self.url = reverse('task-comments', args=[self.task.id])

    def test_list_comments(self):
        """A member sees the comments of the task."""
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_list_comments_outsider_forbidden(self):
        """A user who is not on the board gets status 403."""
        self.client.force_authenticate(user=self.outsider)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_list_comments_task_not_found(self):
        """An unknown task id returns status 404."""
        url = reverse('task-comments', args=[999])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_create_comment(self):
        """A member can write a comment, the author is set automatically."""
        data = {'content': 'New comment'}
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['author'], 'Test User')

    def test_create_comment_empty(self):
        """An empty comment returns status 400."""
        response = self.client.post(self.url, {'content': ''}, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_delete_comment_author(self):
        """The author can delete their comment."""
        self.client.force_authenticate(user=self.member)
        url = reverse('comment-delete', args=[self.task.id, self.comment.id])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Comment.objects.exists())

    def test_delete_comment_not_author(self):
        """Even the board owner can not delete someone else's comment."""
        url = reverse('comment-delete', args=[self.task.id, self.comment.id])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_delete_comment_wrong_task(self):
        """A comment id with the wrong task id returns status 404."""
        url = reverse('comment-delete', args=[999, self.comment.id])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
