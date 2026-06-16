from django.shortcuts import render, redirect
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Sum, Count
from django.utils import timezone
from datetime import timedelta

from accounts.models import User, UserProfile, WithdrawalRequest
from game.models import GameSession
from leaderboard.models import LeaderboardEntry


@staff_member_required
def dashboard(request):
    today = timezone.now().date()
    week_ago = today - timedelta(days=7)

    stats = {
        'total_users': User.objects.count(),
        'new_today': User.objects.filter(date_joined__date=today).count(),
        'new_week': User.objects.filter(date_joined__date__gte=week_ago).count(),
        'active_today': GameSession.objects.filter(created_at__date=today).values('user').distinct().count(),
        'games_today': GameSession.objects.filter(created_at__date=today).count(),
        'pending_withdrawals': WithdrawalRequest.objects.filter(status='pending').count(),
        'total_coins': UserProfile.objects.aggregate(t=Sum('coins'))['t'] or 0,
    }

    pending_withdrawals = WithdrawalRequest.objects.filter(status='pending').select_related('user')[:10]
    recent_users = User.objects.order_by('-date_joined')[:10]

    context = {
        'stats': stats,
        'pending_withdrawals': pending_withdrawals,
        'recent_users': recent_users,
    }
    return render(request, 'admin_panel/dashboard.html', context)


@staff_member_required
def manage_withdrawal(request, pk):
    from accounts.models import WithdrawalRequest
    wr = WithdrawalRequest.objects.get(pk=pk)
    if request.method == 'POST':
        action = request.POST.get('action')
        note = request.POST.get('note', '')
        if action == 'approve':
            wr.status = 'approved'
        elif action == 'reject':
            wr.status = 'rejected'
        wr.admin_note = note
        wr.processed_at = timezone.now()
        wr.save()
    return redirect('admin_panel:dashboard')
