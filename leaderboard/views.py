from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from .models import LeaderboardEntry


@login_required
def leaderboard_view(request):
    today = timezone.now().date()
    week_start = today - timezone.timedelta(days=today.weekday())
    month_start = today.replace(day=1)

    daily   = list(LeaderboardEntry.get_top('daily', today))
    weekly  = list(LeaderboardEntry.get_top('weekly', week_start))
    monthly = list(LeaderboardEntry.get_top('monthly', month_start))
    alltime = list(LeaderboardEntry.get_top('all_time'))

    def get_rank(entries, user):
        for i, e in enumerate(entries, 1):
            if e.user == user:
                return i
        return None

    tabs = [
        ('daily', daily),
        ('weekly', weekly),
        ('monthly', monthly),
        ('alltime', alltime),
    ]

    context = {
        'tabs': tabs,
        'user_daily_rank': get_rank(daily, request.user),
    }
    return render(request, 'leaderboard/leaderboard.html', context)
