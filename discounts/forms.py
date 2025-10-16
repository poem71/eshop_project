from django import forms
from django.utils import timezone
from .models import Discount, SpecialOffer


class DiscountForm(forms.ModelForm):
    class Meta:
        model = Discount
        fields = [
            'name', 'code', 'description', 'discount_type', 'value',
            'max_discount_amount', 'apply_to', 'categories', 'products',
            'min_order_amount', 'max_usage', 'users', 'is_public',
            'valid_from', 'valid_to', 'status'
        ]
        widgets = {
            'valid_from': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'valid_to': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'description': forms.Textarea(attrs={'rows': 3}),
        }

    def clean(self):
        cleaned_data = super().clean()
        valid_from = cleaned_data.get('valid_from')
        valid_to = cleaned_data.get('valid_to')

        if valid_from and valid_to and valid_from >= valid_to:
            raise forms.ValidationError('تاریخ پایان باید بعد از تاریخ شروع باشد.')

        return cleaned_data


class SpecialOfferForm(forms.ModelForm):
    class Meta:
        model = SpecialOffer
        fields = ['name', 'products', 'discount_percentage', 'is_active', 'valid_from', 'valid_to']
        widgets = {
            'valid_from': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'valid_to': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        }


class CouponApplyForm(forms.Form):
    code = forms.CharField(
        max_length=50,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'کد تخفیف خود را وارد کنید...',
            'dir': 'ltr'
        }),
        label='کد تخفیف'
    )

    def clean_code(self):
        code = self.cleaned_data['code'].strip().upper()
        if not code:
            raise forms.ValidationError('لطفاً کد تخفیف را وارد کنید.')
        return code