from django.shortcuts import render,redirect,get_object_or_404
from django.http import JsonResponse,HttpResponse
from django.views.decorators.http import require_GET,require_POST,require_http_methods
from django.contrib import messages
import json
from .models import Department,Location,Employee,JobOpening,Skill,Team,JobRoles,Manager
from django.db.models import Q,F,Count,Sum,Max,Min,Avg
from django.db.models.functions import ExtractYear
from django.utils import timezone
from rest_framework.views import APIView
from .serializers import EmployeeSerializer,JobOpeningsSerializer
from rest_framework.response import Response
from django.views.generic import ListView, UpdateView, DeleteView,CreateView,DetailView
from rest_framework.generics import RetrieveAPIView
from django.urls import reverse_lazy
from .forms import EmployeeForm,JobOpeningForm
from .mongodb import applications
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required
from rest_framework.permissions import IsAuthenticated



class EmployeeListview(LoginRequiredMixin, ListView):

    model = Employee
    template_name = "orgview/home.html"
    context_object_name = "employees"
    paginate_by = 10

    def get_queryset(self):

        queryset = super().get_queryset()

        search = self.request.GET.get("search", "").strip()
        designation = self.request.GET.get("designation", "").strip()
        department = self.request.GET.get("department", "").strip()
        team = self.request.GET.get("team","").strip()
        location = self.request.GET.get("location", "").strip()
        status = self.request.GET.get("status", "").strip()

        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) |
                Q(email__icontains=search) 
            )

        if designation.isascii() and designation.isdigit():
            queryset = queryset.filter(
                designation=designation
            )

        if department.isascii() and department.isdigit():
            queryset = queryset.filter(
                department_id=department
            )
        if team.isascii() and team.isdigit():
            queryset = queryset.filter(
                team_id=team
            )            

        if location.isascii() and location.isdigit():
            queryset = queryset.filter(
                location_id=location
            )

        if status == "active":
            queryset = queryset.filter(is_active=True)

        elif status == "inactive":
            queryset = queryset.filter(is_active=False)

        return queryset.select_related(
            "designation",
            "department",
            "team",
            "location",
            "manager"
        )

    def get_ordering(self):

        sort = self.request.GET.get("sort", "").strip()

        allowed_fields = [
            "name",
            "-name",
            "joining_date",
            "-joining_date"
        ]

        if sort not in allowed_fields:
            sort = "name"

        return [sort, "id"]

    def get_context_data(self, **kwargs):

        context = super().get_context_data(**kwargs)
        context["section_name"] = "employees"

        context["depts"] = Department.objects.values()

        context["locations"] = Location.objects.values()

        context["teams"] = Team.objects.values()

        context["positions"] = JobRoles.objects.values()

        return context

    
class openPositionView(LoginRequiredMixin,ListView):
    model = JobOpening
    template_name = "orgview/home.html"
    context_object_name = "openings" 
    paginate_by = 10

    def get_queryset(self):
        queryset = super().get_queryset()
        department = self.request.GET.get("department","").strip()
        location = self.request.GET.get("location","").strip()
        team = self.request.GET.get("team","").strip()
        designation = self.request.GET.get("designation","").strip()
        status = self.request.GET.get("status","").strip()

        if department.isdigit() and department.isascii():
            queryset = queryset.filter(department_id=department)

        if designation.isascii() and designation.isdigit():
            queryset = queryset.filter(job_role_id=designation)

        if location.isdigit() and location.isascii():
            queryset = queryset.filter(location_id=location)
        
        if team.isdigit() and team.isascii():
            queryset = queryset.filter(team_id=team)

        if status:
            queryset = queryset.filter(status=status)

        skills = [int(skill) for skill in self.request.GET.getlist("skill") if skill.isdigit() and skill.isascii()]
        if skills:
            queryset = queryset.filter(skills__id__in=skills).distinct()

        return queryset.select_related("department","job_role","location","team").prefetch_related("skills").order_by("closing_date", "id")

    def get_context_data(self, **kwargs):
        context =  super().get_context_data(**kwargs)
        context["section_name"] = "openPositions"   
        context["depts"] = Department.objects.values()
        context["teams"] = Team.objects.values()
        context["locations"] = Location.objects.values()
        context["skills"] = Skill.objects.values()
        context["positions"] = JobRoles.objects.values()
        context["selected_skills"] = self.request.GET.getlist("skill")

        return context



class EmployeeDetailsview(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request, id):

        queryset = Employee.objects.select_related(
            "department",
            "team", 
            "designation",
            "location",
            "manager"
        ).prefetch_related("skills")

        emp = get_object_or_404(queryset, id=id)

        serializer = EmployeeSerializer(emp)

        return Response(serializer.data)

class job_openingModalView(LoginRequiredMixin,RetrieveAPIView):

    queryset = JobOpening.objects.select_related(
        "department",
        "team",
        "job_role",
        "location",
    ).prefetch_related(
        "skills",
        "preferred_skills"
    )

    serializer_class = JobOpeningsSerializer

    lookup_field = "id"

class EmployeeUpdateView(LoginRequiredMixin,UpdateView):
    model = Employee
    form_class = EmployeeForm
    template_name = "orgview/employee_form.html"
    context_object_name = "employee"
    success_url = reverse_lazy("emp_page")
    
