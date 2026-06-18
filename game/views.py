import json
import uuid
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.utils import timezone
from django.core.cache import cache
from django.conf import settings

from .models import GameSession
from .services import GameService
from accounts.models import Achievement, UserAchievement
from leaderboard.models import LeaderboardEntry

THEMES = [
    ('dark',      '🌑 Dark'),
    ('light',     '☀️ Light'),
    ('neon',      '💚 Neon'),
    ('midnight',  '🌌 Midnight'),
    ('fire',      '🔥 Fire'),
    ('ice',       '❄️ Ice'),
    ('cyberpunk', '🤖 Cyber'),
    ('golden',    '✨ Golden'),
    ('retro',     '👾 Retro'),
]

ACHIEVEMENT_DEFS = [
    {'id': 'first',  'name': 'First Merge', 'icon': '🔰', 'type': 'merges', 'value': 1},
    {'id': 'f64',    'name': 'Reach 64',    'icon': '🥉', 'type': 'tile',   'value': 64},
    {'id': 'f128',   'name': 'Reach 128',   'icon': '🥈', 'type': 'tile',   'value': 128},
    {'id': 'f256',   'name': 'Reach 256',   'icon': '🥇', 'type': 'tile',   'value': 256},
    {'id': 'f512',   'name': 'Reach 512',   'icon': '💎', 'type': 'tile',   'value': 512},
    {'id': 'f2048',  'name': 'Reach 2048',  'icon': '👑', 'type': 'tile',   'value': 2048},
    {'id': 's10k',   'name': 'Score 10K',   'icon': '⭐', 'type': 'score',  'value': 10000},
    {'id': 's100k',  'name': 'Score 100K',  'icon': '🌟', 'type': 'score',  'value': 100000},
]

MERGE_EXAMPLES = [
    (2, 2, 4), (4, 4, 8), (8, 8, 16),
    (16, 16, 32), (64, 64, 128), (128, 128, 256),
    (512, 512, 1024), (1024, 1024, 2048),
]

TUTORIAL_STEPS = [
    {'icon': '📱', 'title': 'Swipe or arrow keys',     'desc': 'Swipe in any direction on mobile, or use arrow keys on desktop to move all tiles at once.'},
    {'icon': '🔢', 'title': 'Same numbers merge',      'desc': 'When two identical tiles collide they combine — 2+2=4, 4+4=8, and so on, doubling each time.'},
    {'icon': '🔥', 'title': 'Chain combos for points', 'desc': 'Multiple merges in one move trigger a combo multiplier: ×2, ×3, or ×5. Chain them for massive scores.'},
    {'icon': '↩',  'title': 'One undo per game',       'desc': 'Made a mistake? You get exactly one undo per game. Use it wisely.'},
    {'icon': '🪙', 'title': 'Earn coins',              'desc': 'Every 100 points = 1 coin. Coins can be withdrawn to your Nigerian bank account.'},
    {'icon': '🏆', 'title': 'Reach 2048 to win',       'desc': 'Merge tiles until you create the legendary 2048 tile. Then keep going — there is no ceiling.'},
]


@login_required
def play_view(request):
    profile  = request.user.profile
    session  = GameSession.objects.filter(user=request.user, is_active=True).first()
    token    = str(uuid.uuid4())
    cache.set(f'game_token_{request.user.id}', token, 3600)
    unlocked = list(UserAchievement.objects.filter(
        user=request.user).values_list('achievement__name', flat=True))

    context = {
        'profile':          profile,
        'session_data':     json.dumps({
            'board':      session.board if session else None,
            'score':      session.score if session else 0,
            'undo_used':  session.undo_used if session else False,
        }),
        'session_token':    token,
        'theme':            profile.theme,
        'sound_enabled':    profile.sound_enabled,
        'sound_volume':     profile.sound_volume,
        'best_score':       profile.highest_score,
        'coins':            profile.coins,
        'achievements':     json.dumps(unlocked),
        'achievements_def': ACHIEVEMENT_DEFS,
        'themes':           THEMES,
    }
    return render(request, 'game/play.html', context)


@login_required
@require_POST
def save_game(request):
    try:
        data     = json.loads(request.body)
        board    = data.get('board', [])
        score    = data.get('score', 0)
        if not GameService.validate_score(board, score):
            return JsonResponse({'error': 'Invalid score'}, status=400)
        session, _ = GameSession.objects.get_or_create(
            user=request.user, is_active=True,
            defaults={'board': board, 'score': score}
        )
        session.board      = board
        session.score      = score
        session.undo_used  = data.get('undo_used', False)
        session.highest_tile = max((max(r) for r in board), default=0) if board else 0
        session.save()
        return JsonResponse({'status': 'saved'})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


@login_required
@require_POST
def submit_score(request):
    try:
        data         = json.loads(request.body)
        score        = data.get('score', 0)
        board        = data.get('board', [])
        moves        = data.get('moves', 0)
        merges       = data.get('merges', 0)
        highest_tile = data.get('highest_tile', 0)
        longest_combo= data.get('longest_combo', 0)
        play_time    = data.get('play_time', 0)

        if not GameService.validate_score(board, score):
            return JsonResponse({'error': 'Score validation failed'}, status=400)
        if cache.get(f'suspicious_{request.user.id}'):
            return JsonResponse({'error': 'Account flagged'}, status=403)

        # Close active session
        session = GameSession.objects.filter(user=request.user, is_active=True).first()
        if session:
            session.is_active     = False
            session.score         = score
            session.board         = board
            session.moves         = moves
            session.merges        = merges
            session.highest_tile  = highest_tile
            session.longest_combo = longest_combo
            session.play_time     = play_time
            session.is_won        = highest_tile >= 2048
            session.ended_at      = timezone.now()
            session.save()

        profile = request.user.profile
        coins_earned = score // settings.POINTS_TO_COIN_RATE

        if score        > profile.highest_score:  profile.highest_score  = score
        if highest_tile > profile.highest_tile:   profile.highest_tile   = highest_tile
        if longest_combo> profile.longest_combo:  profile.longest_combo  = longest_combo

        profile.total_games    += 1
        profile.total_moves    += moves
        profile.total_merges   += merges
        profile.total_play_time+= play_time
        profile.total_points   += score
        if highest_tile >= 2048:
            profile.total_wins += 1
        profile.save()

        if coins_earned > 0:
            profile.add_coins(coins_earned, f'Game score: {score}')

        LeaderboardEntry.update_entry(request.user, score, highest_tile)
        new_ach = GameService.check_achievements(request.user, profile, highest_tile, score)

        return JsonResponse({
            'status':           'ok',
            'coins_earned':     coins_earned,
            'new_achievements': [a.name for a in new_ach],
            'total_coins':      profile.coins,
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


@login_required
def tutorial_view(request):
    return render(request, 'game/tutorial.html', {
        'steps':          TUTORIAL_STEPS,
        'merge_examples': MERGE_EXAMPLES,
    })
