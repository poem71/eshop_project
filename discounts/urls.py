from django.urls import path
from . import views

app_name = 'discounts'

urlpatterns = [
    path('apply/', views.apply_coupon, name='apply_coupon'),
    path('remove/', views.remove_coupon, name='remove_coupon'),
    path('active/', views.active_discounts, name='active_discounts'),
    path('my-coupons/', views.my_coupons, name='my_coupons'),
]