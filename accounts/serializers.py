from rest_framework import serializers
from .models import Role,CustomUser
from django.contrib.auth.password_validation import validate_password
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate

class RoleListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for list operations"""
    class Meta:
        model = Role
        fields = ['id', 'name', 'description', 'is_active', 'created_at']
        read_only_fields = ['id', 'created_at']

class RoleDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for create/update operations"""
    class Meta:
        model = Role
        fields = '__all__'

class UserListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for list operations"""
    role_name = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = CustomUser
        fields = ['id', 'username', 'email', 'mobile', 'role', 'role_name', 'is_active', 'created_at']
        read_only_fields = ['id', 'created_at', 'role_name']

    def get_role_name(self, obj):
        return obj.role.name if obj.role else None
    
class UserDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for create/update operations"""
    confirm_password = serializers.CharField(write_only=True)

    class Meta:
        model = CustomUser
        fields = ['id', 'username', 'email', 'mobile', 'role', 
                  'password', 'confirm_password', 'is_active', 'created_at']
        read_only_fields = ['id', 'created_at']
        extra_kwargs = {
            'password': {'write_only': True}
        }

    def validate(self, attrs):
        if attrs.get('password') != attrs.pop('confirm_password', None):
            raise serializers.ValidationError({"confirm_password": "Password fields didn't match."})
        if 'password' in attrs:
            validate_password(attrs['password'])
        return attrs

    def create(self, validated_data):
        password = validated_data.pop('password')
        user = CustomUser(**validated_data)
        user.set_password(password)
        user.save()
        return user

    def update(self, instance, validated_data):
        password = validated_data.pop('password', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            instance.set_password(password)
        instance.save()
        return instance
    

class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        username = attrs.get("username")
        password = attrs.get("password")

        user = authenticate(username=username, password=password)
        if not user:
            raise serializers.ValidationError("Invalid credentials")
        if not user.is_active:
            raise serializers.ValidationError("User account is disabled")

        attrs["user"] = user
        return attrs

    def create(self, validated_data):
        """Return tokens and user info after validation"""
        user = validated_data["user"]
        refresh = RefreshToken.for_user(user)

        return {
            "refresh": str(refresh),
            "access": str(refresh.access_token),
            "user": {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "mobile": user.mobile,
                "role": user.role.id if user.role else None,
                "role_name": user.role.name if user.role else None,
                "is_active": user.is_active,
                "created_at": user.created_at,
            }
        }

