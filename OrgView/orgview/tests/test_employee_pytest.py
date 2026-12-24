from unittest.mock import Mock

from orgview import application_views
from django.urls import reverse
def test_employee_name(employee):

    assert employee.name == "Arjun"


def test_employee_department(employee):

    assert employee.department.name == "Engineering"


def test_employee_location(employee):

    assert employee.location.city == "Chennai"


def test_employee_team(employee):

    assert employee.team.name == "Backend Engineering"

def test_employee_search(authenticated_client, employee):

    response = authenticated_client.get(
        reverse("emp_page"),
        {"search": "Arjun"}
    )

    assert response.status_code == 200

    assert len(response.context["employees"]) == 1

def test_employee_api(client, employee):

    response = client.get(
        f"/api/emp/{employee.id}/"
    )

    assert response.status_code == 200

    assert response.json()["name"] == "Arjun"

import pytest


@pytest.mark.parametrize(
    "search, expected_count",
    [
        ("Arjun", 1),
        ("arjun", 1),
        ("ARJUN", 1),
        ("arjun@example.com", 1),
        ("Nonexistent", 0),
        ("", 1)
    ]
)

def test_employee_search_parametrize(authenticated_client,client, employee, search, expected_count):

    response = authenticated_client.get(
        reverse("emp_page"),
        {"search": search}
    )
    assert response.status_code == 200
    assert len(response.context["employees"]) == expected_count


def test_mock_mongodb(monkeypatch):

    mock_collection = Mock()

    mock_collection.find_one.return_value = {
        "candidate": {
            "name": "Arjun"
        }
    }

    monkeypatch.setattr(
        application_views,
        "applications",
        mock_collection
    )

    result = application_views.applications.find_one(
        {"job_id": 1}
    )

    assert result["candidate"]["name"] == "Arjun"
