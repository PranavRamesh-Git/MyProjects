from datetime import date

from django.test import TestCase
from django.urls import reverse

from orgview.models import (
    Employee,
    Department,
    Location,
    JobRoles
)
from django.contrib.auth import get_user_model

User = get_user_model()

class EmployeeListViewTest(TestCase):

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
    def test_employee_search(self):
        response = self.client.get(
            reverse("emp_page"),
            {"search": "Arjun"}
        )

        self.assertEqual(response.status_code, 200)

        employees = response.context["employees"]

        self.assertEqual(len(employees), 1)
        self.assertEqual(employees[0].name, "Arjun")


    def test_search_by_email(self):

        response = self.client.get(
            reverse("emp_page"),
            {"search": "priya@example.com"}
        )

        employees = response.context["employees"]

        self.assertEqual(len(employees), 1)
        self.assertEqual(employees[0].name, "Priya")


    def test_search_no_results(self):

        response = self.client.get(
            reverse("emp_page"),
            {"search": "Nonexistent"}
        )

        self.assertEqual(
            len(response.context["employees"]),
            0
        )


    def test_department_filter(self):

        response = self.client.get(
            reverse("emp_page"),
            {"department": self.engineering.id}
        )

        employees = response.context["employees"]

        self.assertEqual(len(employees), 1)

        self.assertEqual(
            employees[0].department,
            self.engineering
        )

    def test_location_filter(self):

        response = self.client.get(
            reverse("emp_page"),
            {"location": self.chennai.id}
        )

        employees = response.context["employees"]

        self.assertEqual(len(employees), 1)

        self.assertEqual(
            employees[0].location,
            self.chennai
        )

    def test_active_employees(self):

        response = self.client.get(
            reverse("emp_page"),
            {"status": "active"}
        )

        employees = response.context["employees"]

        self.assertEqual(len(employees), 1)
        self.assertTrue(employees[0].is_active)

    def test_inactive_employees(self):

        response = self.client.get(
            reverse("emp_page"),
            {"status": "inactive"}
        )

        employees = response.context["employees"]

        self.assertEqual(len(employees), 1)
        self.assertFalse(employees[0].is_active)

    def test_combined_filters(self):

        response = self.client.get(
            reverse("emp_page"),
            {
                "department": self.engineering.id,
                "location": self.chennai.id,
                "status": "active"
            }
        )

        employees = response.context["employees"]

        self.assertEqual(len(employees), 1)
        self.assertEqual(employees[0].name, "Arjun")

    def test_invalid_department_filter(self):

        response = self.client.get(
            reverse("emp_page"),
            {"department": "invalid"}
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            len(response.context["employees"]),
            2
        )

    def test_name_ascending(self):

        response = self.client.get(
            reverse("emp_page"),
            {"sort": "name"}
        )

        names = [
            emp.name
            for emp in response.context["employees"]
        ]

        self.assertEqual(names, ["Arjun", "Priya"])

    def test_name_descending(self):

        response = self.client.get(
            reverse("emp_page"),
            {"sort": "-name"}
        )

        names = [
            emp.name
            for emp in response.context["employees"]
        ]

        self.assertEqual(names, ["Priya", "Arjun"])