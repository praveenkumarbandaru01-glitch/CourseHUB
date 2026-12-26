from django.core.management import call_command
from rest_framework.test import APITestCase

from accounts.models import User

from .models import Course


class CourseTests(APITestCase):
    def setUp(self):
        call_command("seed_courses", verbosity=0)
        self.student = User.objects.create_user("s@example.com", "Str0ng!Pass99", full_name="S")

    def test_public_catalog(self):
        response = self.client.get("/api/v1/courses/")
        self.assertEqual(response.data["count"], 12)

    def test_student_cannot_delete_course(self):
        self.client.force_authenticate(self.student)
        response = self.client.delete(f"/api/v1/courses/{Course.objects.first().id}/")
        self.assertEqual(response.status_code, 403)

    def test_student_profile(self):
        self.client.force_authenticate(self.student)
        response = self.client.patch("/api/v1/students/me/", {"college": "ABC"})
        self.assertEqual(response.data["college"], "ABC")

    def test_trainer_contact_is_private(self):
        User.objects.create_user("t@example.com", "Str0ng!Pass99", full_name="T", role="trainer")
        trainer = self.client.get("/api/v1/trainers/").data["results"][0]
        self.assertNotIn("email", trainer)
