from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from django.contrib.auth.models import User
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from .models import Task
from .serializers import TaskSerializer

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
        return Response({'error': 'Parol noto‘g‘ri!'}, status=400)

    refresh = RefreshToken.for_user(user)
    return Response({
        'username': user.username,
        'access': str(refresh.access_token),
        'refresh': str(refresh)
    })


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def create_task(request):
    serializer = TaskSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save(user=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=400)

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def list_tasks(request):
    tasks = Task.objects.filter(user=request.user).order_by("-id")
    serializer = TaskSerializer(tasks, many=True)
    return Response(serializer.data)

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def get_task(request, pk):
    try:
        task = Task.objects.get(id=pk, user=request.user)
    except Task.DoesNotExist:
        return Response({"error": "Not found"}, status=404)
    return Response(TaskSerializer(task).data)

@api_view(["PUT"])
@permission_classes([IsAuthenticated])
def update_task(request, pk):
    try:
        task = Task.objects.get(id=pk, user=request.user)
    except Task.DoesNotExist:
        return Response({"error": "Not found"}, status=404)
    serializer = TaskSerializer(task, data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
    return Response(serializer.errors, status=400)

@api_view(["DELETE"])
@permission_classes([IsAuthenticated])
def delete_task(request, pk):
    try:
        task = Task.objects.get(id=pk, user=request.user)
    except Task.DoesNotExist:
        return Response({"error": "Not found"}, status=404)
    task.delete()
    return Response({"message": "Deleted"}, status=204)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def link_telegram(request):
    telegram_id = request.data.get("telegram_id")

    if not telegram_id:
        return Response({"error": "telegram_id kerak!"}, status=400)

    profile = request.user.profile
    profile.telegram_id = telegram_id
    profile.save()

    return Response({"message": "Telegram bog‘landi!"})
