from django.urls import path
from . import views

app_name = 'products'

urlpatterns = [
    path('', views.ProductListView.as_view(), name='product_list'),
    path('category/<slug:category_slug>/', views.ProductListView.as_view(), name='product_list_by_category'),
    path('categories/', views.category_list, name='category_list'),
    path('category/detail/<slug:slug>/', views.category_detail, name='category_detail'),
    path('search/', views.product_search, name='product_search'),
    path('<slug:slug>/', views.ProductDetailView.as_view(), name='product_detail'),

]