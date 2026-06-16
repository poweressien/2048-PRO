from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from . import views

app_name = 'api'

urlpatterns = [
    path('token/', TokenObtainPairView.as_view(), name='token_obtain'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('leaderboard/', views.api_leaderboard, name='leaderboard'),
    path('profile/', views.api_profile, name='profile'),
    path('settings/', views.api_update_settings, name='settings'),
]
