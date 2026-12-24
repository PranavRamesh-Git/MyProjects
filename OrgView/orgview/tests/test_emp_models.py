from datetime import date

from django.test import TestCase

from orgview.models import Employee,Department,Location,Team,JobRoles,Skill
from django.db import IntegrityError, transaction


class EmployeeModelTest(TestCase):

    @classmethod
    def setUpTestData(cls):

        cls.department = Department.objects.create(name="Engineering")

        cls.location = Location.objects.create(city="Chennai",country="India")

        cls.designation = JobRoles.objects.create(name="Software Developer")

        cls.team = Team.objects.create(name="Backend Engineering",department=cls.department,location=cls.location)

        cls.skill = Skill.objects.create(name="Python")

        cls.employee = Employee.objects.create(
            employee_code="EMP001",
            name="Arjun",
            email="arjun@example.com",
            department=cls.department,
            location=cls.location,
            designation=cls.designation,
            team=cls.team,
            joining_date=date(2024, 6, 1),
            is_active=True
        )

        cls.employee.skills.add(cls.skill)


    def test_employee_created(self):

        self.assertEqual(self.employee.name, "Arjun")

        self.assertEqual(
            self.employee.employee_code,
            "EMP001"
        )

        self.assertTrue(self.employee.is_active)


    def test_employee_department(self):

        self.assertEqual(
            self.employee.department.name,
            "Engineering"
        )


    def test_employee_location(self):

        self.assertEqual(
            self.employee.location.city,
            "Chennai"
        )


    def test_employee_skills(self):

        self.assertIn(
            self.skill,
            self.employee.skills.all()
        )


    def test_employee_without_manager(self):

        self.assertIsNone(self.employee.manager)


    def test_employee_update(self):

        self.employee.name = "Arjun Kumar"
        self.employee.save()

        self.employee.refresh_from_db()

        self.assertEqual(
            self.employee.name,
            "Arjun Kumar"
        )


    def test_employee_delete(self):

        employee_id = self.employee.id

        self.employee.delete()

        self.assertFalse(
            Employee.objects.filter(
                id=employee_id
            ).exists()
        )

    def test_duplicate_employee_code(self):

        with self.assertRaises(IntegrityError):

            with transaction.atomic():

                Employee.objects.create(
                    employee_code="EMP001",
                    name="Another Employee",
                    email="another@example.com",
                    department=self.department,
                    location=self.location,
                    designation=self.designation,
                    joining_date=date(2025, 1, 1)
                )