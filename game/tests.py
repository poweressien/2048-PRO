"""
Tests for game logic, API endpoints, and anti-cheat.
Run: python manage.py test game
"""
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
import json

from .models import GameSession
from .services import GameService

User = get_user_model()


class GameServiceTests(TestCase):
    """Test server-side game logic."""

    def test_validate_score_valid(self):
        board = [[0]*4 for _ in range(4)]
        board[0][0] = 2048
        self.assertTrue(GameService.validate_score(board, 20000))

    def test_validate_score_negative(self):
        self.assertFalse(GameService.validate_score([[0]*4]*4, -1))

    def test_validate_score_too_high(self):
        self.assertFalse(GameService.validate_score([[0]*4]*4, 99_999_999))

    def test_validate_score_empty_board(self):
        self.assertTrue(GameService.validate_score([], 0))

    def test_can_move_empty(self):
        board = [[0]*4 for _ in range(4)]
        self.assertTrue(GameService.compute_possible_moves(board))

    def test_can_move_no_moves(self):
        # Alternating pattern with no merges possible
        board = [
            [2, 4, 2, 4],
            [4, 2, 4, 2],
            [2, 4, 2, 4],
            [4, 2, 4, 2],
        ]
        self.assertFalse(GameService.compute_possible_moves(board))

    def test_can_move_has_adjacent(self):
        board = [
            [2, 2, 0, 0],
            [0]*4, [0]*4, [0]*4,
        ]
        self.assertTrue(GameService.compute_possible_moves(board))

    def test_achievement_check_tile(self):
        user = User.objects.create_user(username='tester', email='t@t.com', password='pass')
        from accounts.models import Achievement
        Achievement.objects.create(
            name='Reach 64', description='Get 64', achievement_type='tile',
            icon='🥉', requirement_value=64, coin_reward=20
        )
        profile = user.profile
        new_ach = GameService.check_achievements(user, profile, 64, 500)
        self.assertEqual(len(new_ach), 1)
        self.assertEqual(new_ach[0].name, 'Reach 64')

    def test_achievement_not_duplicated(self):
        user = User.objects.create_user(username='tester2', email='t2@t.com', password='pass')
        from accounts.models import Achievement
        ach = Achievement.objects.create(
            name='Reach 128', description='Get 128', achievement_type='tile',
            icon='🥈', requirement_value=128, coin_reward=30
        )
        profile = user.profile
        GameService.check_achievements(user, profile, 128, 1000)
        result = GameService.check_achievements(user, profile, 256, 2000)
        # Should not re-award Reach 128
        names = [a.name for a in result]
        self.assertNotIn('Reach 128', names)


class GameAPITests(TestCase):
    """Test game API views."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='player1', email='p1@test.com', password='testpass123'
        )
        self.client.login(username='p1@test.com', password='testpass123')

    def test_save_game(self):
        url = reverse('game:save')
        board = [[2, 0, 0, 0], [0]*4, [0]*4, [0]*4]
        res = self.client.post(
            url,
            data=json.dumps({'board': board, 'score': 2, 'undo_used': False}),
            content_type='application/json'
        )
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()['status'], 'saved')

    def test_save_game_invalid_score(self):
        url = reverse('game:save')
        res = self.client.post(
            url,
            data=json.dumps({'board': [], 'score': -999}),
            content_type='application/json'
        )
        self.assertEqual(res.status_code, 400)

    def test_submit_score(self):
        url = reverse('game:submit')
        board = [[2048, 0, 0, 0], [0]*4, [0]*4, [0]*4]
        res = self.client.post(url, data=json.dumps({
            'score': 20480, 'board': board,
            'moves': 100, 'merges': 50,
            'highest_tile': 2048,
            'longest_combo': 5,
            'play_time': 120,
        }), content_type='application/json')
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data['status'], 'ok')
        self.assertGreater(data['coins_earned'], 0)
        # Profile should be updated
        self.user.profile.refresh_from_db()
        self.assertEqual(self.user.profile.highest_score, 20480)
        self.assertEqual(self.user.profile.highest_tile, 2048)
        self.assertEqual(self.user.profile.total_wins, 1)

    def test_play_view_requires_login(self):
        self.client.logout()
        res = self.client.get(reverse('game:play'))
        self.assertRedirects(res, '/accounts/login/?next=/game/')

    def test_play_view_authenticated(self):
        res = self.client.get(reverse('game:play'))
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, 'game-area')


class AccountTests(TestCase):
    """Test account registration, login, profile."""

    def setUp(self):
        self.client = Client()

    def test_register(self):
        res = self.client.post(reverse('accounts:register'), {
            'username': 'newplayer',
            'email': 'new@test.com',
            'password1': 'str0ngP@ssword!',
            'password2': 'str0ngP@ssword!',
        })
        self.assertEqual(User.objects.filter(email='new@test.com').count(), 1)

    def test_login(self):
        User.objects.create_user(username='logintest', email='l@t.com', password='pass12345')
        res = self.client.post(reverse('accounts:login'), {
            'email': 'l@t.com', 'password': 'pass12345'
        })
        self.assertRedirects(res, reverse('game:play'))

    def test_profile_auto_created(self):
        user = User.objects.create_user(username='proftest', email='prof@t.com', password='pass')
        self.assertIsNotNone(user.profile)
        self.assertEqual(user.profile.coins, 0)

    def test_referral_code_auto_generated(self):
        user = User.objects.create_user(username='reftest', email='ref@t.com', password='pass')
        self.assertIsNotNone(user.referral_code)
        self.assertEqual(len(user.referral_code), 8)


class LeaderboardTests(TestCase):
    """Test leaderboard creation and ranking."""

    def setUp(self):
        self.user = User.objects.create_user(username='lb1', email='lb1@t.com', password='pass')

    def test_update_entry(self):
        from leaderboard.models import LeaderboardEntry
        LeaderboardEntry.update_entry(self.user, 10000, 512)
        entry = LeaderboardEntry.objects.filter(user=self.user, period='all_time').first()
        self.assertIsNotNone(entry)
        self.assertEqual(entry.score, 10000)

    def test_higher_score_replaces(self):
        from leaderboard.models import LeaderboardEntry
        LeaderboardEntry.update_entry(self.user, 10000, 512)
        LeaderboardEntry.update_entry(self.user, 25000, 1024)
        entry = LeaderboardEntry.objects.filter(user=self.user, period='all_time').first()
        self.assertEqual(entry.score, 25000)

    def test_lower_score_does_not_replace(self):
        from leaderboard.models import LeaderboardEntry
        LeaderboardEntry.update_entry(self.user, 25000, 1024)
        LeaderboardEntry.update_entry(self.user, 5000, 256)
        entry = LeaderboardEntry.objects.filter(user=self.user, period='all_time').first()
        self.assertEqual(entry.score, 25000)
