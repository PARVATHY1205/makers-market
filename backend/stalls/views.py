from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404
from rest_framework import generics, permissions, status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Stall, Reservation
from .serializers import StallSerializer, ReservationSerializer


class IsAdminOrReadOnly(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return bool(request.user and request.user.is_staff)


class StallListCreateView(generics.ListCreateAPIView):
    queryset = Stall.objects.all().order_by("code")
    serializer_class = StallSerializer
    permission_classes = [IsAdminOrReadOnly]


class StallDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Stall.objects.all()
    serializer_class = StallSerializer
    permission_classes = [IsAdminOrReadOnly]


class ReservationListCreateView(generics.ListCreateAPIView):
    serializer_class = ReservationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        qs = Reservation.objects.select_related("stall", "vendor").order_by("-created_at")
        if self.request.user.is_staff:
            return qs
        return qs.filter(vendor=self.request.user)

    def perform_create(self, serializer):
        stall = serializer.validated_data["stall"]
        if Reservation.objects.filter(stall=stall, status=Reservation.Status.APPROVED).exists():
            raise ValidationError("This stall is already reserved.")
        try:
            serializer.save(vendor=self.request.user, status=Reservation.Status.PENDING)
        except IntegrityError:
            raise ValidationError("You already have a pending request for this stall.")


class ReservationDecideView(APIView):
    permission_classes = [permissions.IsAdminUser]

    def post(self, request, pk):
        decision = request.data.get("status")
        if decision not in [Reservation.Status.APPROVED, Reservation.Status.DECLINED]:
            return Response(
                {"detail": "Status must be 'approved' or 'declined'."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        with transaction.atomic():
            reservation = get_object_or_404(
                Reservation.objects.select_related("stall"), pk=pk
            )
            stall = get_object_or_404(
                Stall.objects.select_for_update(), pk=reservation.stall_id
            )

            if reservation.status != Reservation.Status.PENDING:
                return Response(
                    {"detail": "This request has already been decided."},
                    status=status.HTTP_409_CONFLICT,
                )

            if decision == Reservation.Status.APPROVED:
                if Reservation.objects.filter(
                    stall=stall, status=Reservation.Status.APPROVED
                ).exists():
                    return Response(
                        {"detail": "This stall already has an approved reservation."},
                        status=status.HTTP_409_CONFLICT,
                    )
                reservation.status = Reservation.Status.APPROVED
                reservation.save(update_fields=["status"])
                Reservation.objects.filter(
                    stall=stall, status=Reservation.Status.PENDING
                ).exclude(pk=reservation.pk).update(status=Reservation.Status.DECLINED)
            else:
                reservation.status = Reservation.Status.DECLINED
                reservation.save(update_fields=["status"])

        return Response(
            {
                "reservation": ReservationSerializer(reservation).data,
                "stall": StallSerializer(stall).data,
            },
            status=status.HTTP_200_OK,
        )


class LogoutView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        if request.auth:
            request.auth.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
    