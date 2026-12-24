from rest_framework import serializers
from .models import Employee, Department, Location, Skill,JobRoles,JobOpening,Team


class DepartmentSerializer(serializers.ModelSerializer):

    class Meta:
        model = Department
        fields = ["id", "name"]


class TeamSerializer(serializers.ModelSerializer):
    class Meta:
        model = Team
        fields = ["id","name","department","location"]


class JobRolesSerializer(serializers.ModelSerializer):
    class Meta:
        model = JobRoles
        fields = ["id","name"]



class LocationSerializer(serializers.ModelSerializer):

    class Meta:
        model = Location
        fields = ["id", "city", "country"]


class SkillSerializer(serializers.ModelSerializer):

    class Meta:
        model = Skill
        fields = ["id", "name"]


class ManagerSerializer(serializers.ModelSerializer):

    class Meta:
        model = Employee
        fields = ["id", "employee_code", "name"]


class EmployeeSerializer(serializers.ModelSerializer):

    department = DepartmentSerializer(read_only=True)
    team = TeamSerializer(read_only=True)
    designation = JobRolesSerializer(read_only=True)
    location = LocationSerializer(read_only=True)
    manager = ManagerSerializer(read_only=True)
    skills = SkillSerializer(many=True, read_only=True)

    class Meta:
        model = Employee

        fields = [
            "id",
            "employee_code",
            "name",
            "email",
            "department",
            "team",
            "location",
            "designation",
            "manager",
            "joining_date",
            "skills",
            "is_active"
        ]


class JobOpeningsSerializer(serializers.ModelSerializer):

    department = DepartmentSerializer(read_only=True)
    team = TeamSerializer(read_only=True)
    job_role = JobRolesSerializer(read_only=True)
    location = LocationSerializer(read_only=True)

    skills = SkillSerializer(many=True, read_only=True)

    preferred_skills = SkillSerializer(
        many=True,
        read_only=True
    )

    class Meta:

        model = JobOpening

        fields = [
            "id",
            "title",
            "job_role",
            "department",
            "team",
            "location",
            "employment_type",
            "work_mode",
            "positions",
            "summary",
            "description",
            "responsibilities",
            "basic_qualifications",
            "preferred_qualifications",
            "skills",
            "preferred_skills",
            "min_experience_years",
            "max_experience_years",
            "salary_min",
            "salary_max",
            "salary_currency",
            "posted_date",
            "closing_date",
            "status"
        ]