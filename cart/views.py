from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from discounts.forms import CouponApplyForm
from .models import Cart, CartItem
from products.models import Product
from discounts.views import get_cart_discount



@login_required
def cart_detail(request):
    cart, created = Cart.objects.get_or_create(user=request.user)

    # محاسبه تخفیف
    cart_total = cart.total_price
    discount_amount = get_cart_discount(request, cart_total)
    final_total = cart_total - discount_amount

    # فرم کد تخفیف
    coupon_form = CouponApplyForm()

    return render(request, 'cart/cart_detail.html', {
        'cart': cart,
        'coupon_form': coupon_form,
        'discount_amount': discount_amount,
        'final_total': final_total,
        'applied_coupon': request.session.get('applied_coupon')
    })
@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_active=True)
    cart, created = Cart.objects.get_or_create(user=request.user)

    # بررسی موجودی
    if product.stock <= 0:
        messages.error(request, f'محصول {product.name} در حال حاضر ناموجود است')
        return redirect('products:product_detail', slug=product.slug)

    cart_item, created = CartItem.objects.get_or_create(
        cart=cart,
        product=product
    )

    if not created:
        if cart_item.quantity < product.stock:
            cart_item.quantity += 1
            cart_item.save()
            messages.success(request, f'تعداد {product.name} در سبد خرید به‌روزرسانی شد')
        else:
            messages.error(request, f'تعداد درخواستی بیشتر از موجودی محصول {product.name} است')
    else:
        messages.success(request, f'{product.name} به سبد خرید اضافه شد')

    return redirect('cart:cart_detail')  # تغییر این خط


@login_required
def remove_from_cart(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    product_name = cart_item.product.name
    cart_item.delete()
    messages.success(request, f'{product_name} از سبد خرید حذف شد')
    return redirect('cart:cart_detail')  # تغییر این خط


@login_required
def remove_all_from_cart(request):
    cart = get_object_or_404(Cart, user=request.user)
    cart.items.all().delete()
    messages.success(request, 'سبد خرید خالی شد')
    return redirect('cart:cart_detail')  # تغییر این خط


@login_required
def update_cart_item(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    quantity = request.POST.get('quantity')

    if quantity and quantity.isdigit():
        quantity = int(quantity)
        if quantity > 0:
            # بررسی موجودی
            if quantity <= cart_item.product.stock:
                cart_item.quantity = quantity
                cart_item.save()
                messages.success(request, 'تعداد به‌روزرسانی شد')
            else:
                messages.error(request, f'تعداد درخواستی بیشتر از موجودی محصول است (موجودی: {cart_item.product.stock})')
        else:
            cart_item.delete()
            messages.success(request, 'محصول از سبد خرید حذف شد')

    return redirect('cart:cart_detail')  # تغییر این خط