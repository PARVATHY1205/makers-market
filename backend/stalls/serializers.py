from rest_framework import serializers
from .models import Stall, Reservation


class StallSerializer(serializers.ModelSerializer):
    status = serializers.ReadOnlyField()

    class Meta:
        model = Stall
        fields = ["id", "code", "zone", "size", "status"]


class ReservationSerializer(serializers.ModelSerializer):
    stall_code = serializers.CharField(source="stall.code", read_only=True)
    stall_zone = serializers.CharField(source="stall.zone", read_only=True)
    stall_size = serializers.CharField(source="stall.size", read_only=True)
    vendor_username = serializers.CharField(source="vendor.username", read_only=True)
    stall_id = serializers.PrimaryKeyRelatedField(
        queryset=Stall.objects.all(), source="stall", write_only=True
    )

    class Meta:
        model = Reservation
        fields = [
            "id",
            "stall_id",
            "stall",
            "stall_code",
            "stall_zone",
            "stall_size",
            "vendor",
            "vendor_username",
            "status",
            "created_at",
        ]
        read_only_fields = ["id", "stall", "vendor", "status", "created_at"]