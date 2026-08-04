from django.contrib import messages
from django.db import transaction
from django.http import HttpResponseRedirect
from django.urls import reverse_lazy, reverse
from django.utils.text import slugify
from django.views.generic import TemplateView, DetailView, UpdateView, DeleteView, CreateView, ListView
from django.http import HttpResponseRedirect
from django.views.generic.edit import UpdateView

from .forms import NoteForm, ImageForm, VideoForm, RecipeForm
from .models import Recipe, Category
import re


class RecipesTemplateView(TemplateView):
    template_name = 'main_app/main.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['recipes'] = Recipe.objects.all()
        return context


class RecipesDetailView(DetailView):
    model = Recipe
    template_name = 'main_app/recipe-details.html'
    context_object_name = 'recipe'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Детали рецепта'
        return context

class RecipeUpdateView(UpdateView):
    model = Recipe
    form_class = RecipeForm
    template_name = 'main_app/recipe-update.html'
    slug_url_kwarg = 'slug'
    context_object_name = 'recipe'

    def get_success_url(self):
        return reverse_lazy('main_app:recipe_detail', kwargs={'slug': self.object.slug})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        recipe = self.object

        # Формы: передаём instance, но для отсутствующих объектов — None
        note_instance = recipe.note if recipe.note else None
        image_instance = note_instance.image if note_instance and note_instance.image else None
        video_instance = recipe.video if recipe.video else None

        context['note_form'] = NoteForm(instance=note_instance)
        context['image_form'] = ImageForm(instance=image_instance)
        context['video_form'] = VideoForm(instance=video_instance)

        context['title'] = 'Редактирование рецепта'
        return context

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        form = self.get_form()

        # 1. Сначала валидируем основную форму рецепта
        if not form.is_valid():
            return self.form_invalid(form, None, None, None)

        # 2. Готовим данные для связанных форм только при необходимости
        note_form = None
        image_form = None
        video_form = None

        # Заметка: валидируем всегда, даже если только описание
        note_instance = self.object.note
        note_form = NoteForm(request.POST, instance=note_instance)

        # Изображение: валидируем только если есть файл или если хотим менять существующее
        image_instance = None
        if self.object.note:
            image_instance = self.object.note.image

        if request.FILES.get('src') or image_instance:
            image_form = ImageForm(request.POST, request.FILES, instance=image_instance)
        else:
            # Если файла нет и картинки не было — можно вообще не создавать форму
            image_form = ImageForm()

        # Видео: валидируем ТОЛЬКО если пользователь загрузил файл
        video_instance = self.object.video
        if request.FILES.get('video_file'):
            video_form = VideoForm(request.POST, request.FILES, instance=video_instance)
        elif video_instance:
            # Если файл не загружали, но видео уже есть — не надо его пересобирать формой.
            # Просто оставляем как есть.
            video_form = None  # не валидируем
        else:
            # Видео не было и не загружают — тоже не валидируем
            video_form = None

        # 3. Валидируем формы
        forms_valid = form.is_valid() and note_form.is_valid()

        if image_form:
            forms_valid = forms_valid and image_form.is_valid()
        if video_form:
            forms_valid = forms_valid and video_form.is_valid()

        if not forms_valid:
            # Передаём обратно те формы, которые реально создали
            return self.form_invalid(form, note_form, video_form, image_form)

        # 4. Сохраняем
        recipe = form.save()

        # Сохраняем заметку
        saved_note = note_form.save()
        if not recipe.note:
            recipe.note = saved_note
            recipe.save()

        # Сохраняем изображение (если была форма и есть файл)
        if image_form and image_form.has_changed():
            saved_image = image_form.save()
            if not saved_note.image:
                saved_note.image = saved_image
                saved_note.save()

        # Сохраняем видео ТОЛЬКО если была форма (т.е. пользователь загрузил новый файл)
        if video_form and video_form.has_changed():
            saved_video = video_form.save()
            if not recipe.video:
                recipe.video = saved_video
                recipe.save()

        return HttpResponseRedirect(self.get_success_url())

    def form_invalid(self, form, note_form=None, video_form=None, image_form=None):
        context = self.get_context_data(form=form)
        if note_form is not None:
            context['note_form'] = note_form
        if image_form is not None:
            context['image_form'] = image_form
        if video_form is not None:
            context['video_form'] = video_form
        return self.render_to_response(context)



class RecipeDeleteView(DeleteView):
    model = Recipe
    template_name = 'main_app/recipe-delete.html'
    slug_url_kwarg = 'slug'
    success_url = reverse_lazy('main_app:recipes')  # URL для перенаправления после удаления

    def delete(self, request, *args, **kwargs):
        messages.success(request, f'Рецепт "{self.get_object().title}" был успешно удален.')
        return super().delete(request, *args, **kwargs)


