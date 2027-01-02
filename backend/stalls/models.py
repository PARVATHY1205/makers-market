from django.conf import settings
from django.db import models
from django.db.models import Q


class Stall(models.Model):
    code = models.CharField(max_length=20, unique=True)
    zone = models.CharField(max_length=50)
    size = models.CharField(max_length=30)

    def __str__(self):
        return f"{self.code} ({self.zone} - {self.size})"

    @property
    def status(self):
        if self.reservations.filter(status=Reservation.Status.APPROVED).exists():
            return "reserved"
        if self.reservations.filter(status=Reservation.Status.PENDING).exists():
            return "pending"
        return "free"


class Reservation(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        APPROVED = "approved", "Approved"
        DECLINED = "declined", "Declined"

    stall = models.ForeignKey(Stall, on_delete=models.PROTECT, related_name="reservations")
    vendor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="reservations")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["stall"],
                condition=Q(status="approved"),
                name="one_approved_reservation_per_stall",
            ),
            models.UniqueConstraint(
                fields=["stall", "vendor"],
                condition=Q(status="pending"),
                name="one_pending_request_per_vendor_stall",
            ),
        ]

    def __str__(self):
        return f"{self.stall.code} - {self.vendor.username} ({self.status})"