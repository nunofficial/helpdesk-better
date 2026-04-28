from django.contrib import admin
from .models import Ticket, UserProfile

@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ['id', 'title', 'category', 'status', 'priority', 'college', 'created_by', 'created_at']
    list_filter = ['status', 'category', 'college', 'priority']
    search_fields = ['title', 'description']

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'college', 'role']
