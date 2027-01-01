from rest_framework import serializers
from .models import Stall, Reservation


class StallSerializer(serializers.ModelSerializer):
    class Meta:
        model = Stall
        fields = '__all__'


class ReservationSerializer(serializers.ModelSerializer):
    stall_number = serializers.CharField(source='stall.stall_number', read_only=True)

    class Meta:
        model = Reservation
        fields = [
            'id',
            'stall',
            'stall_number',
            'vendor_name',
            'business_name',
            'email',
            'phone',
            'product_category',
            'event_date',
            'notes',
            'status',
            'created_at',
        ]
        read_only_fields = ['status', 'created_at']

    def validate(self, data):
        stall = data['stall']
        event_date = data['event_date']

        if stall.status == 'MAINTENANCE':
            raise serializers.ValidationError("This stall is currently under maintenance.")

        already_taken = Reservation.objects.filter(
            stall=stall,
            event_date=event_date,
            status__in=['PENDING', 'CONFIRMED']
        ).exists()

        if already_taken:
            raise serializers.ValidationError(
                f"Stall {stall.stall_number} is already reserved or booked for {event_date}."
            )

        return data