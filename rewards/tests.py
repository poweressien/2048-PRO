"""Tests for rewards app."""
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.core.cache import cache
from .models import WheelPrize, Mission, UserMission

User = get_user_model()


class DailyRewardTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='rewardtest', email='r@t.com', password='pass123'
        )
        self.client.login(username='r@t.com', password='pass123')

    def test_claim_daily_first_time(self):
        res = self.client.post(
            reverse('rewards:daily'),
            content_type='application/json',
            HTTP_X_CSRFTOKEN='test'
        )
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertIn('coins_earned', data)
        self.assertGreater(data['coins_earned'], 0)

    def test_cannot_claim_twice(self):
        self.client.post(reverse('rewards:daily'), content_type='application/json')
        res = self.client.post(reverse('rewards:daily'), content_type='application/json')
        self.assertEqual(res.status_code, 400)
        self.assertIn('error', res.json())


class WheelSpinTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='spintest', email='s@t.com', password='pass123'
        )
        self.client.login(username='s@t.com', password='pass123')
        WheelPrize.objects.create(
            name='Test Prize', prize_type='coins', value=100,
            probability=1.0, color='#f5a623', emoji='🪙'
        )

    def tearDown(self):
        cache.delete(f'wheel_spin_{self.user.id}')

    def test_spin_awards_prize(self):
        res = self.client.post(
            reverse('rewards:spin'), content_type='application/json'
        )
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertIn('prize_name', data)

    def test_cannot_spin_twice(self):
        self.client.post(reverse('rewards:spin'), content_type='application/json')
        res = self.client.post(reverse('rewards:spin'), content_type='application/json')
        self.assertEqual(res.status_code, 400)
