from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, UserProfile, WithdrawalRequest


class RegisterForm(UserCreationForm):
    email = forms.EmailField(widget=forms.EmailInput(attrs={'placeholder': 'Email address'}))
    username = forms.CharField(widget=forms.TextInput(attrs={'placeholder': 'Username'}))
    password1 = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder': 'Password'}))
    password2 = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder': 'Confirm password'}))

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']


class LoginForm(forms.Form):
    email = forms.EmailField(widget=forms.EmailInput(attrs={'placeholder': 'Email address'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder': 'Password'}))


class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['avatar', 'bio', 'country', 'theme', 'sound_enabled', 'haptic_enabled']
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 3}),
        }


class WithdrawalForm(forms.Form):
    amount_coins = forms.IntegerField(min_value=1, label='Amount (Coins)')
    payment_method = forms.ChoiceField(choices=WithdrawalRequest.PAYMENT_METHODS)
    account_number = forms.CharField(max_length=50)
    account_name = forms.CharField(max_length=200)
