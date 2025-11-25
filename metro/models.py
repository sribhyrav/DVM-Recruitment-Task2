
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator
from django.utils import timezone
import uuid


class Passenger(AbstractUser):
    phone = models.CharField(max_length=20, blank=True)
    wallet_balance = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        default=0.00,
        validators=[MinValueValidator(0)]
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Passenger'
        verbose_name_plural = 'Passengers'
    
    def __str__(self):
        return f"{self.username} ({self.email})"
    
    def add_money(self, amount):
        if amount > 0:
            self.wallet_balance += amount
            self.save()
            return True
        return False
    
    def deduct_money(self, amount):
        if amount > 0 and self.wallet_balance >= amount:
            self.wallet_balance -= amount
            self.save()
            return True
        return False


class MetroLine(models.Model):
    id = models.CharField(max_length=10, primary_key=True)
    name = models.CharField(max_length=100)
    color = models.CharField(max_length=7, help_text="Hex color code (e.g., #FF0000)")
    is_active = models.BooleanField(default=True, help_text="Line is operational")
    ticket_purchasing_enabled = models.BooleanField(
        default=True, 
        help_text="Allow ticket purchasing for this line"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Metro Line'
        verbose_name_plural = 'Metro Lines'
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} ({self.id})"


class Station(models.Model):
    id = models.CharField(max_length=10, primary_key=True)
    name = models.CharField(max_length=100)
    lines = models.ManyToManyField(MetroLine, related_name='stations')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Station'
        verbose_name_plural = 'Stations'
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} ({self.id})"
    
    def is_transfer_station(self):
        return self.lines.count() > 1
    
    def get_connected_stations(self):
        connected = set()
        for line in self.lines.all():
            line_stations = line.stations.all().order_by('id')
            station_ids = list(line_stations.values_list('id', flat=True))
            if self.id in station_ids:
                idx = station_ids.index(self.id)
                if idx > 0:
                    connected.add(station_ids[idx - 1])
                if idx < len(station_ids) - 1:
                    connected.add(station_ids[idx + 1])
        return Station.objects.filter(id__in=connected)


class StationConnection(models.Model):
    station1 = models.ForeignKey(
        Station, 
        on_delete=models.CASCADE, 
        related_name='connections_from'
    )
    station2 = models.ForeignKey(
        Station, 
        on_delete=models.CASCADE, 
        related_name='connections_to'
    )
    line = models.ForeignKey(
        MetroLine, 
        on_delete=models.CASCADE, 
        related_name='connections'
    )
    
    class Meta:
        unique_together = [['station1', 'station2', 'line']]
        verbose_name = 'Station Connection'
        verbose_name_plural = 'Station Connections'
    
    def __str__(self):
        return f"{self.station1.name} ↔ {self.station2.name} ({self.line.name})"


