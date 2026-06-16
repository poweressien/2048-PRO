"""
Seed initial data: achievements, shop items, wheel prizes, missions.
Run: python manage.py seed_data
"""
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = 'Seed initial game data'

    def handle(self, *args, **kwargs):
        self.seed_achievements()
        self.seed_shop()
        self.seed_wheel()
        self.seed_missions()
        self.stdout.write(self.style.SUCCESS('✅ All data seeded successfully!'))

    def seed_achievements(self):
        from accounts.models import Achievement
        items = [
            ('First Merge', 'Make your first tile merge', 'merges', '🔰', 1, 10),
            ('Reach 64', 'Get a 64 tile', 'tile', '🥉', 64, 20),
            ('Reach 128', 'Get a 128 tile', 'tile', '🥈', 128, 30),
            ('Reach 256', 'Get a 256 tile', 'tile', '🥇', 256, 50),
            ('Reach 512', 'Get a 512 tile', 'tile', '💎', 512, 80),
            ('Reach 1024', 'Get a 1024 tile', 'tile', '🏆', 1024, 120),
            ('LEGEND 2048', 'Reach the legendary 2048 tile!', 'tile', '👑', 2048, 500),
            ('Reach 4096', 'Go beyond 2048!', 'tile', '😈', 4096, 1000),
            ('Score 10K', 'Score 10,000 points', 'score', '⭐', 10000, 50),
            ('Score 100K', 'Score 100,000 points', 'score', '🌟', 100000, 200),
            ('50 Games', 'Play 50 games', 'games', '🎮', 50, 100),
            ('1000 Merges', 'Perform 1000 merges', 'merges', '🔥', 1000, 150),
        ]
        for name, desc, typ, icon, val, coins in items:
            Achievement.objects.get_or_create(
                name=name,
                defaults={'description': desc, 'achievement_type': typ, 'icon': icon,
                          'requirement_value': val, 'coin_reward': coins}
            )
        self.stdout.write(f'  Seeded {len(items)} achievements')

    def seed_shop(self):
        from shop.models import ShopItem
        items = [
            ('Neon Theme', 'Glowing neon green aesthetic', 'theme', '💚', 200, 'neon'),
            ('Galaxy Theme', 'Deep space purple vibes', 'theme', '🌌', 300, 'galaxy'),
            ('Fire Theme', 'Blazing hot red and orange', 'theme', '🔥', 250, 'fire'),
            ('Ice Theme', 'Cool Arctic blue colors', 'theme', '❄️', 250, 'ice'),
            ('Cyberpunk Theme', 'Neon pink future aesthetic', 'theme', '🤖', 400, 'cyberpunk'),
            ('Golden Theme', 'Premium gold everything', 'theme', '✨', 500, 'golden'),
            ('Retro Theme', 'Old school arcade vibes', 'theme', '👾', 350, 'retro'),
            ('Rainbow Effect', 'Rainbow particle explosions', 'effect', '🌈', 300, 'rainbow_effect'),
            ('Galaxy Effect', 'Galaxy explosion particles', 'effect', '🌌', 400, 'galaxy_effect'),
            ('Extra Undo Pack', 'Start each game with 3 undos', 'undo', '↩', 150, 'undo_pack'),
        ]
        for name, desc, typ, icon, price, key in items:
            ShopItem.objects.get_or_create(
                item_key=key,
                defaults={'name': name, 'description': desc, 'item_type': typ,
                          'icon': icon, 'price_coins': price}
            )
        self.stdout.write(f'  Seeded {len(items)} shop items')

    def seed_wheel(self):
        from rewards.models import WheelPrize
        prizes = [
            ('50 Coins', 'coins', 50, 0.30, '#f5a623', '🪙'),
            ('100 Coins', 'coins', 100, 0.20, '#2ecc71', '💰'),
            ('200 Coins', 'coins', 200, 0.15, '#3498db', '💎'),
            ('Extra Undo', 'undo', 1, 0.15, '#9b59b6', '↩'),
            ('2x Boost 1hr', 'multiplier', 2, 0.10, '#e74c3c', '🔥'),
            ('500 Pts Bonus', 'points', 500, 0.07, '#1abc9c', '⭐'),
            ('JACKPOT 1000', 'jackpot', 1000, 0.03, '#ffd700', '🎰'),
        ]
        for name, typ, val, prob, color, emoji in prizes:
            WheelPrize.objects.get_or_create(
                name=name,
                defaults={'prize_type': typ, 'value': val, 'probability': prob,
                          'color': color, 'emoji': emoji}
            )
        self.stdout.write(f'  Seeded {len(prizes)} wheel prizes')

    def seed_missions(self):
        from rewards.models import Mission
        missions = [
            ('Quick Merger', 'Make 20 merges in one game', 'daily', 'merge_count', 20, 30, 0),
            ('Tile Hunter', 'Reach the 128 tile', 'daily', 'reach_tile', 128, 50, 0),
            ('Score Rush', 'Score 5,000 points', 'daily', 'score', 5000, 40, 0),
            ('Weekend Warrior', 'Play 10 games this week', 'weekly', 'games_played', 10, 100, 0),
            ('Weekly Legend', 'Reach the 512 tile this week', 'weekly', 'reach_tile', 512, 200, 0),
            ('Merge Master', 'Make 500 merges this week', 'weekly', 'merge_count', 500, 150, 0),
        ]
        for name, desc, typ, req_type, req_val, coins, pts in missions:
            Mission.objects.get_or_create(
                name=name,
                defaults={'description': desc, 'mission_type': typ,
                          'requirement_type': req_type, 'requirement_value': req_val,
                          'coin_reward': coins, 'points_reward': pts, 'icon': '🎯'}
            )
        self.stdout.write(f'  Seeded {len(missions)} missions')
