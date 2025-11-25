
from django.urls import path, include
from . import views

app_name = 'metro'

urlpatterns = [
    path('', views.home, name='home'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register, name='register'),
    path('logout/', views.logout_view, name='logout'),
    
    path('accounts/', include('allauth.urls')),
    
    path('dashboard/', views.dashboard, name='dashboard'),
    path('buy-ticket/', views.buy_ticket, name='buy_ticket'),
    path('verify-otp/', views.verify_otp_view, name='verify_otp'),
    path('resend-otp/', views.resend_otp, name='resend_otp'),
    path('my-tickets/', views.my_tickets, name='my_tickets'),
    path('profile/', views.profile, name='profile'),
    path('wallet/', views.wallet, name='wallet'),
    path('add-money/', views.add_money, name='add_money'),
    
    path('scanner/', views.scanner_dashboard, name='scanner_dashboard'),
    path('scanner/scan/', views.scan_ticket, name='scan_ticket'),
    path('scanner/create-offline-ticket/', views.create_offline_ticket, name='create_offline_ticket'),
    
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin-dashboard/stations/', views.admin_stations, name='admin_stations'),
    path('admin-dashboard/stations/add/', views.admin_add_station, name='admin_add_station'),
    path('admin-dashboard/lines/', views.admin_lines, name='admin_lines'),
    path('admin-dashboard/lines/add/', views.admin_add_line, name='admin_add_line'),
    path('admin-dashboard/footfall/', views.admin_footfall, name='admin_footfall'),
    path('admin-dashboard/lines/<str:line_id>/toggle/', views.toggle_line_status, name='toggle_line_status'),
    
    path('health/', views.health_check, name='health_check'),
]

