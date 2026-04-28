"""
Seed script: creates 500 tickets with realistic data + users
Run: python manage.py shell < seed_data.py
"""
import os, sys, django, json, random
from datetime import timedelta

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'helpdesk_project.settings')
django.setup()

from django.utils import timezone
from django.contrib.auth.models import User
from tickets.models import Ticket, UserProfile

# Clear old data
Ticket.objects.all().delete()
UserProfile.objects.all().delete()
User.objects.filter(is_superuser=False).delete()

now = timezone.now()

# --- Create admin users ---
admins = []
for i, (uname, college) in enumerate([
    ('admin_iitc', 'IITC'), ('admin_muit', 'MUIT'), ('admin_aitu', 'AITU')
]):
    u = User.objects.create_user(username=uname, password='admin123', first_name=f'Admin{i+1}')
    UserProfile.objects.create(user=u, college=college, role='admin')
    admins.append(u)
print(f"✅ Created {len(admins)} admins (password: admin123)")

# --- Create student users ---
colleges = ['IITC', 'MUIT', 'AITU']
first_names = ['Алия', 'Данияр', 'Айгерим', 'Нурлан', 'Зарина', 'Арман', 'Гульнара',
               'Ерлан', 'Мадина', 'Тимур', 'Ботагоз', 'Санжар', 'Аида', 'Жасур', 'Камила']
last_names = ['Сейткали', 'Муратов', 'Бекова', 'Асанов', 'Нурмагамбетова', 'Жуматов',
              'Сапарова', 'Калиев', 'Дюсенова', 'Байсеитов', 'Ержанова', 'Рахимов']

students = []
for i in range(40):
    college = colleges[i % 3]
    fname = random.choice(first_names)
    lname = random.choice(last_names)
    uname = f"student_{fname.lower()[:4]}_{i}"
    u = User.objects.create_user(username=uname, password='pass123',
                                  first_name=fname, last_name=lname)
    UserProfile.objects.create(user=u, college=college, role='student')
    students.append(u)
print(f"✅ Created {len(students)} students")

# --- Ticket templates ---
ISSUES = {
    'password': [
        ('Забыл пароль от личного кабинета', 'Не могу войти в систему, пароль не подходит. Пробовал сбросить, письмо не приходит.'),
        ('Пароль от корпоративной почты истёк', 'Система требует смены пароля, но новый не принимает. Ошибка: "Пароль не соответствует требованиям".'),
        ('Не могу сменить пароль в Moodle', 'Кнопка смены пароля не работает, страница зависает.'),
        ('Двухфакторная аутентификация не работает', 'Код по SMS не приходит уже 2 дня.'),
    ],
    'wifi': [
        ('Wi-Fi не работает в аудитории 305', 'Нет подключения к сети college_wifi. Другие студенты тоже жалуются.'),
        ('Очень медленный интернет', 'Скорость менее 1 Mbps, невозможно пользоваться онлайн-ресурсами.'),
        ('Не могу подключить ноутбук к сети', 'Телефон подключается, ноутбук пишет "Нет интернета".'),
        ('Отключают от сети каждые 10 минут', 'Автоматический разрыв соединения, очень мешает занятиям.'),
        ('VPN не работает через колледжный Wi-Fi', 'Нужен VPN для доступа к ресурсам, но он блокируется.'),
    ],
    'hardware': [
        ('Компьютер не включается в классе 201', 'ПК не реагирует на кнопку питания, индикатор не светится.'),
        ('Клавиатура залипает на клавише Enter', 'Нажатие Enter дублируется, невозможно нормально набирать текст.'),
        ('Монитор мигает и гаснет', 'Экран периодически чернеет на несколько секунд.'),
        ('Мышь не работает', 'Курсор зависает, кнопки не реагируют.'),
        ('Принтер не захватывает бумагу', 'Принтер HP 3015 выдаёт ошибку "Замятие бумаги" при пустом лотке.'),
        ('USB порты не работают', 'Флешка не определяется ни в одном порту.'),
    ],
    'software': [
        ('Microsoft Office не активирован', 'Excel и Word запускаются в режиме просмотра, редактирование недоступно.'),
        ('IDE JetBrains выдаёт ошибку лицензии', 'IntelliJ IDEA просит активацию, студенческий ключ не принимается.'),
        ('Python не установлен на компьютерах класса', 'Нет интерпретатора Python, нельзя запустить задание.'),
        ('Браузер Chrome постоянно падает', 'Crash при открытии более 3 вкладок.'),
        ('Антивирус блокирует учебные программы', 'Kaspersky удаляет нужный .exe файл из задания.'),
        ('Zoom не видит камеру', 'Камера работает в других приложениях, но не в Zoom.'),
    ],
    'email': [
        ('Не могу войти в корпоративную почту', 'Логин и пароль правильные, но система не пускает.'),
        ('Письма уходят в спам', 'Письма с колледжного адреса попадают в спам получателям.'),
        ('Не приходят уведомления от Moodle', 'Настройки уведомлений включены, но письма не приходят.'),
        ('Почтовый ящик переполнен', 'Нет места, не могу получать новые письма.'),
    ],
    'printer': [
        ('Принтер offline в лаборатории', 'Принтер показан как недоступный, печать не работает.'),
        ('Ужасное качество печати', 'Полосы и пятна на распечатках, заканчивается тонер.'),
        ('Принтер печатает не тот документ', 'Отправил свой, распечаталось чужое задание.'),
    ],
    'projector': [
        ('Проектор в аудитории 402 не работает', 'Изображение не выводится на экран, ноутбук не подключается.'),
        ('Нет звука через проектор', 'Картинка есть, но звук не идёт на колонки.'),
        ('Пульт от проектора потерян', 'Нет возможности переключать режимы.'),
    ],
    'access': [
        ('Нет доступа к электронной библиотеке', 'Система говорит "Учётная запись не найдена".'),
        ('Заблокирован аккаунт в системе', 'После нескольких неверных попыток аккаунт заблокирован.'),
        ('Нет доступа к лабораторному стенду', 'Курс добавили, но стенд недоступен.'),
    ],
    'other': [
        ('Сломан стул в лаборатории', 'Опасная ситуация, стул разваливается при сидении.'),
        ('Нет розеток для зарядки ноутбука', 'В аудитории только 2 розетки на 30 студентов.'),
        ('Плохое освещение в классе', 'Лампа мигает, глаза устают.'),
    ],
}

