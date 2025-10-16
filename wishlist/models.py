from django.db import models
from django.contrib.auth.models import User
from products.models import Product


class Wishlist(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='wishlist',
        verbose_name='کاربر'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'لیست علاقه‌مندی'
        verbose_name_plural = 'لیست‌های علاقه‌مندی'

    def __str__(self):
        return f"لیست علاقه‌مندی {self.user.username}"

    @property
    def items_count(self):
        return self.items.count()

    @property
    def total_value(self):
        return sum(item.product.price for item in self.items.all() if item.product.price)


class WishlistItem(models.Model):
    wishlist = models.ForeignKey(
        Wishlist,
        on_delete=models.CASCADE,
        related_name='items'
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        verbose_name='محصول'
    )
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'آیتم علاقه‌مندی'
        verbose_name_plural = 'آیتم‌های علاقه‌مندی'
        unique_together = ['wishlist', 'product']  # جلوگیری از duplicate
        ordering = ['-added_at']

    def __str__(self):
        return f"{self.product.name} در لیست {self.wishlist.user.username}"