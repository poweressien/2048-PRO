from django.db import models
from django.conf import settings


class ShopItem(models.Model):
    ITEM_TYPES = [
        ('theme', 'Theme'), ('effect', 'Particle Effect'),
        ('sound', 'Sound Pack'), ('emoji', 'Emoji Pack'),
        ('skin', 'Tile Skin'), ('undo', 'Extra Undo'),
    ]

    name = models.CharField(max_length=100)
    description = models.CharField(max_length=255)
    item_type = models.CharField(max_length=20, choices=ITEM_TYPES)
    price_coins = models.PositiveIntegerField(default=0)
    icon = models.CharField(max_length=10, default='🎁')
    preview_image = models.ImageField(upload_to='shop/', blank=True, null=True)
    item_key = models.CharField(max_length=50, unique=True)
    is_active = models.BooleanField(default=True)
    is_premium = models.BooleanField(default=False)

    class Meta:
        ordering = ['item_type', 'price_coins']

    def __str__(self):
        return self.name


class UserPurchase(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='purchases')
    item = models.ForeignKey(ShopItem, on_delete=models.CASCADE)
    purchased_at = models.DateTimeField(auto_now_add=True)
    coins_spent = models.PositiveIntegerField()

    class Meta:
        unique_together = ['user', 'item']
