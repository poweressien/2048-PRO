from django.urls import path
from . import views

app_name = 'game'

urlpatterns = [
    path('', views.play_view, name='play'),
    path('save/', views.save_game, name='save'),
    path('submit/', views.submit_score, name='submit'),
    path('tutorial/', views.tutorial_view, name='tutorial'),
]