class RecipeCreateView(CreateView):
    """Создание нового рецепта"""
    model = Recipe
    form_class = RecipeForm
    template_name = 'main_app/recipe-create.html'

    def get_success_url(self):
        return reverse_lazy('main_app:recipe_detail', kwargs={'slug': self.object.slug})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        if self.request.method == 'POST':
            context['note_form'] = NoteForm(self.request.POST, self.request.FILES)
            context['image_form'] = ImageForm(self.request.POST, self.request.FILES)
            context['video_form'] = VideoForm(self.request.POST, self.request.FILES)
        else:
            context['note_form'] = NoteForm()
            context['image_form'] = ImageForm()
            context['video_form'] = VideoForm()

        context['title'] = 'Создание нового рецепта'
        return context

    def post(self, request, *args, **kwargs):
        self.object = None
        form = self.get_form()

        # Получаем формы
        note_form = NoteForm(request.POST, request.FILES)
        image_form = ImageForm(request.POST, request.FILES)
        video_form = VideoForm(request.POST, request.FILES)

        # Проверяем валидность
        is_valid = form.is_valid()

        # Проверяем видео только если файл загружен
        if request.FILES.get('video_file'):
            is_valid = is_valid and video_form.is_valid()

        # Проверяем изображение только если файл загружен
        if request.FILES.get('src'):
            is_valid = is_valid and image_form.is_valid()

        # Проверяем заметку только если есть описание
        if request.POST.get('description'):
            is_valid = is_valid and note_form.is_valid()

        if is_valid:
            return self.form_valid(form, note_form, image_form, video_form)
        else:
            return self.form_invalid(form, note_form, image_form, video_form)

    def form_valid(self, form, note_form, image_form, video_form):
        with transaction.atomic():
            # Создаем рецепт
            recipe = form.save(commit=False)

            # ПРОВЕРКА: Если title пустой
            if not recipe.title or recipe.title.strip() == '':
                messages.error(self.request, 'Название рецепта не может быть пустым.')
                return self.form_invalid(form, note_form, image_form, video_form)

            # Генерируем slug с проверкой на пустоту
            base_slug = slugify(recipe.title, allow_unicode=False)

            # Если slugify вернул пустую строку (например, только кириллица без transliteration)
            if not base_slug:
                # Альтернативный вариант: используем транслитерацию или добавляем префикс
                # Простая транслитерация для русских букв
                translit_map = {
                    'а': 'a', 'б': 'b', 'в': 'v', 'г': 'g', 'д': 'd', 'е': 'e', 'ё': 'yo',
                    'ж': 'zh', 'з': 'z', 'и': 'i', 'й': 'y', 'к': 'k', 'л': 'l', 'м': 'm',
                    'н': 'n', 'о': 'o', 'п': 'p', 'р': 'r', 'с': 's', 'т': 't', 'у': 'u',
                    'ф': 'f', 'х': 'kh', 'ц': 'ts', 'ч': 'ch', 'ш': 'sh', 'щ': 'shch',
                    'ы': 'y', 'э': 'e', 'ю': 'yu', 'я': 'ya',
                }

                # Конвертируем строку
                title_lower = recipe.title.lower()
                result = []
                for char in title_lower:
                    if char in translit_map:
                        result.append(translit_map[char])
                    elif char.isalnum():
                        result.append(char)
                    elif char.isspace():
                        result.append('-')

                base_slug = ''.join(result)

                # Если все еще пусто, используем timestamp
                if not base_slug:
                    import time
                    base_slug = f'recipe-{int(time.time())}'

            # Удаляем возможные двойные дефисы
            base_slug = re.sub(r'[-]+', '-', base_slug)
            # Удаляем дефисы в начале и конце
            base_slug = base_slug.strip('-')

            # Генерируем уникальный slug
            slug = base_slug
            counter = 1

            while Recipe.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1

            recipe.slug = slug

            # Сохраняем видео если есть
            video = None
            if self.request.FILES.get('video_file'):
                video = video_form.save()
                recipe.video = video

            # Сохраняем изображение если есть
            image = None
            if self.request.FILES.get('src'):
                image = image_form.save()

            # Создаем заметку если есть описание или изображение
            note = None
            if self.request.POST.get('description') or image:
                note = note_form.save(commit=False)
                if image:
                    note.image = image
                note.save()
                recipe.note = note

            # СОХРАНЯЕМ РЕЦЕПТ В БАЗУ ДАННЫХ!
            recipe.save()
            self.object = recipe

        messages.success(self.request, f'Рецепт "{recipe.title}" успешно создан!')
        return HttpResponseRedirect(self.get_success_url())

    def form_invalid(self, form, note_form=None, image_form=None, video_form=None):
        context = self.get_context_data(form=form)

        if note_form:
            context['note_form'] = note_form
        if image_form:
            context['image_form'] = image_form
        if video_form:
            context['video_form'] = video_form

        messages.error(self.request, 'Исправьте ошибки в форме.')
        return self.render_to_response(context)


class CategoryListView(ListView):
    template_name = 'main_app/category-list.html'
    model = Category
    context_object_name = 'categories'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Список категорий'
        return context


class CategoryCreateView(CreateView):
    template_name = 'main_app/category-create.html'
    model = Category
    fields = ['name']
    success_url = reverse_lazy('main_app:category_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Создание категории'
        return context


class CategoryDetailView(DetailView):
    template_name = 'main_app/category-details.html'
    model = Category
    context_object_name = 'category'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Детали категории'
        return context


class CategoryDeleteView(DeleteView):
    template_name = 'main_app/category-delete.html'
    model = Category
    context_object_name = 'category'
    success_url = reverse_lazy('main_app:category_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Удаление категории'
        return context


class CategoryUpdateView(UpdateView):
    template_name = 'main_app/category-update.html'
    model = Category
    fields = ['name', 'slug']
    context_object_name = 'category'

    def get_success_url(self):
        return reverse(
            'main_app:category_detail',
            kwargs={'slug': self.object.slug}
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Изменение категории'
        return context


class CategoryRecipesView(ListView):
    model = Recipe
    template_name = 'main_app/category_recipes.html'
    context_object_name = 'recipes'
    paginate_by = 12

    def get_queryset(self):
        # Получаем slug категории из URL (например, /category/salads/)
        category_slug = self.kwargs.get('slug')
        return Recipe.objects.filter(category__slug=category_slug).select_related('category')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Добавляем текущую категорию в контекст, чтобы в шаблоне вывести её название
        category_slug = self.kwargs.get('slug')
        context['current_category'] = Category.objects.get(slug=category_slug)
        return context
