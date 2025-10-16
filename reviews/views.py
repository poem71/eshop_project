from django.db import models
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import Review, ReviewImage
from .forms import ReviewForm, ReviewImageForm
from products.models import Product
from django.db.models import Avg, Count
from django.core.paginator import Paginator



@login_required
def add_review(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_active=True)

    # بررسی آیا کاربر قبلاً برای این محصول نظر داده
    existing_review = Review.objects.filter(product=product, user=request.user).first()

    if request.method == 'POST':
        form = ReviewForm(request.POST)

        if form.is_valid():
            # اگر نظر قبلی وجود دارد، آپدیت کن
            if existing_review:
                review = existing_review
                review.rating = form.cleaned_data['rating']
                review.title = form.cleaned_data['title']
                review.comment = form.cleaned_data['comment']
                review.is_approved = False  # نیاز به تأیید مجدد
                messages.info(request, 'نظر شما به‌روزرسانی شد و در انتظار تأیید است.')
            else:
                review = form.save(commit=False)
                review.product = product
                review.user = request.user
                messages.success(request, 'نظر شما با موفقیت ثبت شد و در انتظار تأیید است.')

            review.save()

            # مدیریت آپلود تصاویر
            images = request.FILES.getlist('images')
            for image in images[:5]:  # حداکثر ۵ تصویر
                if image.size <= 5 * 1024 * 1024:  # بررسی حجم فایل
                    ReviewImage.objects.create(review=review, image=image)
                else:
                    messages.warning(request, f'تصویر {image.name} به دلیل حجم زیاد آپلود نشد.')

            return redirect('products:product_detail', slug=product.slug)
        else:
            messages.error(request, 'لطفاً خطاهای فرم را برطرف کنید.')
    else:
        if existing_review:
            form = ReviewForm(instance=existing_review)
        else:
            form = ReviewForm()

    return render(request, 'reviews/add_review.html', {
        'form': form,
        'product': product,
        'existing_review': existing_review
    })


def product_reviews(request, product_slug):
    product = get_object_or_404(Product, slug=product_slug, is_active=True)

    # دریافت همه نظرات تأیید شده
    all_reviews = Review.objects.filter(product=product, is_approved=True).select_related('user').prefetch_related(
        'images')

    # صفحه‌بندی
    page_number = request.GET.get('page', 1)
    paginator = Paginator(all_reviews, 10)  # 10 نظر در هر صفحه
    reviews = paginator.get_page(page_number)

    # آمار نظرات
    review_stats = {
        'total': all_reviews.count(),
        'average': all_reviews.aggregate(Avg('rating'))['rating__avg'] or 0
    }

    # توزیع امتیازها
    distribution = {
        5: all_reviews.filter(rating=5).count(),
        4: all_reviews.filter(rating=4).count(),
        3: all_reviews.filter(rating=3).count(),
        2: all_reviews.filter(rating=2).count(),
        1: all_reviews.filter(rating=1).count(),
    }

    return render(request, 'reviews/product_reviews.html', {
        'product': product,
        'reviews': reviews,
        'review_stats': review_stats,
        'distribution': distribution
    })
@login_required
@require_POST
def delete_review(request, review_id):
    review = get_object_or_404(Review, id=review_id, user=request.user)
    product_slug = review.product.slug
    review.delete()
    messages.success(request, 'نظر شما حذف شد.')
    return redirect('products:product_detail', slug=product_slug)


def review_stats_api(request, product_slug):
    """API برای دریافت آمار نظرات محصول"""
    product = get_object_or_404(Product, slug=product_slug)
    reviews = Review.objects.filter(product=product, is_approved=True)

    stats = {
        'average_rating': reviews.aggregate(models.Avg('rating'))['rating__avg'] or 0,
        'total_reviews': reviews.count(),
        'rating_distribution': {
            '5_star': reviews.filter(rating=5).count(),
            '4_star': reviews.filter(rating=4).count(),
            '3_star': reviews.filter(rating=3).count(),
            '2_star': reviews.filter(rating=2).count(),
            '1_star': reviews.filter(rating=1).count(),
        }
    }

    return JsonResponse(stats)