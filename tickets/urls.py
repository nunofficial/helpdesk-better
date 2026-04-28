from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard_view, name='dashboard'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register_view, name='register'),
    path('tickets/', views.tickets_list_view, name='tickets_list'),
    path('tickets/new/', views.ticket_create_view, name='ticket_create'),
    path('tickets/<int:pk>/edit/', views.ticket_edit_view, name='ticket_edit'),
]
