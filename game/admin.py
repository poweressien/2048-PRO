from django.contrib import admin
from .models import GameSession, GameMove, DailyChallenge

@admin.register(GameSession)
class GameSessionAdmin(admin.ModelAdmin):
    list_display = ['user', 'score', 'highest_tile', 'is_active', 'is_won', 'created_at']
    list_filter = ['is_active', 'is_won']
    search_fields = ['user__username']

admin.site.register(GameMove)
admin.site.register(DailyChallenge)
