from django import forms
from .models import Payment, Refund


class PaymentForm(forms.ModelForm):
    """فرم پرداخت (شبیه‌سازی شده)"""
    card_number = forms.CharField(
        max_length=16,
        min_length=16,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '6037 9911 1234 5678',
            'dir': 'ltr'
        }),
        label='شماره کارت'
    )

    card_holder = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'نام صاحب کارت'
        }),
        label='صاحب کارت'
    )

    # فیلدهای شبیه‌سازی شده برای پرداخت تستی
    simulate_success = forms.BooleanField(
        required=False,
        initial=True,
        widget=forms.HiddenInput()
    )

    class Meta:
        model = Payment
        fields = ['card_number', 'card_holder', 'gateway']
        widgets = {
            'gateway': forms.RadioSelect(attrs={'class': 'form-check-input'})
        }

    def clean_card_number(self):
        card_number = self.cleaned_data['card_number'].replace(' ', '')
        if not card_number.isdigit() or len(card_number) != 16:
            raise forms.ValidationError('شماره کارت باید ۱۶ رقمی باشد.')
        return card_number


class RefundForm(forms.ModelForm):
    class Meta:
        model = Refund
        fields = ['reason']
        widgets = {
            'reason': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'دلیل درخواست عودت وجه را شرح دهید...',
                'rows': 4
            })
        }
        labels = {
            'reason': 'دلیل عودت'
        }


class GatewaySelectionForm(forms.Form):
    """فرم انتخاب درگاه پرداخت"""
    gateway = forms.ChoiceField(
        choices=Payment.GATEWAY_CHOICES,
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'}),
        label='درگاه پرداخت',
        initial='sandbox'
    )