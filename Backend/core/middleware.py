from django.utils import timezone
from datetime import timedelta
from .models import UserStats


class DailyLoginBonusMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        if not request.user.is_authenticated:
            return response

        stats, _ = UserStats.objects.get_or_create(user=request.user)

        today = timezone.now().date()

        if stats.last_daily_bonus != today:
            stats.total_points += 10
            stats.last_daily_bonus = today
            stats.save(update_fields=['total_points', 'last_daily_bonus'])

            request.session['daily_bonus_just_given'] = True
            request.session['daily_bonus_amount'] = 50

        return response
