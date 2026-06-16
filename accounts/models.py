import uuid
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
from django.db.models.signals import post_save
from django.dispatch import receiver


class User(AbstractUser):
    email = models.EmailField(unique=True)
    is_email_verified = models.BooleanField(default=False)
    referral_code = models.CharField(max_length=20, unique=True, blank=True)
    referred_by = models.ForeignKey('self', null=True, blank=True, on_delete=models.SET_NULL, related_name='referrals')
    is_banned = models.BooleanField(default=False)
    ban_reason = models.TextField(blank=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    def save(self, *args, **kwargs):
        if not self.referral_code:
            self.referral_code = str(uuid.uuid4())[:8].upper()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.username


class UserProfile(models.Model):
    THEME_CHOICES = [
        ('dark', 'Dark'), ('light', 'Light'), ('neon', 'Neon'),
        ('galaxy', 'Galaxy'), ('fire', 'Fire'), ('ice', 'Ice'),
        ('cyberpunk', 'Cyberpunk'), ('golden', 'Golden'), ('retro', 'Retro'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    bio = models.TextField(blank=True, max_length=200)
    country = models.CharField(max_length=100, blank=True)
    coins = models.PositiveIntegerField(default=0)
    total_points = models.PositiveBigIntegerField(default=0)

    # Game stats
    highest_score = models.PositiveBigIntegerField(default=0)
    highest_tile = models.PositiveIntegerField(default=0)
    total_games = models.PositiveIntegerField(default=0)
    total_wins = models.PositiveIntegerField(default=0)
    total_moves = models.PositiveBigIntegerField(default=0)
    total_merges = models.PositiveBigIntegerField(default=0)
    total_play_time = models.PositiveBigIntegerField(default=0)  # seconds
    longest_combo = models.PositiveIntegerField(default=0)

    # Earnings
    daily_earnings = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    weekly_earnings = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    monthly_earnings = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    lifetime_earnings = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    # Settings
    theme = models.CharField(max_length=20, choices=THEME_CHOICES, default='dark')
    sound_enabled = models.BooleanField(default=True)
    sound_volume = models.FloatField(default=0.7)
    notifications_enabled = models.BooleanField(default=True)
    haptic_enabled = models.BooleanField(default=True)

    # Daily reward
    last_daily_claim = models.DateTimeField(null=True, blank=True)
    daily_streak = models.PositiveIntegerField(default=0)

    # Unlocked items
    unlocked_themes = models.JSONField(default=list)
    unlocked_effects = models.JSONField(default=list)

    # Referral earnings
    referral_earnings = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'{self.user.username} Profile'

    def add_coins(self, amount, reason=''):
        self.coins += amount
        self.save(update_fields=['coins'])
        CoinTransaction.objects.create(user=self.user, amount=amount, transaction_type='credit', description=reason)

    def deduct_coins(self, amount, reason=''):
        if self.coins >= amount:
            self.coins -= amount
            self.save(update_fields=['coins'])
            CoinTransaction.objects.create(user=self.user, amount=amount, transaction_type='debit', description=reason)
            return True
        return False

    @property
    def can_claim_daily(self):
        if not self.last_daily_claim:
            return True
        return (timezone.now() - self.last_daily_claim).total_seconds() >= 86400

    @property
    def next_daily_in(self):
        if not self.last_daily_claim:
            return 0
        elapsed = (timezone.now() - self.last_daily_claim).total_seconds()
        return max(0, 86400 - elapsed)


class CoinTransaction(models.Model):
    TYPE_CHOICES = [('credit', 'Credit'), ('debit', 'Debit')]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='coin_transactions')
    amount = models.PositiveIntegerField()
    transaction_type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    description = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']


class WithdrawalRequest(models.Model):
    STATUS_CHOICES = [('pending', 'Pending'), ('approved', 'Approved'), ('rejected', 'Rejected')]
    PAYMENT_METHODS = [
        ('opay', 'Opay'), ('palmpay', 'PalmPay'), ('moniepoint', 'Moniepoint'),
        ('kuda', 'Kuda'), ('access', 'Access Bank'), ('uba', 'UBA'),
        ('gtbank', 'GTBank'), ('zenith', 'Zenith Bank'), ('firstbank', 'First Bank'),
        ('paypal', 'PayPal'), ('wise', 'Wise'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='withdrawals')
    amount_coins = models.PositiveIntegerField()
    amount_naira = models.DecimalField(max_digits=10, decimal_places=2)
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHODS)
    account_number = models.CharField(max_length=50)
    account_name = models.CharField(max_length=200)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    admin_note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    processed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']


class Achievement(models.Model):
    ACHIEVEMENT_TYPES = [
        ('tile', 'Tile Milestone'), ('score', 'Score Milestone'),
        ('games', 'Games Played'), ('merges', 'Total Merges'), ('special', 'Special'),
    ]

    name = models.CharField(max_length=100)
    description = models.CharField(max_length=255)
    achievement_type = models.CharField(max_length=20, choices=ACHIEVEMENT_TYPES)
    icon = models.CharField(max_length=10, default='🏅')
    requirement_value = models.PositiveBigIntegerField()
    coin_reward = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class UserAchievement(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='achievements')
    achievement = models.ForeignKey(Achievement, on_delete=models.CASCADE)
    unlocked_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['user', 'achievement']


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)
