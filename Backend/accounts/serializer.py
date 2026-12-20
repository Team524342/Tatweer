from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):

    class Meta:
        model = User
        fields = [
            'id',
            'username',
            'first_name',
            'last_name',
            'email',
            'phone_number',
            'role',
            'date_joined',
        ]

        read_only_fields = ['id', 'role', 'date_joined']


class RegisterSerializer(serializers.ModelSerializer):

    password = serializers.CharField(
        write_only=True,
        required=True
    )

    class Meta:
        model = User
        fields = [
            'username',
            'email',
            'password',
            'first_name',
            'last_name',
            'phone_number',
        ]

    def validate_password(self, value):
        validate_password(value)
        return value

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):

    def validate(self, attrs):
        data = super().validate(attrs)

        data['user'] = UserSerializer(self.user).data

        return data






# from rest_framework import serializers
# from .models import User

# class UserSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = User
#         fields = ['id', 'username','first_name','last_name', 'email', 'phone_number', 'role', 'date_joined']
#         read_only_fields = ['role', 'date_joined']

# class RegisterSerializer(serializers.ModelSerializer): 
#     class Meta:
#         model = User
#         fields = ['username', 'email', 'password', 'first_name', 'last_name', 'phone_number']

#     # def validate_email(self, value):
#     #     if User.objects.filter(email=value).exists():
#     #         raise serializers.ValidationError("Email is already in use.")
#     #     return value    
#     # def validate_username(self, value):
#     #     if User.objects.filter(username=value).exists():
#     #         raise serializers.ValidationError("Username is already in use.")
#     #     return value
#     # def password(self, value):
#     #     if len(value) < 8:
#     #         raise serializers.ValidationError("Password must be at least 8 characters long.")
#     #     return value
#     def create(self, validated_data):
#         user = User.objects.create_user(
#             username=validated_data['username'],
#             email=validated_data['email'],
#             password=validated_data['password'],
#             first_name=validated_data.get('first_name', ''),
#             last_name=validated_data.get('last_name', ''),
#             phone_number=validated_data.get('phone_number', ''),
#         )
#         return user 
    