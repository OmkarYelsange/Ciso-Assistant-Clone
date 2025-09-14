from rest_framework import serializers
from .models import User

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'email', 'first_name', 'last_name', 'firebase_uid')
        read_only_fields = ('id', 'firebase_uid')

class LoginSerializer(serializers.Serializer):
    firebase_uid = serializers.CharField(max_length=128)
    email = serializers.EmailField()

    def validate(self, data):
        if not data.get('firebase_uid'):
            raise serializers.ValidationError("firebase_uid is required.")
        if not data.get('email'):
            raise serializers.ValidationError("email is required.")
        return data

class RegisterSerializer(serializers.Serializer):
    firebase_uid = serializers.CharField(max_length=128)
    email = serializers.EmailField()
    first_name = serializers.CharField(max_length=30)
    last_name = serializers.CharField(max_length=30)

    def validate(self, data):
        required_fields = ['firebase_uid', 'email', 'first_name', 'last_name']
        for field in required_fields:
            if not data.get(field):
                raise serializers.ValidationError(f"{field} is required.")
        
        if len(data['firebase_uid']) < 8:
            raise serializers.ValidationError("firebase_uid must be at least 8 characters long.")
        
        return data