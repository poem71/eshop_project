from django import forms
from .models import ContactMessage


class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ['name', 'email', 'phone', 'subject', 'message']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'نام و نام خانوادگی خود را وارد کنید'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'example@email.com'
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '۰۹۱۲۳۴۵۶۷۸۹'
            }),
            'subject': forms.Select(attrs={
                'class': 'form-select'
            }),
            'message': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'پیام خود را با جزئیات کامل بنویسید...',
                'rows': 5
            }),
        }
        labels = {
            'name': 'نام کامل',
            'email': 'آدرس ایمیل',
            'phone': 'شماره تلفن',
            'subject': 'موضوع',
            'message': 'پیام شما',
        }

    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        if phone and not phone.startswith('۰۹') and not phone.startswith('09'):
            raise forms.ValidationError('شماره تلفن باید با ۰۹ شروع شود')
        return phone