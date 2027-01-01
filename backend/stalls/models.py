from django.db import models


class Stall(models.Model):
    SIZE_CHOICES = [
        ('SMALL', 'Small (6x6 ft)'),
        ('MEDIUM', 'Medium (10x10 ft)'),
        ('LARGE', 'Large (10x20 ft)'),
    ]

    STATUS_CHOICES = [
        ('AVAILABLE', 'Available'),
        ('RESERVED', 'Reserved'),
        ('BOOKED', 'Booked'),
        ('MAINTENANCE', 'Maintenance'),
    ]

    stall_number = models.CharField(max_length=10, unique=True)
    zone = models.CharField(max_length=50, default='Main Hall')
    size = models.CharField(max_length=10, choices=SIZE_CHOICES, default='MEDIUM')
    price_per_day = models.DecimalField(max_digits=8, decimal_places=2)
    has_power = models.BooleanField(default=False)
    row = models.PositiveIntegerField(help_text="Grid row position on the stall map")
    column = models.PositiveIntegerField(help_text="Grid column position on the stall map")
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='AVAILABLE')

    class Meta:
        ordering = ['row', 'column', 'stall_number']

    def __str__(self):
        return f"Stall {self.stall_number} ({self.get_status_display()})"


class Reservation(models.Model):
    BOOKING_STATUS = [
        ('PENDING', 'Pending Approval'),
        ('CONFIRMED', 'Confirmed'),
        ('CANCELLED', 'Cancelled'),
    ]

    stall = models.ForeignKey(Stall, on_delete=models.CASCADE, related_name='reservations')
    vendor_name = models.CharField(max_length=120)
    business_name = models.CharField(max_length=150)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    product_category = models.CharField(max_length=100)
    event_date = models.DateField()
    notes = models.TextField(blank=True)
    status = models.CharField(max_length=15, choices=BOOKING_STATUS, default='PENDING')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.business_name} -> Stall {self.stall.stall_number} ({self.event_date})"