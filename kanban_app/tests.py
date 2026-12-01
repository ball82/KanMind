from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from auth_app.models import CustomUser
from kanban_app.models import Board


def create_user(email):
    """Create and return a user with a default password and name."""
    return CustomUser.objects.create_user(
        username=email, email=email, password='test1234',
        fullname='Test User',
    )


class BoardTests(APITestCase):
    """Tests for the board endpoints."""

    def setUp(self):
        """Create owner, member, outsider and one board."""
        self.owner = create_user('owner@example.com')
        self.member = create_user('member@example.com')
        self.outsider = create_user('outsider@example.com')
        self.board = Board.objects.create(title='Board', owner=self.owner)
        self.board.members.add(self.owner, self.member)
        self.list_url = reverse('board-list-create')
        self.detail_url = reverse('board-detail', args=[self.board.id])
        self.client.force_authenticate(user=self.owner)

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
