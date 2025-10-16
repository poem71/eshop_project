from django.db.models import Q, Avg
from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView, DetailView
from .models import Product, Category, ContactMessage
from django.contrib import messages
from .forms import ContactForm



def contact_us(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            contact_message = form.save()
            messages.success(
                request,
                f'پیام شما با موفقیت ارسال شد. شماره پیگیری: #{contact_message.id}'
            )
            return redirect('contact_us')
    else:
        form = ContactForm()

    # اطلاعات تماس
    contact_info = {
        'address': 'شیراز ، بلوار رحمت ، خیابان 12 تجلی',
        'phone': '09376407752',
        'mobile': '09178938093',
        'email': '94poem@gmail.com',
        'support_email': '94poem@gmail.com',
        'working_hours': 'شنبه تا پنجشنبه: ۸:۰۰ تا ۲۰:۰۰',
    }

    return render(request, 'contact_us.html', {
        'form': form,
        'contact_info': contact_info
    })


class ProductListView(ListView):
    model = Product
    template_name = 'products/product_list.html'
    context_object_name = 'products'
    paginate_by = 12

    def get_queryset(self):
        queryset = Product.objects.filter(is_active=True)

        # فیلتر بر اساس دسته‌بندی
        category_slug = self.kwargs.get('category_slug')
        if category_slug:
            self.category = get_object_or_404(Category, slug=category_slug)
            queryset = queryset.filter(category=self.category)
        else:
            self.category = None

        # جستجو
        search_query = self.request.GET.get('search')
        if search_query:
            queryset = queryset.filter(
                Q(name__icontains=search_query) |
                Q(description__icontains=search_query) |
                Q(category__name__icontains=search_query)
            )

        # فیلتر قیمت
        min_price = self.request.GET.get('min_price')
        max_price = self.request.GET.get('max_price')
        if min_price:
            queryset = queryset.filter(price__gte=min_price)
        if max_price:
            queryset = queryset.filter(price__lte=max_price)

        # فیلتر محصولات ویژه
        featured = self.request.GET.get('featured')
        if featured:
            queryset = queryset.filter(is_featured=True)

        # مرتب‌سازی
        sort = self.request.GET.get('sort', 'newest')
        if sort == 'price_asc':
            queryset = queryset.order_by('price')
        elif sort == 'price_desc':
            queryset = queryset.order_by('-price')
        elif sort == 'name':
            queryset = queryset.order_by('name')
        else:  # newest
            queryset = queryset.order_by('-created_at')

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()
        context['current_category'] = self.category

        # پارامترهای جستجو برای نمایش در تمپلیت
        context['search_query'] = self.request.GET.get('search', '')
        context['min_price'] = self.request.GET.get('min_price', '')
        context['max_price'] = self.request.GET.get('max_price', '')
        context['featured_filter'] = self.request.GET.get('featured', '')
        context['sort_by'] = self.request.GET.get('sort', 'newest')

        return context


def product_search(request):
    query = request.GET.get('q', '')
    category_slug = request.GET.get('category', '')
    min_price = request.GET.get('min_price', '')
    max_price = request.GET.get('max_price', '')
    sort_by = request.GET.get('sort', 'newest')

    products = Product.objects.filter(is_active=True)

    # جستجو در نام و توضیحات
    if query:
        products = products.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query) |
            Q(category__name__icontains=query)
        )

    # فیلتر دسته‌بندی
    if category_slug:
        products = products.filter(category__slug=category_slug)

    # فیلتر قیمت
    if min_price:
        products = products.filter(price__gte=min_price)
    if max_price:
        products = products.filter(price__lte=max_price)

    # مرتب‌سازی
    if sort_by == 'price_asc':
        products = products.order_by('price')
    elif sort_by == 'price_desc':
        products = products.order_by('-price')
    elif sort_by == 'name':
        products = products.order_by('name')
    else:  # newest
        products = products.order_by('-created_at')

    categories = Category.objects.all()

    return render(request, 'products/product_search.html', {
        'products': products,
        'categories': categories,
        'search_query': query,
        'selected_category': category_slug,
        'min_price': min_price,
        'max_price': max_price,
        'sort_by': sort_by,
        'results_count': products.count()
    })


class ProductDetailView(DetailView):
    model = Product
    template_name = 'products/product_detail.html'
    context_object_name = 'product'

    def get_object(self):
        return get_object_or_404(Product, slug=self.kwargs['slug'], is_active=True)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        product = self.object

        # محاسبه آمار نظرات
        reviews = product.reviews.all()
        context['total_reviews'] = reviews.count()

        if reviews:
            context['average_rating'] = reviews.aggregate(Avg('rating'))['rating__avg']
            context['latest_reviews'] = reviews.order_by('-created_at')[:3]
        else:
            context['average_rating'] = 0
            context['latest_reviews'] = []

        return context







def category_list(request):
    categories = Category.objects.all()
    return render(request, 'products/category_list.html', {'categories': categories})


# ویوی جدید برای نمایش محصولات یک دسته‌بندی خاص
def category_detail(request, slug):
    category = get_object_or_404(Category, slug=slug)
    products = Product.objects.filter(category=category, is_active=True)

    return render(request, 'products/category_detail.html', {
        'category': category,
        'products': products
    })


