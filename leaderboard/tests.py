"""Tests for leaderboard app."""
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.utils import timezone
from .models import LeaderboardEntry

User = get_user_model()


class LeaderboardViewTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='lbtest', email='lb@t.com', password='pass'
        )
        self.client.login(username='lb@t.com', password='pass')

    def test_leaderboard_page_loads(self):
        res = self.client.get(reverse('leaderboard:leaderboard'))
        self.assertEqual(res.status_code, 200)

    def test_leaderboard_shows_scores(self):
        LeaderboardEntry.update_entry(self.user, 99999, 2048)
        res = self.client.get(reverse('leaderboard:leaderboard'))
        self.assertContains(res, 'lbtest')

    def test_api_leaderboard_endpoint(self):
        LeaderboardEntry.update_entry(self.user, 55000, 1024)
        res = self.client.get('/api/leaderboard/?period=all_time')
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertIn('results', data)
        self.assertTrue(len(data['results']) >= 1)

    def test_get_top_returns_ordered(self):
        u2 = User.objects.create_user(username='lb2', email='lb2@t.com', password='pass')
        u3 = User.objects.create_user(username='lb3', email='lb3@t.com', password='pass')
        LeaderboardEntry.update_entry(self.user, 1000, 64)
        LeaderboardEntry.update_entry(u2, 5000, 256)
        LeaderboardEntry.update_entry(u3, 3000, 128)
        top = LeaderboardEntry.get_top('all_time', limit=3)
        scores = [e.score for e in top]
        self.assertEqual(scores, sorted(scores, reverse=True))
