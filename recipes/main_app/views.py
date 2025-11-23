from django.contrib import messages
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404
from django.urls import reverse, reverse_lazy
from django.views.generic import TemplateView, DetailView, UpdateView, DeleteView

from .forms import NoteForm, ImageForm, VideoForm, RecipeForm
from .models import Recipe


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

        # Всегда создаем формы
        context['note_form'] = NoteForm(instance=self.object.note)
        context['image_form'] = ImageForm(instance=self.object.note.image if self.object.note else None)
        context['video_form'] = VideoForm(instance=self.object.video)
        context['title'] = 'Редактирование рецепта'

        return context

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        form = self.get_form()

        # Инициализируем формы
        note_form = NoteForm(request.POST, instance=self.object.note)
        image_form = ImageForm(request.POST, request.FILES,
                               instance=self.object.note.image if self.object.note else None)
        video_form = VideoForm(request.POST, request.FILES, instance=self.object.video)

        if form.is_valid() and note_form.is_valid() and image_form.is_valid() and video_form.is_valid():
            # Сохраняем основную форму
            self.object = form.save()

            # Сохраняем заметку
            if note_form.has_changed():
                note_instance = note_form.save()
                if not self.object.note:
                    self.object.note = note_instance
                    self.object.save()

            # Сохраняем изображение
            if image_form.has_changed() and image_form.cleaned_data.get('src'):
                image_instance = image_form.save()
                if self.object.note and not self.object.note.image:
                    self.object.note.image = image_instance
                    self.object.note.save()

            # Сохраняем видео
            if video_form.has_changed():
                video_instance = video_form.save()
                if not self.object.video:
                    self.object.video = video_instance
                    self.object.save()

            return HttpResponseRedirect(self.get_success_url())
        else:
            return self.form_invalid(form, note_form, video_form, image_form)

    def form_invalid(self, form, note_form=None, video_form=None, image_form=None):
        context = self.get_context_data(form=form, note_form=note_form, video_form=video_form, image_form=image_form)
        return self.render_to_response(context)


class RecipeDeleteView(DeleteView):
    model = Recipe
    template_name = 'main_app/recipe_delete.html'
    slug_url_kwarg = 'slug'
    success_url = reverse_lazy('main_app:recipes')  # URL для перенаправления после удаления

    def delete(self, request, *args, **kwargs):
        messages.success(request, f'Рецепт "{self.get_object().title}" был успешно удален.')
        return super().delete(request, *args, **kwargs)