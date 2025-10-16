from django.db import models
from django.contrib.auth.models import User
from products.models import Product, Category
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone


class Discount(models.Model):
    DoesNotExist = None
    DISCOUNT_TYPES = [
        ('percentage', 'درصدی'),
        ('fixed', 'مبلغ ثابت'),
    ]

    APPLY_TO = [
        ('all', 'همه محصولات'),
        ('category', 'دسته‌بندی خاص'),
        ('product', 'محصول خاص'),
    ]

    STATUS = [
        ('active', 'فعال'),
        ('inactive', 'غیرفعال'),
        ('expired', 'منقضی شده'),
    ]

    # اطلاعات اصلی
    name = models.CharField(max_length=200, verbose_name='نام تخفیف')
    code = models.CharField(max_length=50, unique=True, verbose_name='کد تخفیف')
    description = models.TextField(blank=True, verbose_name='توضیحات')

    # نوع تخفیف
    discount_type = models.CharField(max_length=20, choices=DISCOUNT_TYPES, verbose_name='نوع تخفیف')
    value = models.DecimalField(max_digits=10, decimal_places=0, verbose_name='مقدار تخفیف')
    max_discount_amount = models.DecimalField(
        max_digits=10, decimal_places=0, blank=True, null=True,
        verbose_name='حداکثر مبلغ تخفیف'
    )

    # محدوده اعمال
    apply_to = models.CharField(max_length=20, choices=APPLY_TO, verbose_name='اعمال به')
    categories = models.ManyToManyField(Category, blank=True, verbose_name='دسته‌بندی‌ها')
    products = models.ManyToManyField(Product, blank=True, verbose_name='محصولات')

    # محدودیت‌ها
    min_order_amount = models.DecimalField(
        max_digits=10, decimal_places=0, default=0,
        verbose_name='حداقل مبلغ سفارش'
    )
    max_usage = models.PositiveIntegerField(default=0, verbose_name='حداکثر تعداد استفاده (0=نامحدود)')
    usage_count = models.PositiveIntegerField(default=0, verbose_name='تعداد استفاده شده')

    # کاربران خاص
    users = models.ManyToManyField(User, blank=True, verbose_name='کاربران مجاز')
    is_public = models.BooleanField(default=True, verbose_name='عمومی')

    # زمان‌بندی
    valid_from = models.DateTimeField(verbose_name='اعتبار از تاریخ')
    valid_to = models.DateTimeField(verbose_name='اعتبار تا تاریخ')

    # وضعیت
    status = models.CharField(max_length=20, choices=STATUS, default='active', verbose_name='وضعیت')

    # متا
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'تخفیف'
        verbose_name_plural = 'تخفیف‌ها'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} ({self.code})"

    def is_valid(self):
        """بررسی اعتبار تخفیف"""
        now = timezone.now()
        return (
                self.status == 'active' and
                self.valid_from <= now <= self.valid_to and
                (self.max_usage == 0 or self.usage_count < self.max_usage)
        )

    def can_use(self, user=None, cart_total=0):
        """بررسی امکان استفاده از تخفیف"""
        if not self.is_valid():
            return False, 'تخفیف معتبر نیست'

        if cart_total < self.min_order_amount:
            return False, f'حداقل مبلغ سفارش باید {self.min_order_amount} تومان باشد'

        if not self.is_public and user and not self.users.filter(id=user.id).exists():
            return False, 'شما مجاز به استفاده از این تخفیف نیستید'

        return True, 'معتبر'

    def calculate_discount(self, amount):
        """محاسبه مقدار تخفیف"""
        if self.discount_type == 'percentage':
            discount_amount = (amount * self.value) / 100
            if self.max_discount_amount and discount_amount > self.max_discount_amount:
                return self.max_discount_amount
            return discount_amount
        else:  # fixed
            return min(self.value, amount)

    def apply_to_product(self, product):
        """بررسی اعمال تخفیف روی محصول"""
        if self.apply_to == 'all':
            return True
        elif self.apply_to == 'category':
            return self.categories.filter(id=product.category.id).exists()
        elif self.apply_to == 'product':
            return self.products.filter(id=product.id).exists()
        return False


class CouponUsage(models.Model):
    """ردیابی استفاده از کپن‌ها"""
    discount = models.ForeignKey(Discount, on_delete=models.CASCADE, related_name='usages')
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='کاربر')
    order = models.ForeignKey('orders.Order', on_delete=models.CASCADE, null=True, blank=True)
    used_at = models.DateTimeField(auto_now_add=True)
    discount_amount = models.DecimalField(max_digits=10, decimal_places=0, verbose_name='مبلغ تخفیف')

    class Meta:
        verbose_name = 'استفاده از کپن'
        verbose_name_plural = 'استفاده‌های کپن'
        unique_together = ['discount', 'user', 'order']

    def __str__(self):
        return f"{self.user.username} - {self.discount.code}"


class SpecialOffer(models.Model):
    """پیشنهادهای ویژه"""
    name = models.CharField(max_length=200, verbose_name='نام پیشنهاد')
    products = models.ManyToManyField(Product, verbose_name='محصولات')
    discount_percentage = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(100)],
        verbose_name='درصد تخفیف'
    )
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    valid_from = models.DateTimeField(verbose_name='اعتبار از تاریخ')
    valid_to = models.DateTimeField(verbose_name='اعتبار تا تاریخ')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'پیشنهاد ویژه'
        verbose_name_plural = 'پیشنهادهای ویژه'
        ordering = ['-created_at']

    def __str__(self):
        return self.name

    def is_valid(self):
        now = timezone.now()
        return self.is_active and self.valid_from <= now <= self.valid_to