from rest_framework.test import APITestCase

from .models import User


class AuthTests(APITestCase):
    data = {"email": "asha@example.com", "full_name": "Asha", "password": "Str0ng!Pass99"}

    def test_register_always_creates_student(self):
        response = self.client.post("/api/v1/auth/register/", {**self.data, "role": "admin"})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(User.objects.get().role, "student")

    def test_login_refresh_logout(self):
        User.objects.create_user(**self.data)
        login = self.client.post("/api/v1/auth/login/", self.data)
        self.assertEqual(login.status_code, 200)
        old = login.cookies["refresh_token"].value
        self.assertEqual(self.client.post("/api/v1/auth/refresh/").status_code, 200)
        self.client.post("/api/v1/auth/logout/")
        self.client.cookies["refresh_token"] = old
        self.assertEqual(self.client.post("/api/v1/auth/refresh/").status_code, 401)

    def test_me_requires_login(self):
        self.assertEqual(self.client.get("/api/v1/auth/me/").status_code, 401)
