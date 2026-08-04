from django.core.cache import cache
from .models import Category


def categories(request):
    # Пытаемся взять из кэша
    cats = cache.get('all_categories_with_slug')

    if not cats:
        # Фильтруем: slug не NULL И slug не пустая строка
        cats = list(
            Category.objects.filter(slug__isnull=False, slug__gt='').order_by('name')
        )
        # Кэшируем на 5 минут (300 секунд)
        cache.set('all_categories_with_slug', cats, 300)

    return {'categories': cats}
