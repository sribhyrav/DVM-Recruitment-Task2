
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html
from .models import (
    Passenger, MetroLine, Station, StationConnection, 
    Ticket, TicketScan, WalletTransaction, OTP
)

# Customize admin site
admin.site.site_header = "Metro Ticket System Administration"
admin.site.site_title = "Metro Ticket Admin"
admin.site.index_title = "Welcome to Metro Ticket System Admin"


@admin.register(Passenger)
class PassengerAdmin(BaseUserAdmin):
    list_display = ['username', 'email', 'wallet_balance', 'is_staff', 'date_joined']
    list_filter = ['is_staff', 'is_superuser', 'date_joined']
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Metro System', {
            'fields': ('phone', 'wallet_balance')
        }),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Metro System', {
            'fields': ('phone', 'wallet_balance')
        }),
    )


@admin.register(MetroLine)
class MetroLineAdmin(admin.ModelAdmin):
    list_display = ['name', 'id', 'color_display', 'is_active', 'ticket_purchasing_enabled', 'station_count']
    list_filter = ['is_active', 'ticket_purchasing_enabled']
    search_fields = ['name', 'id']
    
    def color_display(self, obj):
        return format_html(
            '<span style="background-color: {}; padding: 5px 15px; border-radius: 3px;">{}</span>',
            obj.color,
            obj.color
        )
    color_display.short_description = 'Color'
    
    def station_count(self, obj):
        return obj.stations.count()
    station_count.short_description = 'Stations'


@admin.register(Station)
class StationAdmin(admin.ModelAdmin):
    list_display = ['name', 'id', 'is_transfer_station', 'line_count', 'created_at']
    list_filter = ['created_at']
    search_fields = ['name', 'id']
    filter_horizontal = ['lines']
    
    def is_transfer_station(self, obj):
        return obj.is_transfer_station()
    is_transfer_station.boolean = True
    is_transfer_station.short_description = 'Transfer Station'
    
    def line_count(self, obj):
        return obj.lines.count()
    line_count.short_description = 'Lines'


@admin.register(StationConnection)
class StationConnectionAdmin(admin.ModelAdmin):
    list_display = ['station1', 'station2', 'line']
    list_filter = ['line']
    search_fields = ['station1__name', 'station2__name']


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = [
        'ticket_id', 'passenger', 'origin', 'destination', 
        'price', 'status', 'purchase_date', 'entry_time', 'exit_time'
    ]
    list_filter = ['status', 'purchase_date', 'is_offline_purchase']
    search_fields = ['ticket_id', 'passenger__username', 'origin__name', 'destination__name']
    readonly_fields = ['ticket_id', 'purchase_date', 'entry_time', 'exit_time']
    date_hierarchy = 'purchase_date'


@admin.register(TicketScan)
class TicketScanAdmin(admin.ModelAdmin):
    list_display = ['ticket', 'station', 'scan_type', 'scanned_at', 'scanner_user']
    list_filter = ['scan_type', 'scanned_at', 'station']
    search_fields = ['ticket__ticket_id', 'station__name']
    date_hierarchy = 'scanned_at'


@admin.register(WalletTransaction)
class WalletTransactionAdmin(admin.ModelAdmin):
    list_display = ['passenger', 'transaction_type', 'amount', 'balance_after', 'created_at']
    list_filter = ['transaction_type', 'created_at']
    search_fields = ['passenger__username']
    readonly_fields = ['created_at']
    date_hierarchy = 'created_at'


@admin.register(OTP)
class OTPAdmin(admin.ModelAdmin):
    list_display = ['passenger', 'code', 'purpose', 'is_used', 'is_expired', 'created_at', 'expires_at']
    list_filter = ['purpose', 'is_used', 'created_at']
    search_fields = ['passenger__username', 'code']
    readonly_fields = ['created_at', 'expires_at']
    date_hierarchy = 'created_at'
    
    def is_expired(self, obj):
        return obj.is_expired()
    is_expired.boolean = True
    is_expired.short_description = 'Expired'
