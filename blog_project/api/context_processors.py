from .models import Category

def category_list(request):
    """
    Context processor to make all categories available to every template,
    allowing the top nav-scroller to display dynamic categories globally.
    """
    return {
        'nav_categories': Category.objects.all()
    }
