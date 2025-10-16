from django.db import models
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.utils import timezone
from django.db.models import Q
from .models import Discount, CouponUsage, SpecialOffer
from .forms import CouponApplyForm
from cart.models import Cart


@login_required
def apply_coupon(request):
    """اعمال کد تخفیف روی سبد خرید"""
    if request.method == 'POST':
        form = CouponApplyForm(request.POST)

        if form.is_valid():
            code = form.cleaned_data['code']

            try:
                discount = Discount.objects.get(code=code)
                cart, created = Cart.objects.get_or_create(user=request.user)
                cart_total = cart.total_price

                # بررسی اعتبار تخفیف
                is_valid, message = discount.can_use(request.user, cart_total)

                if is_valid:
                    # محاسبه تخفیف
                    discount_amount = discount.calculate_discount(cart_total)

                    # ذخیره در session
                    request.session['applied_coupon'] = {
                        'code': discount.code,
                        'discount_id': discount.id,
                        'discount_amount': float(discount_amount),
                        'discount_type': discount.discount_type,
                        'discount_value': float(discount.value)
                    }

                    messages.success(request, f'کد تخفیف "{code}" با موفقیت اعمال شد.')

                    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                        return JsonResponse({
                            'success': True,
                            'message': f'کد تخفیف "{code}" اعمال شد.',
                            'discount_amount': discount_amount,
                            'new_total': cart_total - discount_amount
                        })
                else:
                    messages.error(request, message)

                    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                        return JsonResponse({
                            'success': False,
                            'message': message
                        })

            except Discount.DoesNotExist:
                messages.error(request, 'کد تخفیف معتبر نیست.')

                if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                    return JsonResponse({
                        'success': False,
                        'message': 'کد تخفیف معتبر نیست.'
                    })

    return redirect('cart:cart_detail')


@login_required
def remove_coupon(request):
    """حذف کد تخفیف از سبد خرید"""
    if 'applied_coupon' in request.session:
        code = request.session['applied_coupon']['code']
        del request.session['applied_coupon']
        messages.info(request, f'کد تخفیف "{code}" حذف شد.')

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        cart, created = Cart.objects.get_or_create(user=request.user)
        return JsonResponse({
            'success': True,
            'message': 'کد تخفیف حذف شد.',
            'new_total': cart.total_price
        })

    return redirect('cart:cart_detail')


def active_discounts(request):
    """لیست تخفیف‌های فعال"""
    now = timezone.now()
    discounts = Discount.objects.filter(
        status='active',
        valid_from__lte=now,
        valid_to__gte=now
    ).order_by('-valid_to')

    # فیلتر پیشنهادهای ویژه به صورت دستی
    special_offers = SpecialOffer.objects.filter(
        is_active=True,
        valid_from__lte=now,
        valid_to__gte=now
    )

    return render(request, 'discounts/active_discounts.html', {
        'discounts': discounts,
        'special_offers': special_offers
    })


@login_required
def my_coupons(request):
    """کپن‌های قابل استفاده توسط کاربر"""
    now = timezone.now()

    # کپن‌های عمومی و مخصوص کاربر
    available_coupons = Discount.objects.filter(
        Q(is_public=True) | Q(users=request.user),
        status='active',
        valid_from__lte=now,
        valid_to__gte=now
    ).exclude(
        Q(max_usage__gt=0) & Q(usage_count__gte=models.F('max_usage'))
    ).distinct().order_by('-valid_to')

    # کپن‌های استفاده شده
    used_coupons = CouponUsage.objects.filter(
        user=request.user
    ).select_related('discount', 'order').order_by('-used_at')

    return render(request, 'discounts/my_coupons.html', {
        'available_coupons': available_coupons,
        'used_coupons': used_coupons
    })

# تابع کمکی برای محاسبه تخفیف در ویوهای دیگر
def get_cart_discount(request, cart_total):
    """محاسبه تخفیف سبد خرید"""
    if 'applied_coupon' in request.session:
        coupon_data = request.session['applied_coupon']
        try:
            discount = Discount.objects.get(id=coupon_data['discount_id'])
            if discount.is_valid():
                return discount.calculate_discount(cart_total)
        except Discount.DoesNotExist:
            pass

    return 0


def validate_coupon_for_order(request, cart_total):
    """اعتبارسنجی نهایی کپن قبل از ثبت سفارش"""
    if 'applied_coupon' in request.session:
        coupon_data = request.session['applied_coupon']
        try:
            discount = Discount.objects.get(id=coupon_data['discount_id'])
            is_valid, message = discount.can_use(request.user, cart_total)
            return is_valid, message, discount
        except Discount.DoesNotExist:
            return False, 'کد تخفیف معتبر نیست', None

    return True, '', None