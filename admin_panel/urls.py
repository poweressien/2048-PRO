from django.urls import path
from . import views

app_name = 'admin_panel'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('withdrawal/<int:pk>/', views.manage_withdrawal, name='manage_withdrawal'),
]
