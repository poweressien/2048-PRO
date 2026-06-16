import random
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.utils import timezone
from django.core.cache import cache

from .models import WheelPrize, WheelSpin, Mission, UserMission
from accounts.models import UserProfile


@login_required
def rewards_view(request):
    profile = request.user.profile
    today = timezone.now().date()

    # Get or create daily missions
    daily_missions = Mission.objects.filter(mission_type='daily', is_active=True)
    weekly_missions = Mission.objects.filter(mission_type='weekly', is_active=True)
    user_missions = []

    for m in list(daily_missions) + list(weekly_missions):
        um, _ = UserMission.objects.get_or_create(
            user=request.user, mission=m, assigned_date=today,
            defaults={'current_progress': 0}
        )
        user_missions.append(um)

    wheel_prizes = WheelPrize.objects.filter(is_active=True)
    recent_spins = WheelSpin.objects.filter(user=request.user)[:5]

    context = {
        'profile': profile,
        'user_missions': user_missions,
        'wheel_prizes': wheel_prizes,
        'recent_spins': recent_spins,
        'can_spin': _can_spin(request.user),
        'next_spin_in': _next_spin_in(request.user),
    }
    return render(request, 'rewards/rewards.html', context)


def _can_spin(user):
    key = f'wheel_spin_{user.id}'
    return not cache.get(key)


def _next_spin_in(user):
    key = f'wheel_spin_{user.id}'
    ttl = cache.ttl(key)
    return max(0, ttl) if ttl else 0


@login_required
@require_POST
def spin_wheel(request):
    if not _can_spin(request.user):
        return JsonResponse({'error': 'Wheel already spun today. Come back later!'}, status=400)

    prizes = list(WheelPrize.objects.filter(is_active=True))
    if not prizes:
        return JsonResponse({'error': 'No prizes configured'}, status=400)

    # Weighted random selection
    total = sum(p.probability for p in prizes)
    r = random.uniform(0, total)
    cumulative = 0
    selected = prizes[-1]
    for prize in prizes:
        cumulative += prize.probability
        if r <= cumulative:
            selected = prize
            break

    # Award prize
    profile = request.user.profile
    award_msg = ''
    if selected.prize_type == 'coins':
        profile.add_coins(selected.value, f'Lucky Wheel: {selected.name}')
        award_msg = f'+{selected.value} coins!'
    elif selected.prize_type == 'undo':
        cache.set(f'extra_undo_{request.user.id}', True, 86400)
        award_msg = 'Extra Undo for 24h!'
    elif selected.prize_type == 'multiplier':
        cache.set(f'score_multiplier_{request.user.id}', selected.value, 3600)
        award_msg = f'{selected.value}x Score for 1h!'
    elif selected.prize_type == 'points':
        profile.total_points += selected.value
        profile.save()
        award_msg = f'+{selected.value} bonus points!'
    elif selected.prize_type == 'jackpot':
        profile.add_coins(selected.value, 'JACKPOT!')
        award_msg = f'JACKPOT! +{selected.value} coins!'

    WheelSpin.objects.create(user=request.user, prize=selected)
    cache.set(f'wheel_spin_{request.user.id}', True, 86400)

    return JsonResponse({
        'prize_index': prizes.index(selected),
        'prize_name': selected.name,
        'prize_emoji': selected.emoji,
        'award_msg': award_msg,
        'new_coins': profile.coins,
    })


@login_required
@require_POST
def claim_daily(request):
    profile = request.user.profile
    if not profile.can_claim_daily:
        return JsonResponse({'error': 'Already claimed today!', 'next_in': profile.next_daily_in}, status=400)

    # Streak bonus
    streak = profile.daily_streak + 1
    base_coins = 50
    streak_bonus = min(streak * 10, 200)
    total_coins = base_coins + streak_bonus

    profile.last_daily_claim = timezone.now()
    profile.daily_streak = streak
    profile.save(update_fields=['last_daily_claim', 'daily_streak'])
    profile.add_coins(total_coins, f'Daily reward (streak {streak})')

    return JsonResponse({
        'coins_earned': total_coins,
        'streak': streak,
        'new_coins': profile.coins,
        'next_in': 86400,
    })
