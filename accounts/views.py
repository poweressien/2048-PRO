from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.conf import settings
from django.utils import timezone
from django.http import JsonResponse
from django.views.decorators.http import require_POST
import json

from .models import User, UserProfile, WithdrawalRequest, CoinTransaction
from .forms import RegisterForm, LoginForm, ProfileUpdateForm, WithdrawalForm
from game.models import GameSession


def register_view(request):
    if request.user.is_authenticated:
        return redirect('game:play')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Handle referral
            ref_code = request.session.get('ref_code')
            if ref_code:
                try:
                    referrer = User.objects.get(referral_code=ref_code)
                    user.referred_by = referrer
                    user.save()
                    referrer.profile.add_coins(50, 'Referral bonus')
                except User.DoesNotExist:
                    pass
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            messages.success(request, f'Welcome to 2048 Pro, {user.username}! 🎮')
            return redirect('game:play')
    else:
        form = RegisterForm()
        ref_code = request.GET.get('ref')
        if ref_code:
            request.session['ref_code'] = ref_code
    return render(request, 'registration/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('game:play')
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            user = authenticate(request, username=email, password=password)
            if user:
                if user.is_banned:
                    messages.error(request, f'Your account has been banned: {user.ban_reason}')
                    return render(request, 'registration/login.html', {'form': form})
                login(request, user)
                return redirect(request.GET.get('next', 'game:play'))
            messages.error(request, 'Invalid email or password.')
    else:
        form = LoginForm()
    return render(request, 'registration/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.success(request, 'Logged out successfully. See you soon! 👋')
    return redirect('home')


@login_required
def profile_view(request):
    profile = request.user.profile
    recent_games = GameSession.objects.filter(user=request.user).order_by('-created_at')[:10]
    transactions = CoinTransaction.objects.filter(user=request.user)[:10]
    withdrawals = WithdrawalRequest.objects.filter(user=request.user)[:5]

    context = {
        'profile': profile,
        'recent_games': recent_games,
        'transactions': transactions,
        'withdrawals': withdrawals,
        'referral_url': f"{settings.SITE_URL}/?ref={request.user.referral_code}",
        'referral_count': request.user.referrals.count(),
    }
    return render(request, 'accounts/profile.html', context)


@login_required
def edit_profile_view(request):
    profile = request.user.profile
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('accounts:profile')
    else:
        form = ProfileUpdateForm(instance=profile)
    return render(request, 'accounts/edit_profile.html', {'form': form})


@login_required
def withdraw_view(request):
    profile = request.user.profile
    min_amount = settings.MIN_WITHDRAWAL_AMOUNT
    coin_rate = settings.COIN_TO_NAIRA_RATE

    if request.method == 'POST':
        form = WithdrawalForm(request.POST)
        if form.is_valid():
            coins = form.cleaned_data['amount_coins']
            if coins < min_amount:
                messages.error(request, f'Minimum withdrawal is {min_amount} coins.')
            elif coins > profile.coins:
                messages.error(request, 'Insufficient coins.')
            else:
                naira = coins * coin_rate
                wr = WithdrawalRequest.objects.create(
                    user=request.user,
                    amount_coins=coins,
                    amount_naira=naira,
                    payment_method=form.cleaned_data['payment_method'],
                    account_number=form.cleaned_data['account_number'],
                    account_name=form.cleaned_data['account_name'],
                )
                profile.deduct_coins(coins, 'Withdrawal request')
                messages.success(request, f'Withdrawal request of ₦{naira:.2f} submitted! Processing in 1-3 days.')
                return redirect('accounts:profile')
    else:
        form = WithdrawalForm()

    context = {
        'form': form, 'profile': profile,
        'min_amount': min_amount, 'coin_rate': coin_rate,
        'withdrawals': WithdrawalRequest.objects.filter(user=request.user)[:10],
    }
    return render(request, 'accounts/withdraw.html', context)


@login_required
def stats_view(request):
    profile = request.user.profile
    games = GameSession.objects.filter(user=request.user).order_by('-created_at')
    context = {
        'profile': profile,
        'games': games[:20],
        'total_games': games.count(),
    }
    return render(request, 'accounts/stats.html', context)
