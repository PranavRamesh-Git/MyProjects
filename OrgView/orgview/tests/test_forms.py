from datetime import date
from django.test import TestCase
from django.urls import reverse
from orgview.forms import EmployeeForm
from orgview.models import JobRoles, Department, Employee, Location
from django.contrib.auth import get_user_model

User = get_user_model()


class EmployeeFormTest(TestCase):

    @classmethod
    def setUpTestData(cls):

        cls.user = User.objects.create_user(
            username="testemployee",
            password="TestPassword123"
        )


        cls.engineering = Department.objects.create(name="Engineering")
        cls.chennai = Location.objects.create(city="Chennai", country="India")
        cls.designation = JobRoles.objects.create(name="Associate")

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

    def setUp(self):
        self.client.force_login(self.user)
        self.valid_data = {
            "employee_code": "EMP003",
            "name": "Rahul",
            "email": "rahul@example.com",
            "department": self.engineering.id,
            "location": self.chennai.id,
            "designation": self.designation.id,
            "joining_date": "2024-06-01",
            "is_active": True
        }

    # FORM VALIDATION TESTS

    def test_valid_employee_form(self):
        form = EmployeeForm(data=self.valid_data)
        self.assertTrue(form.is_valid(), form.errors)

    def test_missing_required_fields(self):
        form = EmployeeForm(data={})
        self.assertFalse(form.is_valid())
        self.assertIn("name", form.errors)
        self.assertIn("email", form.errors)

    def test_invalid_email(self):
        self.valid_data["email"] = "invalid-email"
        form = EmployeeForm(data=self.valid_data)
        self.assertFalse(form.is_valid())
        self.assertIn("email", form.errors)

    def test_duplicate_employee_code(self):
        self.valid_data["employee_code"] = "EMP001"
        form = EmployeeForm(data=self.valid_data)
        self.assertFalse(form.is_valid())
        self.assertIn("employee_code", form.errors)

    def test_duplicate_email(self):
        self.valid_data["email"] = "arjun@example.com"
        form = EmployeeForm(data=self.valid_data)
        self.assertFalse(form.is_valid())
        self.assertIn("email", form.errors)

    # CRUD VIEW TESTS

    def test_create_employee(self):
        response = self.client.post(
            reverse("employee_add"),
            self.valid_data
        )

        self.assertRedirects(response,reverse("emp_page"))        
        self.assertTrue(
            Employee.objects.filter(employee_code="EMP003").exists()
        )

    def test_update_employee(self):
        data = {
            "employee_code": self.emp1.employee_code,
            "name": "Arjun Kumar",
            "email": self.emp1.email,
            "department": self.engineering.id,
            "location": self.chennai.id,
            "designation": self.designation.id,
            "joining_date": "2022-06-01",
            "is_active": True
        }

        response = self.client.post(
            reverse("employee_edit", args=[self.emp1.id]),
            data
        )

        self.assertRedirects(response,reverse("emp_page")) 
        self.emp1.refresh_from_db()
        self.assertEqual(self.emp1.name, "Arjun Kumar")

    def test_delete_employee(self):
        employee_id = self.emp1.id

        response = self.client.post(
            reverse("employee_delete", args=[employee_id])
        )

        self.assertRedirects(response,reverse("emp_page")) 
        self.assertFalse(
            Employee.objects.filter(id=employee_id).exists()
        )

    def test_create_invalid_employee(self):
        self.valid_data["email"] = "invalid-email"

        response = self.client.post(
            reverse("employee_add"),
            self.valid_data
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("email", response.context["form"].errors)

        self.assertFalse(
            Employee.objects.filter(employee_code="EMP003").exists()
        )