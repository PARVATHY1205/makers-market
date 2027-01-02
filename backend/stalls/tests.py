from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from .models import Stall, Reservation

User = get_user_model()

class MakersMarketTests(APITestCase):
    def setUp(self):
        self.vendor1 = User.objects.create_user(username="v1", password="Password123")
        self.vendor2 = User.objects.create_user(username="v2", password="Password123")
        self.staff = User.objects.create_user(username="staff1", password="Password123", is_staff=True)
        self.stall = Stall.objects.create(code="A-01", zone="North Hall", size="10x10 ft")

    def test_list_stalls_shows_saved_stall(self):
        self.client.force_authenticate(user=self.vendor1)
        response = self.client.get("/api/stalls/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data[0]["code"], "A-01")

    def test_vendor_cannot_approve_reservation(self):
        res = Reservation.objects.create(stall=self.stall, vendor=self.vendor1)
        self.client.force_authenticate(user=self.vendor2)
        response = self.client.post(f"/api/reservations/{res.id}/decide/", {"status": "approved"}, format="json")
        self.assertEqual(response.status_code, 403)

    def test_only_one_approved_reservation_per_stall(self):
        r1 = Reservation.objects.create(stall=self.stall, vendor=self.vendor1)
        r2 = Reservation.objects.create(stall=self.stall, vendor=self.vendor2)

        self.client.force_authenticate(user=self.staff)
        res1 = self.client.post(f"/api/reservations/{r1.id}/decide/", {"status": "approved"}, format="json")
        self.assertEqual(res1.status_code, 200)

        res2 = self.client.post(f"/api/reservations/{r2.id}/decide/", {"status": "approved"}, format="json")
        self.assertIn(res2.status_code, [400, 409])
        self.assertEqual(Reservation.objects.filter(stall=self.stall, status="approved").count(), 1)