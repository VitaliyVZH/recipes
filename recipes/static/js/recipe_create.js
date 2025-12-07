// static/main_app/js/recipe_create.js

document.addEventListener('DOMContentLoaded', function() {
    // Проверяем, есть ли форма на странице
    const form = document.getElementById('recipeForm');
    if (!form) {
        return;
    }

    // Элементы формы
    const titleInput = document.getElementById('id_title');
    const descriptionTextarea = document.getElementById('id_description');
    const descriptionCounter = document.getElementById('descriptionCounter');

    // Файловые инпуты
    const videoFileInput = document.getElementById('id_video_file');
    const videoFileInfo = document.getElementById('videoFileInfo');
    const previewInput = document.getElementById('id_preview');
    const previewPreview = document.getElementById('previewPreview');
    const imageInput = document.getElementById('id_src');
    const imagePreview = document.getElementById('imagePreview');

    // Кнопка отправки
    const submitBtn = form.querySelector('.create-btn-submit');

    /* ===== СЧЕТЧИК СИМВОЛОВ ДЛЯ ОПИСАНИЯ ===== */

    if (descriptionTextarea && descriptionCounter) {
        function updateCharCount() {
            const count = descriptionTextarea.value.length;
            descriptionCounter.textContent = count;

            if (count > 5000) {
                descriptionCounter.style.color = '#dc3545';
                descriptionTextarea.classList.add('is-invalid');
            } else {
                descriptionCounter.style.color = '#6c757d';
                descriptionTextarea.classList.remove('is-invalid');
            }
        }

        updateCharCount();
        descriptionTextarea.addEventListener('input', updateCharCount);
    }

    /* ===== ОБРАБОТКА ФАЙЛОВ ===== */

    // Обработчик для видеофайла
    if (videoFileInput) {
        videoFileInput.addEventListener('change', handleVideoFile);

        function handleVideoFile(e) {
            const file = e.target.files[0];
            if (!file) {
                if (videoFileInfo) {
                    videoFileInfo.classList.remove('active');
                }
                return;
            }

            // Проверка размера (100MB)
            const maxSize = 100 * 1024 * 1024;
            if (file.size > maxSize) {
                if (videoFileInfo) {
                    videoFileInfo.innerHTML = `
                        <div style="color: #dc3545;">
                            <i class="fas fa-exclamation-triangle"></i>
                            Файл слишком большой (${formatBytes(file.size)} > 100MB)
                        </div>
                    `;
                    videoFileInfo.classList.add('active');
                }
                videoFileInput.classList.add('is-invalid');
                return;
            }

            // Проверка типа файла
            const validTypes = ['video/mp4', 'video/avi', 'video/quicktime', 'video/x-ms-wmv', 'video/x-flv', 'video/x-matroska'];
            if (!validTypes.includes(file.type)) {
                if (videoFileInfo) {
                    videoFileInfo.innerHTML = `
                        <div style="color: #dc3545;">
                            <i class="fas fa-exclamation-triangle"></i>
                            Неподдерживаемый формат файла
                        </div>
                    `;
                    videoFileInfo.classList.add('active');
                }
                videoFileInput.classList.add('is-invalid');
                return;
            }

            // Все проверки пройдены
            if (videoFileInfo) {
                videoFileInfo.innerHTML = `
                    <div style="color: #28a745;">
                        <i class="fas fa-check-circle"></i>
                        Выбран файл: <strong>${file.name}</strong> (${formatBytes(file.size)})
                    </div>
                `;
                videoFileInfo.classList.add('active');
            }
            videoFileInput.classList.remove('is-invalid');
        }
    }

    // Обработчик для превью видео
    if (previewInput) {
        previewInput.addEventListener('change', function(e) {
            handleImageFile(previewPreview, e);
        });
    }

    // Обработчик для изображения заметки
    if (imageInput) {
        imageInput.addEventListener('change', function(e) {
            handleImageFile(imagePreview, e);
        });
    }

    function handleImageFile(previewContainer, e) {
        const file = e.target.files[0];
        const input = e.target;

        if (!file) {
            if (previewContainer) {
                previewContainer.classList.remove('active');
                previewContainer.innerHTML = '';
            }
            return;
        }

        // Проверка типа файла
        const validTypes = ['image/jpeg', 'image/png', 'image/gif', 'image/bmp', 'image/webp'];
        if (!validTypes.includes(file.type)) {
            if (previewContainer) {
                previewContainer.innerHTML = `
                    <div style="color: #dc3545; padding: 10px; background: #f8d7da; border-radius: 6px;">
                        <i class="fas fa-exclamation-triangle"></i>
                        Неподдерживаемый формат изображения
                    </div>
                `;
                previewContainer.classList.add('active');
            }
            input.classList.add('is-invalid');
            return;
        }

        // Проверка размера (10MB)
        const maxSize = 10 * 1024 * 1024;
        if (file.size > maxSize) {
            if (previewContainer) {
                previewContainer.innerHTML = `
                    <div style="color: #dc3545; padding: 10px; background: #f8d7da; border-radius: 6px;">
                        <i class="fas fa-exclamation-triangle"></i>
                        Изображение слишком большое (${formatBytes(file.size)} > 10MB)
                    </div>
                `;
                previewContainer.classList.add('active');
            }
            input.classList.add('is-invalid');
            return;
        }

        // Превью изображения
        const reader = new FileReader();
        reader.onload = function(e) {
            if (previewContainer) {
                previewContainer.innerHTML = `
                    <div style="text-align: center;">
                        <img src="${e.target.result}" alt="Превью" style="max-width: 100%; max-height: 300px; border-radius: 8px; box-shadow: 0 3px 10px rgba(0,0,0,0.1);">
                        <div style="margin-top: 10px; color: #6c757d; font-size: 0.9rem;">
                            ${file.name} (${formatBytes(file.size)})
                        </div>
                    </div>
                `;
                previewContainer.classList.add('active');
            }
            input.classList.remove('is-invalid');
        };
        reader.readAsDataURL(file);
    }

    // Функция форматирования размера файла
    function formatBytes(bytes, decimals = 2) {
        if (bytes === 0) return '0 Bytes';

        const k = 1024;
        const dm = decimals < 0 ? 0 : decimals;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];

        const i = Math.floor(Math.log(bytes) / Math.log(k));

        return parseFloat((bytes / Math.pow(k, i)).toFixed(dm)) + ' ' + sizes[i];
    }

    /* ===== ПЕРЕТАСКИВАНИЕ ФАЙЛОВ ===== */

    // Применяем drag & drop ко всем файловым инпутам
    document.querySelectorAll('.create-file-input').forEach(input => {
        const label = input.nextElementSibling;
        if (label && label.classList.contains('create-file-label')) {
            addDragAndDrop(input, label);
        }
    });

    function addDragAndDrop(fileInput, fileLabel) {
        if (!fileInput || !fileLabel) return;

        // Предотвращаем стандартное поведение браузера
        ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
            fileLabel.addEventListener(eventName, preventDefaults, false);
        });

        function preventDefaults(e) {
            e.preventDefault();
            e.stopPropagation();
        }

        // Подсветка при drag over
        ['dragenter', 'dragover'].forEach(eventName => {
            fileLabel.addEventListener(eventName, highlight, false);
        });

        ['dragleave', 'drop'].forEach(eventName => {
            fileLabel.addEventListener(eventName, unhighlight, false);
        });

        function highlight() {
            fileLabel.style.borderColor = '#4aa591';
            fileLabel.style.backgroundColor = '#f0f9f6';
            fileLabel.style.transform = 'scale(1.02)';
        }

        function unhighlight() {
            fileLabel.style.borderColor = '';
            fileLabel.style.backgroundColor = '';
            fileLabel.style.transform = '';
        }

        // Обработка drop
        fileLabel.addEventListener('drop', handleDrop, false);

        function handleDrop(e) {
            const dt = e.dataTransfer;
            const files = dt.files;

            if (files.length > 0) {
                fileInput.files = files;
                fileInput.dispatchEvent(new Event('change'));
            }
        }
    }

    /* ===== ВАЛИДАЦИЯ ПРИ ОТПРАВКЕ ===== */

    form.addEventListener('submit', function(e) {
        let isValid = true;
        const errors = [];

        // Проверка названия
        if (titleInput && !titleInput.value.trim()) {
            titleInput.classList.add('is-invalid');
            errors.push('Название рецепта обязательно для заполнения');
            isValid = false;
        } else if (titleInput) {
            titleInput.classList.remove('is-invalid');
        }

        // Проверка длины описания
        if (descriptionTextarea && descriptionTextarea.value.length > 5000) {
            descriptionTextarea.classList.add('is-invalid');
            errors.push('Описание не должно превышать 5000 символов');
            isValid = false;
        }

        // Проверка видеофайла (если загружен)
        if (videoFileInput && videoFileInput.files.length > 0) {
            const videoFile = videoFileInput.files[0];
            const maxVideoSize = 100 * 1024 * 1024;

            if (videoFile.size > maxVideoSize) {
                videoFileInput.classList.add('is-invalid');
                errors.push('Размер видеофайла не должен превышать 100MB');
                isValid = false;
            }
        }

        // Проверка изображений (если загружены)
        if (previewInput && previewInput.files.length > 0) {
            const previewFile = previewInput.files[0];
            const maxImageSize = 10 * 1024 * 1024;

            if (previewFile.size > maxImageSize) {
                previewInput.classList.add('is-invalid');
                errors.push('Размер изображения превью не должен превышать 10MB');
                isValid = false;
            }
        }

        if (imageInput && imageInput.files.length > 0) {
            const imageFile = imageInput.files[0];
            const maxImageSize = 10 * 1024 * 1024;

            if (imageFile.size > maxImageSize) {
                imageInput.classList.add('is-invalid');
                errors.push('Размер изображения заметки не должен превышать 10MB');
                isValid = false;
            }
        }

        // Если есть ошибки, показываем их и предотвращаем отправку
        if (!isValid) {
            e.preventDefault();

            // Создаем сообщение об ошибках
            let errorMessage = '<strong>Исправьте следующие ошибки:</strong><ul>';
            errors.forEach(error => {
                errorMessage += `<li>${error}</li>`;
            });
            errorMessage += '</ul>';

            // Показываем уведомление
            showNotification(errorMessage, 'error');

            // Прокручиваем к первой ошибке
            const firstInvalid = form.querySelector('.is-invalid');
            if (firstInvalid) {
                firstInvalid.scrollIntoView({
                    behavior: 'smooth',
                    block: 'center'
                });
            }
        } else {
            // Отключаем кнопку отправки
            if (submitBtn) {
                submitBtn.disabled = true;
                submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Создание...';
            }
        }
    });

    /* ===== УВЕДОМЛЕНИЯ ОБ ОШИБКАХ ===== */

    function showNotification(message, type = 'info') {
        // Удаляем предыдущие уведомления
        const existingNotifications = document.querySelectorAll('.custom-notification');
        existingNotifications.forEach(notification => notification.remove());

        // Создаем новое уведомление
        const notification = document.createElement('div');
        notification.className = `custom-notification alert-${type}`;
        notification.innerHTML = `
            <div class="notification-content">
                <i class="fas ${type === 'error' ? 'fa-exclamation-circle' : type === 'success' ? 'fa-check-circle' : 'fa-info-circle'}"></i>
                <div>${message}</div>
            </div>
            <button class="notification-close">
                <i class="fas fa-times"></i>
            </button>
        `;

        // Стили
        notification.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            background: ${type === 'error' ? '#f8d7da' : type === 'success' ? '#d4edda' : '#d1ecf1'};
            color: ${type === 'error' ? '#721c24' : type === 'success' ? '#155724' : '#0c5460'};
            padding: 15px 20px;
            border-radius: 8px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.2);
            z-index: 9999;
            max-width: 400px;
            animation: slideIn 0.3s ease-out;
            border-left: 4px solid ${type === 'error' ? '#dc3545' : type === 'success' ? '#28a745' : '#17a2b8'};
        `;

        // Стили контента
        const contentStyle = `
            display: flex;
            align-items: flex-start;
            gap: 10px;
        `;
        notification.querySelector('.notification-content').style.cssText = contentStyle;

        // Кнопка закрытия
        const closeBtn = notification.querySelector('.notification-close');
        closeBtn.style.cssText = `
            background: none;
            border: none;
            color: inherit;
            cursor: pointer;
            padding: 0;
            margin-left: 15px;
            font-size: 1.2em;
            opacity: 0.7;
            transition: opacity 0.3s;
        `;

        closeBtn.addEventListener('mouseenter', () => {
            closeBtn.style.opacity = '1';
        });

        closeBtn.addEventListener('mouseleave', () => {
            closeBtn.style.opacity = '0.7';
        });

        closeBtn.addEventListener('click', () => {
            notification.style.animation = 'slideOut 0.3s ease-out';
            setTimeout(() => notification.remove(), 300);
        });

        // Добавляем в DOM
        document.body.appendChild(notification);

        // Автоматическое скрытие через 5 секунд (кроме ошибок)
        if (type !== 'error') {
            setTimeout(() => {
                if (notification.parentNode) {
                    notification.style.animation = 'slideOut 0.3s ease-out';
                    setTimeout(() => notification.remove(), 300);
                }
            }, 5000);
        }
    }

    // Анимации для уведомлений
    const style = document.createElement('style');
    style.textContent = `
        @keyframes slideIn {
            from {
                transform: translateX(100%);
                opacity: 0;
            }
            to {
                transform: translateX(0);
                opacity: 1;
            }
        }
        
        @keyframes slideOut {
            from {
                transform: translateX(0);
                opacity: 1;
            }
            to {
                transform: translateX(100%);
                opacity: 0;
            }
        }
    `;
    document.head.appendChild(style);

    /* ===== ОЧИСТКА ФОРМЫ ===== */

    // Обработчик для кнопки очистки формы
    const resetBtn = form.querySelector('[type="reset"]');
    if (resetBtn) {
        resetBtn.addEventListener('click', function() {
            // Очищаем превью
            if (previewPreview) {
                previewPreview.classList.remove('active');
                previewPreview.innerHTML = '';
            }

            if (imagePreview) {
                imagePreview.classList.remove('active');
                imagePreview.innerHTML = '';
            }

            if (videoFileInfo) {
                videoFileInfo.classList.remove('active');
                videoFileInfo.innerHTML = '';
            }

            // Очищаем счетчик символов
            if (descriptionTextarea && descriptionCounter) {
                descriptionCounter.textContent = '0';
                descriptionCounter.style.color = '#6c757d';
                descriptionTextarea.classList.remove('is-invalid');
            }

            // Сбрасываем ошибки валидации
            form.querySelectorAll('.is-invalid').forEach(el => {
                el.classList.remove('is-invalid');
            });

            // Сбрасываем файловые инпуты
            form.querySelectorAll('.create-file-input').forEach(input => {
                input.value = '';
            });

            // Сбрасываем текстовые поля
            form.querySelectorAll('.create-form-control').forEach(input => {
                if (input.type !== 'file') {
                    input.value = '';
                }
            });

            // Фокус на первое поле
            if (titleInput) {
                titleInput.focus();
            }
        });
    }

    /* ===== ДОПОЛНИТЕЛЬНЫЕ УЛУЧШЕНИЯ ===== */

    // Фокус на поле названия при загрузке
    if (titleInput) {
        titleInput.focus();
    }

    // Плавная прокрутка к ошибкам
    function scrollToError() {
        const firstError = form.querySelector('.is-invalid');
        if (firstError) {
            firstError.scrollIntoView({
                behavior: 'smooth',
                block: 'center'
            });
        }
    }
});