class Ticket(models.Model):
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('in_use', 'In Use'),
        ('used', 'Used'),
        ('expired', 'Expired'),
    ]
    
    ticket_id = models.CharField(max_length=20, unique=True, primary_key=True)
    passenger = models.ForeignKey(
        Passenger, 
        on_delete=models.CASCADE, 
        related_name='tickets'
    )
    origin = models.ForeignKey(
        Station, 
        on_delete=models.CASCADE, 
        related_name='tickets_from'
    )
    destination = models.ForeignKey(
        Station, 
        on_delete=models.CASCADE, 
        related_name='tickets_to'
    )
    price = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='active')
    path = models.JSONField(default=list, help_text="List of station IDs in the journey path")
    transfer_instructions = models.JSONField(
        default=list, 
        help_text="List of transfer instructions"
    )
    purchase_date = models.DateTimeField(auto_now_add=True)
    entry_station = models.ForeignKey(
        Station,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='entry_tickets',
        help_text="Station where ticket was scanned for entry"
    )
    entry_time = models.DateTimeField(null=True, blank=True)
    exit_station = models.ForeignKey(
        Station,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='exit_tickets',
        help_text="Station where ticket was scanned for exit"
    )
    exit_time = models.DateTimeField(null=True, blank=True)
    is_offline_purchase = models.BooleanField(
        default=False,
        help_text="Ticket purchased offline at station"
    )
    
    class Meta:
        verbose_name = 'Ticket'
        verbose_name_plural = 'Tickets'
        ordering = ['-purchase_date']
    
    def __str__(self):
        return f"Ticket {self.ticket_id}: {self.origin.name} → {self.destination.name}"
    
    def save(self, *args, **kwargs):
        if not self.ticket_id:
            self.ticket_id = f"TKT-{str(uuid.uuid4())[:8].upper()}"
        super().save(*args, **kwargs)
    
    def scan_entry(self, station):
        if self.status != 'active':
            return False, "Ticket is not active"
        if self.entry_time:
            return False, "Ticket already scanned for entry"
        
        self.entry_station = station
        self.entry_time = timezone.now()
        self.status = 'in_use'
        self.save()
        return True, "Entry successful"
    
    def scan_exit(self, station):
        if self.status != 'in_use':
            return False, "Ticket is not in use"
        if not self.entry_time:
            return False, "Ticket not scanned for entry"
        if self.exit_time:
            return False, "Ticket already scanned for exit"
        
        self.exit_station = station
        self.exit_time = timezone.now()
        self.status = 'used'
        self.save()
        return True, "Exit successful"
    
    def is_direct_journey(self):
        return len(self.transfer_instructions) == 0


class TicketScan(models.Model):
    SCAN_TYPE_CHOICES = [
        ('entry', 'Entry'),
        ('exit', 'Exit'),
    ]
    
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name='scans')
    station = models.ForeignKey(Station, on_delete=models.CASCADE, related_name='scans')
    scan_type = models.CharField(max_length=5, choices=SCAN_TYPE_CHOICES)
    scanned_at = models.DateTimeField(auto_now_add=True)
    scanner_user = models.ForeignKey(
        Passenger,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='scans_performed',
        help_text="User who performed the scan (ticket scanner)"
    )
    
    class Meta:
        verbose_name = 'Ticket Scan'
        verbose_name_plural = 'Ticket Scans'
        ordering = ['-scanned_at']
    
    def __str__(self):
        return f"{self.scan_type.upper()} scan at {self.station.name} - {self.scanned_at}"


class WalletTransaction(models.Model):
    TRANSACTION_TYPE_CHOICES = [
        ('deposit', 'Deposit'),
        ('withdrawal', 'Withdrawal'),
        ('ticket_purchase', 'Ticket Purchase'),
        ('refund', 'Refund'),
    ]
    
    passenger = models.ForeignKey(
        Passenger, 
        on_delete=models.CASCADE, 
        related_name='transactions'
    )
    transaction_type = models.CharField(max_length=20, choices=TRANSACTION_TYPE_CHOICES)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    balance_after = models.DecimalField(max_digits=10, decimal_places=2)
    ticket = models.ForeignKey(
        Ticket, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='transactions'
    )
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Wallet Transaction'
        verbose_name_plural = 'Wallet Transactions'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.transaction_type} - ₹{self.amount} - {self.passenger.username}"


class OTP(models.Model):
    passenger = models.ForeignKey(
        Passenger,
        on_delete=models.CASCADE,
        related_name='otps'
    )
    code = models.CharField(max_length=6)
    purpose = models.CharField(
        max_length=50,
        default='ticket_purchase',
        help_text="Purpose of OTP (e.g., ticket_purchase)"
    )
    is_used = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    
    class Meta:
        verbose_name = 'OTP'
        verbose_name_plural = 'OTPs'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['passenger', 'code', 'is_used']),
        ]
    
    def __str__(self):
        return f"OTP {self.code} for {self.passenger.username}"
    
    def is_expired(self):
        from django.utils import timezone
        return timezone.now() > self.expires_at
    
    def is_valid(self):
        return not self.is_used and not self.is_expired()

