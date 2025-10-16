from django.db import models
from django.contrib.auth.models import User
from orders.models import Order
from django.utils import timezone


class Payment(models.Model):
    STATUS_CHOICES = [
        ('pending', 'در انتظار پرداخت'),
        ('completed', 'پرداخت موفق'),
        ('failed', 'پرداخت ناموفق'),
        ('cancelled', 'لغو شده'),
        ('refunded', 'عودت داده شده'),
    ]

    GATEWAY_CHOICES = [
        ('zarinpal', 'زرین‌پال'),
        ('idpay', 'آیدی پی'),
        ('sandbox', 'درگاه تستی'),
    ]

    # اطلاعات اصلی
    order = models.OneToOneField(
        Order,
        on_delete=models.CASCADE,
        related_name='payment',
        null=True,  # اضافه کردن این خط
        blank=True  # اضافه کردن این خط
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='payments')

    # اطلاعات پرداخت
    amount = models.DecimalField(max_digits=10, decimal_places=0, verbose_name='مبلغ')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    gateway = models.CharField(max_length=20, choices=GATEWAY_CHOICES, default='sandbox')

    # اطلاعات تراکنش
    transaction_id = models.CharField(max_length=100, unique=True, blank=True, null=True)
    reference_id = models.CharField(max_length=100, blank=True, null=True)
    tracking_code = models.CharField(max_length=100, blank=True, null=True)

    # زمان‌ها
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    paid_at = models.DateTimeField(null=True, blank=True)

    # اطلاعات کارت (در واقعیت ذخیره نمی‌شه، فقط برای شبیه‌سازی)
    card_number = models.CharField(max_length=16, blank=True, verbose_name='شماره کارت')
    card_holder = models.CharField(max_length=100, blank=True, verbose_name='صاحب کارت')

    class Meta:
        verbose_name = 'پرداخت'
        verbose_name_plural = 'پرداخت‌ها'
        ordering = ['-created_at']

    def __str__(self):
        if self.order:
            return f"پرداخت {self.order.order_number} - {self.get_status_display()}"
        else:
            return f"پرداخت {self.transaction_id} - {self.get_status_display()}"

    def is_paid(self):
        return self.status == 'completed'

    def can_refund(self):
        return self.status == 'completed' and self.paid_at and (timezone.now() - self.paid_at).days <= 7

    def generate_transaction_id(self, order_number=None):
        """تولید شناسه تراکنش یکتا"""
        import uuid
        import hashlib
        import time

        # اگر order_number داده شده از آن استفاده کن، در غیر این صورت از self.order
        if order_number:
            unique_id = f"{order_number}-{uuid.uuid4()}-{time.time()}"
        elif self.order and self.order.order_number:
            unique_id = f"{self.order.order_number}-{uuid.uuid4()}-{time.time()}"
        else:
            unique_id = f"temp-{uuid.uuid4()}-{time.time()}"

        return hashlib.md5(unique_id.encode()).hexdigest()[:20]

    def save(self, *args, **kwargs):
        """ذخیره payment با تولید خودکار transaction_id"""
        if not self.transaction_id:
            self.transaction_id = self.generate_transaction_id(
                self.order.order_number if self.order else None
            )
        super().save(*args, **kwargs)
class PaymentGateway(models.Model):
    """تنظیمات درگاه‌های پرداخت"""
    name = models.CharField(max_length=100, verbose_name='نام درگاه')
    gateway = models.CharField(max_length=20, choices=Payment.GATEWAY_CHOICES, verbose_name='نوع درگاه')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    merchant_id = models.CharField(max_length=100, blank=True, verbose_name='مرچنت ID')
    api_key = models.CharField(max_length=200, blank=True, verbose_name='API Key')
    sandbox_mode = models.BooleanField(default=True, verbose_name='حالت تستی')

    # تنظیمات خاص هر درگاه
    config = models.JSONField(default=dict, blank=True, verbose_name='تنظیمات')

    class Meta:
        verbose_name = 'درگاه پرداخت'
        verbose_name_plural = 'درگاه‌های پرداخت'

    def __str__(self):
        return self.name


class Refund(models.Model):
    """سیستم عودت وجه"""
    STATUS_CHOICES = [
        ('pending', 'در انتظار'),
        ('completed', 'عودت داده شده'),
        ('rejected', 'رد شده'),
    ]

    payment = models.ForeignKey(Payment, on_delete=models.CASCADE, related_name='refunds')
    amount = models.DecimalField(max_digits=10, decimal_places=0, verbose_name='مبلغ عودت')
    reason = models.TextField(verbose_name='دلیل عودت')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    processed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = 'عودت وجه'
        verbose_name_plural = 'عودت‌های وجه'
        ordering = ['-created_at']

    def __str__(self):
        return f"عودت {self.payment.order.order_number}"