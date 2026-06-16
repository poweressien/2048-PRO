from django.db import models
from django.conf import settings
from django.utils import timezone
import random


class DailyReward(models.Model):
    day_number = models.PositiveIntegerField()  # streak day
    coins = models.PositiveIntegerField(default=50)
    bonus_description = models.CharField(max_length=100, blank=True)
    is_special = models.BooleanField(default=False)

    class Meta:
        ordering = ['day_number']


class WheelPrize(models.Model):
    PRIZE_TYPES = [
        ('coins', 'Coins'), ('undo', 'Extra Undo'),
        ('multiplier', 'Score Multiplier'), ('points', 'Bonus Points'), ('jackpot', 'Jackpot'),
    ]
    name = models.CharField(max_length=100)
    prize_type = models.CharField(max_length=20, choices=PRIZE_TYPES)
    value = models.PositiveIntegerField(default=0)
    probability = models.FloatField(default=0.1)  # 0-1
    color = models.CharField(max_length=7, default='#f5a623')
    emoji = models.CharField(max_length=5, default='🎁')
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class WheelSpin(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='wheel_spins')
    prize = models.ForeignKey(WheelPrize, on_delete=models.SET_NULL, null=True)
    spun_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-spun_at']


class Mission(models.Model):
    MISSION_TYPES = [('daily', 'Daily'), ('weekly', 'Weekly')]
    REQUIREMENT_TYPES = [
        ('reach_tile', 'Reach Tile'), ('merge_count', 'Total Merges'),
        ('score', 'Score'), ('games_played', 'Games Played'),
    ]

    name = models.CharField(max_length=100)
    description = models.CharField(max_length=255)
    mission_type = models.CharField(max_length=10, choices=MISSION_TYPES)
    requirement_type = models.CharField(max_length=20, choices=REQUIREMENT_TYPES)
    requirement_value = models.PositiveBigIntegerField()
    coin_reward = models.PositiveIntegerField(default=0)
    points_reward = models.PositiveBigIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    icon = models.CharField(max_length=5, default='🎯')

    def __str__(self):
        return self.name


class UserMission(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='missions')
    mission = models.ForeignKey(Mission, on_delete=models.CASCADE)
    current_progress = models.PositiveBigIntegerField(default=0)
    is_completed = models.BooleanField(default=False)
    is_claimed = models.BooleanField(default=False)
    assigned_date = models.DateField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ['user', 'mission', 'assigned_date']

    @property
    def progress_percent(self):
        return min(100, int(self.current_progress / self.mission.requirement_value * 100))
