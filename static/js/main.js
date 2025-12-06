// Основной JavaScript файл

document.addEventListener('DOMContentLoaded', function() {
    // Инициализация
    initTheme();
    initTooltips();
    initForms();
    initLikeButtons();
    initComments();
});

// ============ ТЕМА ============
function initTheme() {
    const themeToggle = document.querySelector('[data-theme-toggle]');
    if (!themeToggle) return;
    
    const savedTheme = localStorage.getItem('theme') || 'light';
    setTheme(savedTheme);
    
    themeToggle.addEventListener('click', () => {
        const currentTheme = document.documentElement.getAttribute('data-theme') || 'light';
        const newTheme = currentTheme === 'light' ? 'dark' : 'light';
        setTheme(newTheme);
        localStorage.setItem('theme', newTheme);
    });
}

function setTheme(theme) {
    document.documentElement.setAttribute('data-theme', theme);
    const themeToggle = document.querySelector('[data-theme-toggle]');
    if (themeToggle) {
        themeToggle.innerHTML = theme === 'light' ? '🌙' : '☀️';
    }
}

// ============ ПОДСКАЗКИ ============
function initTooltips() {
    const tooltips = document.querySelectorAll('[data-tooltip]');
    tooltips.forEach(element => {
        element.addEventListener('mouseenter', showTooltip);
        element.addEventListener('mouseleave', hideTooltip);
    });
}

function showTooltip(event) {
    const tooltipText = event.target.getAttribute('data-tooltip');
    const tooltip = document.createElement('div');
    tooltip.className = 'tooltip';
    tooltip.textContent = tooltipText;
    tooltip.style.position = 'fixed';
    tooltip.style.background = 'var(--color-dark)';
    tooltip.style.color = 'white';
    tooltip.style.padding = '0.5rem 0.75rem';
    tooltip.style.borderRadius = 'var(--radius-sm)';
    tooltip.style.fontSize = '0.75rem';
    tooltip.style.zIndex = '9999';
    tooltip.style.pointerEvents = 'none';
    
    const rect = event.target.getBoundingClientRect();
    tooltip.style.left = rect.left + rect.width / 2 + 'px';
    tooltip.style.top = rect.top - 40 + 'px';
    tooltip.style.transform = 'translateX(-50%)';
    
    tooltip.id = 'current-tooltip';
    document.body.appendChild(tooltip);
}

function hideTooltip() {
    const tooltip = document.getElementById('current-tooltip');
    if (tooltip) {
        tooltip.remove();
    }
}

// ============ ФОРМЫ ============
function initForms() {
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', handleFormSubmit);
    });
    
    // Валидация пароля
    const passwordInputs = document.querySelectorAll('input[type="password"]');
    passwordInputs.forEach(input => {
        input.addEventListener('input', validatePassword);
    });
}

function handleFormSubmit(event) {
    const form = event.target;
    const submitBtn = form.querySelector('button[type="submit"]');
    
    if (submitBtn) {
        submitBtn.disabled = true;
        submitBtn.innerHTML = '<span class="pulse">⏳</span> Обработка...';
    }
    
    // Можно добавить дополнительную валидацию здесь
}

function validatePassword(event) {
    const password = event.target.value;
    const strength = calculatePasswordStrength(password);
    
    // Обновляем индикатор силы пароля
    const strengthIndicator = event.target.parentElement.querySelector('.password-strength');
    if (!strengthIndicator) return;
    
    strengthIndicator.textContent = strength.label;
    strengthIndicator.style.color = strength.color;
}

function calculatePasswordStrength(password) {
    if (password.length === 0) return { label: '', color: '' };
    if (password.length < 6) return { label: 'Слабый', color: 'var(--color-error)' };
    if (password.length < 10) return { label: 'Средний', color: 'orange' };
    if (/[A-Z]/.test(password) && /[0-9]/.test(password) && /[^A-Za-z0-9]/.test(password)) {
        return { label: 'Сильный', color: 'var(--color-success)' };
    }
    return { label: 'Хороший', color: 'lightgreen' };
}

// ============ ЛАЙКИ ============
function initLikeButtons() {
    const likeForms = document.querySelectorAll('form[action*="/like"], form[action*="/unlike"]');
    likeForms.forEach(form => {
        form.addEventListener('submit', handleLike);
    });
}

