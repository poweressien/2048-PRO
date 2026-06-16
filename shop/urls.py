from django.urls import path
from . import views

app_name = 'shop'

urlpatterns = [
    path('', views.shop_view, name='shop'),
    path('purchase/', views.purchase_item, name='purchase'),
]
