import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.utils import timezone
from .models import LeaderboardEntry


class LeaderboardConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.group_name = 'leaderboard'
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()
        await self.send_leaderboard()

    async def disconnect(self, code):
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def receive(self, text_data=None, bytes_data=None):
        await self.send_leaderboard()

    @database_sync_to_async
    def get_top_scores(self):
        today = timezone.now().date()
        entries = LeaderboardEntry.objects.filter(
            period='daily', period_start=today
        ).select_related('user').order_by('-score')[:10]
        return [
            {
                'rank': i + 1,
                'username': e.user.username,
                'score': e.score,
                'tile': e.highest_tile,
            }
            for i, e in enumerate(entries)
        ]

    async def send_leaderboard(self):
        data = await self.get_top_scores()
        await self.send(json.dumps({'type': 'leaderboard', 'data': data}))

    async def leaderboard_update(self, event):
        await self.send_leaderboard()