async function handleLike(event) {
    event.preventDefault();
    const form = event.target;
    const button = form.querySelector('button');
    
    if (!button) return;
    
    // Сохраняем исходный текст
    const originalText = button.innerHTML;
    const originalClass = button.className;
    
    // Показываем состояние загрузки
    button.disabled = true;
    button.innerHTML = '<span class="pulse">❤️</span>';
    button.className = originalClass + ' pulse';
    
    try {
        const response = await fetch(form.action, {
            method: 'POST',
            headers: {
                'X-Requested-With': 'XMLHttpRequest'
            }
        });
        
        if (response.ok) {
            // Обновляем интерфейс
            const postId = form.action.match(/\/posts\/(\d+)\//)?.[1];
            if (postId) {
                updateLikeUI(postId, form.action.includes('/unlike'));
            }
        }
    } catch (error) {
        console.error('Like error:', error);
        // Возвращаем исходное состояние
        button.innerHTML = originalText;
        button.className = originalClass;
        button.disabled = false;
    }
}

function updateLikeUI(postId, isUnlike) {
    const likeButton = document.querySelector(`form[action*="/posts/${postId}/"] button`);
    if (likeButton) {
        if (isUnlike) {
            likeButton.innerHTML = '<span>🤍</span> Лайк';
            likeButton.closest('form').action = `/posts/${postId}/like`;
            likeButton.className = likeButton.className.replace('liked', 'like-btn');
        } else {
            likeButton.innerHTML = '<span>❤️</span> Убрать лайк';
            likeButton.closest('form').action = `/posts/${postId}/unlike`;
            likeButton.className = likeButton.className.replace('like-btn', 'liked');
        }
        likeButton.disabled = false;
    }
    
    // Обновляем счетчик
    const likesCount = document.querySelector(`[data-post-id="${postId}"] .likes-count`);
    if (likesCount) {
        const currentCount = parseInt(likesCount.textContent) || 0;
        likesCount.textContent = isUnlike ? currentCount - 1 : currentCount + 1;
    }
}

// ============ КОММЕНТАРИИ ============
function initComments() {
    const commentForms = document.querySelectorAll('form[action*="/comments"]');
    commentForms.forEach(form => {
        form.addEventListener('submit', handleCommentSubmit);
    });
    
    // Предпросмотр комментария
    const commentInputs = document.querySelectorAll('textarea[name="content"]');
    commentInputs.forEach(input => {
        input.addEventListener('input', updateCommentPreview);
    });
}

async function handleCommentSubmit(event) {
    event.preventDefault();
    const form = event.target;
    const button = form.querySelector('button[type="submit"]');
    
    if (!button) return;
    
    const originalText = button.innerHTML;
    button.disabled = true;
    button.innerHTML = '<span class="pulse">💬</span> Отправка...';
    
    try {
        const formData = new FormData(form);
        const response = await fetch(form.action, {
            method: 'POST',
            body: formData
        });
        
        if (response.redirected) {
            window.location.href = response.url;
        }
    } catch (error) {
        console.error('Comment error:', error);
        button.innerHTML = originalText;
        button.disabled = false;
    }
}

function updateCommentPreview(event) {
    const textarea = event.target;
    const preview = textarea.parentElement.querySelector('.comment-preview');
    if (!preview) return;
    
    const content = textarea.value;
    preview.textContent = content || 'Предпросмотр комментария...';
    preview.style.opacity = content ? '1' : '0.5';
}

// ============ УТИЛИТЫ ============
function showToast(message, type = 'info') {
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.textContent = message;
    toast.style.position = 'fixed';
    toast.style.top = '20px';
    toast.style.right = '20px';
    toast.style.padding = '1rem 1.5rem';
    toast.style.borderRadius = 'var(--radius-md)';
    toast.style.background = type === 'success' ? 'var(--color-success)' : 
                            type === 'error' ? 'var(--color-error)' : 
                            'var(--color-accent)';
    toast.style.color = 'white';
    toast.style.zIndex = '9999';
    toast.style.boxShadow = 'var(--shadow-lg)';
    toast.style.animation = 'slideIn 0.3s ease forwards';
    
    document.body.appendChild(toast);
    
    setTimeout(() => {
        toast.style.animation = 'fadeIn 0.3s ease reverse forwards';
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

function formatDate(dateString) {
    const date = new Date(dateString);
    const now = new Date();
    const diff = now - date;
    
    // Менее минуты назад
    if (diff < 60000) return 'только что';
    
    // Менее часа назад
    if (diff < 3600000) return `${Math.floor(diff / 60000)} мин назад`;
    
    // Менее дня назад
    if (diff < 86400000) return `${Math.floor(diff / 3600000)} ч назад`;
    
    // Менее недели назад
    if (diff < 604800000) return `${Math.floor(diff / 86400000)} дн назад`;
    
    // Более недели - показываем дату
    return date.toLocaleDateString('ru-RU', {
        day: 'numeric',
        month: 'long',
        year: 'numeric'
    });
}

// Автоматическое обновление дат
document.querySelectorAll('.post-date, .comment-date').forEach(element => {
    const dateString = element.getAttribute('data-date') || element.textContent;
    element.textContent = formatDate(dateString);
    element.setAttribute('title', new Date(dateString).toLocaleString('ru-RU'));
});