from django.contrib.auth.models import User
from rest_framework.test import APITestCase


class AccountsAndHealthTests(APITestCase):
    def test_register_login_and_me(self):
        reg = self.client.post(
            "/api/auth/register/",
            {
                "username": "alice",
                "email": "ALICE@example.com",
                "password": "StrongPassword123!",
                "first_name": "Alice",
                "last_name": "Tester",
            },
            format="json",
        )
        self.assertEqual(reg.status_code, 201)

        dup = self.client.post(
            "/api/auth/register/",
            {
                "username": "alice2",
                "email": "alice@example.com",
                "password": "StrongPassword123!",
            },
            format="json",
        )
        self.assertEqual(dup.status_code, 400)

        login = self.client.post(
            "/api/auth/login/",
            {"username": "alice", "password": "StrongPassword123!"},
            format="json",
        )
        self.assertEqual(login.status_code, 200)
        self.assertIn("access", login.data)
        self.assertIn("refresh", login.data)

        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {login.data['access']}")
        me = self.client.get("/api/auth/me/")
        self.assertEqual(me.status_code, 200)
        self.assertEqual(me.data["role"], "user")

    def test_refresh_rotation_blacklists_previous_token(self):
        User.objects.create_user(username="bob", email="bob@example.com", password="StrongPassword123!")
        login = self.client.post(
            "/api/auth/login/",
            {"username": "bob", "password": "StrongPassword123!"},
            format="json",
        )
        old_refresh = login.data["refresh"]

        refreshed = self.client.post("/api/auth/token/refresh/", {"refresh": old_refresh}, format="json")
        self.assertEqual(refreshed.status_code, 200)
        self.assertIn("access", refreshed.data)
        self.assertNotEqual(refreshed.data["refresh"], old_refresh)

        reuse = self.client.post("/api/auth/token/refresh/", {"refresh": old_refresh}, format="json")
        self.assertEqual(reuse.status_code, 401)

    def test_logout_blacklists_refresh_token(self):
        User.objects.create_user(username="carol", email="carol@example.com", password="StrongPassword123!")
        login = self.client.post(
            "/api/auth/login/",
            {"username": "carol", "password": "StrongPassword123!"},
            format="json",
        )
        refresh = login.data["refresh"]

        logout_res = self.client.post("/api/auth/logout/", {"refresh": refresh}, format="json")
        self.assertEqual(logout_res.status_code, 200)

        refresh_after = self.client.post("/api/auth/token/refresh/", {"refresh": refresh}, format="json")
        self.assertEqual(refresh_after.status_code, 401)

        bad_logout = self.client.post("/api/auth/logout/", {"refresh": "not-a-valid-token"}, format="json")
        self.assertEqual(bad_logout.status_code, 400)

    def test_health_endpoint(self):
        res = self.client.get("/api/health/")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json(), {"status": "ok", "database": "connected"})
