from django import forms
from .models import Wishlist, WishlistItem

class WishlistItemForm(forms.ModelForm):
    class Meta:
        model = WishlistItem
        fields = []  # هیچ فیلدی نیاز نیست، فقط product از URL گرفته می‌شود