from datetime import date

from rest_framework.test import APITestCase
from rest_framework import status

from orgview.models import (
    Employee,
    Department,
    Location,
    JobRoles,
    Skill
)
from django.contrib.auth import get_user_model

User = get_user_model()

class EmployeeAPITest(APITestCase):

    @classmethod
    def setUpTestData(cls):

        cls.user = User.objects.create_user(
            username="apiuser",
            password="TestPassword123"
        )
        
        department = Department.objects.create(
            name="Engineering"
        )

        location = Location.objects.create(
            city="Chennai",
            country="India"
        )

        designation = JobRoles.objects.create(
            name="Software Developer"
        )

        cls.employee = Employee.objects.create(
            employee_code="EMP001",
            name="Arjun",
            email="arjun@example.com",
            department=department,
            location=location,
            designation=designation,
            joining_date=date(2024, 6, 1)
        )

        skill = Skill.objects.create(name="Python")

        cls.employee.skills.add(skill)

    def setUp(self):

        self.client.force_authenticate(user=self.user)

    def test_employee_api(self):

        response = self.client.get(
            f"/api/emp/{self.employee.id}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )


    def test_employee_json(self):
        response = self.client.get(
            f"/api/emp/{self.employee.id}/"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        data = response.json()

        self.assertEqual(data["name"], "Arjun")
        self.assertEqual(data["employee_code"], "EMP001")

    def test_nested_serializer(self):

        response = self.client.get(
            f"/api/emp/{self.employee.id}/"
        )

        data = response.json()

        self.assertEqual(
            data["department"]["name"],
            "Engineering"
        )

        self.assertEqual(
            data["location"]["city"],
            "Chennai"
        )

        self.assertEqual(
            data["designation"]["name"],
            "Software Developer"
        )



    def test_employee_skills(self):

        response = self.client.get(
            f"/api/emp/{self.employee.id}/"
        )

        data = response.json()


        skills = [skill["name"] for skill in data["skills"]]

        self.assertIn("Python", skills)
        self.assertEqual(len(skills), 1)

    def test_employee_not_found(self):

        response = self.client.get(
            "/api/emp/999999/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )