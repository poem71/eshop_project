def wishlist_processor(request):
    if request.user.is_authenticated:
        try:
            wishlist = request.user.wishlist
            wishlist_count = wishlist.items_count
        except:
            from .models import Wishlist
            wishlist, created = Wishlist.objects.get_or_create(user=request.user)
            wishlist_count = wishlist.items_count
    else:
        wishlist_count = 0

    return {
        'wishlist_count': wishlist_count
    }