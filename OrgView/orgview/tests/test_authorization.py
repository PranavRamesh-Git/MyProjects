from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from bson import ObjectId
from unittest.mock import patch

User = get_user_model()


class AuthorizationTest(TestCase):

    @classmethod
    def setUpTestData(cls):

        cls.user = User.objects.create_user(
            username="hr_user",
            password="TestPassword123"
        )

    def test_anonymous_employee_access(self):

        response = self.client.get(
            reverse("emp_page")
        )

        self.assertEqual(response.status_code, 302)


    def test_authenticated_employee_access(self):

        self.client.force_login(self.user)

        response = self.client.get(
            reverse("emp_page")
        )

        self.assertEqual(response.status_code, 200)


    @patch("orgview.application_views.applications")
    def test_anonymous_resume_access(self, mock_applications):

        application_id = ObjectId()

        response = self.client.get(
            reverse(
                "download_resume",
                args=[str(application_id)]
            )
        )

        self.assertEqual(response.status_code, 302)

        mock_applications.find_one.assert_not_called()


    @patch("orgview.application_views.applications")
    def test_authenticated_resume_access(self, mock_applications):

        self.client.force_login(self.user)

        application_id = ObjectId()

        mock_applications.find_one.return_value = None

        response = self.client.get(
            reverse(
                "download_resume",
                args=[str(application_id)]
            )
        )

        self.assertEqual(response.status_code, 404)

        mock_applications.find_one.assert_called_once_with(
            {"_id": application_id}
        )