class JobOpeningUpdateView(LoginRequiredMixin,UpdateView):
    model = JobOpening
    form_class  = JobOpeningForm
    template_name = "orgview/job_opening_form.html"
    context_object_name = "job"
    success_url = reverse_lazy("openPositions_page")


class JobOpeningDeleteView(LoginRequiredMixin,DeleteView):
    model = JobOpening
    template_name = "orgview/job_opening_delete.html"
    context_object_name = "job"
    success_url = reverse_lazy("openPositions_page")

class EmployeeDeleteView(LoginRequiredMixin,DeleteView):

    model = Employee

    template_name = "orgview/employee_confirm_delete.html"

    context_object_name = "employee"

    success_url = reverse_lazy("emp_page")


class EmployeeCreateView(LoginRequiredMixin,CreateView):
    model = Employee
    form_class = EmployeeForm
    template_name = "orgview/employee_create.html"
    context_object_name = "job"
    success_url = reverse_lazy("emp_page")


class JobOpeningCreateView(LoginRequiredMixin,CreateView):
    model = JobOpening
    form_class = JobOpeningForm
    template_name = "orgview/job_opening_create.html"
    context_object_name = "job"
    success_url = reverse_lazy("openPositions_page")

@login_required
def analyticsView(request):
    LocationInput = request.GET.get("location", "").strip()

    employees = Employee.objects.all()
    skills = Skill.objects.all()
    jobPosts = JobOpening.objects.all()
    Locations = Location.objects.values("id", "city")

    locationSelected = "ALL LOCATIONS"
    selectedLocation = ""

    if LocationInput.isascii() and LocationInput.isdigit():
        employees = employees.filter(location_id=int(LocationInput))
        jobPosts = jobPosts.filter(location_id=int(LocationInput))
        skills = skills.filter(employees__location_id=int(LocationInput))
        locationSelected = Location.objects.filter(id=int(LocationInput)).values_list("city", flat=True).first() or "Unknown Location"
        selectedLocation = Location.objects.filter(id=int(LocationInput)).values_list("id", flat=True).first() or ""
    # EMPLOYEES BY TEAM

    empTeamData = employees.values("team__name").annotate(total=Count("id")).order_by("team__name")
    empTeamLabels = [data["team__name"] or "Unassigned" for data in empTeamData]
    empTeamTotal = [data["total"] for data in empTeamData]

    # EMPLOYEES BY DEPARTMENT

    empDepartmentData = employees.values("department__name").annotate(total=Count("id")).order_by("department__name")
    empDeptLabels = [data["department__name"] for data in empDepartmentData]
    empDeptTotal = [data["total"] for data in empDepartmentData]

    # DEPARTMENT WISE JOB OPENINGS

    empJobOpeningsData = jobPosts.values("department__name").annotate(total=Count("id")).order_by("department__name")
    openingMap = {data["department__name"]: data["total"] for data in empJobOpeningsData}
    empDeptOpeningLabels = empDeptLabels
    empOpeningsTotal = [openingMap.get(dept, 0) for dept in empDeptLabels]

    # TOP 10 EMPLOYEE SKILLS

    topskills = skills.annotate(total=Count("employees")).filter(total__gt=0).values("name", "total").order_by("-total", "name")
    empSkillLabels = [data["name"] for data in topskills]
    empSkillTotal = [data["total"] for data in topskills]

    # EMPLOYEE JOINING TRENDS

    empJoiningData = employees.annotate(year=ExtractYear("joining_date")).values("year").annotate(total=Count("id")).order_by("year")
    empJoiningLabels = [data["year"] for data in empJoiningData]
    empJoiningTotal = [data["total"] for data in empJoiningData]

    # ACTIVE AND INACTIVE EMPLOYEES

    deptActivity = employees.values("department__name").annotate(
        active=Count("id", filter=Q(is_active=True)),
        inactive=Count("id", filter=Q(is_active=False))
    ).order_by("department__name")

    deptStatusLabels = [data["department__name"] for data in deptActivity]
    deptActive = [data["active"] for data in deptActivity]
    deptNonActive = [data["inactive"] for data in deptActivity]

    context = {
        "section_name": "analytics-section",
        "Locations": Locations,
        "locationSelected": locationSelected,
        "selectedLocation": selectedLocation,
        "LocationInput": LocationInput,
        "empTeamLabels": empTeamLabels,
        "empTeamTotal": empTeamTotal,
        "empDeptLabels": empDeptLabels,
        "empDeptTotal": empDeptTotal,
        "empDeptOpeningLabels": empDeptOpeningLabels,
        "empOpeningsTotal": empOpeningsTotal,
        "empSkillLabels": empSkillLabels,
        "empSkillTotal": empSkillTotal,
        "empJoiningLabels": empJoiningLabels,
        "empJoiningTotal": empJoiningTotal,
        "deptStatusLabels": deptStatusLabels,
        "deptActive": deptActive,
        "deptNonActive": deptNonActive
    }

    return render(request, "orgview/home.html", context=context)

@login_required
def jobResponses_view(request):
    jobs = list(JobOpening.objects.select_related("department", "location").order_by("title"))

    for job in jobs:
        job.response_count = applications.count_documents({"job_id": job.id})

    context = {
        "section_name": "jobResponses",
        "jobs": jobs
    }

    return render(request, "orgview/home.html", context=context)

