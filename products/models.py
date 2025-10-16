from django.db import models
from django.urls import reverse


class Category(models.Model):
    name = models.CharField(max_length=100, verbose_name='نام دسته‌بندی')
    slug = models.SlugField(unique=True, verbose_name='اسلاگ')
    description = models.TextField(blank=True, verbose_name='توضیحات')
    image = models.ImageField(upload_to='categories/', blank=True, null=True)

    class Meta:
        verbose_name = 'دسته‌بندی'
        verbose_name_plural = 'دسته‌بندی‌ها'

    def __str__(self):
        return self.name


class Product(models.Model):
    name = models.CharField(max_length=200, verbose_name='نام محصول')
    slug = models.SlugField(unique=True, verbose_name='اسلاگ')
    description = models.TextField(verbose_name='توضیحات')
    category = models.ForeignKey(Category, on_delete=models.CASCADE, verbose_name='دسته‌بندی')
    price = models.DecimalField(max_digits=10, decimal_places=0, verbose_name='قیمت')
    compare_price = models.DecimalField(max_digits=10, decimal_places=0, blank=True, null=True,
                                        verbose_name='قیمت مقایسه‌ای')
    stock = models.PositiveIntegerField(default=0, verbose_name='موجودی')
    main_image = models.ImageField(upload_to='products/', verbose_name='تصویر اصلی')
    image_2 = models.ImageField(upload_to='products/', blank=True, null=True)
    image_3 = models.ImageField(upload_to='products/', blank=True, null=True)
    image_4 = models.ImageField(upload_to='products/', blank=True, null=True)
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    is_featured = models.BooleanField(default=False, verbose_name='محصول ویژه')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'محصول'
        verbose_name_plural = 'محصولات'
        ordering = ['-created_at']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('product_detail', args=[self.slug])

    def is_in_stock(self):
        return self.stock > 0

    def get_discount_percent(self):
        if self.compare_price and self.compare_price > self.price:
            discount = ((self.compare_price - self.price) / self.compare_price) * 100
            return round(discount)
        return 0


class ContactMessage(models.Model):
    SUBJECT_CHOICES = [
        ('general', 'سوال عمومی'),
        ('product', 'سوال درباره محصول'),
        ('order', 'پیگیری سفارش'),
        ('complaint', 'اعتراض'),
        ('suggestion', 'پیشنهاد'),
        ('other', 'سایر'),
    ]

    name = models.CharField(max_length=100, verbose_name='نام کامل')
    email = models.EmailField(verbose_name='ایمیل')
    phone = models.CharField(max_length=15, blank=True, verbose_name='تلفن')
    subject = models.CharField(max_length=20, choices=SUBJECT_CHOICES, verbose_name='موضوع')
    message = models.TextField(verbose_name='پیام')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ارسال')
    is_read = models.BooleanField(default=False, verbose_name='خوانده شده')

    class Meta:
        verbose_name = 'پیام تماس'
        verbose_name_plural = 'پیام‌های تماس'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} - {self.get_subject_display()}"