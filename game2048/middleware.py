import json
import hashlib
import time
from django.http import JsonResponse
from django.core.cache import cache
from django.utils import timezone


class AntiCheatMiddleware:
    """Server-side validation to prevent score manipulation."""

    SUSPICIOUS_THRESHOLD = 50  # requests per minute

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path.startswith('/api/game/') and request.method == 'POST':
            if not self._check_rate_limit(request):
                return JsonResponse({'error': 'Too many requests. Slow down!'}, status=429)
            if not self._validate_game_token(request):
                return JsonResponse({'error': 'Invalid game session'}, status=403)
        return self.get_response(request)

    def _check_rate_limit(self, request):
        if not request.user.is_authenticated:
            return True
        key = f'anticheat_rate_{request.user.id}'
        count = cache.get(key, 0)
        if count > self.SUSPICIOUS_THRESHOLD:
            # Flag user as suspicious
            cache.set(f'suspicious_{request.user.id}', True, 3600)
            return False
        cache.set(key, count + 1, 60)
        return True

    def _validate_game_token(self, request):
        """Validate that game moves come from a real game session."""
        try:
            data = json.loads(request.body)
            token = data.get('session_token')
            if not token:
                return True  # Allow if no token required
            cached_token = cache.get(f'game_token_{request.user.id}')
            return token == cached_token
        except Exception:
            return True


class GameSessionMiddleware:
    """Track game sessions for analytics and anti-cheat."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if request.user.is_authenticated and request.path.startswith('/game/'):
            self._update_session_time(request)
        return response

    def _update_session_time(self, request):
        key = f'session_start_{request.user.id}'
        if not cache.get(key):
            cache.set(key, time.time(), 3600)
