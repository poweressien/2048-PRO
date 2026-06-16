from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, UserProfile, CoinTransaction, WithdrawalRequest, Achievement, UserAchievement


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ['username', 'email', 'is_email_verified', 'is_banned', 'date_joined']
    list_filter = ['is_banned', 'is_email_verified', 'is_staff']
    search_fields = ['username', 'email']
    actions = ['ban_users', 'unban_users']

    fieldsets = UserAdmin.fieldsets + (
        ('Game Info', {'fields': ('is_email_verified', 'is_banned', 'ban_reason', 'referral_code', 'referred_by')}),
    )

    def ban_users(self, request, queryset):
        queryset.update(is_banned=True)

    def unban_users(self, request, queryset):
        queryset.update(is_banned=False)


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'coins', 'highest_score', 'highest_tile', 'total_games']
    search_fields = ['user__username', 'user__email']


@admin.register(WithdrawalRequest)
class WithdrawalAdmin(admin.ModelAdmin):
    list_display = ['user', 'amount_coins', 'amount_naira', 'payment_method', 'status', 'created_at']
    list_filter = ['status', 'payment_method']


@admin.register(Achievement)
class AchievementAdmin(admin.ModelAdmin):
    list_display = ['name', 'achievement_type', 'requirement_value', 'coin_reward', 'is_active']

admin.site.register(CoinTransaction)
admin.site.register(UserAchievement)
