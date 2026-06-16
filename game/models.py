import json
from django.db import models
from django.conf import settings


class GameSession(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='game_sessions')
    board = models.JSONField(default=list)
    score = models.PositiveBigIntegerField(default=0)
    highest_tile = models.PositiveIntegerField(default=0)
    moves = models.PositiveIntegerField(default=0)
    merges = models.PositiveIntegerField(default=0)
    longest_combo = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    is_won = models.BooleanField(default=False)  # reached 2048
    undo_used = models.BooleanField(default=False)
    theme = models.CharField(max_length=20, default='dark')
    session_token = models.CharField(max_length=64, blank=True)
    play_time = models.PositiveIntegerField(default=0)  # seconds
    created_at = models.DateTimeField(auto_now_add=True)
    ended_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.username} - {self.score} pts'

    def get_board_display(self):
        return self.board

    def get_max_tile(self):
        if not self.board:
            return 0
        return max(max(row) for row in self.board)


class GameMove(models.Model):
    """Store moves for replay and anti-cheat verification."""
    DIRECTIONS = [('left', 'Left'), ('right', 'Right'), ('up', 'Up'), ('down', 'Down')]

    session = models.ForeignKey(GameSession, on_delete=models.CASCADE, related_name='moves_log')
    direction = models.CharField(max_length=5, choices=DIRECTIONS)
    board_before = models.JSONField()
    board_after = models.JSONField()
    score_gained = models.PositiveIntegerField(default=0)
    combo_count = models.PositiveIntegerField(default=0)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['timestamp']


class DailyChallenge(models.Model):
    """Daily challenge with special starting board."""
    date = models.DateField(unique=True)
    starting_board = models.JSONField()
    target_tile = models.PositiveIntegerField(default=512)
    target_score = models.PositiveBigIntegerField(default=10000)
    coin_reward = models.PositiveIntegerField(default=100)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-date']


class DailyChallengeEntry(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    challenge = models.ForeignKey(DailyChallenge, on_delete=models.CASCADE)
    score = models.PositiveBigIntegerField(default=0)
    highest_tile = models.PositiveIntegerField(default=0)
    completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['user', 'challenge']
