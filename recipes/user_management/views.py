# views.py
from django.views.generic import FormView, TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib import messages
from django.db import transaction
from django.urls import reverse_lazy
from django.db.models import Q
from django.utils import timezone
from .forms import UserManagementForm, UserFilterForm
from django.contrib.auth.models import User

from django.contrib.auth import get_user_model
User = get_user_model()


class UsersListView(LoginRequiredMixin, UserPassesTestMixin, FormView):
    """Представление для управления пользователями"""
    template_name = 'user_management/users_list.html'
    form_class = UserManagementForm
    success_url = reverse_lazy('users_list')

    def test_func(self):
        return self.request.user.is_staff

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['request'] = self.request
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Форма фильтрации
        filter_form = UserFilterForm(self.request.GET or None)
        context['filter_form'] = filter_form

        # Фильтрация пользователей
        users = User.objects.all()

        if filter_form.is_valid():
            status = filter_form.cleaned_data.get('status', 'active')
            search = filter_form.cleaned_data.get('search', '')

            # Фильтр по статусу
            if status == 'active':
                users = users.filter(is_active=True, is_soft_deleted=False)
            elif status == 'inactive':
                users = users.filter(is_active=False, is_soft_deleted=False)
            elif status == 'deleted':
                users = users.filter(is_soft_deleted=True)
            # 'all' - не фильтруем

            # Поиск
            if search:
                users = users.filter(
                    Q(username__icontains=search) |
                    Q(email__icontains=search) |
                    Q(first_name__icontains=search) |
                    Q(last_name__icontains=search)
                )

        # Статистика
        context.update({
            'title': 'Управление пользователями',
            'users': users.order_by('-date_joined'),
            'total_count': User.objects.count(),
            'active_count': User.objects.filter(is_active=True, is_soft_deleted=False).count(),
            'inactive_count': User.objects.filter(is_active=False, is_soft_deleted=False).count(),
            'deleted_count': User.objects.filter(is_soft_deleted=True).count(),
            'status': filter_form.cleaned_data.get('status', 'active') if filter_form.is_valid() else 'active',
        })

        return context

    def form_valid(self, form):
        """Обработка валидной формы"""
        form.set_request(self.request)

        # Повторная валидация с request
        if not form.is_valid():
            return self.form_invalid(form)

        selected_users = form.cleaned_data['selected_users']
        action = form.cleaned_data['action']
        count = selected_users.count()

        try:
            with transaction.atomic():
                if action == 'activate':
                    self._activate_users(selected_users)
                    msg = f'Активировано {count} пользователей'

                elif action == 'soft_delete':
                    self._soft_delete_users(selected_users)
                    msg = f'Мягко удалено {count} пользователей'

                elif action == 'delete':
                    self._delete_users(selected_users)
                    msg = f'Полностью удалено {count} пользователей'

                elif action == 'restore':
                    self._restore_users(selected_users)
                    msg = f'Восстановлено {count} пользователей'

                else:
                    messages.error(self.request, 'Неизвестное действие')
                    return self.form_invalid(form)

                messages.success(self.request, msg)

        except Exception as e:
            messages.error(self.request, f'Ошибка: {str(e)}')
            return self.form_invalid(form)

        return super().form_valid(form)

    def _activate_users(self, users):
        """Активация пользователей"""
        for user in users:
            user.activate()

    def _soft_delete_users(self, users):
        """Мягкое удаление пользователей"""
        for user in users:
            user.soft_delete()

    def _delete_users(self, users):
        """Полное удаление пользователей"""
        if not self.request.user.is_superuser:
            raise PermissionError('Только суперпользователь может удалять пользователей')
        users.delete()

    def _restore_users(self, users):
        """Восстановление мягко удаленных пользователей"""
        users.update(
            is_soft_deleted=False,
            is_active=True,
            soft_deleted_at=None
        )


class UserDetailView(LoginRequiredMixin, UserPassesTestMixin, TemplateView):
    """Детальная информация о пользователе"""
    template_name = 'user_management/user_detail.html'

    def test_func(self):
        return self.request.user.is_staff

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user_id = self.kwargs.get('pk')

        try:
            user = User.objects.get(pk=user_id)
            context.update({
                'title': f'Пользователь: {user.username}',
                'user': user,
                'recipes_count': user.recipe_set.count() if hasattr(user, 'recipe_set') else 0,
                'last_login': user.last_login.strftime('%d.%m.%Y %H:%M') if user.last_login else 'Никогда',
                'date_joined': user.date_joined.strftime('%d.%m.%Y %H:%M'),
            })
        except User.DoesNotExist:
            messages.error(self.request, 'Пользователь не найден')

        return context


class UserStatsView(LoginRequiredMixin, UserPassesTestMixin, TemplateView):
    """Статистика пользователей"""
    template_name = 'main_app/user_stats.html'

    def test_func(self):
        return self.request.user.is_staff

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Статистика по месяцам
        from django.db.models import Count
        from django.db.models.functions import TruncMonth

        monthly_stats = User.objects.annotate(
            month=TruncMonth('date_joined')
        ).values('month').annotate(
            count=Count('id')
        ).order_by('-month')[:12]

        context.update({
            'title': 'Статистика пользователей',
            'monthly_stats': monthly_stats,
            'total_users': User.objects.count(),
            'today_users': User.objects.filter(
                date_joined__date=timezone.now().date()
            ).count(),
            'week_users': User.objects.filter(
                date_joined__gte=timezone.now() - timezone.timedelta(days=7)
            ).count(),
            'month_users': User.objects.filter(
                date_joined__gte=timezone.now() - timezone.timedelta(days=30)
            ).count(),
        })

        return context
