from django.contrib import admin
from .models import Payment, PaymentGateway, Refund


class RefundInline(admin.TabularInline):
    model = Refund
    extra = 0
    readonly_fields = ['created_at', 'processed_at']
    can_delete = False


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['order', 'user', 'amount', 'gateway', 'status', 'created_at', 'paid_at']
    list_filter = ['status', 'gateway', 'created_at', 'paid_at']
    list_editable = ['status']
    search_fields = ['order__order_number', 'user__username', 'transaction_id', 'tracking_code']
    readonly_fields = ['created_at', 'updated_at', 'transaction_id']
    inlines = [RefundInline]

    fieldsets = (
        ('اطلاعات اصلی', {
            'fields': ('order', 'user', 'amount', 'status')
        }),
        ('اطلاعات درگاه', {
            'fields': ('gateway', 'transaction_id', 'reference_id', 'tracking_code')
        }),
        ('اطلاعات کارت (تستی)', {
            'fields': ('card_number', 'card_holder'),
            'classes': ('collapse',)
        }),
        ('زمان‌ها', {
            'fields': ('created_at', 'updated_at', 'paid_at'),
            'classes': ('collapse',)
        })
    )

    def mark_completed(self, request, queryset):
        from django.utils import timezone
        queryset.update(status='completed', paid_at=timezone.now())

    mark_completed.short_description = 'علامت‌گذاری به عنوان پرداخت شده'

    def mark_failed(self, request, queryset):
        queryset.update(status='failed')

    mark_failed.short_description = 'علامت‌گذاری به عنوان پرداخت ناموفق'

    actions = [mark_completed, mark_failed]


@admin.register(PaymentGateway)
class PaymentGatewayAdmin(admin.ModelAdmin):
    list_display = ['name', 'gateway', 'is_active', 'sandbox_mode']
    list_filter = ['gateway', 'is_active', 'sandbox_mode']
    list_editable = ['is_active']
    search_fields = ['name', 'merchant_id']

    fieldsets = (
        ('اطلاعات اصلی', {
            'fields': ('name', 'gateway', 'is_active')
        }),
        ('تنظیمات اتصال', {
            'fields': ('merchant_id', 'api_key', 'sandbox_mode')
        }),
        ('تنظیمات پیشرفته', {
            'fields': ('config',),
            'classes': ('collapse',)
        })
    )


@admin.register(Refund)
class RefundAdmin(admin.ModelAdmin):
    list_display = ['payment', 'amount', 'status', 'created_at', 'processed_at']
    list_filter = ['status', 'created_at']
    list_editable = ['status']
    search_fields = ['payment__order__order_number', 'payment__transaction_id']
    readonly_fields = ['created_at']

    def process_refund(self, request, queryset):
        from django.utils import timezone
        queryset.update(status='completed', processed_at=timezone.now())

    process_refund.short_description = 'پردازش عودت‌های انتخاب شده'

    def reject_refund(self, request, queryset):
        queryset.update(status='rejected')

    reject_refund.short_description = 'رد عودت‌های انتخاب شده'

    actions = [process_refund, reject_refund]