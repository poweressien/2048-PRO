from django.contrib import admin
from .models import LeaderboardEntry

@admin.register(LeaderboardEntry)
class LeaderboardEntryAdmin(admin.ModelAdmin):
    list_display = ['user', 'period', 'score', 'highest_tile', 'rank', 'period_start', 'updated_at']
    list_filter = ['period']
    search_fields = ['user__username']
