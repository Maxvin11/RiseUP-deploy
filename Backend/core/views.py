from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated, BasePermission
from rest_framework.response import Response
from django.contrib.auth.models import User
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import get_user_model
from rest_framework import status
from .models import Task, UserStats, Profile
from .serializers import TaskSerializer
from datetime import date
from django.db.models import Count
from django.core.exceptions import ObjectDoesNotExist
import traceback
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.contrib.auth import update_session_auth_hash
from django.contrib import messages
from django.shortcuts import render, redirect
from .forms import UserUpdateForm, ProfileUpdateForm, PasswordChangeCustomForm


User = get_user_model()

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
        'refresh': str(refresh),
        'is_superuser': user.is_superuser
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

# /////////////////////////////////////////////////////////////////////////////////////////////////
# statistic uchun
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def stats(request):
    try:
        user = request.user
        print(f"Getting stats for user: {user.username}")
        
        try:
            user_stats = UserStats.objects.get(user=user)
            print(f"Found existing UserStats: {user_stats.id}")
        except UserStats.DoesNotExist:
            print(f"Creating new UserStats for user: {user.username}")
            user_stats = UserStats.objects.create(
                user=user,
                total_points=0,
                correct_answers=0,
                wrong_answers=0
            )
        
        user_tasks = Task.objects.filter(user=user)
        total_tasks = user_tasks.count()
        print(f"Total tasks for user: {total_tasks}")
        
        tasks_data = {
            "total": total_tasks,
            "by_type": [],
            "by_category": [],
            "by_date": []
        }
        
        if total_tasks > 0:
            try:
                tasks_data["by_type"] = list(
                    user_tasks.values("type")
                    .annotate(count=Count("id"))
                    .order_by("-count")
                )
            except Exception as e:
                print(f"Error in by_type aggregation: {e}")
                tasks_data["by_type"] = []
            
            try:
                tasks_data["by_category"] = list(
                    user_tasks.values("category")
                    .annotate(count=Count("id"))
                    .order_by("-count")
                )
            except Exception as e:
                print(f"Error in by_category aggregation: {e}")
                tasks_data["by_category"] = []
            
            try:
                tasks_data["by_date"] = list(
                    user_tasks.values("created_at__date")
                    .annotate(count=Count("id"))
                    .order_by("created_at__date")
                )
            except Exception as e:
                print(f"Error in by_date aggregation: {e}")
                tasks_data["by_date"] = []
        
        total_answers = user_stats.correct_answers + user_stats.wrong_answers
        accuracy = 0
        if total_answers > 0:
            accuracy = (user_stats.correct_answers / total_answers) * 100
        
        data = {
            "user_stats": {
                "total_points": user_stats.total_points,
                "success_rate": round(accuracy, 2)
            },
            "answers": {
                "correct": user_stats.correct_answers,
                "wrong": user_stats.wrong_answers,
                "total": total_answers,
                "accuracy": round(accuracy, 2)
            },
            "tasks": tasks_data,
            "user_info": {
                "username": user.username,
                "email": user.email
            }
        }
        
        print(f"Successfully prepared stats data")
        return Response(data)
        
    except Exception as e:
        error_trace = traceback.format_exc()
        print(f"ERROR in stats view: {e}")
        print(f"Error traceback: {error_trace}")
        
        return Response({
            "error": "Internal server error",
            "message": str(e),
            "user_stats": {
                "total_points": 0,
                "success_rate": 0
            },
            "answers": {
                "correct": 0,
                "wrong": 0,
                "total": 0,
                "accuracy": 0
            },
            "tasks": {
                "total": 0,
                "by_type": [],
                "by_category": [],
                "by_date": []
            }
        }, status=status.HTTP_200_OK)
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def health_check(request):
    return Response({
        "status": "ok",
        "message": "API is working",
        "user": request.user.username if request.user.is_authenticated else "anonymous"
    })

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def update_stats(request):
    is_correct_raw = request.data.get('correct', False)
    
    if isinstance(is_correct_raw, bool):
        is_correct = is_correct_raw
    elif isinstance(is_correct_raw, str):
        is_correct = is_correct_raw.lower() == 'true'
    elif isinstance(is_correct_raw, int):
        is_correct = bool(is_correct_raw)
    else:
        is_correct = False
    
    stats, created = UserStats.objects.get_or_create(user=request.user)
    
    if is_correct:
        stats.correct_answers += 1
        stats.total_points += 0
        action = "correct"
    else:
        stats.wrong_answers += 1
        action = "wrong"
    
    stats.save()
    
    return Response({
        'message': f'{action} answer recorded',
        'stats': {
            'correct_answers': stats.correct_answers,
            'wrong_answers': stats.wrong_answers,
            'total_answers': stats.correct_answers + stats.wrong_answers,
            'accuracy': stats.success_rate,
            'total_points': stats.total_points
        }
    })
