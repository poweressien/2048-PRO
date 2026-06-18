from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('privacy/', views.privacy_view, name='privacy'),
    path('terms/', views.terms_view, name='terms'),
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('auth/', include('allauth.urls')),
    path('game/', include('game.urls')),
    path('leaderboard/', include('leaderboard.urls')),
    path('rewards/', include('rewards.urls')),
    path('shop/', include('shop.urls')),
    path('dashboard/', include('admin_panel.urls')),
    path('api/', include('api.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

handler404 = 'game2048.views.handler404'
handler500 = 'game2048.views.handler500'
