from django.contrib.auth import authenticate
from rest_framework import serializers

from auth_app.models import CustomUser


class RegistrationSerializer(serializers.ModelSerializer):
    """Validates registration data and creates a new user."""

    repeated_password = serializers.CharField(write_only=True)

    class Meta:
        model = CustomUser
        fields = ['fullname', 'email', 'password', 'repeated_password']
        extra_kwargs = {'password': {'write_only': True}}

    def validate(self, attrs):
        """Check that both passwords are the same."""
        if attrs['password'] != attrs['repeated_password']:
            raise serializers.ValidationError(
                {'password': 'Passwords do not match.'}
            )
        return attrs

    def create(self, validated_data):
        """Create the user with a hashed password."""
        validated_data.pop('repeated_password')
        return CustomUser.objects.create_user(
            username=validated_data['email'], **validated_data
        )


class LoginSerializer(serializers.Serializer):
    """Checks email and password and returns the matching user."""

    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        """Authenticate the user with email and password."""
        user = authenticate(
            email=attrs['email'], password=attrs['password']
        )
        if user is None:
            raise serializers.ValidationError(
                'Invalid email or password.'
            )
        attrs['user'] = user
        return attrs


class UserSerializer(serializers.ModelSerializer):
    """Shows the public data of a user."""

    class Meta:
        model = CustomUser
        fields = ['id', 'email', 'fullname']


class EmailCheckSerializer(serializers.Serializer):
    """Checks that the email query parameter is a valid email."""

    email = serializers.EmailField()
