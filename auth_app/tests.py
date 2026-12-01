from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from auth_app.models import CustomUser


class RegistrationTests(APITestCase):
    """Tests for POST /api/registration/."""

    def setUp(self):
        """Prepare the URL and valid registration data."""
        self.url = reverse('registration')
        self.data = {
            'fullname': 'Test User',
            'email': 'test@example.com',
            'password': 'test1234',
            'repeated_password': 'test1234',
        }

    def test_registration_success(self):
        """A new user gets a token and status 201."""
        response = self.client.post(self.url, self.data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('token', response.data)

    def test_registration_passwords_do_not_match(self):
        """Different passwords return status 400."""
        self.data['repeated_password'] = 'other1234'
        response = self.client.post(self.url, self.data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_registration_email_already_exists(self):
        """A second registration with the same email returns 400."""
        self.client.post(self.url, self.data, format='json')
        response = self.client.post(self.url, self.data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class LoginTests(APITestCase):
    """Tests for POST /api/login/."""

    def setUp(self):
        """Create a user that can log in."""
        self.url = reverse('login')
        CustomUser.objects.create_user(
            username='test@example.com', email='test@example.com',
            password='test1234', fullname='Test User',
        )

    def test_login_success(self):
        """Correct email and password return a token and status 200."""
        data = {'email': 'test@example.com', 'password': 'test1234'}
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('token', response.data)

    def test_login_wrong_password(self):
        """A wrong password returns status 400."""
        data = {'email': 'test@example.com', 'password': 'wrong'}
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class EmailCheckTests(APITestCase):
    """Tests for GET /api/email-check/."""

    def setUp(self):
        """Create a user and log the client in."""
        self.url = reverse('email-check')
        self.user = CustomUser.objects.create_user(
            username='test@example.com', email='test@example.com',
            password='test1234', fullname='Test User',
        )
        self.client.force_authenticate(user=self.user)

    def test_email_check_found(self):
        """An existing email returns the user and status 200."""
        response = self.client.get(self.url, {'email': 'test@example.com'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['id'], self.user.id)

    def test_email_check_not_found(self):
        """An unknown email returns status 404."""
        response = self.client.get(self.url, {'email': 'no@example.com'})
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_email_check_invalid_email(self):
        """An invalid email format returns status 400."""
        response = self.client.get(self.url, {'email': 'no-email'})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_email_check_not_logged_in(self):
        """Without login the request returns status 401."""
        self.client.force_authenticate(user=None)
        response = self.client.get(self.url, {'email': 'test@example.com'})
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
