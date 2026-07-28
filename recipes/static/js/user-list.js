// ===== КОНФИГУРАЦИЯ =====
const UserListConfig = {
    actionNames: {
        'activate': { verb: 'активировать', icon: '✅', color: '#20c997' },
        'soft_delete': { verb: 'мягко удалить', icon: '🚫', color: '#ffc107' },
        'delete': { verb: 'полностью удалить', icon: '🗑️', color: '#dc3545' },
        'restore': { verb: 'восстановить', icon: '♻️', color: '#17a2b8' }
    },
    selectors: {
        selectAll: '#select-all',
        userCheckboxes: '.user-checkbox',
        userItems: '.user-item',
        form: '#users-management-form',
        actionField: '#id_action',
        submitBtn: '#submit-btn',
        subtitle: '.change-subtitle',
        pageTitle: '.change-page-title'
    }
};

// ===== ГЛОБАЛЬНЫЕ ПЕРЕМЕННЫЕ =====
let currentAction = '';
let originalPageTitle = '';
let originalSubtitle = '';
let userListManager = null;

// ===== КЛАСС МЕНЕДЖЕРА ПОЛЬЗОВАТЕЛЕЙ =====
class UserListManager {
    constructor() {
        console.log('Инициализация UserListManager');
        this.selectedUsers = new Set();
        this.isLoading = false;
        this.init();
    }

    init() {
        // Сохраняем оригинальные заголовки
        const pageTitle = document.querySelector(UserListConfig.selectors.pageTitle);
        const subtitle = document.querySelector(UserListConfig.selectors.subtitle);

        if (pageTitle) originalPageTitle = pageTitle.textContent;
        if (subtitle) originalSubtitle = subtitle.textContent;

        this.initEventListeners();
        this.updateCounter();
        this.initStatsCardsAnimation();
        console.log('UserListManager инициализирован');
    }

    initEventListeners() {
        // "Выбрать всех"
        const selectAll = document.querySelector(UserListConfig.selectors.selectAll);
        if (selectAll) {
            selectAll.addEventListener('change', (e) => this.handleSelectAll(e));
        }

        // Чекбоксы пользователей
        const userCheckboxes = document.querySelectorAll(UserListConfig.selectors.userCheckboxes);
        userCheckboxes.forEach(checkbox => {
            checkbox.addEventListener('change', () => this.handleUserCheckboxChange(checkbox));
        });

        // Клики по строкам пользователей
        const userItems = document.querySelectorAll(UserListConfig.selectors.userItems);
        userItems.forEach(item => {
            item.addEventListener('click', (e) => this.handleUserItemClick(e, item));
        });

        // Отправка формы
        const form = document.querySelector(UserListConfig.selectors.form);
        if (form) {
            form.addEventListener('submit', (e) => this.handleFormSubmit(e));
        }

        // Карточки статистики
        document.querySelectorAll('.stat-card').forEach(card => {
            card.addEventListener('click', () => this.handleStatCardClick(card));
        });
    }

    // ===== ОБРАБОТЧИКИ СОБЫТИЙ =====
    handleSelectAll(event) {
        const isChecked = event.target.checked;
        const checkboxes = document.querySelectorAll(UserListConfig.selectors.userCheckboxes);

        checkboxes.forEach(checkbox => {
            if (!checkbox.disabled) {
                checkbox.checked = isChecked;
                this.updateUserSelection(checkbox);
            }
        });

        this.updateCounter();
        this.updateVisualSelection();
    }

    handleUserCheckboxChange(checkbox) {
        this.updateUserSelection(checkbox);
        this.updateCounter();
        this.updateVisualSelection();
        this.updateSelectAllState();
    }

    handleUserItemClick(event, item) {
        if (event.target.type === 'checkbox' || event.target.closest('a')) {
            return;
        }

        const checkbox = item.querySelector('.user-checkbox:not([disabled])');
        if (checkbox) {
            checkbox.checked = !checkbox.checked;
            checkbox.dispatchEvent(new Event('change'));
        }
    }

    handleFormSubmit(event) {
        if (!currentAction) {
            event.preventDefault();
            this.showNotification('Выберите действие', 'warning');
            return;
        }

        const selectedCount = this.getSelectedCount();
        if (selectedCount === 0) {
            event.preventDefault();
            this.showNotification('Выберите хотя бы одного пользователя', 'warning');
            return;
        }
    }

