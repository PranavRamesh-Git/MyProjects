from django.db import models
from django.db.models import Q,F
from django.utils import timezone
class Location(models.Model):
    city = models.CharField(max_length=100)
    country = models.CharField(max_length=100)

    class Meta:
        ordering = ["city"]
        constraints = [
            models.UniqueConstraint(fields=["city", "country"], name="unique_city_country")
        ]

    def __str__(self):
        return f"{self.city}, {self.country}"


class Department(models.Model):
    name = models.CharField(max_length=100, unique=True)


    def __str__(self):
        return self.name

class JobRoles(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name

class Team(models.Model):
    name = models.CharField(max_length=100,unique=True)
    department = models.ForeignKey(Department,on_delete=models.PROTECT,related_name="teams")
    location = models.ForeignKey(Location, on_delete=models.PROTECT, related_name="teams")
    def __str__(self):
        return f"{self.name} - {self.department} -{self.location}"



class Skill(models.Model):
    name = models.CharField(max_length=60, unique=True)

    def __str__(self):
        return self.name


class Employee(models.Model):
    employee_code = models.CharField(max_length=10, unique=True)
    name = models.CharField(max_length=120)
    email = models.EmailField(unique=True)
    department = models.ForeignKey(Department, on_delete=models.PROTECT, related_name="employees")
    location = models.ForeignKey(Location, on_delete=models.PROTECT, related_name="employees")
    designation = models.ForeignKey(JobRoles, on_delete=models.PROTECT, related_name="employees")
    team = models.ForeignKey(Team,on_delete=models.PROTECT,related_name="employees",null=True,blank=True)
    manager = models.ForeignKey("self", on_delete=models.SET_NULL, null=True, blank=True, related_name="direct_reports")
    joining_date = models.DateField()
    skills = models.ManyToManyField(Skill, blank=True, related_name="employees")
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return (f"{self.name} - {self.employee_code}-{self.department.name}-{self.team.name if self.team else 'NIL'}-{self.location.city}")

class JobOpening(models.Model):
    class Status(models.TextChoices):
        OPEN = "open", "Open"
        ON_HOLD = "on_hold", "On Hold"
        CLOSED = "closed", "Closed"

    class EmploymentType(models.TextChoices):
        FULL_TIME = "full_time", "Full-time"
        PART_TIME = "part_time", "Part-time"
        CONTRACT = "contract", "Contract"
        INTERNSHIP = "internship", "Internship"

    class WorkMode(models.TextChoices):
        ONSITE = "onsite", "On-site"
        HYBRID = "hybrid", "Hybrid"
        REMOTE = "remote", "Remote"

    # --- what and where ---
    title = models.CharField(max_length=100)
    job_role = models.ForeignKey(JobRoles, on_delete=models.PROTECT, related_name="job_openings", null=True, blank=True)
    department = models.ForeignKey(Department, on_delete=models.PROTECT, related_name="job_openings")
    team = models.ForeignKey(Team, on_delete=models.PROTECT, related_name="job_openings", null=True, blank=True)
    location = models.ForeignKey(Location, on_delete=models.PROTECT, related_name="job_openings")
    employment_type = models.CharField(max_length=12, choices=EmploymentType.choices, default=EmploymentType.FULL_TIME)
    work_mode = models.CharField(max_length=10, choices=WorkMode.choices, default=WorkMode.ONSITE)
    positions = models.PositiveSmallIntegerField(default=1)          # how many people to hire

    # --- the posting itself ---
    summary = models.CharField(max_length=300, blank=True)           # one line for cards / lists
    description = models.TextField()                                 # full text, paragraphs separated by blank lines
    responsibilities = models.JSONField(default=list, blank=True)    # ["Design and build...", ...]
    basic_qualifications = models.JSONField(default=list, blank=True)
    preferred_qualifications = models.JSONField(default=list, blank=True)
    skills = models.ManyToManyField(Skill, blank=True, related_name="job_openings")            # required
    preferred_skills = models.ManyToManyField(Skill, blank=True, related_name="preferred_in_job_openings")

    # --- experience and pay ---
    min_experience_years = models.PositiveSmallIntegerField(default=0)
    max_experience_years = models.PositiveSmallIntegerField(null=True, blank=True)
    salary_min = models.PositiveIntegerField(null=True, blank=True)  # annual, in salary_currency
    salary_max = models.PositiveIntegerField(null=True, blank=True)
    salary_currency = models.CharField(max_length=3, default="INR")  # INR, GBP, SGD

    # --- dates and status ---
    posted_date = models.DateField(default=timezone.localdate)
    closing_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.OPEN)

    class Meta:
        ordering = ["closing_date", "title"]
        constraints = [
            models.CheckConstraint(
                condition=Q(closing_date__isnull=True) | Q(closing_date__gt=F("posted_date")),
                name="check_posted_before_closing",
            ),
            models.CheckConstraint(
                condition=Q(max_experience_years__isnull=True) | Q(max_experience_years__gte=F("min_experience_years")),
                name="check_experience_range",
            ),
            models.CheckConstraint(
                condition=Q(salary_min__isnull=True) | Q(salary_max__isnull=True) | Q(salary_max__gte=F("salary_min")),
                name="check_salary_range",
            ),
            models.CheckConstraint(condition=Q(positions__gte=1), name="check_positions_at_least_one"),
        ]

    def __str__(self):
        return f"{self.title} — {self.department}"

class Manager(models.Model):

    id = models.BigIntegerField(primary_key=True)

    employee_code = models.CharField(max_length=10)
    name = models.CharField(max_length=120)
    email = models.EmailField()

    designation_id = models.BigIntegerField()

    department_id = models.BigIntegerField()
    department_name = models.CharField(max_length=100)

    team_id = models.BigIntegerField(null=True)
    team_name = models.CharField(max_length=100, null=True)

    location_id = models.BigIntegerField()
    city = models.CharField(max_length=100)
    country = models.CharField(max_length=100)

    is_active = models.BooleanField()

    class Meta:
        managed = False
        db_table = "view_manager_details"

    def __str__(self):
        return f"{self.name} - {self.department_name} - {self.team_name or 'NIL'} - {self.city}"