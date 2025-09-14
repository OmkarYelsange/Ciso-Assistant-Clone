from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.utils import timezone
from datetime import timedelta
import jwt
from django.conf import settings
from django.db import IntegrityError

from .models import User, UserSession
from .serializers import UserSerializer, LoginSerializer, RegisterSerializer

@api_view(['POST'])
@permission_classes([AllowAny])
def verify_firebase_auth(request):
    """
    Verify Firebase authentication and return JWT token
    """
    serializer = LoginSerializer(data=request.data)
    
    if not serializer.is_valid():
        return Response(
            {'error': 'Invalid data', 'details': serializer.errors},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        user = User.objects.get(
            firebase_uid=serializer.validated_data['firebase_uid'],
            email=serializer.validated_data['email']
        )
        
        # Generate JWT token with 24-hour expiration
        payload = {
            'user_id': str(user.id),
            'email': user.email,
            'exp': timezone.now() + timedelta(hours=24)
        }
        
        token = jwt.encode(payload, settings.SECRET_KEY, algorithm='HS256')
        
        # Store session in database
        UserSession.objects.create(
            user=user,
            token=token,
            expires_at=timezone.now() + timedelta(hours=24)
        )
        
        return Response({
            'token': token,
            'user': UserSerializer(user).data,
            'message': 'Authentication successful'
        })
        
    except User.DoesNotExist:
        return Response(
            {'error': 'User not found. Please register first.'},
            status=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        return Response(
            {'error': f'Authentication failed: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['POST'])
@permission_classes([AllowAny])
def register_user(request):
    """
    Register a new user with Firebase UID
    """
    serializer = RegisterSerializer(data=request.data)
    
    if not serializer.is_valid():
        return Response(
            {'error': 'Invalid data', 'details': serializer.errors},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        # Check if user already exists with this firebase_uid
        if User.objects.filter(firebase_uid=serializer.validated_data['firebase_uid']).exists():
            return Response(
                {'error': 'User already exists with this Firebase UID'},
                status=status.HTTP_409_CONFLICT
            )
    except Exception:
        pass
    
    try:
        # Check if user already exists with this email
        if User.objects.filter(email=serializer.validated_data['email']).exists():
            return Response(
                {'error': 'User already exists with this email'},
                status=status.HTTP_409_CONFLICT
            )
    except Exception:
        pass
    
    try:
        # Create new user
        user = User.objects.create_user(
            firebase_uid=serializer.validated_data['firebase_uid'],
            email=serializer.validated_data['email'],
            first_name=serializer.validated_data['first_name'],
            last_name=serializer.validated_data['last_name'],
            password=None  # We're using Firebase for authentication
        )
        
        # Generate JWT token
        payload = {
            'user_id': str(user.id),
            'email': user.email,
            'exp': timezone.now() + timedelta(hours=24)
        }
        
        token = jwt.encode(payload, settings.SECRET_KEY, algorithm='HS256')
        
        # Store session
        UserSession.objects.create(
            user=user,
            token=token,
            expires_at=timezone.now() + timedelta(hours=24)
        )
        
        return Response({
            'token': token,
            'user': UserSerializer(user).data,
            'message': 'Registration successful'
        }, status=status.HTTP_201_CREATED)
        
    except IntegrityError as e:
        return Response(
            {'error': 'Database integrity error', 'details': str(e)},
            status=status.HTTP_400_BAD_REQUEST
        )
    except Exception as e:
        return Response(
            {'error': f'Registration failed: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout(request):
    """
    Logout user by invalidating their token
    """
    token = request.auth
    try:
        session = UserSession.objects.get(token=token)
        session.delete()
        return Response({'message': 'Successfully logged out'})
    except UserSession.DoesNotExist:
        return Response(
            {'error': 'Session not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        return Response(
            {'error': f'Logout failed: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def check_auth(request):
    """
    Check if authentication is valid
    """
    return Response({
        'user': UserSerializer(request.user).data,
        'valid': True,
        'message': 'Authentication is valid'
    })

@api_view(['GET'])
@permission_classes([AllowAny])
def health_check(request):
    """
    Health check endpoint
    """
    return Response({
        'status': 'healthy',
        'message': 'CISO Assistant API is running'
    })