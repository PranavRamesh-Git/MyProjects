from django.test import TestCase

from orgview.forms import EmployeeForm

from orgview.models import (
    JobOpening,
    JobRoles,
    Department,
    Employee,
    Team,
    Skill,
    Location
)
from django.urls import reverse
from datetime import date
from django.contrib.auth import get_user_model

User = get_user_model()

class AnalyticsTest(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            username="hr_user",
            password="TestPassword123"
        )
        cls.engineering = Department.objects.create(
            name="Engineering"
        )

        cls.finance = Department.objects.create(
            name="Finance"
        )

        cls.chennai = Location.objects.create(
            city="Chennai",
            country="India"
        )

        cls.mumbai = Location.objects.create(
            city="Mumbai",
            country="India"
        )

        cls.designation = JobRoles.objects.create(
            name="Associate"
        )

        cls.emp1 = Employee.objects.create(
            employee_code="EMP001",
            name="Arjun",
            email="arjun@example.com",
            department=cls.engineering,
            location=cls.chennai,
            designation=cls.designation,
            joining_date=date(2022, 6, 1),
            is_active=True
        )

        cls.emp2 = Employee.objects.create(
            employee_code="EMP002",
            name="Priya",
            email="priya@example.com",
            department=cls.finance,
            location=cls.mumbai,
            designation=cls.designation,
            joining_date=date(2024, 6, 1),
            is_active=False
        )

    def setUp(self):
        self.client.force_login(self.user)

    def test_department_employee_counts(self):

        response = self.client.get(
            reverse("analytics_page")
        )

        self.assertEqual(response.status_code, 200)

        labels = response.context["empDeptLabels"]
        totals = response.context["empDeptTotal"]

        result = dict(zip(labels, totals))

        self.assertEqual(
            result,
            {
                "Engineering": 1,
                "Finance": 1
            }
        )

    def test_location_analytics(self):

        response = self.client.get(
            reverse("analytics_page"),
            {"location": self.chennai.id}
        )

        labels = response.context["empDeptLabels"]
        totals = response.context["empDeptTotal"]

        result = dict(zip(labels, totals))

        self.assertEqual(
            result,
            {"Engineering": 1}
        )


