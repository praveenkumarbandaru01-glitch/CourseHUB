from django.core.management import call_command
from rest_framework.test import APITestCase

from accounts.models import User

from .models import Batch


class EnrollmentTests(APITestCase):
    def setUp(self):
        call_command("seed_courses", verbosity=0)
        self.batch = Batch.objects.first()
        self.batch.capacity = 1
        self.batch.save()
        self.admin = User.objects.create_superuser("a@example.com", "Str0ng!Pass99", full_name="A")
        self.one, self.two = [User.objects.create_user(f"{n}@example.com", "Str0ng!Pass99", full_name=n)
                              for n in ("one", "two")]

    def apply(self, user):
        self.client.force_authenticate(user)
        return self.client.post("/api/v1/enrollments/", {"batch": self.batch.id})

    def approve(self, pk, user):
        self.client.force_authenticate(user)
        return self.client.post(f"/api/v1/enrollments/{pk}/approve/")

    def test_duplicate_is_blocked(self):
        self.assertEqual(self.apply(self.one).status_code, 201)
        self.assertEqual(self.apply(self.one).status_code, 400)

    def test_approval_and_capacity(self):
        first, second = self.apply(self.one).data["id"], self.apply(self.two).data["id"]
        self.assertEqual(self.approve(first, self.one).status_code, 403)
        self.assertEqual(self.approve(first, self.admin).status_code, 200)
        self.assertEqual(self.approve(second, self.admin).status_code, 400)

    def test_students_see_only_their_own(self):
        pk = self.apply(self.one).data["id"]
        self.client.force_authenticate(self.two)
        self.assertEqual(self.client.get(f"/api/v1/enrollments/{pk}/").status_code, 404)
