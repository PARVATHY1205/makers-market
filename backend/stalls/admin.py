from django.contrib import admin
from .models import Stall, Reservation


@admin.register(Stall)
class StallAdmin(admin.ModelAdmin):
    list_display = ('stall_number', 'zone', 'size', 'price_per_day', 'has_power', 'row', 'column', 'status')
    list_filter = ('zone', 'size', 'status', 'has_power')
    search_fields = ('stall_number', 'zone')
    list_editable = ('status', 'price_per_day')


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ('business_name', 'vendor_name', 'stall', 'event_date', 'status', 'created_at')
    list_filter = ('status', 'event_date')
    search_fields = ('business_name', 'vendor_name', 'email', 'stall__stall_number')
    list_editable = ('status',)