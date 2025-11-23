# main_app/forms.py
from django import forms
from django.forms import inlineformset_factory
from .models import Recipe, Note, Image, Video

class RecipeForm(forms.ModelForm):
    class Meta:
        model = Recipe
        # Указываем поля, которые будем редактировать.
        # Slug генерируется автоматически, его в форму не включаем.
        fields = ['title']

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


# Inline formset factory для создания/обновления заметки через рецепт
# NoteFormset = inlineformset_factory(
#     Recipe,
#     Note,
#     form=NoteForm,
#     extra=0, # Не добавлять пустые формы по умолчанию
#     can_delete=False,
#     fields=['description']
# )

# Если вы хотите управлять всеми связанными объектами на одной странице,
# логика во view будет сложнее, но формы выглядят так.
# Для простоты сосредоточимся на Recipe, Note и Video.
