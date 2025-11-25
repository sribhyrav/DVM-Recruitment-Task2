
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.models import Q, Count, Sum
from django.utils import timezone
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings
from decimal import Decimal
from datetime import datetime, timedelta
from collections import deque
import random
import string

from .models import (
    Passenger, MetroLine, Station, StationConnection, 
    Ticket, TicketScan, WalletTransaction, OTP
)
from .utils import create_otp, verify_otp, send_ticket_purchase_email


def is_admin(user):
    return user.is_authenticated and user.is_staff


def is_scanner(user):
    return user.is_authenticated and user.is_staff


def home(request):
    return render(request, 'metro/home.html')


def login_view(request):
    if request.user.is_authenticated:
        return redirect('metro:dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user:
            login(request, user)
            if user.is_staff:
                return redirect('metro:admin_dashboard')
            return redirect('metro:dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    
    return render(request, 'metro/login.html')


def register(request):
    if request.user.is_authenticated:
        return redirect('metro:dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password2 = request.POST.get('password2')
        first_name = request.POST.get('first_name', '')
        last_name = request.POST.get('last_name', '')
        phone = request.POST.get('phone', '')
        
        if password != password2:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'metro/register.html')
        
        if Passenger.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists.')
            return render(request, 'metro/register.html')
        
        user = Passenger.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name,
            phone=phone
        )
        login(request, user)
        messages.success(request, 'Registration successful!')
        return redirect('metro:dashboard')
    
    return render(request, 'metro/register.html')


def logout_view(request):
    from django.contrib.auth import logout
    logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('metro:home')


@login_required
def dashboard(request):
    passenger = request.user
    recent_tickets = passenger.tickets.all()[:5]
    total_spent = passenger.tickets.aggregate(total=Sum('price'))['total'] or 0
    
    context = {
        'passenger': passenger,
        'recent_tickets': recent_tickets,
        'total_spent': total_spent,
    }
    return render(request, 'metro/dashboard.html', context)


@login_required
def buy_ticket(request):
    if request.method == 'POST' and 'otp_code' in request.POST:
        otp_code = request.POST.get('otp_code', '').strip()
        origin_id = request.session.get('pending_origin_id')
        destination_id = request.session.get('pending_destination_id')
        
        if not origin_id or not destination_id:
            messages.error(request, 'Session expired. Please select stations again.')
            return redirect('metro:buy_ticket')
        
        is_valid, message = verify_otp(request.user, otp_code, 'ticket_purchase')
        
        if not is_valid:
            messages.error(request, message)
            return render(request, 'metro/verify_otp.html', {
                'origin_id': origin_id,
                'destination_id': destination_id,
            })
        
        try:
            origin = Station.objects.get(id=origin_id)
            destination = Station.objects.get(id=destination_id)
            
            path, price = find_shortest_path(origin, destination)
            
            if not path:
                messages.error(request, 'No route found between the selected stations.')
                return redirect('metro:buy_ticket')
            
            if request.user.wallet_balance < price:
                messages.error(request, f'Insufficient balance. You need ₹{price:.2f}, but you have ₹{request.user.wallet_balance:.2f}.')
                return redirect('metro:wallet')
            
            transfer_instructions = get_transfer_instructions(path)
            ticket = Ticket.objects.create(
                passenger=request.user,
                origin=origin,
                destination=destination,
                price=price,
                path=[s.id for s in path],
                transfer_instructions=transfer_instructions
            )
            
            request.user.deduct_money(price)
            
            WalletTransaction.objects.create(
                passenger=request.user,
                transaction_type='ticket_purchase',
                amount=price,
                balance_after=request.user.wallet_balance,
                ticket=ticket,
                description=f'Ticket purchase: {origin.name} to {destination.name}'
            )
            
            if request.user.email:
                send_ticket_purchase_email(ticket)
            
            request.session.pop('pending_origin_id', None)
            request.session.pop('pending_destination_id', None)
            
            messages.success(request, f'Ticket purchased successfully! Ticket ID: {ticket.ticket_id}')
            return redirect('metro:my_tickets')
        
        except Station.DoesNotExist:
            messages.error(request, 'Invalid station selected.')
            return redirect('metro:buy_ticket')
    
    if request.method == 'POST':
        origin_id = request.POST.get('origin')
        destination_id = request.POST.get('destination')
        
        if not origin_id or not destination_id:
            messages.error(request, 'Please select both origin and destination stations.')
            return redirect('metro:buy_ticket')
        
        if origin_id == destination_id:
            messages.error(request, 'Origin and destination cannot be the same.')
            return redirect('metro:buy_ticket')
        
        try:
            origin = Station.objects.get(id=origin_id)
            destination = Station.objects.get(id=destination_id)
            
            origin_lines = origin.lines.filter(ticket_purchasing_enabled=True, is_active=True)
            destination_lines = destination.lines.filter(ticket_purchasing_enabled=True, is_active=True)
            
            if not origin_lines.exists() or not destination_lines.exists():
                messages.error(request, 'Ticket purchasing is currently disabled for this route.')
                return redirect('metro:buy_ticket')
            
            path, price = find_shortest_path(origin, destination)
            
            if not path:
                messages.error(request, 'No route found between the selected stations.')
                return redirect('metro:buy_ticket')
            
            if request.user.wallet_balance < price:
                messages.error(request, f'Insufficient balance. You need ₹{price:.2f}, but you have ₹{request.user.wallet_balance:.2f}.')
                return redirect('metro:wallet')
            
            if not request.user.email:
                messages.error(request, 'Please add an email address to your profile to purchase tickets.')
                return redirect('metro:profile')
            

            otp = create_otp(request.user, 'ticket_purchase')
            
            request.session['pending_origin_id'] = origin_id
            request.session['pending_destination_id'] = destination_id
            
            messages.info(request, f'OTP has been sent to your email ({request.user.email}). Please verify to complete the purchase.')
            return render(request, 'metro/verify_otp.html', {
                'origin': origin,
                'destination': destination,
                'price': price,
                'path': path,
            })
        
        except Station.DoesNotExist:
            messages.error(request, 'Invalid station selected.')
            return redirect('metro:buy_ticket')
    
    stations = Station.objects.all().order_by('name')
    context = {
        'stations': stations,
    }
    return render(request, 'metro/buy_ticket.html', context)


def find_shortest_path(origin, destination):

    if origin == destination:
        return [origin], Decimal('10.00')
    
    graph = {}
    station_objects = {s.id: s for s in Station.objects.prefetch_related('lines').all()}
    
    for station_id, station in station_objects.items():
        graph[station_id] = []
        
        for line in station.lines.filter(is_active=True):
            line_stations = list(line.stations.filter(is_active=True).order_by('id'))
            line_station_ids = [s.id for s in line_stations]
            
            if station_id in line_station_ids:
                idx = line_station_ids.index(station_id)
                if idx > 0:
                    prev_station_id = line_station_ids[idx - 1]
                    if prev_station_id not in graph[station_id]:
                        graph[station_id].append(prev_station_id)
                if idx < len(line_station_ids) - 1:
                    next_station_id = line_station_ids[idx + 1]
                    if next_station_id not in graph[station_id]:
                        graph[station_id].append(next_station_id)
    
    queue = deque([(origin.id, [origin.id])])
    visited = {origin.id}
    
    while queue:
        current_id, path = queue.popleft()
        
        for next_id in graph.get(current_id, []):
            if next_id == destination.id:
                full_path = path + [next_id]
                stations_path = [station_objects[sid] for sid in full_path]
                price = calculate_price(len(full_path) - 1)
                return stations_path, price
            
            if next_id not in visited:
                visited.add(next_id)
                queue.append((next_id, path + [next_id]))
    
    return None, Decimal('0.00')


def calculate_price(stations_crossed):
    base_fare = Decimal('10.00')  # ₹10 base fare
    per_station_fare = Decimal('5.00')  # ₹5 per station
    return base_fare + (stations_crossed * per_station_fare)


def get_transfer_instructions(path):
    if len(path) < 2:
        return []
    
    instructions = []
    current_line = None
    
    for i in range(len(path) - 1):
        current_station = path[i]
        next_station = path[i + 1]
        
        # Find common lines
        current_lines = set(current_station.lines.filter(is_active=True).values_list('id', flat=True))
        next_lines = set(next_station.lines.filter(is_active=True).values_list('id', flat=True))
        common_lines = current_lines.intersection(next_lines)
        
        if not common_lines:
            # Need to transfer
            if current_line:
                instructions.append(f"Transfer at {current_station.name}")
            # Find line for next segment
            for line_id in next_lines:
                line = MetroLine.objects.get(id=line_id)
                line_stations = list(line.stations.all().order_by('id'))
                station_ids = [s.id for s in line_stations]
                if current_station.id in station_ids and next_station.id in station_ids:
                    current_line = line_id
                    break
        else:
            if not current_line:
                current_line = list(common_lines)[0]
    
    return instructions


@login_required
def my_tickets(request):
    tickets = request.user.tickets.all().order_by('-purchase_date')
    
    context = {
        'tickets': tickets,
    }
    return render(request, 'metro/my_tickets.html', context)


@login_required
def profile(request):
    if request.method == 'POST':
        user = request.user
        user.first_name = request.POST.get('first_name', '')
        user.last_name = request.POST.get('last_name', '')
        user.email = request.POST.get('email', '')
        user.phone = request.POST.get('phone', '')
        user.save()
        messages.success(request, 'Profile updated successfully!')
        return redirect('metro:profile')
    
    return render(request, 'metro/profile.html')


@login_required
def wallet(request):
    transactions = request.user.transactions.all().order_by('-created_at')[:20]
    
    context = {
        'passenger': request.user,
        'transactions': transactions,
    }
    return render(request, 'metro/wallet.html', context)


@login_required
@require_http_methods(["POST"])
def add_money(request):
    try:
        amount = Decimal(request.POST.get('amount', '0'))
        if amount <= 0:
            messages.error(request, 'Amount must be greater than 0.')
            return redirect('metro:wallet')
        
        request.user.add_money(amount)
        
        WalletTransaction.objects.create(
            passenger=request.user,
            transaction_type='deposit',
            amount=amount,
            balance_after=request.user.wallet_balance,
            description=f'Wallet deposit of ₹{amount:.2f}'
        )
        
        messages.success(request, f'₹{amount:.2f} added to your wallet successfully!')
    except (ValueError, TypeError):
        messages.error(request, 'Invalid amount.')
    
    return redirect('metro:wallet')


@login_required
@user_passes_test(is_scanner)
def scanner_dashboard(request):
    """Ticket scanner dashboard."""
    today = timezone.now().date()
    today_scans = TicketScan.objects.filter(
        scanned_at__date=today,
        scanner_user=request.user
    ).count()
    
    context = {
        'today_scans': today_scans,
    }
    return render(request, 'metro/scanner_dashboard.html', context)


@login_required
@user_passes_test(is_scanner)
def scan_ticket(request):
    """Scan ticket view."""
    if request.method == 'POST':
        ticket_id = request.POST.get('ticket_id', '').strip()
        scan_type = request.POST.get('scan_type')
        station_id = request.POST.get('station_id')
        
        if not ticket_id or not scan_type or not station_id:
            messages.error(request, 'Please fill all fields.')
            return redirect('metro:scan_ticket')
        
        try:
            ticket = Ticket.objects.get(ticket_id=ticket_id)
            station = Station.objects.get(id=station_id)
            
            if scan_type == 'entry':
                success, message = ticket.scan_entry(station)
                if success:
                    TicketScan.objects.create(
                        ticket=ticket,
                        station=station,
                        scan_type='entry',
                        scanner_user=request.user
                    )
                    messages.success(request, message)
                else:
                    messages.error(request, message)
            elif scan_type == 'exit':
                success, message = ticket.scan_exit(station)
                if success:
                    TicketScan.objects.create(
                        ticket=ticket,
                        station=station,
                        scan_type='exit',
                        scanner_user=request.user
                    )
                    messages.success(request, message)
                else:
                    messages.error(request, message)
            else:
                messages.error(request, 'Invalid scan type.')
        
        except Ticket.DoesNotExist:
            messages.error(request, 'Ticket not found.')
        except Station.DoesNotExist:
            messages.error(request, 'Station not found.')
        
        return redirect('metro:scan_ticket')
    
    stations = Station.objects.all().order_by('name')
    context = {
        'stations': stations,
    }
    return render(request, 'metro/scan_ticket.html', context)


@login_required
@user_passes_test(is_scanner)
def create_offline_ticket(request):
    """Create offline ticket view."""
    if request.method == 'POST':
        passenger_id = request.POST.get('passenger_id')
        origin_id = request.POST.get('origin')
        destination_id = request.POST.get('destination')
        
        if not all([passenger_id, origin_id, destination_id]):
            messages.error(request, 'Please fill all fields.')
            return redirect('metro:create_offline_ticket')
        
        try:
            passenger = Passenger.objects.get(id=passenger_id)
            origin = Station.objects.get(id=origin_id)
            destination = Station.objects.get(id=destination_id)
            
            if origin == destination:
                messages.error(request, 'Origin and destination cannot be the same.')
                return redirect('metro:create_offline_ticket')
            
            path, price = find_shortest_path(origin, destination)
            
            if not path:
                messages.error(request, 'No route found.')
                return redirect('metro:create_offline_ticket')
            
            transfer_instructions = get_transfer_instructions(path)
            ticket = Ticket.objects.create(
                passenger=passenger,
                origin=origin,
                destination=destination,
                price=price,
                path=[s.id for s in path],
                transfer_instructions=transfer_instructions,
                is_offline_purchase=True,
                status='used'  
            )
            
            messages.success(request, f'Offline ticket created: {ticket.ticket_id}')
            return redirect('metro:scanner_dashboard')
        
        except Passenger.DoesNotExist:
            messages.error(request, 'Passenger not found.')
        except Station.DoesNotExist:
            messages.error(request, 'Invalid station.')
        
        return redirect('metro:create_offline_ticket')
    
    passengers = Passenger.objects.all().order_by('username')
    stations = Station.objects.all().order_by('name')
    context = {
        'passengers': passengers,
        'stations': stations,
    }
    return render(request, 'metro/create_offline_ticket.html', context)


@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    """Admin dashboard."""
    total_stations = Station.objects.count()
    total_lines = MetroLine.objects.count()
    total_tickets = Ticket.objects.count()
    total_passengers = Passenger.objects.count()
    
    today = timezone.now().date()
    today_tickets = Ticket.objects.filter(purchase_date__date=today).count()
    today_scans = TicketScan.objects.filter(scanned_at__date=today).count()
    
    context = {
        'total_stations': total_stations,
        'total_lines': total_lines,
        'total_tickets': total_tickets,
        'total_passengers': total_passengers,
        'today_tickets': today_tickets,
        'today_scans': today_scans,
    }
    return render(request, 'metro/admin_dashboard.html', context)


@login_required
@user_passes_test(is_admin)
def admin_stations(request):
    """Admin stations management."""
    stations = Station.objects.all().order_by('name')
    context = {
        'stations': stations,
    }
    return render(request, 'metro/admin_stations.html', context)


@login_required
@user_passes_test(is_admin)
def admin_add_station(request):
    """Add new station."""
    if request.method == 'POST':
        station_id = request.POST.get('station_id', '').strip().upper()
        name = request.POST.get('name', '').strip()
        line_ids = request.POST.getlist('lines')
        
        if not station_id or not name:
            messages.error(request, 'Station ID and name are required.')
            return redirect('metro:admin_add_station')
        
        if Station.objects.filter(id=station_id).exists():
            messages.error(request, 'Station ID already exists.')
            return redirect('metro:admin_add_station')
        
        station = Station.objects.create(id=station_id, name=name)
        if line_ids:
            station.lines.set(MetroLine.objects.filter(id__in=line_ids))
        
        messages.success(request, f'Station {name} added successfully!')
        return redirect('metro:admin_stations')
    
    lines = MetroLine.objects.all().order_by('name')
    context = {
        'lines': lines,
    }
    return render(request, 'metro/admin_add_station.html', context)


@login_required
@user_passes_test(is_admin)
def admin_lines(request):
    lines = MetroLine.objects.all().order_by('name')
    context = {
        'lines': lines,
    }
    return render(request, 'metro/admin_lines.html', context)


@login_required
@user_passes_test(is_admin)
def admin_add_line(request):
    """Add new metro line."""
    if request.method == 'POST':
        line_id = request.POST.get('line_id', '').strip().upper()
        name = request.POST.get('name', '').strip()
        color = request.POST.get('color', '#000000').strip()
        station_ids = request.POST.getlist('stations')
        
        if not line_id or not name:
            messages.error(request, 'Line ID and name are required.')
            return redirect('metro:admin_add_line')
        
        if MetroLine.objects.filter(id=line_id).exists():
            messages.error(request, 'Line ID already exists.')
            return redirect('metro:admin_add_line')
        
        line = MetroLine.objects.create(id=line_id, name=name, color=color)
        if station_ids:
            line.stations.set(Station.objects.filter(id__in=station_ids))
        
        messages.success(request, f'Line {name} added successfully!')
        return redirect('metro:admin_lines')
    
    stations = Station.objects.all().order_by('name')
    context = {
        'stations': stations,
    }
    return render(request, 'metro/admin_add_line.html', context)


@login_required
@user_passes_test(is_admin)
def admin_footfall(request):
    today = timezone.now().date()
    
    footfall_data = TicketScan.objects.filter(
        scanned_at__date=today
    ).values('station__name', 'station__id').annotate(
        entry_count=Count('id', filter=Q(scan_type='entry')),
        exit_count=Count('id', filter=Q(scan_type='exit')),
        total=Count('id')
    ).order_by('-total')
    
    seven_days_ago = today - timedelta(days=7)
    daily_footfall = TicketScan.objects.filter(
        scanned_at__date__gte=seven_days_ago
    ).extra(
        select={'day': 'date(scanned_at)'}
    ).values('day').annotate(
        count=Count('id')
    ).order_by('day')
    
    context = {
        'footfall_data': footfall_data,
        'daily_footfall': daily_footfall,
        'today': today,
    }
    return render(request, 'metro/admin_footfall.html', context)


@login_required
@user_passes_test(is_admin)
@require_http_methods(["POST"])
def toggle_line_status(request, line_id):
    """Toggle line active status or ticket purchasing."""
    line = get_object_or_404(MetroLine, id=line_id)
    action = request.POST.get('action')
    
    if action == 'toggle_active':
        line.is_active = not line.is_active
        line.save()
        messages.success(request, f'Line {line.name} is now {"active" if line.is_active else "inactive"}.')
    elif action == 'toggle_purchasing':
        line.ticket_purchasing_enabled = not line.ticket_purchasing_enabled
        line.save()
        messages.success(request, f'Ticket purchasing for {line.name} is now {"enabled" if line.ticket_purchasing_enabled else "disabled"}.')
    
    return redirect('metro:admin_lines')


@login_required
def verify_otp_view(request):
    """OTP verification view."""
    if request.method == 'POST':
        otp_code = request.POST.get('otp_code', '').strip()
        
        if not otp_code:
            messages.error(request, 'Please enter the OTP code.')
            return render(request, 'metro/verify_otp.html')
        
        is_valid, message = verify_otp(request.user, otp_code, 'ticket_purchase')
        
        if is_valid:
            return redirect('metro:buy_ticket')
        else:
            messages.error(request, message)
    
    origin_id = request.session.get('pending_origin_id')
    destination_id = request.session.get('pending_destination_id')
    
    if not origin_id or not destination_id:
        messages.error(request, 'No pending purchase. Please select stations again.')
        return redirect('metro:buy_ticket')
    
    try:
        origin = Station.objects.get(id=origin_id)
        destination = Station.objects.get(id=destination_id)
        path, price = find_shortest_path(origin, destination)
        
        context = {
            'origin': origin,
            'destination': destination,
            'price': price,
            'path': path,
        }
        return render(request, 'metro/verify_otp.html', context)
    except Station.DoesNotExist:
        messages.error(request, 'Invalid station.')
        return redirect('metro:buy_ticket')


@login_required
@require_http_methods(["POST"])
def resend_otp(request):
    """Resend OTP."""
    if not request.user.email:
        messages.error(request, 'Please add an email address to your profile.')
        return redirect('metro:profile')
    
    OTP.objects.filter(
        passenger=request.user,
        purpose='ticket_purchase',
        is_used=False
    ).update(is_used=True)
    
    otp = create_otp(request.user, 'ticket_purchase')
    
    messages.success(request, f'New OTP has been sent to your email ({request.user.email}).')
    return redirect('metro:verify_otp')


def health_check(request):
    """Health check endpoint for monitoring."""
    from django.db import connection
    from django.http import JsonResponse
    
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
        
        return JsonResponse({
            'status': 'healthy',
            'database': 'connected',
            'timestamp': timezone.now().isoformat()
        })
    except Exception as e:
        return JsonResponse({
            'status': 'unhealthy',
            'database': 'disconnected',
            'error': str(e),
            'timestamp': timezone.now().isoformat()
        }, status=503)

