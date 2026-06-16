from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.utils import timezone

from leaderboard.models import LeaderboardEntry
from accounts.models import UserProfile


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def api_leaderboard(request):
    period = request.GET.get('period', 'daily')
    today = timezone.now().date()
    week_start = today - timezone.timedelta(days=today.weekday())
    month_start = today.replace(day=1)

    period_map = {'daily': today, 'weekly': week_start, 'monthly': month_start, 'all_time': None}
    start = period_map.get(period, today)

    entries = LeaderboardEntry.get_top(period, start, limit=20)
    data = [
        {
            'rank': i + 1,
            'username': e.user.username,
            'score': e.score,
            'highest_tile': e.highest_tile,
            'country': e.user.profile.country if hasattr(e.user, 'profile') else '',
        }
        for i, e in enumerate(entries)
    ]
    return Response({'results': data, 'period': period})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def api_profile(request):
    profile = request.user.profile
    return Response({
        'username': request.user.username,
        'coins': profile.coins,
        'highest_score': profile.highest_score,
        'highest_tile': profile.highest_tile,
        'total_games': profile.total_games,
        'daily_streak': profile.daily_streak,
        'can_claim_daily': profile.can_claim_daily,
        'theme': profile.theme,
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def api_update_settings(request):
    profile = request.user.profile
    data = request.data
    if 'theme' in data:
        profile.theme = data['theme']
    if 'sound_enabled' in data:
        profile.sound_enabled = bool(data['sound_enabled'])
    if 'sound_volume' in data:
        profile.sound_volume = float(data['sound_volume'])
    profile.save()
    return Response({'status': 'updated'})
