from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import Wishlist, WishlistItem
from products.models import Product


@login_required
def wishlist_detail(request):
    """نمایش لیست علاقه‌مندی‌های کاربر"""
    wishlist, created = Wishlist.objects.get_or_create(user=request.user)
    wishlist_items = wishlist.items.select_related('product').all()

    return render(request, 'wishlist/wishlist_detail.html', {
        'wishlist': wishlist,
        'wishlist_items': wishlist_items
    })


@login_required
@require_POST
def add_to_wishlist(request, product_id):
    """افزودن محصول به لیست علاقه‌مندی‌ها"""
    product = get_object_or_404(Product, id=product_id, is_active=True)
    wishlist, created = Wishlist.objects.get_or_create(user=request.user)

    # بررسی آیا محصول قبلاً اضافه شده
    if WishlistItem.objects.filter(wishlist=wishlist, product=product).exists():
        messages.info(request, 'این محصول قبلاً به لیست علاقه‌مندی‌های شما اضافه شده است.')
    else:
        WishlistItem.objects.create(wishlist=wishlist, product=product)
        messages.success(request, f'محصول "{product.name}" به لیست علاقه‌مندی‌های شما اضافه شد.')

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        # اگر درخواست AJAX هست
        return JsonResponse({
            'success': True,
            'message': 'محصول به لیست علاقه‌مندی‌ها اضافه شد.',
            'wishlist_count': wishlist.items_count
        })

    return redirect(request.META.get('HTTP_REFERER', 'products:product_list'))


@login_required
@require_POST
def remove_from_wishlist(request, item_id):
    """حذف محصول از لیست علاقه‌مندی‌ها"""
    wishlist_item = get_object_or_404(
        WishlistItem,
        id=item_id,
        wishlist__user=request.user
    )
    product_name = wishlist_item.product.name
    wishlist_item.delete()

    messages.success(request, f'محصول "{product_name}" از لیست علاقه‌مندی‌های شما حذف شد.')

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True,
            'message': 'محصول از لیست علاقه‌مندی‌ها حذف شد.',
            'wishlist_count': request.user.wishlist.items_count
        })

    return redirect('wishlist:wishlist_detail')


@login_required
def toggle_wishlist(request, product_id):
    """تغییر وضعیت محصول در لیست علاقه‌مندی‌ها (اضافه/حذف)"""
    product = get_object_or_404(Product, id=product_id, is_active=True)
    wishlist, created = Wishlist.objects.get_or_create(user=request.user)

    wishlist_item = WishlistItem.objects.filter(
        wishlist=wishlist,
        product=product
    ).first()

    if wishlist_item:
        # اگر وجود دارد، حذف کن
        wishlist_item.delete()
        action = 'removed'
        message = f'محصول "{product.name}" از لیست علاقه‌مندی‌های شما حذف شد.'
    else:
        # اگر وجود ندارد، اضافه کن
        WishlistItem.objects.create(wishlist=wishlist, product=product)
        action = 'added'
        message = f'محصول "{product.name}" به لیست علاقه‌مندی‌های شما اضافه شد.'

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True,
            'action': action,
            'message': message,
            'wishlist_count': wishlist.items_count,
            'product_id': product_id
        })

    messages.success(request, message)
    return redirect(request.META.get('HTTP_REFERER', 'products:product_list'))


@login_required
def clear_wishlist(request):
    """پاک کردن کل لیست علاقه‌مندی‌ها"""
    wishlist = get_object_or_404(Wishlist, user=request.user)
    items_count = wishlist.items_count

    if items_count > 0:
        wishlist.items.all().delete()
        messages.success(request, f'لیست علاقه‌مندی‌های شما با {items_count} محصول پاک شد.')
    else:
        messages.info(request, 'لیست علاقه‌مندی‌های شما خالی است.')

    return redirect('wishlist:wishlist_detail')