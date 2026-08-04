# main_app/forms.py
from django import forms
from .models import Recipe, Note, Image, Video, Category


class RecipeForm(forms.ModelForm):
    category = forms.ModelChoiceField(
        queryset=Category.objects.filter(slug__isnull=False, slug__gt=''),
        empty_label="Выберите категорию",
        required=False,              # поставь True, если категория обязательна
        label="Категория рецепта"
    )

    class Meta:
        model = Recipe
        # Добавляем category в список полей
        fields = ['title', 'category']


# Форма для редактирования заметки (Note)
class NoteForm(forms.ModelForm):
    class Meta:
        model = Note
        fields = ['description']


# Форма для редактирования изображения (Image), связанного с заметкой
class ImageForm(forms.ModelForm):
    class Meta:
        model = Image
        fields = ['src']


# Форма для редактирования видео (Video)
class VideoForm(forms.ModelForm):
    class Meta:
        model = Video
        fields = ['format_video', 'video_file', 'preview']

