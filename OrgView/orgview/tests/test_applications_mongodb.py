from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from django.core.files.uploadedfile import SimpleUploadedFile
from unittest.mock import patch
from bson import ObjectId
from pymongo.errors import PyMongoError
from datetime import timedelta
from io import BytesIO

from orgview.models import JobOpening, Department, Location
from django.contrib.auth import get_user_model

User = get_user_model()

class JobResponsesTest(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.staff_user = User.objects.create_user(
            username="recruiter",
            password="TestPassword123",
            is_staff=True
        )

        cls.department = Department.objects.create(name="Engineering")
        cls.location = Location.objects.create(city="Chennai", country="India")

        cls.job = JobOpening.objects.create(
            title="Software Developer",
            department=cls.department,
            location=cls.location,
            employment_type="full_time",
            work_mode="hybrid",
            positions=1,
            summary="Develop backend applications",
            description="Build and maintain REST APIs",
            min_experience_years=0,
            max_experience_years=3,
            status="open",
            closing_date=timezone.localdate() + timedelta(days=30)
        )

    def setUp(self):
        self.application_id = ObjectId()

        self.sample_application = {
            "_id": self.application_id,
            "job_id": self.job.id,
            "job_title": self.job.title,
            "candidate": {
                "name": "Arjun",
                "email": "arjun@example.com",
                "phone": "9876543210",
                "experience": 2.0
            },
            "education": [],
            "work_experience": [],
            "resume_path": f"resumes/{self.job.id}/test.pdf",
            "resume_original_name": "resume.pdf",
            "status": "submitted",
            "submitted_at": timezone.now()
        }

        self.valid_data = {
            "name": "Arjun",
            "email": "arjun@example.com",
            "phone": "9876543210",
            "current_company": "ABC Ltd",
            "experience": "2.0",

            "resume": SimpleUploadedFile(
                "resume.pdf",
                b"%PDF-1.4\nTest resume",
                content_type="application/pdf"
            ),

            "education-TOTAL_FORMS": "1",
            "education-INITIAL_FORMS": "0",
            "education-0-degree_type": "bachelors",
            "education-0-degree_name": "B.E.",
            "education-0-college_name": "ABC College",
            "education-0-joining_year": "2020",
            "education-0-graduation_year": "2024",
            "education-0-cgpa": "8.5",
            "education-0-cgpa_scale": "10",

            "work-TOTAL_FORMS": "0",
            "work-INITIAL_FORMS": "0"
        }

    # APPLICATION RETRIEVAL TESTS

    @patch("orgview.application_views.applications")
    def test_job_responses(self, mock_applications):

        self.client.force_login(self.staff_user)

        mock_applications.find.return_value.sort.return_value = [
            self.sample_application,
            {
                "_id": ObjectId(),
                "job_id": self.job.id,
                "candidate": {
                    "name": "Priya",
                    "email": "priya@example.com"
                }
            }
        ]

        response = self.client.get(
            reverse("job_responses", args=[self.job.id])
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["total"], 2)

        responses = response.context["responses"]
        names = [application["candidate"]["name"] for application in responses]

        self.assertEqual(names, ["Arjun", "Priya"])

        mock_applications.find.assert_called_once_with(
            {"job_id": self.job.id}
        )

        mock_applications.find.return_value.sort.assert_called_once_with(
            "submitted_at", -1
        )

    @patch("orgview.application_views.applications")
    def test_no_applications(self, mock_applications):
        self.client.force_login(self.staff_user)
        mock_applications.find.return_value.sort.return_value = []

        response = self.client.get(
            reverse("job_responses", args=[self.job.id])
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["total"], 0)
        self.assertEqual(response.context["responses"], [])

        mock_applications.find.assert_called_once_with(
            {"job_id": self.job.id}
        )

    @patch("orgview.application_views.applications")
    def test_job_not_found(self, mock_applications):
        self.client.force_login(self.staff_user)
        response = self.client.get(
            reverse("job_responses", args=[999999])
        )

        self.assertEqual(response.status_code, 404)
        mock_applications.find.assert_not_called()

    # APPLICATION SUBMISSION TESTS

    @patch("orgview.application_views.resume_storage")
    @patch("orgview.application_views.applications")
    def test_submit_application(self, mock_applications, mock_storage):

        self.client.force_login(self.staff_user)
        mock_applications.find_one.return_value = None
        mock_storage.save.return_value = self.sample_application["resume_path"]

        response = self.client.post(
            reverse("job_application", args=[self.job.id]),
            self.valid_data
        )

        self.assertEqual(response.status_code, 302)

        mock_storage.save.assert_called_once()
        mock_applications.insert_one.assert_called_once()

        inserted_data = mock_applications.insert_one.call_args.args[0]

        self.assertEqual(inserted_data["job_id"], self.job.id)
        self.assertEqual(inserted_data["candidate"]["name"], "Arjun")
        self.assertEqual(inserted_data["candidate"]["email"], "arjun@example.com")
        self.assertEqual(inserted_data["candidate"]["experience"], 2.0)
        self.assertEqual(inserted_data["status"], "submitted")
        self.assertEqual(len(inserted_data["education"]), 1)
        self.assertEqual(inserted_data["work_experience"], [])
        self.assertEqual(inserted_data["resume_path"], mock_storage.save.return_value)

    @patch("orgview.application_views.resume_storage")
    @patch("orgview.application_views.applications")
    def test_invalid_application(self, mock_applications, mock_storage):

        self.client.force_login(self.staff_user)
        self.valid_data["email"] = "invalid-email"

        response = self.client.post(
            reverse("job_application", args=[self.job.id]),
            self.valid_data
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("email", response.context["form"].errors)

        mock_storage.save.assert_not_called()
        mock_applications.insert_one.assert_not_called()

    @patch("orgview.application_views.resume_storage")
    @patch("orgview.application_views.applications")
    def test_closed_job_application(self, mock_applications, mock_storage):

        self.client.force_login(self.staff_user)
        self.job.status = "closed"
        self.job.save()

        response = self.client.post(
            reverse("job_application", args=[self.job.id]),
            self.valid_data
        )

        self.assertEqual(response.status_code, 404)

        mock_storage.save.assert_not_called()
        mock_applications.insert_one.assert_not_called()

    @patch("orgview.application_views.resume_storage")
    @patch("orgview.application_views.applications")
    def test_mongodb_failure(self, mock_applications, mock_storage):

        self.client.force_login(self.staff_user)
        mock_applications.find_one.return_value = None
        mock_storage.save.return_value = self.sample_application["resume_path"]

        mock_applications.insert_one.side_effect = PyMongoError(
            "Database unavailable"
        )

        response = self.client.post(
            reverse("job_application", args=[self.job.id]),
            self.valid_data
        )

        self.assertEqual(response.status_code, 200)

        self.assertIn(
            "Unable to confirm submission",
            str(response.context["form"].non_field_errors())
        )

        mock_applications.insert_one.assert_called_once()

    # RESUME DOWNLOAD TESTS

    @patch("orgview.application_views.applications")
    def test_missing_application(self, mock_applications):

        self.client.force_login(self.staff_user)
        mock_applications.find_one.return_value = None

        response = self.client.get(
            reverse("download_resume", args=[str(self.application_id)])
        )

        self.assertEqual(response.status_code, 404)

        mock_applications.find_one.assert_called_once_with(
            {"_id": self.application_id}
        )

    @patch("orgview.application_views.applications")
    def test_invalid_application_id(self, mock_applications):

        self.client.force_login(self.staff_user)
        response = self.client.get(
            reverse("download_resume", args=["invalid-id"])
        )

        self.assertEqual(response.status_code, 404)

        mock_applications.find_one.assert_not_called()

    @patch("orgview.application_views.resume_storage")
    @patch("orgview.application_views.applications")
    def test_missing_resume(self, mock_applications, mock_storage):

        self.client.force_login(self.staff_user)
        mock_applications.find_one.return_value = self.sample_application
        mock_storage.exists.return_value = False

        response = self.client.get(
            reverse("download_resume", args=[str(self.application_id)])
        )

        self.assertEqual(response.status_code, 404)

        mock_storage.exists.assert_called_once_with(
            self.sample_application["resume_path"]
        )

        mock_storage.open.assert_not_called()

    @patch("orgview.application_views.resume_storage")
    @patch("orgview.application_views.applications")
    def test_download_resume(self, mock_applications, mock_storage):

        self.client.force_login(self.staff_user)
        pdf_content = b"%PDF-1.4\nTest resume"

        mock_applications.find_one.return_value = self.sample_application
        mock_storage.exists.return_value = True
        mock_storage.open.return_value = BytesIO(pdf_content)

        response = self.client.get(
            reverse("download_resume", args=[str(self.application_id)])
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "application/pdf")
        self.assertIn("resume.pdf", response["Content-Disposition"])
        self.assertEqual(b"".join(response.streaming_content), pdf_content)

        mock_storage.open.assert_called_once_with(
            self.sample_application["resume_path"], "rb"
        )

    @patch("orgview.application_views.resume_storage")
    @patch("orgview.application_views.applications")
    def test_duplicate_application(self, mock_applications, mock_storage):

        self.client.force_login(self.staff_user)
        mock_applications.find_one.return_value = self.sample_application

        response = self.client.post(
            reverse("job_application", args=[self.job.id]),
            self.valid_data
        )

        self.assertEqual(response.status_code, 200)

        self.assertIn(
            "You have already applied for this job.",
            response.context["form"].errors["email"]
        )

        mock_applications.find_one.assert_called_once()

        mock_storage.save.assert_not_called()
        mock_applications.insert_one.assert_not_called()