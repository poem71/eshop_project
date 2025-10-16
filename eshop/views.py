from django.shortcuts import render
from products.models import Product


def home(request):
    featured_products = Product.objects.filter(is_featured=True, is_active=True)[:8]
    latest_products = Product.objects.filter(is_active=True).order_by('-created_at')[:8]

    return render(request, 'home.html', {
        'featured_products': featured_products,
        'latest_products': latest_products
    })

def about_us(request):
    return render(request, 'about_us.html')

def terms_and_conditions(request):
    return render(request, 'terms_and_conditions.html', {
        'last_updated': '۱۴۰۳/۱۰/۱۵'
    })