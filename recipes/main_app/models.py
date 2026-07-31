from django.db import models


class TimeStampedModel(models.Model):
    """
    Абстрактная базовая модель с временными метками
    """
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата создания'
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Дата изменения'
    )

    class Meta:
        abstract = True


class Image(models.Model):
    """Модель изображения"""

    src = models.ImageField(
        'Изображение',
        upload_to='images/',
        max_length=255,
        blank=True,
        null=True,
        help_text='Загрузите изображение')

    class Meta:
        db_table = 'image'
        verbose_name = 'Изображение'
        verbose_name_plural = 'Изображения'


class Video(TimeStampedModel):
    """Модель для хранения видеофайлов"""

    FORMAT = [
        ('G', 'Горизонтальное'),
        ('V', 'Вертикальное'),
    ]

    format_video = models.CharField(
        'Формат фидео',
        max_length=50,
        choices=FORMAT,
        default='V',
        help_text='Выберете формат видео (Вертикальное/Горизонтальное)'
    )

    video_file = models.FileField(
        'Видеофайл',
        upload_to='videos/%Y/%m/%d/',
        max_length=255,
        help_text='Загрузите видеофайл'
    )

    preview = models.ImageField(
        upload_to='images/',
        max_length=255,
        blank=True,
        null=True,
        help_text='Загрузите изображение для первичного изображения видео',
        verbose_name='Превью видео'
    )

    class Meta:
        db_table = 'videos'
        verbose_name = 'Видео'
        verbose_name_plural = 'Видео'


class Note(models.Model):
    """Заметки"""
    description = models.TextField(
        'Описание рецепта',
        blank=True,
        null=True
    )
    image = models.OneToOneField(
        Image,
        on_delete=models.CASCADE,
        blank=True,
        null=True,
        verbose_name='Фото для заметки'
    )

    class Meta:
        db_table = 'note'
        verbose_name = 'Заметка'
        verbose_name_plural = 'Заметки'


class Category(models.Model):
    """Категории."""
    name = models.CharField("Название", max_length=100)
    slug = models.SlugField("URL", unique=True)

    def __str__(self):
        return self.name


class Recipe(TimeStampedModel):
    """Модель рецептов"""

    title = models.CharField(
        'Название рецепта',
        max_length=250,
        help_text='Название должно быть уникально'
    )
    slug = models.SlugField(
        max_length=255,
        unique=True,
        db_index=True,
        verbose_name='слаг (автоматически)'
    )

    video = models.OneToOneField(
        Video,
        on_delete=models.CASCADE,
        help_text='Загрузите видеофайл',
        blank=True,
        null=True,
        verbose_name='Видео рецепта',

    )

    note = models.ForeignKey(
        Note,
        verbose_name='Заметка к рецепту',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        help_text='Добавьте заметку к рецепту'
    )

    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="recipes"
    )

    class Meta:
        db_table = 'recipe'
        verbose_name = 'Рецепт'
        verbose_name_plural = 'Рецепты'

    def __str__(self):
        return self.title
