from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from django.contrib.auth.models import User
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.permissions import IsAuthenticated

# Ro‘yxatdan o‘tish (register)
@api_view(['POST'])
@permission_classes([AllowAny])
def register_user(request):
    name = (request.data.get('name') or '').strip()
    email = (request.data.get('email') or '').strip().lower()
    password = request.data.get('password')

    if not email or not password:
        return Response({'error': 'Email va parol kerak!'}, status=400)

    if User.objects.filter(email=email).exists():
        return Response({'error': 'Bu email allaqachon mavjud!'}, status=400)

    username = name.replace(' ', '_') if name else email.split('@')[0]
    orig = username
    i = 1
    while User.objects.filter(username=username).exists():
        username = f"{orig}{i}"
        i += 1

    user = User.objects.create_user(username=username, email=email, password=password)
    refresh = RefreshToken.for_user(user)
    return Response({
        'username': user.username,
        'access': str(refresh.access_token),
        'refresh': str(refresh)
    })


# Login (kirish)
@api_view(['POST'])
@permission_classes([AllowAny])
def login_user(request):
    email = (request.data.get('email') or '').strip().lower()
    password = request.data.get('password')

    if not email or not password:
        return Response({'error': 'Email va parol kerak!'}, status=400)

    try:
        user = User.objects.get(email=email)
    except User.DoesNotExist:
        return Response({'error': 'Bunday foydalanuvchi topilmadi!'}, status=400)

    if not user.check_password(password):
        return Response({'error': 'Parol noto`g`ri!'}, status=400)

    refresh = RefreshToken.for_user(user)
    return Response({
        'username': user.username,
        'access': str(refresh.access_token),
        'refresh': str(refresh)
    })

# Foydalanuvchi profilini olish (token orqali)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_profile(request):
    user = request.user
    return Response({
        'username': user.username,
        'email': user.email,
        'message': f'Welcome back, {user.username}!'
    })
