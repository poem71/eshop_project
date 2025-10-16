from django.db import models
from django.contrib.auth.models import User
from products.models import Product
from django.core.validators import MinValueValidator, MaxValueValidator


class Review(models.Model):
    RATING_CHOICES = [
        (1, '۱ ستاره - بسیار ضعیف'),
        (2, '۲ ستاره - ضعیف'),
        (3, '۳ ستاره - متوسط'),
        (4, '۴ ستاره - خوب'),
        (5, '۵ ستاره - عالی'),
    ]

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews')
    rating = models.PositiveSmallIntegerField(
        choices=RATING_CHOICES,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        verbose_name='امتیاز'
    )
    title = models.CharField(max_length=200, verbose_name='عنوان نظر')
    comment = models.TextField(verbose_name='متن نظر')
    is_approved = models.BooleanField(default=False, verbose_name='تأیید شده')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'نظر و امتیاز'
        verbose_name_plural = 'نظرات و امتیازها'
        ordering = ['-created_at']
        unique_together = ['product', 'user']  # هر کاربر فقط یک نظر برای هر محصول

    def __str__(self):
        return f"{self.user.username} - {self.product.name} - {self.rating} ستاره"

    def get_rating_stars(self):
        """بازگرداندن ستاره‌های امتیاز برای نمایش در تمپلیت"""
        return range(self.rating)

    def get_empty_stars(self):
        """بازگرداندن ستاره‌های خالی برای نمایش در تمپلیت"""
        return range(5 - self.rating)


class ReviewImage(models.Model):
    review = models.ForeignKey(Review, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='review_images/', verbose_name='تصویر')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'تصویر نظر'
        verbose_name_plural = 'تصاویر نظرات'

    def __str__(self):
        return f"تصویر برای {self.review}"
