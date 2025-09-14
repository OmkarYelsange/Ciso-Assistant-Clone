from django.urls import path
from . import views

urlpatterns = [
    path('verify', views.verify_firebase_auth, name='verify-auth'),
    path('register', views.register_user, name='register-user'),
    path('logout', views.logout, name='logout'),
    path('check', views.check_auth, name='check-auth'),
    path('health', views.health_check, name='health-check'),
]