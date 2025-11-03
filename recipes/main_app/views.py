from django.views.generic import TemplateView

from .models import Recipe


class RecipesTemplateView(TemplateView):
    template_name = 'main_app/base.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['recipes'] = Recipe.objects.all()
        return context
