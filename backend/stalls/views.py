from rest_framework import viewsets
from .models import Stall, Reservation
from .serializers import StallSerializer, ReservationSerializer


class StallViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Stall.objects.all()
    serializer_class = StallSerializer


class ReservationViewSet(viewsets.ModelViewSet):
    queryset = Reservation.objects.all()
    serializer_class = ReservationSerializer

    def perform_create(self, serializer):
        reservation = serializer.save()
        stall = reservation.stall
        if stall.status == 'AVAILABLE':
            stall.status = 'RESERVED'
            stall.save(update_fields=['status'])