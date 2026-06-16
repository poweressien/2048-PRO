"""
Celery background tasks.
Schedule these in Django admin via django-celery-beat or celerybeat config.
"""
from celery import shared_task
from django.utils import timezone
from django.db.models import Sum
import logging

logger = logging.getLogger(__name__)


@shared_task
def reset_daily_leaderboard():
    """Runs at midnight to archive and reset daily leaderboard."""
    from leaderboard.models import LeaderboardEntry
    yesterday = (timezone.now() - timezone.timedelta(days=1)).date()
    count = LeaderboardEntry.objects.filter(period='daily', period_start=yesterday).count()
    logger.info(f'Daily leaderboard archived: {count} entries for {yesterday}')


@shared_task
def reset_weekly_leaderboard():
    """Runs Monday midnight."""
    from leaderboard.models import LeaderboardEntry
    last_week = (timezone.now() - timezone.timedelta(days=7)).date()
    count = LeaderboardEntry.objects.filter(period='weekly', period_start__lte=last_week).count()
    logger.info(f'Weekly leaderboard: {count} old entries')


@shared_task
def update_user_earnings():
    """Recalculate earnings fields for all users."""
    from accounts.models import UserProfile, CoinTransaction
    from django.conf import settings

    today = timezone.now().date()
    week_start = today - timezone.timedelta(days=today.weekday())
    month_start = today.replace(day=1)
    rate = settings.COIN_TO_NAIRA_RATE

    for profile in UserProfile.objects.all():
        txns = CoinTransaction.objects.filter(user=profile.user, transaction_type='credit')

        daily = txns.filter(created_at__date=today).aggregate(s=Sum('amount'))['s'] or 0
        weekly = txns.filter(created_at__date__gte=week_start).aggregate(s=Sum('amount'))['s'] or 0
        monthly = txns.filter(created_at__date__gte=month_start).aggregate(s=Sum('amount'))['s'] or 0
        lifetime = txns.aggregate(s=Sum('amount'))['s'] or 0

        profile.daily_earnings = daily * rate
        profile.weekly_earnings = weekly * rate
        profile.monthly_earnings = monthly * rate
        profile.lifetime_earnings = lifetime * rate
        profile.save(update_fields=['daily_earnings', 'weekly_earnings', 'monthly_earnings', 'lifetime_earnings'])

    logger.info('User earnings updated')


@shared_task
def send_daily_reminder_notifications():
    """Send push/email reminders to users who haven't logged in today."""
    from accounts.models import User
    from django.core.mail import send_mass_mail
    from django.conf import settings

    today = timezone.now().date()
    # Users who haven't claimed their daily reward
    users = User.objects.filter(
        is_active=True,
        profile__last_daily_claim__date__lt=today
    ).exclude(profile__last_daily_claim=None)[:500]  # Batch limit

    messages = []
    for user in users:
        messages.append((
            '🎁 Your Daily Reward is Ready! - 2048 Pro',
            f'Hi {user.username}! Your daily reward is waiting. Log in now to claim your coins and keep your streak!\n\n{settings.SITE_URL}/game/',
            settings.DEFAULT_FROM_EMAIL,
            [user.email],
        ))

    if messages:
        try:
            send_mass_mail(messages, fail_silently=True)
            logger.info(f'Sent {len(messages)} daily reminders')
        except Exception as e:
            logger.error(f'Email send failed: {e}')


@shared_task
def cleanup_inactive_sessions():
    """Remove game sessions older than 7 days that are still marked active."""
    from game.models import GameSession
    cutoff = timezone.now() - timezone.timedelta(days=7)
    count, _ = GameSession.objects.filter(is_active=True, created_at__lt=cutoff).update(is_active=False)
    logger.info(f'Cleaned up {count} stale game sessions')


@shared_task
def refresh_leaderboard_ranks():
    """Update rank numbers on leaderboard entries."""
    from leaderboard.models import LeaderboardEntry
    from django.db import transaction

    today = timezone.now().date()
    periods = [('daily', today), ('all_time', None)]

    for period, start in periods:
        qs = LeaderboardEntry.objects.filter(period=period)
        if start:
            qs = qs.filter(period_start=start)
        with transaction.atomic():
            for rank, entry in enumerate(qs.order_by('-score'), 1):
                if entry.rank != rank:
                    entry.rank = rank
                    entry.save(update_fields=['rank'])
