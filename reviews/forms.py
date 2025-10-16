from django import forms
from .models import Review, ReviewImage
from django.core.validators import MinValueValidator, MaxValueValidator


class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class MultipleFileField(forms.FileField):
    def __init__(self, *args, **kwargs):
        kwargs.setdefault("widget", MultipleFileInput())
        super().__init__(*args, **kwargs)

    def clean(self, data, initial=None):
        single_file_clean = super().clean
        if isinstance(data, (list, tuple)):
            result = [single_file_clean(d, initial) for d in data]
        else:
            result = single_file_clean(data, initial)
        return result


class ReviewForm(forms.ModelForm):
    rating = forms.IntegerField(
        widget=forms.HiddenInput(),
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )

    class Meta:
        model = Review
        fields = ['rating', 'title', 'comment']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'عنوان نظر خود را وارد کنید...'
            }),
            'comment': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'تجربه خود از استفاده این محصول را بنویسید...',
                'rows': 4
            }),
        }
        labels = {
            'title': 'عنوان نظر',
            'comment': 'متن نظر',
        }


class ReviewImageForm(forms.ModelForm):
    image = MultipleFileField(required=False)

    class Meta:
        model = ReviewImage
        fields = ['image']