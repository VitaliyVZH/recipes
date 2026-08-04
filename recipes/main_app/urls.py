
from django.urls import path, include

from .views import RecipesTemplateView, RecipesDetailView, RecipeUpdateView, RecipeDeleteView, RecipeCreateView, \
    CategoryListView, CategoryCreateView, CategoryDetailView, CategoryDeleteView, CategoryUpdateView, \
    CategoryRecipesView

app_name = "main_app"

urlpatterns = [
    path('', RecipesTemplateView.as_view(), name='recipes'),
    path('recipe-create/', RecipeCreateView.as_view(), name='recipe_create'),
    path('recipe-detail/<slug:slug>/', RecipesDetailView.as_view(), name='recipe_detail'),
    path('recipe-update/<slug:slug>/', RecipeUpdateView.as_view(), name='recipe_update'),
    path('recipe-delete/<slug:slug>/', RecipeDeleteView.as_view(), name='recipe_delete'),
    path('category/', CategoryListView.as_view(), name='category_list'),
    path('category-create/', CategoryCreateView.as_view(), name='category_create'),
    path('category-detail/<slug:slug>/', CategoryDetailView.as_view(), name='category_detail'),
    path('category-delete/<slug:slug>/', CategoryDeleteView.as_view(), name='category_delete'),
    path('category-update/<slug:slug>/', CategoryUpdateView.as_view(), name='category_update'),
    path('category/<slug:slug>/', CategoryRecipesView.as_view(), name='category_recipes')
]


