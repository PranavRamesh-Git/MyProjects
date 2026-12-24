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
            username="testemployee",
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

    def test_employee_page_loads(self):

        response = self.client.get(
            reverse("emp_page")
        )

        self.assertEqual(response.status_code, 200)


    def test_employee_template(self):

        response = self.client.get(
            reverse("emp_page")
        )

        self.assertTemplateUsed(
            response,
            "orgview/home.html"
        )


    def test_all_employees_displayed(self):

        response = self.client.get(
            reverse("emp_page")
        )

        self.assertContains(response, "Arjun")
        self.assertContains(response, "Priya")



#reverse -> response = self.client.get("/") 
# instead of hardcoding -> self.client.get("/employees/") 
# we can write -> self.client.get(reverse("emp_page")) from django.urls import reverse