    handleStatCardClick(card) {
        const type = Array.from(card.classList)
            .find(cls => ['all', 'active', 'inactive', 'deleted'].includes(cls));

        if (type) {
            this.filterByStatus(type);
        }
    }

    // ===== ОСНОВНЫЕ МЕТОДЫ =====
    setAction(action) {
        currentAction = action;

        const actionField = document.querySelector(UserListConfig.selectors.actionField);
        if (actionField) {
            actionField.value = action;
        }

        const selectedCount = this.getSelectedCount();
        if (selectedCount === 0) {
            this.showNotification('Выберите хотя бы одного пользователя', 'warning');
            return false;
        }

        return this.showConfirmation(action, selectedCount);
    }

    showConfirmation(action, count) {
        const actionData = UserListConfig.actionNames[action];
        if (!actionData) return false;

        let confirmMessage = `${actionData.icon} Вы уверены, что хотите ${actionData.verb} ${count} пользователей?`;

        if (action === 'delete') {
            confirmMessage += '\n\n⚠️ Это действие НЕОБРАТИМО! Пользователи будут удалены навсегда.';
        }

        if (!confirm(confirmMessage)) {
            return false;
        }

        this.showLoading(true);

        const submitBtn = document.querySelector(UserListConfig.selectors.submitBtn);
        if (submitBtn) {
            submitBtn.click();
        }

        return true;
    }

    updateCounter() {
        const selectedCount = this.getSelectedCount();
        this.updateSelectAllState(selectedCount);
        this.updateTitle(selectedCount);
        this.updateSelectedUsersSet();
    }

    updateSelectAllState(selectedCount = null) {
        if (selectedCount === null) selectedCount = this.getSelectedCount();
        const totalCount = document.querySelectorAll('.user-checkbox:not([disabled])').length;

        const selectAll = document.querySelector(UserListConfig.selectors.selectAll);
        if (!selectAll) return;

        if (selectedCount === 0) {
            selectAll.checked = false;
            selectAll.indeterminate = false;
        } else if (selectedCount === totalCount) {
            selectAll.checked = true;
            selectAll.indeterminate = false;
        } else {
            selectAll.checked = false;
            selectAll.indeterminate = true;
        }
    }

    updateTitle(selectedCount) {
        const subtitle = document.querySelector(UserListConfig.selectors.subtitle);
        const actionData = UserListConfig.actionNames[currentAction];

        if (subtitle) {
            if (selectedCount > 0 && actionData) {
                subtitle.textContent = `${originalSubtitle} | Выбрано: ${selectedCount}`;
                subtitle.style.color = actionData.color;
                subtitle.style.fontWeight = '600';
            } else {
                subtitle.textContent = originalSubtitle;
                subtitle.style.color = '';
                subtitle.style.fontWeight = '';
            }
        }
    }

    updateVisualSelection() {
        const userItems = document.querySelectorAll(UserListConfig.selectors.userItems);
        const userCheckboxes = document.querySelectorAll(UserListConfig.selectors.userCheckboxes);

        userItems.forEach((item, index) => {
            const checkbox = userCheckboxes[index];
            if (checkbox && checkbox.checked) {
                item.classList.add('selected');
            } else {
                item.classList.remove('selected');
            }
        });
    }

    updateUserSelection(checkbox) {
        const userId = checkbox.value;
        if (checkbox.checked) {
            this.selectedUsers.add(userId);
        } else {
            this.selectedUsers.delete(userId);
        }
    }

    updateSelectedUsersSet() {
        this.selectedUsers.clear();
        document.querySelectorAll('.user-checkbox:checked').forEach(checkbox => {
            this.selectedUsers.add(checkbox.value);
        });
    }

    filterByStatus(status) {
        const url = new URL(window.location.href);
        const params = new URLSearchParams(url.search);

        const statusMap = {
            'all': 'all',
            'active': 'active',
            'inactive': 'inactive',
            'deleted': 'deleted'
        };

        if (statusMap[status]) {
            params.set('status', statusMap[status]);
            url.search = params.toString();
            window.location.href = url.toString();
        }
    }

