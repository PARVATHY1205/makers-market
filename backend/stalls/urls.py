from django.urls import path
from .views import (
    StallListCreateView,
    StallDetailView,
    ReservationListCreateView,
    ReservationDecideView,
    LogoutView,
)

urlpatterns = [
    path("stalls/", StallListCreateView.as_view(), name="stall-list"),
    path("stalls/<int:pk>/", StallDetailView.as_view(), name="stall-detail"),
    path("reservations/", ReservationListCreateView.as_view(), name="reservation-list"),
    path("reservations/<int:pk>/decide/", ReservationDecideView.as_view(), name="reservation-decide"),
    path("logout/", LogoutView.as_view(), name="api-logout"),
]