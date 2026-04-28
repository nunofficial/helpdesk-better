from django.db import models
from django.contrib.auth.models import User


class UserProfile(models.Model):
    COLLEGE_CHOICES = [
        ('IITC', 'IITC - International IT College'),
        ('MUIT', 'MUIT - Международный университет IT'),
        ('AITU', 'AITU - Astana IT University'),
    ]
    ROLE_CHOICES = [
        ('student', 'Студент'),
        ('admin', 'Администратор'),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    college = models.CharField(max_length=10, choices=COLLEGE_CHOICES, default='IITC')
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='student')

    def __str__(self):
        return f"{self.user.username} ({self.get_role_display()})"

    def is_admin(self):
        return self.role == 'admin'


class Ticket(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Ожидает'),
        ('active', 'Активен'),
        ('cancelled', 'Отменён'),
    ]
    CATEGORY_CHOICES = [
        ('password', 'Проблема с паролем'),
        ('wifi', 'Wi-Fi / Сеть'),
        ('hardware', 'Железо (Hardware)'),
        ('software', 'Программы (Software)'),
        ('email', 'Почта / Аккаунт'),
        ('printer', 'Принтер'),
        ('projector', 'Проектор / AV'),
        ('access', 'Доступ к системе'),
        ('other', 'Другое'),
    ]
    PRIORITY_CHOICES = [
        ('low', 'Низкий'),
        ('medium', 'Средний'),
        ('high', 'Высокий'),
        ('critical', 'Критический'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    college = models.CharField(max_length=10, choices=UserProfile.COLLEGE_CHOICES)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tickets')
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_tickets')
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField(auto_now=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    admin_note = models.TextField(blank=True)

    def resolution_time_hours(self):
        if self.resolved_at and self.created_at:
            delta = self.resolved_at - self.created_at
            return round(delta.total_seconds() / 3600, 1)
        return None

    def __str__(self):
        return f"#{self.id} {self.title} [{self.get_status_display()}]"

    class Meta:
        ordering = ['-created_at']
