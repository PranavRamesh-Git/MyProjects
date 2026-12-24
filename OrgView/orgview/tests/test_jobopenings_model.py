from datetime import timedelta

from django.test import TestCase
from django.db import IntegrityError, transaction
from django.utils import timezone

from orgview.models import (
    JobOpening,
    JobRoles,
    Department,
    Employee,
    Team,
    Skill,
    Location
)


class JobOpeningTest(TestCase):

    @classmethod
    def setUpTestData(cls):

        cls.department = Department.objects.create(
            name="Marketing"
        )

        cls.jobrole = JobRoles.objects.create(
            name="Marketing Associate"
        )

        cls.location = Location.objects.create(
            city="Bengaluru",
            country="India"
        )

        cls.team = Team.objects.create(
            name="Growth Marketing",
            department=cls.department,
            location=cls.location
        )

        cls.skill1 = Skill.objects.create(
            name="Content Writing"
        )

        cls.skill2 = Skill.objects.create(
            name="Google Analytics"
        )

        cls.skill3 = Skill.objects.create(
            name="Power BI"
        )

        cls.jobopening = JobOpening.objects.create(
            title="Marketing Associate",
            job_role=cls.jobrole,
            department=cls.department,
            team=cls.team,
            location=cls.location,
            employment_type="full_time",
            work_mode="hybrid",
            positions=2,

            summary="Help plan and run marketing campaigns.",

            description="Coordinate marketing campaigns across email, social media and events.",

            responsibilities=[
                "Coordinate marketing campaigns",
                "Write and edit campaign copy",
                "Track campaign performance",
                "Manage the marketing calendar",
                "Support webinars and community events"
            ],

            basic_qualifications=[
                "Bachelor's degree in Marketing",
                "0–2 years of marketing experience",
                "Strong writing skills",
                "Organised and detail-oriented"
            ],

            min_experience_years=1,
            max_experience_years=4,

            closing_date=timezone.localdate() + timedelta(days=30),

            status="open"
        )

        cls.jobopening.skills.add(cls.skill1)

        cls.jobopening.preferred_skills.add(
            cls.skill2,
            cls.skill3
        )


    def test_job_opening_created(self):

        self.assertEqual(
            self.jobopening.title,
            "Marketing Associate"
        )

        self.assertEqual(
            self.jobopening.status,
            "open"
        )

        self.assertEqual(
            self.jobopening.positions,
            2
        )    


    def test_job_opening_relationships(self):

        self.assertEqual(
            self.jobopening.department,
            self.department
        )

        self.assertEqual(
            self.jobopening.location,
            self.location
        )

        self.assertEqual(
            self.jobopening.team,
            self.team
        )

        self.assertEqual(
            self.jobopening.job_role,
            self.jobrole
        )

    def test_required_skills(self):

        self.assertIn(
            self.skill1,
            self.jobopening.skills.all()
        )

        self.assertEqual(
            self.jobopening.skills.count(),
            1
        )


    def test_preferred_skills(self):

        self.assertIn(
            self.skill2,
            self.jobopening.preferred_skills.all()
        )

        self.assertIn(
            self.skill3,
            self.jobopening.preferred_skills.all()
        )

        self.assertEqual(
            self.jobopening.preferred_skills.count(),
            2
        )

    def test_responsibilities(self):

        self.jobopening.refresh_from_db()

        self.assertIsInstance(
            self.jobopening.responsibilities,
            list
        )

        self.assertIn(
            "Track campaign performance",
            self.jobopening.responsibilities
        )

        self.assertEqual(
            len(self.jobopening.responsibilities),
            5
        )

    def test_update_job_status(self):

        self.jobopening.status = "closed"

        self.jobopening.save()

        self.jobopening.refresh_from_db()

        self.assertEqual(
            self.jobopening.status,
            "closed"
        )


    def test_delete_job_opening(self):

        job_id = self.jobopening.id

        self.jobopening.delete()

        self.assertFalse(
            JobOpening.objects.filter(
                id=job_id
            ).exists()
        )

    def test_invalid_experience_range(self):

        with self.assertRaises(IntegrityError):

            with transaction.atomic():

                self.jobopening.min_experience_years = 5

                self.jobopening.max_experience_years = 2

                self.jobopening.save()

    def test_invalid_positions(self):

        with self.assertRaises(IntegrityError):

            with transaction.atomic():

                self.jobopening.positions = 0

                self.jobopening.save()

    def test_invalid_closing_date(self):

        with self.assertRaises(IntegrityError):

            with transaction.atomic():

                self.jobopening.closing_date = (
                    self.jobopening.posted_date
                    - timedelta(days=1)
                )

                self.jobopening.save()

    def test_invalid_salary_range(self):

        with self.assertRaises(IntegrityError):

            with transaction.atomic():

                self.jobopening.salary_min = 1000000

                self.jobopening.salary_max = 500000

                self.jobopening.save()