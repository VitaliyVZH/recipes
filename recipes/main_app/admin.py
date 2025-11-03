from django.contrib import admin

from .models import Recipe, Color, Image, Video, Note


@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'video')
    list_display_links = ('id', 'title')
    search_fields = ('title',)
    prepopulated_fields = {'slug': ('title',)}


@admin.register(Color)
class ColorAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'hex_code')
    list_display_links = ('id', 'title')


@admin.register(Image)
class ImageAdmin(admin.ModelAdmin):
    list_display = ('id', 'src')


@admin.register(Video)
class VideoAdmin(admin.ModelAdmin):
    list_display = ('id', 'video_file')
    list_display_links = ('id', 'video_file')


@admin.register(Note)
class NoteAdmin(admin.ModelAdmin):
    list_display = ('id', 'description')
    list_display_links = ('id', 'description')
