from rest_framework import serializers
from django.contrib.auth import get_user_model

User = get_user_model()

class RegisterSerializer(serializers.ModelSerializer):
    """
    Serializer for registering a new user.
    """
    password = serializers.CharField(write_only=True)
    confirmed_password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['email', 'password', 'confirmed_password']

    def validate(self, data):
        """
        Validates that the provided password and confirmed_password match.

        Raises:
        - `serializers.ValidationError`: If passwords do not match.
        """
        if data['password'] != data['confirmed_password']:
            raise serializers.ValidationError("Passwords do not match.")
        return data

    def create(self, validated_data):
        """
        Creates a new user instance.

        Description:
        Removes the confirmation password, sets the username equal to the email,
        and creates the user with `is_active=False` pending email activation.

        Args:
        - `validated_data` (dict): The validated data from the request.

        Returns:
        - `User`: The created user instance.
        """
        validated_data.pop('confirmed_password', None)

        user = User.objects.create_user(
            username=validated_data['email'], 
            email=validated_data['email'],
            password=validated_data['password'],
            is_active=False 
        )
        return user