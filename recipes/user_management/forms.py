# forms.py
from django import forms
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.utils import timezone

from django.contrib.auth import get_user_model
User = get_user_model()


class UserManagementForm(forms.Form):
    """Форма для управления пользователями с мягким удалением"""
    selected_users = forms.ModelMultipleChoiceField(
        queryset=User.objects.filter(is_soft_deleted=False),
        widget=forms.CheckboxSelectMultiple,
        required=True,
        error_messages={
            'required': 'Выберите хотя бы одного пользователя'
        }
    )
    action = forms.ChoiceField(
        choices=[
            ('activate', '✅ Активировать'),
            ('soft_delete', '🚫 Мягкое удаление'),
            ('delete', '🗑️ Полное удаление'),
            ('restore', '♻️ Восстановить'),
        ],
        widget=forms.HiddenInput,
        required=True
    )

    def __init__(self, *args, **kwargs):
        # Получаем фильтр из GET-параметров
        request = kwargs.pop('request', None)
        super().__init__(*args, **kwargs)

        if request:
            show_deleted = request.GET.get('show_deleted', 'false') == 'true'
            if show_deleted:
                self.fields['selected_users'].queryset = User.objects.all()
            else:
                self.fields['selected_users'].queryset = User.objects.filter(is_soft_deleted=False)

    def clean(self):
        cleaned_data = super().clean()
        action = cleaned_data.get('action')
        selected_users = cleaned_data.get('selected_users')

        if not selected_users:
            return cleaned_data

        # Проверки в зависимости от действия
        if action == 'delete':
            # Только суперпользователь может полностью удалять
            if not hasattr(self, '_request') or not self._request.user.is_superuser:
                raise ValidationError('Только суперпользователь может удалять пользователей')

        elif action == 'activate':
            # Проверяем, что пользователи неактивны
            active_users = selected_users.filter(is_active=True)
            if active_users.exists():
                raise ValidationError(
                    f'Пользователи {", ".join(u.username for u in active_users)} уже активны'
                )

        elif action == 'restore':
            # Проверяем, что пользователи мягко удалены
            not_deleted = selected_users.filter(is_soft_deleted=False)
            if not_deleted.exists():
                raise ValidationError(
                    f'Пользователи {", ".join(u.username for u in not_deleted)} не были удалены'
                )

        elif action == 'soft_delete':
            # Проверяем, что пользователи активны
            inactive_users = selected_users.filter(is_active=False)
            if inactive_users.exists():
                raise ValidationError(
                    f'Пользователи {", ".join(u.username for u in inactive_users)} уже неактивны'
                )

        return cleaned_data

    def set_request(self, request):
        """Сохраняем request для проверок"""
        self._request = request


class UserFilterForm(forms.Form):
    """Форма фильтрации пользователей"""
    STATUS_CHOICES = [
        ('all', 'Все'),
        ('active', 'Активные'),
        ('inactive', 'Неактивные'),
        ('deleted', 'Мягко удаленные'),
    ]

    status = forms.ChoiceField(
        choices=STATUS_CHOICES,
        required=False,
        initial='active',
        widget=forms.Select(attrs={
            'class': 'form-select',
            'onchange': 'this.form.submit()'
        })
    )

    search = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Поиск по имени или email...',
            'style': 'width: 250px;'
        })
    )


class UserAdminForm(forms.ModelForm):
    """Форма для редактирования пользователя в админке"""

    class Meta:
        model = User
        fields = [
            'username', 'email', 'first_name', 'last_name',
            'is_active', 'is_staff', 'is_superuser',
            'is_soft_deleted', 'soft_deleted_at',
            'groups', 'user_permissions'
        ]
        widgets = {
            'soft_deleted_at': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Делаем поле soft_deleted_at только для чтения
        if self.instance.soft_deleted_at:
            self.fields['soft_deleted_at'].widget.attrs['readonly'] = True