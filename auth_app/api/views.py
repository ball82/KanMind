from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from auth_app.models import CustomUser
from .serializers import (
    EmailCheckSerializer,
    LoginSerializer,
    RegistrationSerializer,
    UserSerializer,
)


class RegistrationView(APIView):
    """Registers a new user and returns an auth token."""

    permission_classes = [AllowAny]

    def post(self, request):
        """Create the user and return token and user data."""
        serializer = RegistrationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        token, _ = Token.objects.get_or_create(user=user)
        return Response({
            'token': token.key,
            'fullname': user.fullname,
            'email': user.email,
            'user_id': user.id,
        }, status=status.HTTP_201_CREATED)


class LoginView(APIView):
    """Logs in a user and returns an auth token."""

    permission_classes = [AllowAny]

    def post(self, request):
        """Check credentials and return token and user data."""
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        token, _ = Token.objects.get_or_create(user=user)
        return Response({
            'token': token.key,
            'fullname': user.fullname,
            'email': user.email,
            'user_id': user.id,
        }, status=status.HTTP_200_OK)


class EmailCheckView(APIView):
    """Returns the user that belongs to a given email."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        """Validate the email and return the matching user."""
        serializer = EmailCheckSerializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)
        user = get_object_or_404(
            CustomUser, email=serializer.validated_data['email']
        )
        return Response(UserSerializer(user).data)
