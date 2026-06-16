from django.contrib import admin
from .models import WheelPrize, WheelSpin, Mission, UserMission, DailyReward

@admin.register(WheelPrize)
class WheelPrizeAdmin(admin.ModelAdmin):
    list_display = ['name', 'prize_type', 'value', 'probability', 'is_active']
    list_editable = ['probability', 'is_active']

@admin.register(Mission)
class MissionAdmin(admin.ModelAdmin):
    list_display = ['name', 'mission_type', 'requirement_value', 'coin_reward', 'is_active']

admin.site.register(UserMission)
admin.site.register(WheelSpin)
admin.site.register(DailyReward)
