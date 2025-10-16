from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.utils import timezone
import random
import time

from .models import Payment, PaymentGateway, Refund
from .forms import PaymentForm, RefundForm, GatewaySelectionForm
from orders.models import Order, OrderItem
from cart.models import Cart


@login_required
def create_order_from_cart(request):
    """ایجاد سفارش از سبد خرید"""
    from orders.models import Order, OrderItem
    from cart.models import Cart

    cart, created = Cart.objects.get_or_create(user=request.user)

    if cart.items.count() == 0:
        messages.error(request, 'سبد خرید شما خالی است.')
        return redirect('cart:cart_detail')

    # محاسبه قیمت نهایی با در نظر گرفتن تخفیف
    from discounts.views import get_cart_discount
    cart_total = cart.total_price
    discount_amount = get_cart_discount(request, cart_total)
    final_total = cart_total - discount_amount

    # ایجاد سفارش جدید
    order = Order.objects.create(
        user=request.user,
        total_price=final_total,
        shipping_address=request.user.profile.address if hasattr(request.user, 'profile') else 'آدرس تعریف نشده',
        shipping_city=request.user.profile.city if hasattr(request.user, 'profile') else 'شهر تعریف نشده',
        shipping_postal_code=request.user.profile.postal_code if hasattr(request.user, 'profile') else '0000000000'
    )

    # اضافه کردن آیتم‌ها به سفارش
    for cart_item in cart.items.all():
        OrderItem.objects.create(
            order=order,
            product=cart_item.product,
            quantity=cart_item.quantity,
            price=cart_item.product.price
        )

    # حذف کد تخفیف از session پس از ایجاد سفارش
    if 'applied_coupon' in request.session:
        del request.session['applied_coupon']

    # خالی کردن سبد خرید
    cart.items.all().delete()

    messages.success(request, f'سفارش شما با شماره {order.order_number} ایجاد شد.')
    return redirect('payments:gateway_selection', order_number=order.order_number)


@login_required
def payment_gateway_selection(request, order_number):
    """انتخاب درگاه پرداخت"""
    order = get_object_or_404(Order, order_number=order_number, user=request.user)

    # بررسی اینکه سفارش قابل پرداخت هست
    if order.status != 'pending':
        messages.error(request, 'این سفارش قابل پرداخت نیست.')
        return redirect('orders:order_detail', order_number=order_number)

    if request.method == 'POST':
        form = GatewaySelectionForm(request.POST)
        if form.is_valid():
            gateway = form.cleaned_data['gateway']
            return redirect('payments:payment_process', order_number=order_number, gateway=gateway)
    else:
        form = GatewaySelectionForm()

    # درگاه‌های فعال
    active_gateways = PaymentGateway.objects.filter(is_active=True)

    return render(request, 'payments/gateway_selection.html', {
        'order': order,
        'form': form,
        'active_gateways': active_gateways
    })


@login_required
def payment_process(request, order_number, gateway):
    """صفحه پرداخت"""
    order = get_object_or_404(Order, order_number=order_number, user=request.user)

    # ایجاد یا دریافت رکورد پرداخت
    payment, created = Payment.objects.get_or_create(
        order=order,
        defaults={
            'user': request.user,
            'amount': order.total_price,
            'gateway': gateway,
            'transaction_id': Payment().generate_transaction_id(order_number)  # تغییر این خط
        }
    )

    if request.method == 'POST':
        form = PaymentForm(request.POST, instance=payment)
        if form.is_valid():
            payment = form.save(commit=False)

            # شبیه‌سازی پرداخت
            simulate_success = form.cleaned_data.get('simulate_success', True)

            if simulate_success:
                # پرداخت موفق
                payment.status = 'completed'
                payment.paid_at = timezone.now()
                payment.tracking_code = f"TK{random.randint(100000, 999999)}"
                payment.reference_id = f"REF{random.randint(1000000, 9999999)}"

                # آپدیت وضعیت سفارش
                order.status = 'paid'
                order.paid_at = timezone.now()
                order.save()

                # خالی کردن سبد خرید
                Cart.objects.filter(user=request.user).delete()

                messages.success(request, 'پرداخت با موفقیت انجام شد.')
                return redirect('payments:payment_success', order_number=order_number)
            else:
                # پرداخت ناموفق
                payment.status = 'failed'
                messages.error(request, 'پرداخت ناموفق بود. لطفاً مجدداً تلاش کنید.')

            payment.save()
    else:
        form = PaymentForm(instance=payment)

    return render(request, 'payments/payment_process.html', {
        'order': order,
        'payment': payment,
        'form': form,
        'gateway': gateway
    })


@login_required
def payment_success(request, order_number):
    """صفحه موفقیت پرداخت"""
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    payment = get_object_or_404(Payment, order=order)

    return render(request, 'payments/payment_success.html', {
        'order': order,
        'payment': payment
    })


@login_required
def payment_failed(request, order_number):
    """صفحه شکست پرداخت"""
    order = get_object_or_404(Order, order_number=order_number, user=request.user)

    return render(request, 'payments/payment_failed.html', {
        'order': order
    })


@login_required
def payment_history(request):
    """تاریخچه پرداخت‌های کاربر"""
    payments = Payment.objects.filter(user=request.user).select_related('order').order_by('-created_at')

    return render(request, 'payments/payment_history.html', {
        'payments': payments
    })


@login_required
def request_refund(request, order_number):
    """درخواست عودت وجه"""
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    payment = get_object_or_404(Payment, order=order, user=request.user)

    if not payment.can_refund():
        messages.error(request, 'این پرداخت قابل عودت نیست.')
        return redirect('orders:order_detail', order_number=order_number)

    if request.method == 'POST':
        form = RefundForm(request.POST)
        if form.is_valid():
            refund = form.save(commit=False)
            refund.payment = payment
            refund.amount = payment.amount
            refund.save()

            messages.success(request, 'درخواست عودت وجه با موفقیت ثبت شد.')
            return redirect('orders:order_detail', order_number=order_number)
    else:
        form = RefundForm()

    return render(request, 'payments/request_refund.html', {
        'order': order,
        'payment': payment,
        'form': form
    })


# API برای شبیه‌سازی درگاه پرداخت
@require_POST
def simulate_payment_api(request):
    """API شبیه‌سازی شده برای درگاه پرداخت"""
    data = request.POST
    transaction_id = data.get('transaction_id')
    amount = data.get('amount')

    # شبیه‌سازی تاخیر در پرداخت
    time.sleep(2)

    # شبیه‌سازی موفقیت یا شکست تصادفی
    success = random.choice([True, True, True, False])  # 75% موفقیت

    if success:
        return JsonResponse({
            'success': True,
            'transaction_id': transaction_id,
            'reference_id': f"REF{random.randint(1000000, 9999999)}",
            'tracking_code': f"TK{random.randint(100000, 999999)}",
            'message': 'پرداخت با موفقیت انجام شد.'
        })
    else:
        return JsonResponse({
            'success': False,
            'error': 'پرداخت ناموفق بود. لطفاً مجدداً تلاش کنید.',
            'error_code': 'PAYMENT_FAILED'
        })