statuses = ['pending', 'pending', 'pending', 'active', 'active', 'cancelled']
priorities = ['low', 'low', 'medium', 'medium', 'medium', 'high', 'critical']

tickets_data = []
for i in range(500):
    category = random.choice(list(ISSUES.keys()))
    title, description = random.choice(ISSUES[category])
    status = random.choice(statuses)
    priority = random.choice(priorities)
    student = random.choice(students)
    college = student.profile.college
    
    # Random date in past 6 months, weighted toward recent
    days_ago = int(random.expovariate(0.02))
    days_ago = min(days_ago, 180)
    # Add weekday bias (more Mon-Fri)
    created_at = now - timedelta(days=days_ago, 
                                  hours=random.randint(8, 18),
                                  minutes=random.randint(0, 59))
    
    resolved_at = None
    if status == 'active':
        res_hours = random.uniform(0.5, 72)
        resolved_at = created_at + timedelta(hours=res_hours)
        if resolved_at > now:
            resolved_at = now - timedelta(hours=1)
    
    assigned = random.choice(admins) if status in ('active', 'cancelled') else None
    
    t = Ticket(
        title=title,
        description=description,
        category=category,
        priority=priority,
        status=status,
        college=college,
        created_by=student,
        assigned_to=assigned,
        created_at=created_at,
        resolved_at=resolved_at,
        admin_note=f"Принято в работу. Ожидайте решения." if status == 'active' else '',
    )
    tickets_data.append(t)

Ticket.objects.bulk_create(tickets_data)
print(f"✅ Created {len(tickets_data)} tickets")

# Export JSON summary
summary = {
    'total': Ticket.objects.count(),
    'by_status': {s: Ticket.objects.filter(status=s).count() for s in ['pending', 'active', 'cancelled']},
    'by_category': {c: Ticket.objects.filter(category=c).count() for c in ISSUES.keys()},
    'by_college': {col: Ticket.objects.filter(college=col).count() for col in ['IITC', 'MUIT', 'AITU']},
    'admins': [{'username': a.username, 'password': 'admin123', 'college': a.profile.college} for a in admins],
    'sample_students': [{'username': s.username, 'password': 'pass123', 'college': s.profile.college} for s in students[:5]],
}
with open('seed_summary.json', 'w', encoding='utf-8') as f:
    json.dump(summary, f, ensure_ascii=False, indent=2)

print("\n📊 Seed Summary:")
print(json.dumps(summary, ensure_ascii=False, indent=2))
print("\n✅ Done! seed_summary.json saved.")
