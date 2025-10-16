from django.contrib import admin
from .models import Discount, CouponUsage, SpecialOffer


class CouponUsageInline(admin.TabularInline):
    model = CouponUsage
    extra = 0
    readonly_fields = ['used_at', 'discount_amount']


@admin.register(Discount)
class DiscountAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'discount_type', 'value', 'status', 'valid_from', 'valid_to', 'usage_count']
    list_filter = ['discount_type', 'status', 'apply_to', 'valid_from', 'valid_to']
    list_editable = ['status']
    search_fields = ['name', 'code', 'description']
    filter_horizontal = ['categories', 'products', 'users']
    readonly_fields = ['usage_count', 'created_at', 'updated_at']
    inlines = [CouponUsageInline]

    fieldsets = (
        ('اطلاعات اصلی', {
            'fields': ('name', 'code', 'description', 'status')
        }),
        ('تنظیمات تخفیف', {
            'fields': ('discount_type', 'value', 'max_discount_amount')
        }),
        ('محدوده اعمال', {
            'fields': ('apply_to', 'categories', 'products')
        }),
        ('محدودیت‌ها', {
            'fields': ('min_order_amount', 'max_usage', 'usage_count')
        }),
        ('کاربران', {
            'fields': ('is_public', 'users')
        }),
        ('زمان‌بندی', {
            'fields': ('valid_from', 'valid_to')
        }),
        ('متا', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )

    def mark_active(self, request, queryset):
        queryset.update(status='active')

    mark_active.short_description = 'فعال کردن تخفیف‌های انتخاب شده'

    def mark_inactive(self, request, queryset):
        queryset.update(status='inactive')

    mark_inactive.short_description = 'غیرفعال کردن تخفیف‌های انتخاب شده'

    actions = [mark_active, mark_inactive]


@admin.register(CouponUsage)
class CouponUsageAdmin(admin.ModelAdmin):
    list_display = ['discount', 'user', 'discount_amount', 'used_at']
    list_filter = ['used_at', 'discount']
    search_fields = ['discount__name', 'discount__code', 'user__username']
    readonly_fields = ['used_at']


@admin.register(SpecialOffer)
class SpecialOfferAdmin(admin.ModelAdmin):
    list_display = ['name', 'discount_percentage', 'is_active', 'valid_from', 'valid_to']
    list_filter = ['is_active', 'valid_from', 'valid_to']
    list_editable = ['is_active']
    search_fields = ['name']
    filter_horizontal = ['products']

    def mark_active(self, request, queryset):
        queryset.update(is_active=True)

    mark_active.short_description = 'فعال کردن پیشنهادهای انتخاب شده'

    def mark_inactive(self, request, queryset):
        queryset.update(is_active=False)

    mark_inactive.short_description = 'غیرفعال کردن پیشنهادهای انتخاب شده'

    actions = [mark_active, mark_inactive]