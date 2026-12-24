from django.urls import path
from . import views,application_views
from django.contrib.auth.views import LoginView, LogoutView


urlpatterns = [
    path("", views.EmployeeListview.as_view(), name="home_page"),

    path("employees/", views.EmployeeListview.as_view(), name="emp_page"),

    path("openPositions/", views.openPositionView.as_view(), name="openPositions_page"),

    path("jobResponses/", views.jobResponses_view, name="jobResponses_page"),

    path("analytics/", views.analyticsView, name="analytics_page"),  

    path("api/emp/<int:id>/", views.EmployeeDetailsview.as_view(), name="emp_Modal_Details"),
    path("api/jobOpening/<int:id>/",views.job_openingModalView.as_view(),name="jobOpeningModalDetails"),
    path("employees/<int:pk>/edit/",views.EmployeeUpdateView.as_view(),name="employee_edit"),
    path("employees/<int:pk>/delete/",views.EmployeeDeleteView.as_view(),name="employee_delete"),   
    path("openPositions/<int:pk>/edit/",views.JobOpeningUpdateView.as_view(),name="open_Position_edit"),
    path("openPositions/<int:pk>/delete/",views.JobOpeningDeleteView.as_view(),name="open_Position_delete") ,
    path("employees/add/",views.EmployeeCreateView.as_view(),name="employee_add"),   
    path("openPositions/add/",views.JobOpeningCreateView.as_view(),name="open_Position_add"),
    path("jobs/<int:job_id>/apply/", application_views.jobApplicationView, name="job_application"),
    path("responses/", views.jobResponses_view, name="jobResponses_page"),
    path("responses/<int:job_id>/", application_views.jobResponsesView, name="job_responses"),
    path("responses/<str:application_id>/resume/", application_views.downloadResumeView, name="download_resume"),   
    path("jobs/<int:job_id>/success/", application_views.applicationSuccessView, name="application_success"),
    path("login/",LoginView.as_view(template_name="orgview/login.html"),name="login"),
    path("logout/",LogoutView.as_view(next_page="login"),name="logout"),     
]