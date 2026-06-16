from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from .models import LeaderboardEntry


@login_required
def leaderboard_view(request):
    today = timezone.now().date()
    week_start = today - timezone.timedelta(days=today.weekday())
    month_start = today.replace(day=1)

    daily = LeaderboardEntry.get_top('daily', today)
    weekly = LeaderboardEntry.get_top('weekly', week_start)
    monthly = LeaderboardEntry.get_top('monthly', month_start)
    all_time = LeaderboardEntry.get_top('all_time')

    # User ranks
    def get_rank(qs, user):
        for i, entry in enumerate(qs, 1):
            if entry.user == user:
                return i
        return None

    daily_list = list(daily)
    context = {
        'daily': daily_list,
        'weekly': list(weekly),
        'monthly': list(monthly),
        'all_time': list(all_time),
        'user_daily_rank': get_rank(daily_list, request.user),
    }
    return render(request, 'leaderboard/leaderboard.html', context)
