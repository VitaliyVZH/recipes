
from django.urls import path, include

from .views import RecipesTemplateView, RecipesDetailView, RecipeUpdateView, RecipeDeleteView

app_name = "main_app"

urlpatterns = [
    path('', RecipesTemplateView.as_view(), name='recipes'),
    path('recipe-detail/<slug:slug>/', RecipesDetailView.as_view(), name='recipe_detail'),
    path('recipe-update/<slug:slug>/', RecipeUpdateView.as_view(), name='recipe_update'),
    path('recipe-delete/<slug:slug>/', RecipeDeleteView.as_view(), name='recipe_delete'),
]


