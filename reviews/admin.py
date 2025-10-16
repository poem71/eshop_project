from django.contrib import admin
from .models import Review, ReviewImage


class ReviewImageInline(admin.TabularInline):
    model = ReviewImage
    extra = 0


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['product', 'user', 'rating', 'title', 'is_approved', 'created_at']
    list_filter = ['rating', 'is_approved', 'created_at']
    list_editable = ['is_approved']
    search_fields = ['product__name', 'user__username', 'title', 'comment']
    inlines = [ReviewImageInline]
    readonly_fields = ['created_at', 'updated_at']

    def approve_reviews(self, request, queryset):
        queryset.update(is_approved=True)

    approve_reviews.short_description = 'تأیید نظرات انتخاب شده'

    def unapprove_reviews(self, request, queryset):
        queryset.update(is_approved=False)

    unapprove_reviews.short_description = 'لغو تأیید نظرات انتخاب شده'

    actions = [approve_reviews, unapprove_reviews]


@admin.register(ReviewImage)
class ReviewImageAdmin(admin.ModelAdmin):
    list_display = ['review', 'image', 'uploaded_at']
    list_filter = ['uploaded_at']
    search_fields = ['review__product__name', 'review__user__username']