
from django.urls import path, include

from .views import RecipesTemplateView

app_name = "main_app"

urlpatterns = [
    path('', RecipesTemplateView.as_view(), name='recipes'),
]


