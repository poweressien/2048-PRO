from django.urls import path
from . import views

app_name = 'rewards'

urlpatterns = [
    path('', views.rewards_view, name='rewards'),
    path('spin/', views.spin_wheel, name='spin'),
    path('daily/', views.claim_daily, name='daily'),
]
