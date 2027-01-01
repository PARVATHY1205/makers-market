from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import StallViewSet, ReservationViewSet

router = DefaultRouter()
router.register(r'stalls', StallViewSet, basename='stall')
router.register(r'reservations', ReservationViewSet, basename='reservation')

urlpatterns = [
    path('', include(router.urls)),
]
