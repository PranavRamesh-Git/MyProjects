from django.test import TestCase
from django.contrib.auth import get_user_model

User = get_user_model()


class AuthenticationTest(TestCase):

    @classmethod
    def setUpTestData(cls):

        cls.user = User.objects.create_user(
            username="employee",
            password="TestPassword123"
        )

        cls.staff = User.objects.create_user(
            username="recruiter",
            password="TestPassword123",
            is_staff=True
        )

    def test_valid_login(self):

        logged_in = self.client.login(
            username="employee",
            password="TestPassword123"
        )

        self.assertTrue(logged_in)

    def test_invalid_password(self):

        logged_in = self.client.login(
            username="employee",
            password="wrongpassword"
        )

        self.assertFalse(logged_in)

    def test_nonexistent_user(self):

        logged_in = self.client.login(
            username="nonexistent",
            password="TestPassword123"
        )

        self.assertFalse(logged_in)

    def test_logout(self):

        self.client.force_login(self.user)

        self.client.logout()

        self.assertNotIn(
            "_auth_user_id",
            self.client.session
        )