"""Tests for accounts app."""
from django.test import TestCase
from django.contrib.auth import get_user_model
from .models import UserProfile, CoinTransaction, WithdrawalRequest

User = get_user_model()


class CoinSystemTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(username='cointest', email='c@t.com', password='pass')

    def test_add_coins(self):
        self.user.profile.add_coins(100, 'Test credit')
        self.user.profile.refresh_from_db()
        self.assertEqual(self.user.profile.coins, 100)
        self.assertEqual(CoinTransaction.objects.filter(user=self.user).count(), 1)

    def test_deduct_coins_success(self):
        self.user.profile.add_coins(200, 'Test')
        result = self.user.profile.deduct_coins(150, 'Test debit')
        self.assertTrue(result)
        self.user.profile.refresh_from_db()
        self.assertEqual(self.user.profile.coins, 50)

    def test_deduct_coins_insufficient(self):
        result = self.user.profile.deduct_coins(999, 'Test debit')
        self.assertFalse(result)
        self.user.profile.refresh_from_db()
        self.assertEqual(self.user.profile.coins, 0)

    def test_can_claim_daily_initially(self):
        self.assertTrue(self.user.profile.can_claim_daily)

    def test_cannot_claim_daily_twice(self):
        from django.utils import timezone
        self.user.profile.last_daily_claim = timezone.now()
        self.user.profile.save()
        self.assertFalse(self.user.profile.can_claim_daily)
