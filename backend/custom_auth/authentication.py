import jwt
from django.conf import settings
from django.contrib.auth import get_user_model
from rest_framework import authentication
from rest_framework.exceptions import AuthenticationFailed
from custom_auth.models import UserSession
from django.utils import timezone

User = get_user_model()

class JWTAuthentication(authentication.BaseAuthentication):
    def authenticate(self, request):
        auth_header = request.headers.get('Authorization')
        
        if not auth_header:
            return None
            
        try:
            # Extract token from "Bearer <token>"
            if not auth_header.startswith('Bearer '):
                raise AuthenticationFailed('Invalid authorization header format')
                
            token = auth_header.split(' ')[1]
            
            if not token:
                raise AuthenticationFailed('Token not provided')
            
            # Verify token signature and decode
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=['HS256'])
            
            # Check if session exists and is valid
            try:
                session = UserSession.objects.get(token=token)
                if session.expires_at < timezone.now():
                    session.delete()
                    raise AuthenticationFailed('Token has expired')
            except UserSession.DoesNotExist:
                raise AuthenticationFailed('Invalid token')
            
            # Get user from database
            try:
                user = User.objects.get(id=payload['user_id'])
            except User.DoesNotExist:
                raise AuthenticationFailed('User not found')
            
            return (user, token)
            
        except jwt.ExpiredSignatureError:
            raise AuthenticationFailed('Token has expired')
        except jwt.InvalidTokenError:
            raise AuthenticationFailed('Invalid token')
        except IndexError:
            raise AuthenticationFailed('Token prefix missing')
        except Exception as e:
            raise AuthenticationFailed(f'Authentication failed: {str(e)}')