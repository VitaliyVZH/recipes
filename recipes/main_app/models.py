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


class Color(models.Model):
    """Цветовая палитра"""
    title = models.CharField(
        'Название цвета',
        max_length=100,
        help_text='Укажите название цвета'
    )
    hex_code = models.CharField(
        'HEX код цвета',
        max_length=7,
        help_text='Укажите HEX код цвета',
        default='#FF6B6B'
    )

    class Meta:
        verbose_name = 'Цвет'
        verbose_name_plural = 'Цвета'
        db_table = 'color'

    def __str__(self):
        return f'{self.title} {self.hex_code}'


def get_default_color():
    """Функция возвращает дефолтный цвет"""
    try:
        # Пытаемся найти цвет с определенным ID или названием
        return Color.objects.get(hex_code='#FF6B6B')
    except Color.DoesNotExist:
        # Если дефолтного цвета нет, создаем его
        return Color.objects.create(
            title='Красный (по умолчанию)',
            hex_code='#FF6B6B'
        )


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
    color = models.ForeignKey(
        Color,
        verbose_name='Цвет рецепта',
        on_delete=models.SET(get_default_color),
        blank=True,
        null=True,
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

    class Meta:
        db_table = 'recipe'
        verbose_name = 'Рецепт'
        verbose_name_plural = 'Рецепты'

    def __str__(self):
        return self.title