# ============================================================================================
# daily bonus
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def daily_bonus(request):
    user = request.user
    today = timezone.now().date()

    stats, created = UserStats.objects.get_or_create(user=user)

    if stats.last_daily_bonus == today:
        return Response({
            "message": "Bugun bo'nus obo'ldiz.",
            "total_points": stats.total_points,
            "bonus_received": False
        })

    stats.total_points += 10
    stats.last_daily_bonus = today
    stats.save()

    return Response({
        "message": "Kunlik bo'nus berildi!",
        "total_points": stats.total_points,
        "bonus_received": True
    })

# =======================================================================================================
# user settings
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_profile(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    avatar_url = request.build_absolute_uri(profile.avatar.url) if profile.avatar else None

    return Response({
        "first_name": request.user.first_name or "",
        "avatar": avatar_url,
        "default_avatar": f"https://api.dicebear.com/7.x/bottts/svg?seed={request.user.username}"
    })

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def update_name(request):
    request.user.first_name = request.data.get("name", "").strip()
    request.user.save()
    return Response({"success": True, "first_name": request.user.first_name})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def upload_avatar(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    
    if "avatar" not in request.FILES:
        return Response({"error": "fayl yo'q"}, status=400)
    
    profile.avatar = request.FILES["avatar"]
    profile.save()
    
    return Response({
        "success": True,
        "avatar": request.build_absolute_uri(profile.avatar.url)
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def remove_avatar(request):
    profile = request.user.profile
    if profile.avatar:
        profile.avatar.delete(save=False)
        profile.avatar = None
        profile.save()
    return Response({"success": True, "avatar": None})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def change_password(request):
    old = request.data.get("old_password")
    new1 = request.data.get("new_password")
    new2 = request.data.get("confirm_password")

    if not request.user.check_password(old):
        return Response({"error": "Hozirgi paro'l noto'g'ri"}, status=400)
    if new1 != new2:
        return Response({"error": "Paro'lar mosemas"}, status=400)
    if len(new1) < 6:
        return Response({"error": "Paro'l juda qisqa"}, status=400)

    request.user.set_password(new1)
    request.user.save()
    update_session_auth_hash(request, request.user)

    return Response({"success": True, "message": "Paro'l o'zgradi"})
# /////////////////////////////////////////////////////////////////////////////////////////////////
# is_admin

# --- Permission shu yerda ---
class IsSuperUser(BasePermission):
    def has_permission(self, request, view):
        return bool(
            request.user and
            request.user.is_authenticated and
            request.user.is_superuser
        )


# --- admin-panel ---

# --- admin dashboard ---
@api_view(['GET'])
@permission_classes([IsSuperUser])
def admin_dashboard(request):
    today = date.today()

    return Response({
        "total_users": User.objects.count(),
        "telegram_connected": User.objects.filter(
            profile__telegram_id__isnull=False
        ).count(),
        "total_tasks": Task.objects.count(),
        "today_tasks": Task.objects.filter(
            scheduled_time__date=today
        ).count(),
    })

@api_view(['GET'])
@permission_classes([IsSuperUser])
def admin_users(request):
    users = User.objects.all().order_by('-date_joined')

    data = []
    for u in users:
        data.append({
            "id": u.id,
            "username": u.username,
            "email": u.email,
            "is_staff": u.is_staff,
            "telegram_linked": (
                u.profile.telegram_id is not None
                if hasattr(u, 'profile') else False
            ),
            "tasks_count": u.task_set.count(),
            "created_at": u.date_joined,
            "last_login": u.last_login,
        })

    return Response(data)

@api_view(['GET'])
@permission_classes([IsSuperUser])
def admin_tasks(request):
    qs = Task.objects.select_related('user')

    sent = request.GET.get('sent')
    date = request.GET.get('date')

    if sent in ['true', 'false']:
        qs = qs.filter(sent_to_telegram=(sent == 'true'))

    if date:
        qs = qs.filter(scheduled_time__date=date)

    return Response([
        {
            "id": t.id,
            "user_username": t.user.username,
            "user_email": t.user.email,
            "title": t.title,
            "type": t.type,
            "category": t.category,
            "scheduled_time": t.scheduled_time,
            "sent_to_telegram": t.sent_to_telegram,
        }
        for t in qs
    ])

@api_view(['DELETE'])
@permission_classes([IsSuperUser])
def admin_delete_task(request, pk):
    Task.objects.filter(pk=pk).delete()
    return Response({"success": True})

@api_view(['DELETE'])
@permission_classes([IsSuperUser])
def admin_delete_user(request, pk):
    try:
        user = User.objects.get(pk=pk)
    except User.DoesNotExist:
        return Response({"error": 'User topilmadi'}, status=404)
    
    if user.id == request.user.id:
        return Response(
            {"error": "O'zizi ochira olmaysiz"},
            status=400
        )
    user.delete()
    return Response({"Success": True})
    