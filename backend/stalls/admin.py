from django.contrib import admin
from .models import Stall, Reservation


@admin.register(Stall)
class StallAdmin(admin.ModelAdmin):
    list_display = ("code", "zone", "size", "status")
    search_fields = ("code", "zone")


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ("stall", "vendor", "status", "created_at")
    list_filter = ("status",)
    search_fields = ("stall__code", "vendor__username")
    