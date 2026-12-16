from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.utils import timezone
from rest_framework.test import APITestCase

from .models import Field, Machine, Material, WorkOrder, WorkType

User = get_user_model()


class OrderFlowTests(APITestCase):
    def setUp(self):
        call_command("seed_demo")
        self.agro = User.objects.get(username="agro")
        self.boss = User.objects.get(username="boss")
        self.driver = User.objects.get(username="driver")
        self.payload = {
            "field": Field.objects.first().pk, "work_type": WorkType.objects.first().pk,
            "machine": Machine.objects.first().pk, "executor": self.driver.pk,
            "start_at": (timezone.now() + timedelta(days=1)).isoformat(),
            "end_at": (timezone.now() + timedelta(days=1, hours=5)).isoformat(),
            "items": [{"material": Material.objects.get(name="Аммиачная селитра").pk, "quantity": "1000"}],
        }

    def create_order(self):
        self.client.force_authenticate(self.agro)
        return self.client.post("/api/orders/", self.payload, format="json")

    def test_full_flow_writes_off_stock(self):
        r = self.create_order()
        self.assertEqual(r.status_code, 201, r.data)
        oid = r.data["id"]
        self.client.force_authenticate(self.boss)
        self.assertEqual(self.client.post(f"/api/orders/{oid}/approve/").status_code, 200)
        self.client.force_authenticate(self.driver)
        self.assertEqual(self.client.post(f"/api/orders/{oid}/start/").status_code, 200)
        self.assertEqual(self.client.post(f"/api/orders/{oid}/complete/").status_code, 200)
        self.assertEqual(Material.objects.get(name="Аммиачная селитра").stock, 19000)

    def test_machine_overlap_rejected(self):
        self.assertEqual(self.create_order().status_code, 201)
        self.assertEqual(self.create_order().status_code, 400)

    def test_norm_limit(self):
        self.payload["items"][0]["quantity"] = "999999"
        self.assertEqual(self.create_order().status_code, 400)

    def test_agronomist_cannot_approve(self):
        oid = self.create_order().data["id"]
        self.assertEqual(self.client.post(f"/api/orders/{oid}/approve/").status_code, 403)

    def test_reject_requires_comment_and_returns(self):
        oid = self.create_order().data["id"]
        self.client.force_authenticate(self.boss)
        self.assertEqual(self.client.post(f"/api/orders/{oid}/reject/").status_code, 400)
        self.assertEqual(self.client.post(f"/api/orders/{oid}/reject/", {"comment": "Уточнить норму"}).status_code, 200)
        self.assertEqual(WorkOrder.objects.get(pk=oid).status, "returned")
