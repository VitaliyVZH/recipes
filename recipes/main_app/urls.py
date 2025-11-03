
from django.urls import path, include

from .views import RecipesTemplateView, RecipesDetailView

app_name = "main_app"

urlpatterns = [
    path('', RecipesTemplateView.as_view(), name='recipes'),
    path('recipe-detail/<slug:slug>/', RecipesDetailView.as_view(), name='recipe_detail'),
]