    getSelectedCount() {
        return document.querySelectorAll('.user-checkbox:checked').length;
    }

    showLoading(show = true) {
        const buttons = document.querySelectorAll('.action-button');
        const selectAll = document.querySelector(UserListConfig.selectors.selectAll);
        const checkboxes = document.querySelectorAll(UserListConfig.selectors.userCheckboxes);

        if (show) {
            buttons.forEach(btn => {
                btn.disabled = true;
                const originalText = btn.innerHTML;
                btn.setAttribute('data-original-text', originalText);
                btn.innerHTML = `<i class="fas fa-spinner fa-spin"></i> Обработка...`;
            });

            if (selectAll) selectAll.disabled = true;
            checkboxes.forEach(cb => {
                if (!cb.disabled) cb.disabled = true;
            });

        } else {
            buttons.forEach(btn => {
                btn.disabled = false;
                const originalText = btn.getAttribute('data-original-text');
                if (originalText) btn.innerHTML = originalText;
            });

            if (selectAll) selectAll.disabled = false;
            checkboxes.forEach(cb => {
                if (cb.hasAttribute('data-original-disabled')) {
                    cb.disabled = true;
                } else {
                    cb.disabled = false;
                }
            });
        }
    }

    showNotification(message, type = 'info') {
        // Создаем уведомление
        const notification = document.createElement('div');
        notification.className = `notification ${type}`;
        notification.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            padding: 1rem 1.2rem;
            border-radius: 8px;
            color: white;
            font-weight: 500;
            z-index: 1000;
            animation: slideIn 0.3s ease-out;
            box-shadow: 0 4px 12px rgba(0,0,0,0.15);
            display: flex;
            align-items: center;
            gap: 0.6rem;
            max-width: 350px;
        `;

        if (type === 'warning') {
            notification.style.background = '#ffc107';
            notification.style.color = '#212529';
        } else if (type === 'error') {
            notification.style.background = '#dc3545';
        } else if (type === 'success') {
            notification.style.background = '#28a745';
        } else {
            notification.style.background = '#17a2b8';
        }

        notification.innerHTML = `
            <i class="fas ${this.getNotificationIcon(type)}"></i>
            <span>${message}</span>
            <button class="notification-close" style="
                background: none;
                border: none;
                color: inherit;
                cursor: pointer;
                font-size: 1rem;
                margin-left: auto;
                opacity: 0.7;
                padding: 0 0 0 0.5rem;
            ">
                <i class="fas fa-times"></i>
            </button>
        `;

        document.body.appendChild(notification);

        // Добавляем стили для анимации
        if (!document.querySelector('#notification-styles')) {
            const style = document.createElement('style');
            style.id = 'notification-styles';
            style.textContent = `
                @keyframes slideIn {
                    from { transform: translateX(100%); opacity: 0; }
                    to { transform: translateX(0); opacity: 1; }
                }
                @keyframes slideOut {
                    from { transform: translateX(0); opacity: 1; }
                    to { transform: translateX(100%); opacity: 0; }
                }
            `;
            document.head.appendChild(style);
        }

        // Автоматическое скрытие
        setTimeout(() => {
            if (notification.parentNode) {
                notification.style.animation = 'slideOut 0.3s ease-out forwards';
                setTimeout(() => notification.remove(), 300);
            }
        }, 5000);

        // Кнопка закрытия
        const closeBtn = notification.querySelector('.notification-close');
        closeBtn.addEventListener('click', () => {
            notification.style.animation = 'slideOut 0.3s ease-out forwards';
            setTimeout(() => notification.remove(), 300);
        });
    }

    getNotificationIcon(type) {
        const icons = {
            'success': 'fa-check-circle',
            'error': 'fa-exclamation-circle',
            'warning': 'fa-exclamation-triangle',
            'info': 'fa-info-circle'
        };
        return icons[type] || 'fa-info-circle';
    }

    initStatsCardsAnimation() {
        const statsCards = document.querySelectorAll('.stat-card');
        statsCards.forEach((card, index) => {
            card.style.opacity = '0';
            card.style.transform = 'translateY(20px)';

            setTimeout(() => {
                card.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
                card.style.opacity = '1';
                card.style.transform = 'translateY(0)';
            }, 100 * index);
        });
    }
}

// ===== ФУНКЦИЯ ДЛЯ КНОПОК =====
function setAction(action) {
    if (userListManager) {
        return userListManager.setAction(action);
    }
    return fallbackSetAction(action);
}

function fallbackSetAction(action) {
    const selectedCheckboxes = document.querySelectorAll('.user-checkbox:checked:not([disabled])');
    if (selectedCheckboxes.length === 0) {
        alert('Выберите хотя бы одного пользователя');
        return false;
    }

    const actionData = UserListConfig.actionNames[action];
    if (!actionData) {
        alert('Неизвестное действие');
        return false;
    }

    let confirmMessage = `${actionData.icon} Вы уверены, что хотите ${actionData.verb} ${selectedCheckboxes.length} пользователей?`;
    if (action === 'delete') {
        confirmMessage += '\n\n⚠️ Это действие НЕОБРАТИМО!';
    }

    if (!confirm(confirmMessage)) {
        return false;
    }

    const actionField = document.querySelector(UserListConfig.selectors.actionField);
    if (actionField) {
        actionField.value = action;
    }

    showSimpleLoading();

    const submitBtn = document.querySelector(UserListConfig.selectors.submitBtn);
    if (submitBtn) {
        submitBtn.click();
    }

    return true;
}

function showSimpleLoading() {
    const buttons = document.querySelectorAll('.action-button');
    const selectAll = document.querySelector(UserListConfig.selectors.selectAll);
    const checkboxes = document.querySelectorAll(UserListConfig.selectors.userCheckboxes);

    buttons.forEach(btn => {
        const originalText = btn.innerHTML;
        btn.innerHTML = `<i class="fas fa-spinner fa-spin"></i> Обработка...`;
        btn.disabled = true;
        btn.setAttribute('data-original-text', originalText);
    });

    if (selectAll) selectAll.disabled = true;
    checkboxes.forEach(cb => {
        if (!cb.disabled) {
            cb.disabled = true;
            cb.setAttribute('data-original-disabled', 'false');
        }
    });

    // Автосброс через 5 секунд (на всякий случай)
    setTimeout(() => {
        buttons.forEach(btn => {
            const originalText = btn.getAttribute('data-original-text');
            if (originalText) btn.innerHTML = originalText;
            btn.disabled = false;
        });

        if (selectAll) selectAll.disabled = false;
        checkboxes.forEach(cb => {
            if (cb.getAttribute('data-original-disabled') === 'false') {
                cb.disabled = false;
                cb.removeAttribute('data-original-disabled');
            }
        });
    }, 5000);
}

// ===== ИНИЦИАЛИЗАЦИЯ =====
function initUserList() {
    console.log('Инициализация списка пользователей...');

    try {
        userListManager = new UserListManager();
        window.userListManager = userListManager;
        window.setAction = setAction;

        console.log('Список пользователей инициализирован');
    } catch (error) {
        console.error('Ошибка инициализации:', error);
        initFallbackFunctionality();
    }
}

function initFallbackFunctionality() {
    console.log('Используем базовую функциональность');

    const selectAll = document.querySelector(UserListConfig.selectors.selectAll);
    const userCheckboxes = document.querySelectorAll(UserListConfig.selectors.userCheckboxes);
    const userItems = document.querySelectorAll(UserListConfig.selectors.userItems);

    if (selectAll && userCheckboxes.length > 0) {
        selectAll.addEventListener('change', function() {
            const isChecked = this.checked;
            userCheckboxes.forEach(checkbox => {
                if (!checkbox.disabled) {
                    checkbox.checked = isChecked;
                }
            });
            updateFallbackCounter();
            updateFallbackVisualSelection();
        });
    }

    userCheckboxes.forEach((checkbox, index) => {
        checkbox.addEventListener('change', function() {
            updateFallbackCounter();
            updateFallbackVisualSelection();
            updateFallbackSelectAllState();
        });

        if (userItems[index]) {
            userItems[index].addEventListener('click', function(e) {
                if (e.target.type !== 'checkbox' && !e.target.closest('a')) {
                    checkbox.checked = !checkbox.checked;
                    checkbox.dispatchEvent(new Event('change'));
                }
            });
        }
    });

    window.setAction = fallbackSetAction;

    updateFallbackCounter();
    updateFallbackSelectAllState();
    updateFallbackVisualSelection();
}

function updateFallbackCounter() {
    const selectedCount = document.querySelectorAll('.user-checkbox:checked').length;
    const subtitle = document.querySelector(UserListConfig.selectors.subtitle);

    if (subtitle) {
        if (selectedCount > 0) {
            subtitle.textContent = `${originalSubtitle || 'Управление пользователями'} | Выбрано: ${selectedCount}`;
            subtitle.style.fontWeight = '600';
            subtitle.style.color = '#20c997';
        } else {
            subtitle.textContent = originalSubtitle || 'Управление пользователями';
            subtitle.style.fontWeight = '';
            subtitle.style.color = '';
        }
    }
}

function updateFallbackVisualSelection() {
    const userItems = document.querySelectorAll(UserListConfig.selectors.userItems);
    const userCheckboxes = document.querySelectorAll(UserListConfig.selectors.userCheckboxes);

    userItems.forEach((item, index) => {
        const checkbox = userCheckboxes[index];
        if (checkbox && checkbox.checked) {
            item.classList.add('selected');
        } else {
            item.classList.remove('selected');
        }
    });
}

function updateFallbackSelectAllState() {
    const selectedCount = document.querySelectorAll('.user-checkbox:checked').length;
    const totalCount = document.querySelectorAll('.user-checkbox:not([disabled])').length;
    const selectAll = document.querySelector(UserListConfig.selectors.selectAll);

    if (!selectAll) return;

    if (selectedCount === 0) {
        selectAll.checked = false;
        selectAll.indeterminate = false;
    } else if (selectedCount === totalCount) {
        selectAll.checked = true;
        selectAll.indeterminate = false;
    } else {
        selectAll.checked = false;
        selectAll.indeterminate = true;
    }
}

// ===== ЗАГРУЗКА ДОКУМЕНТА =====
document.addEventListener('DOMContentLoaded', function() {
    console.log('DOM загружен');

    // Инициализируем только если есть форма управления пользователями
    const userForm = document.querySelector(UserListConfig.selectors.form);
    if (userForm) {
        initUserList();
    }

    // Адаптивная верстка
    handleResponsiveLayout();
});

function handleResponsiveLayout() {
    function updateLayout() {
        const isMobile = window.innerWidth < 768;
        const userInfoElements = document.querySelectorAll('.user-info');

        userInfoElements.forEach(info => {
            if (isMobile) {
                info.style.flexDirection = 'column';
                info.style.alignItems = 'flex-start';
                info.style.gap = '0.5rem';

                const userMeta = info.querySelector('.user-meta');
                if (userMeta) {
                    userMeta.style.width = '100%';
                    userMeta.style.flexDirection = 'row';
                    userMeta.style.justifyContent = 'space-between';
                }
            } else {
                info.style.flexDirection = '';
                info.style.alignItems = '';
                info.style.gap = '';

                const userMeta = info.querySelector('.user-meta');
                if (userMeta) {
                    userMeta.style.width = '';
                    userMeta.style.flexDirection = '';
                    userMeta.style.justifyContent = '';
                }
            }
        });
    }

    updateLayout();
    window.addEventListener('resize', updateLayout);
}

// ===== ПОЛИФИЛЛЫ ДЛЯ СОВМЕСТИМОСТИ =====
if (!Element.prototype.matches) {
    Element.prototype.matches =
        Element.prototype.matchesSelector ||
        Element.prototype.mozMatchesSelector ||
        Element.prototype.msMatchesSelector ||
        Element.prototype.oMatchesSelector ||
        Element.prototype.webkitMatchesSelector ||
        function(s) {
            var matches = (this.document || this.ownerDocument).querySelectorAll(s),
                i = matches.length;
            while (--i >= 0 && matches.item(i) !== this) {}
            return i > -1;
        };
}

if (!Element.prototype.closest) {
    Element.prototype.closest = function(s) {
        var el = this;
        if (!document.documentElement.contains(el)) return null;
        do {
            if (el.matches(s)) return el;
            el = el.parentElement || el.parentNode;
        } while (el !== null && el.nodeType === 1);
        return null;
    };
}

console.log('users_list.js загружен');