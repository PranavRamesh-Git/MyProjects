import pytest

from datetime import date

from orgview.models import (
    Employee,
    Department,
    Location,
    JobRoles,
    Team
)

@pytest.fixture
def authenticated_client(client, django_user_model):

    user = django_user_model.objects.create_user(
        username="testemployee",
        password="TestPassword123"
    )

    client.force_login(user)

    return client

    
@pytest.fixture
def department(db):

    return Department.objects.create(
        name="Engineering"
    )


@pytest.fixture
def location(db):

    return Location.objects.create(
        city="Chennai",
        country="India"
    )


@pytest.fixture
def jobrole(db):

    return JobRoles.objects.create(
        name="Software Developer"
    )


@pytest.fixture
def team(db, department, location):

    return Team.objects.create(
        name="Backend Engineering",
        department=department,
        location=location
    )


@pytest.fixture
def employee(db, department, location, jobrole, team):

    return Employee.objects.create(
        employee_code="EMP001",
        name="Arjun",
        email="arjun@example.com",
        department=department,
        location=location,
        designation=jobrole,
        team=team,
        joining_date=date(2024, 6, 1),
        is_active=True
    )