from django.contrib import admin
from .models import ShopItem, UserPurchase

@admin.register(ShopItem)
class ShopItemAdmin(admin.ModelAdmin):
    list_display = ['name', 'item_type', 'price_coins', 'is_active', 'is_premium']
    list_editable = ['is_active']
    list_filter = ['item_type', 'is_premium']

@admin.register(UserPurchase)
class UserPurchaseAdmin(admin.ModelAdmin):
    list_display = ['user', 'item', 'coins_spent', 'purchased_at']
