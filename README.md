# ⚡ HelpDesk — College IT Support System

## Стек
- Django 6.x (Python)
- SQLite (встроенная БД)
- Chart.js (графики на дашборде)
- Кастомный CSS (тёмная тема)

## Быстрый старт

```bash
# 1. Установить Django
pip install django

# 2. Применить миграции
python manage.py migrate

# 3. Заполнить 500 записями
python manage.py shell < seed_data.py

# 4. Запустить
python manage.py runserver
```

Открыть: http://127.0.0.1:8000/

## Тестовые аккаунты (после seed_data.py)

### Администраторы (видят весь дашборд + все записи):
| Логин        | Пароль   | Колледж |
|--------------|----------|---------|
| admin_iitc   | admin123 | IITC    |
| admin_muit   | admin123 | MUIT    |
| admin_aitu   | admin123 | AITU    |

### Студенты (пример, первые 5):
| Логин              | Пароль  | Колледж |
|--------------------|---------|---------|
| student_бота_0     | pass123 | IITC    |
| student_ками_1     | pass123 | MUIT    |
| student_дани_2     | pass123 | AITU    |

> Полный список в seed_summary.json

## Структура проекта

```
helpdesk_project/
├── helpdesk_project/    # Конфиг Django
│   ├── settings.py
│   └── urls.py
├── tickets/             # Приложение
│   ├── models.py        # Ticket, UserProfile
│   ├── views.py         # Все вьюхи
│   ├── urls.py
│   └── admin.py
├── templates/           # HTML шаблоны
│   ├── base.html        # Сайдбар, общий стиль
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html   # Дашборд с Chart.js
│   ├── tickets_list.html
│   ├── ticket_create.html
│   └── ticket_edit.html
├── seed_data.py         # Скрипт генерации 500 тикетов
├── seed_summary.json    # Сводка данных
└── db.sqlite3           # База данных (после migrate)
```

## Страницы

| URL | Описание |
|-----|----------|
| `/` | Дашборд (графики, статистика) |
| `/tickets/` | Список записей с фильтрами |
| `/tickets/new/` | Создать заявку (студент) |
| `/tickets/<id>/edit/` | Редактировать заявку |
| `/login/` | Вход |
| `/register/` | Регистрация |

## Дашборд (графики)

- 📈 **Динамика** — заявки по месяцам (6 мес.)
- 🥧 **Статусы** — donut: Ожидает / Активен / Отменён
- 📅 **По дням недели** — bar chart нагрузки
- 🔥 **Частые проблемы** — horizontal bar категорий
- 🏛 **По колледжам** — IITC / MUIT / AITU (admin only)
- ⚡ **Приоритеты** — donut (admin only)

## Роли

- **Студент**: регистрация с выбором колледжа, создание заявок, отмена своих pending заявок
- **Администратор**: все заявки, смена статуса (pending→active→cancelled), добавление заметок, назначение приоритета
