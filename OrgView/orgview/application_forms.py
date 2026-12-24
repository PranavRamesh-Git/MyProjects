from django import forms
from django.forms import formset_factory
from django.utils import timezone


class DefaultApplicationForm(forms.Form):

    name = forms.CharField(max_length=120)
    email = forms.EmailField()
    phone = forms.CharField(max_length=20)
    current_company = forms.CharField(max_length=120, required=False)
    experience = forms.DecimalField(min_value=0, max_digits=4, decimal_places=1)
    resume = forms.FileField(required=True)


class EducationForm(forms.Form):

    DEGREE_TYPES = [
        ("diploma", "Diploma"),
        ("bachelors", "Bachelor's"),
        ("masters", "Master's"),
        ("doctorate", "Doctorate"),
        ("other", "Other")
    ]

    degree_type = forms.ChoiceField(choices=DEGREE_TYPES)
    degree_name = forms.CharField(max_length=150)
    college_name = forms.CharField(max_length=200)
    joining_year = forms.IntegerField(min_value=1900, max_value=timezone.now().year)
    graduation_year = forms.IntegerField(min_value=1900, required=False)
    cgpa = forms.DecimalField(min_value=0, max_digits=4, decimal_places=2, required=False)
    cgpa_scale = forms.TypedChoiceField(choices=[(10, "Out of 10"), (4, "Out of 4"), (5, "Out of 5")], coerce=int)
    currently_pursuing = forms.BooleanField(required=False)


class WorkExperienceForm(forms.Form):

    job_title = forms.CharField(max_length=200)
    company_name = forms.CharField(max_length=200)
    location = forms.CharField(max_length=100)
    start_date = forms.DateField(widget=forms.DateInput(attrs={"type": "date"}))
    end_date = forms.DateField(required=False, widget=forms.DateInput(attrs={"type": "date"}))
    still_working = forms.BooleanField(required=False)
    description = forms.CharField(widget=forms.Textarea(attrs={"rows": 4}), required=False)

    def clean(self):
        cleaned_data = super().clean()

        start = cleaned_data.get("start_date")
        end = cleaned_data.get("end_date")
        working = cleaned_data.get("still_working")

        if start and start > timezone.localdate():
            self.add_error("start_date", "Start date cannot be in the future.")

        if not working and not end:
            self.add_error("end_date", "Please enter an end date.")

        if working and end:
            self.add_error("end_date", "Leave end date empty if currently working.")

        if start and end and end < start:
            self.add_error("end_date", "End date cannot be before start date.")

        if end and end > timezone.localdate():
            self.add_error("end_date", "End date cannot be in the future.")

        return cleaned_data


EducationFormSet = formset_factory(EducationForm, extra=1, can_delete=True, max_num=10, validate_max=True)

WorkExperienceFormSet = formset_factory(WorkExperienceForm, extra=0, can_delete=True, max_num=15, validate_max=True)