from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST
import json

from .models import ShopItem, UserPurchase


@login_required
def shop_view(request):
    items = ShopItem.objects.filter(is_active=True)
    purchased = set(UserPurchase.objects.filter(user=request.user).values_list('item_id', flat=True))
    context = {
        'items': items,
        'purchased_ids': purchased,
        'coins': request.user.profile.coins,
    }
    return render(request, 'shop/shop.html', context)


@login_required
@require_POST
def purchase_item(request):
    try:
        data = json.loads(request.body)
        item_id = data.get('item_id')
        item = ShopItem.objects.get(id=item_id, is_active=True)

        if UserPurchase.objects.filter(user=request.user, item=item).exists():
            return JsonResponse({'error': 'Already owned'}, status=400)

        profile = request.user.profile
        if not profile.deduct_coins(item.price_coins, f'Purchase: {item.name}'):
            return JsonResponse({'error': 'Insufficient coins'}, status=400)

        UserPurchase.objects.create(user=request.user, item=item, coins_spent=item.price_coins)

        # Unlock in profile
        if item.item_type == 'theme':
            unlocked = profile.unlocked_themes
            unlocked.append(item.item_key)
            profile.unlocked_themes = unlocked
        elif item.item_type == 'effect':
            unlocked = profile.unlocked_effects
            unlocked.append(item.item_key)
            profile.unlocked_effects = unlocked
        profile.save()

        return JsonResponse({'success': True, 'new_coins': profile.coins})
    except ShopItem.DoesNotExist:
        return JsonResponse({'error': 'Item not found'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)
