from django.db import models
from django.conf import settings
from django.utils import timezone


class LeaderboardEntry(models.Model):
    PERIOD_CHOICES = [
        ('daily', 'Daily'), ('weekly', 'Weekly'),
        ('monthly', 'Monthly'), ('all_time', 'All Time'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    period = models.CharField(max_length=10, choices=PERIOD_CHOICES)
    score = models.PositiveBigIntegerField(default=0)
    highest_tile = models.PositiveIntegerField(default=0)
    rank = models.PositiveIntegerField(default=0)
    period_start = models.DateField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['user', 'period', 'period_start']
        ordering = ['-score']
        indexes = [
            models.Index(fields=['period', '-score']),
            models.Index(fields=['period', 'period_start', '-score']),
        ]

    @classmethod
    def update_entry(cls, user, score, highest_tile):
        today = timezone.now().date()
        week_start = today - timezone.timedelta(days=today.weekday())
        month_start = today.replace(day=1)

        periods = [
            ('daily', today),
            ('weekly', week_start),
            ('monthly', month_start),
            ('all_time', None),
        ]

        for period, start in periods:
            entry, _ = cls.objects.get_or_create(
                user=user, period=period, period_start=start,
                defaults={'score': 0, 'highest_tile': 0}
            )
            if score > entry.score:
                entry.score = score
                entry.highest_tile = highest_tile
                entry.save()

    @classmethod
    def get_top(cls, period, period_start=None, limit=10):
        qs = cls.objects.filter(period=period)
        if period_start:
            qs = qs.filter(period_start=period_start)
        return qs.select_related('user', 'user__profile').order_by('-score')[:limit]
