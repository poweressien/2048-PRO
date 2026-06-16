"""Tests for shop app."""
import json
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from .models import ShopItem, UserPurchase

User = get_user_model()


class ShopPurchaseTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='shoptest', email='sh@t.com', password='pass123'
        )
        self.client.login(username='sh@t.com', password='pass123')
        self.item = ShopItem.objects.create(
            name='Neon Theme', description='Test', item_type='theme',
            price_coins=200, icon='💚', item_key='neon'
        )

    def test_purchase_with_enough_coins(self):
        self.user.profile.add_coins(500, 'Test credit')
        res = self.client.post(
            reverse('shop:purchase'),
            data=json.dumps({'item_id': self.item.id}),
            content_type='application/json'
        )
        self.assertEqual(res.status_code, 200)
        self.assertTrue(res.json()['success'])
        self.assertEqual(UserPurchase.objects.filter(user=self.user).count(), 1)
        self.user.profile.refresh_from_db()
        self.assertEqual(self.user.profile.coins, 300)

    def test_purchase_without_enough_coins(self):
        res = self.client.post(
            reverse('shop:purchase'),
            data=json.dumps({'item_id': self.item.id}),
            content_type='application/json'
        )
        self.assertEqual(res.status_code, 400)
        self.assertIn('error', res.json())

    def test_cannot_purchase_same_item_twice(self):
        self.user.profile.add_coins(1000, 'Test')
        self.client.post(
            reverse('shop:purchase'),
            data=json.dumps({'item_id': self.item.id}),
            content_type='application/json'
        )
        res = self.client.post(
            reverse('shop:purchase'),
            data=json.dumps({'item_id': self.item.id}),
            content_type='application/json'
        )
        self.assertEqual(res.status_code, 400)
        self.assertIn('Already owned', res.json()['error'])
