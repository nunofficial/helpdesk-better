import json
from collections import Counter
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Count, Q
from django.utils import timezone
from django.http import JsonResponse
from .models import Ticket, UserProfile


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    error = None
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        college = request.POST.get('college', 'IITC')
        role = request.POST.get('role', 'student')
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        if not username or not password:
            error = 'Заполните все поля'
        elif User.objects.filter(username=username).exists():
            error = 'Пользователь уже существует'
        else:
            user = User.objects.create_user(username=username, password=password,
                                            first_name=first_name, last_name=last_name)
            UserProfile.objects.create(user=user, college=college, role=role)
            login(request, user)
            return redirect('dashboard')
    return render(request, 'register.html', {'error': error})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    error = None
    if request.method == 'POST':
        username = request.POST.get('username', '')
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('dashboard')
        error = 'Неверный логин или пароль'
    return render(request, 'login.html', {'error': error})


def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def dashboard_view(request):
    profile = getattr(request.user, 'profile', None)
    is_admin = profile and profile.is_admin()

    tickets = Ticket.objects.all() if is_admin else Ticket.objects.filter(created_by=request.user)

    total = tickets.count()
    pending = tickets.filter(status='pending').count()
    active = tickets.filter(status='active').count()
    cancelled = tickets.filter(status='cancelled').count()

    # Avg resolution time
    resolved = tickets.filter(status='active', resolved_at__isnull=False)
    avg_hours = 0
    if resolved.exists():
        total_hours = sum(t.resolution_time_hours() or 0 for t in resolved)
        avg_hours = round(total_hours / resolved.count(), 1)

    # Tickets by weekday
    weekdays = ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс']
    weekday_counts = [0] * 7
    for t in tickets:
        wd = t.created_at.weekday()
        weekday_counts[wd] += 1

    # Category distribution
    cat_counter = Counter(tickets.values_list('category', flat=True))
    cat_labels = [Ticket._meta.get_field('category').choices]
    cat_dict = dict(Ticket.CATEGORY_CHOICES)
    categories_data = {cat_dict.get(k, k): v for k, v in cat_counter.items()}

    # Monthly trend (last 6 months)
    from datetime import timedelta
    now = timezone.now()
    monthly = []
    for i in range(5, -1, -1):
        month_start = (now.replace(day=1) - timedelta(days=i*30)).replace(day=1, hour=0, minute=0, second=0)
        month_end = (month_start + timedelta(days=32)).replace(day=1)
        count = tickets.filter(created_at__gte=month_start, created_at__lt=month_end).count()
        monthly.append({'month': month_start.strftime('%b %Y'), 'count': count})

    # Priority breakdown
    priority_data = {
        'low': tickets.filter(priority='low').count(),
        'medium': tickets.filter(priority='medium').count(),
        'high': tickets.filter(priority='high').count(),
        'critical': tickets.filter(priority='critical').count(),
    }

    # College breakdown (admin only)
    college_data = {}
    if is_admin:
        for code, name in UserProfile.COLLEGE_CHOICES:
            college_data[code] = tickets.filter(college=code).count()

    # Recent tickets
    recent = tickets[:10]

    context = {
        'is_admin': is_admin,
        'total': total,
        'pending': pending,
        'active': active,
        'cancelled': cancelled,
        'avg_hours': avg_hours,
        'weekday_labels': json.dumps(weekdays),
        'weekday_data': json.dumps(weekday_counts),
        'categories_labels': json.dumps(list(categories_data.keys())),
        'categories_data': json.dumps(list(categories_data.values())),
        'monthly_labels': json.dumps([m['month'] for m in monthly]),
        'monthly_data': json.dumps([m['count'] for m in monthly]),
        'priority_data': json.dumps(priority_data),
        'college_data': json.dumps(college_data),
        'recent': recent,
    }
    return render(request, 'dashboard.html', context)


@login_required
def tickets_list_view(request):
    profile = getattr(request.user, 'profile', None)
    is_admin = profile and profile.is_admin()

    if is_admin:
        tickets = Ticket.objects.all().select_related('created_by', 'assigned_to')
    else:
        tickets = Ticket.objects.filter(created_by=request.user)

    status_filter = request.GET.get('status', '')
    category_filter = request.GET.get('category', '')
    college_filter = request.GET.get('college', '')
    search = request.GET.get('search', '')

    if status_filter:
        tickets = tickets.filter(status=status_filter)
    if category_filter:
        tickets = tickets.filter(category=category_filter)
    if college_filter:
        tickets = tickets.filter(college=college_filter)
    if search:
        tickets = tickets.filter(Q(title__icontains=search) | Q(description__icontains=search))

    context = {
        'tickets': tickets,
        'is_admin': is_admin,
        'status_filter': status_filter,
        'category_filter': category_filter,
        'college_filter': college_filter,
        'search': search,
        'status_choices': Ticket.STATUS_CHOICES,
        'category_choices': Ticket.CATEGORY_CHOICES,
        'college_choices': UserProfile.COLLEGE_CHOICES,
    }
    return render(request, 'tickets_list.html', context)


@login_required
def ticket_create_view(request):
    profile = getattr(request.user, 'profile', None)
    error = None
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        description = request.POST.get('description', '').strip()
        category = request.POST.get('category', '')
        priority = request.POST.get('priority', 'medium')
        if not title or not category:
            error = 'Заполните все обязательные поля'
        else:
            college = profile.college if profile else 'IITC'
            Ticket.objects.create(
                title=title,
                description=description,
                category=category,
                priority=priority,
                status='pending',
                college=college,
                created_by=request.user,
                created_at=timezone.now(),
            )
            return redirect('tickets_list')
    return render(request, 'ticket_create.html', {
        'error': error,
        'category_choices': Ticket.CATEGORY_CHOICES,
        'priority_choices': Ticket.PRIORITY_CHOICES,
    })


@login_required
def ticket_edit_view(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk)
    profile = getattr(request.user, 'profile', None)
    is_admin = profile and profile.is_admin()

    # Only admin or owner can edit
    if not is_admin and ticket.created_by != request.user:
        return redirect('tickets_list')

    # Students can only cancel their pending tickets
    if not is_admin and ticket.status != 'pending':
        return redirect('tickets_list')

    error = None
    if request.method == 'POST':
        if is_admin:
            ticket.status = request.POST.get('status', ticket.status)
            ticket.admin_note = request.POST.get('admin_note', ticket.admin_note)
            ticket.priority = request.POST.get('priority', ticket.priority)
            if ticket.status == 'active' and not ticket.resolved_at:
                ticket.resolved_at = timezone.now()
            elif ticket.status == 'pending':
                ticket.resolved_at = None
        else:
            new_status = request.POST.get('status', ticket.status)
            if new_status == 'cancelled':
                ticket.status = 'cancelled'
        ticket.save()
        return redirect('tickets_list')

    admins = User.objects.filter(profile__role='admin') if is_admin else []
    return render(request, 'ticket_edit.html', {
        'ticket': ticket,
        'is_admin': is_admin,
        'error': error,
        'status_choices': Ticket.STATUS_CHOICES,
        'priority_choices': Ticket.PRIORITY_CHOICES,
        'admins': admins,
    })
