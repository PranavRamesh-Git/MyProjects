from django import forms
from .models import Employee,JobOpening,Team,Manager




class EmployeeForm(forms.ModelForm):

    class Meta:

        model = Employee

        fields = [
            "employee_code",
            "name",
            "email",
            "department",
            "designation",
            "team",
            "location",
            "manager",
            "joining_date",
            "skills",
            "is_active"
        ]

        widgets = {
            "joining_date": forms.DateInput(
                format="%Y-%m-%d",
                attrs={"type": "date"}
            ),

            "skills": forms.CheckboxSelectMultiple()
        }


class ListInput(forms.Widget):

    template_name = "orgview/list_field.html"

    def value_from_datadict(self, data, files, name):

        return data.getlist(name)

    def format_value(self, value):

        return value or []


class ListField(forms.Field):

    widget = ListInput

    def to_python(self, value):

        return [line.strip() for line in (value or []) if line.strip()]
    

class JobOpeningForm(forms.ModelForm):

    responsibilities = ListField(required=False,label="Responsibilities")

    basic_qualifications = ListField(required=False,label="Basic Qualifications")

    preferred_qualifications = ListField(required=False,label="Preferred Qualifications")

    class Meta:

        model = JobOpening

        fields = [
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

        widgets = {

            "description": forms.Textarea(
                attrs={"rows": 5}
            ),

            "summary": forms.Textarea(
                attrs={"rows": 2}
            ),

            "skills": forms.CheckboxSelectMultiple(),

            "preferred_skills": forms.CheckboxSelectMultiple(),

            "posted_date": forms.DateInput(
                format="%Y-%m-%d",
                attrs={"type": "date"}
            ),

            "closing_date": forms.DateInput(
                format="%Y-%m-%d",
                attrs={"type": "date"}
            ),

            "positions": forms.NumberInput(
                attrs={"min": 1}
            ),

            "min_experience_years": forms.NumberInput(
                attrs={"min": 0}
            ),

            "max_experience_years": forms.NumberInput(
                attrs={"min": 0}
            )
        }