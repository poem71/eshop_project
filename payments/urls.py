from django.urls import path
from . import views

app_name = 'payments'

urlpatterns = [
    path('create-order/', views.create_order_from_cart, name='create_order'),
    path('gateway/<str:order_number>/', views.payment_gateway_selection, name='gateway_selection'),
    path('gateway/<str:order_number>/', views.payment_gateway_selection, name='gateway_selection'),
    path('process/<str:order_number>/<str:gateway>/', views.payment_process, name='payment_process'),
    path('success/<str:order_number>/', views.payment_success, name='payment_success'),
    path('failed/<str:order_number>/', views.payment_failed, name='payment_failed'),
    path('history/', views.payment_history, name='payment_history'),
    path('refund/<str:order_number>/', views.request_refund, name='request_refund'),
    path('api/simulate/', views.simulate_payment_api, name='simulate_payment_api'),
]