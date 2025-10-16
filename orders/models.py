from django.db import models
from django.contrib.auth.models import User
from products.models import Product


class Order(models.Model):
    ORDER_STATUS = (
        ('pending', 'در انتظار پرداخت'),
        ('paid', 'پرداخت شده'),
        ('processing', 'در حال پردازش'),
        ('shipped', 'ارسال شده'),
        ('delivered', 'تحویل داده شده'),
        ('cancelled', 'لغو شده'),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='کاربر', related_name='orders')

    # اطلاعات سفارش
    order_number = models.CharField(max_length=20, unique=True, verbose_name='شماره سفارش')
    status = models.CharField(max_length=20, choices=ORDER_STATUS, default='pending', verbose_name='وضعیت')

    # اطلاعات مالی
    total_price = models.DecimalField(max_digits=10, decimal_places=0, verbose_name='مبلغ کل')

    # اطلاعات ارسال
    shipping_address = models.TextField(verbose_name='آدرس ارسال')
    shipping_city = models.CharField(max_length=100, verbose_name='شهر')
    shipping_postal_code = models.CharField(max_length=10, verbose_name='کد پستی')

    # زمان‌ها
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    paid_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = 'سفارش'
        verbose_name_plural = 'سفارش‌ها'
        ordering = ['-created_at']

    def __str__(self):
        return f"سفارش {self.order_number}"

    def save(self, *args, **kwargs):
        if not self.order_number:
            # تولید شماره سفارش
            import random
            import string
            self.order_number = ''.join(random.choices(string.digits, k=10))
        super().save(*args, **kwargs)


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(verbose_name='تعداد')
    price = models.DecimalField(max_digits=10, decimal_places=0, verbose_name='قیمت واحد')

    class Meta:
        verbose_name = 'آیتم سفارش'
        verbose_name_plural = 'آیتم‌های سفارش'

    def __str__(self):
        return f"{self.quantity} x {self.product.name}"

    @property
    def total_price(self):
        return self.price * self.quantity