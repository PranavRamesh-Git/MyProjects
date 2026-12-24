from django.shortcuts import render, redirect, get_object_or_404
from django.http import Http404, FileResponse, HttpResponseBadRequest,request
from django.views.decorators.http import require_POST
from django.contrib.admin.views.decorators import staff_member_required
from django.core.files.storage import FileSystemStorage
from django.conf import settings
from django.utils import timezone

from bson import ObjectId
from bson.errors import InvalidId
from pymongo.errors import PyMongoError
from decimal import Decimal
from datetime import date
from uuid import uuid4

from .models import JobOpening
from .application_forms import DefaultApplicationForm, EducationFormSet, WorkExperienceFormSet
from .mongodb import applications
from django.contrib.auth.decorators import login_required

resume_storage = FileSystemStorage(location=settings.PRIVATE_MEDIA_ROOT)

def processFormset(formset):
    records = []

    for data in formset.cleaned_data:
        if not data or data.get("DELETE"):
            continue

        record = data.copy()
        record.pop("DELETE", None)

        for key, value in record.items():
            if isinstance(value, Decimal):
                record[key] = float(value)
            elif isinstance(value, date):
                record[key] = value.isoformat()

        records.append(record)

    return records

@login_required
def jobApplicationView(request, job_id):
    job = get_object_or_404(JobOpening, id=job_id, status="open")

    if job.closing_date and job.closing_date < timezone.localdate():
        raise Http404("Applications are closed")

    if request.method == "POST":
        form = DefaultApplicationForm(request.POST, request.FILES)
        educationFormset = EducationFormSet(request.POST, prefix="education")
        workFormset = WorkExperienceFormSet(request.POST, prefix="work")

        formValid = form.is_valid()
        educationValid = educationFormset.is_valid()
        workValid = workFormset.is_valid()

        if formValid and educationValid and workValid:
            candidate = form.cleaned_data.copy()
            candidate["email"] = candidate["email"].strip().lower()

            existingApplication = applications.find_one({
                "job_id": job.id,
                "candidate.email": candidate["email"]
            })

            if existingApplication:
                form.add_error("email", "You have already applied for this job.")

                context = {
                    "job": job,
                    "form": form,
                    "educationFormset": educationFormset,
                    "workFormset": workFormset
                }

                return render(request, "orgview/job_application.html", context=context)
            candidate = form.cleaned_data.copy()
            resume = candidate.pop("resume")
            candidate["experience"] = float(candidate["experience"])

            education = processFormset(educationFormset)
            workExperience = processFormset(workFormset)

            resumePath = resume_storage.save(
                f"resumes/{job.id}/{uuid4().hex}.pdf", resume
            )

            applicationData = {
                "job_id": job.id,
                "job_title": job.title,
                "candidate": candidate,
                "education": education,
                "work_experience": workExperience,
                "resume_path": resumePath,
                "resume_original_name": resume.name,
                "status": "submitted",
                "submitted_at": timezone.now()
            }

            try:
                applications.insert_one(applicationData)
            except PyMongoError:
                # A connection failure can leave the insert outcome uncertain.
                # Retain the file for later reconciliation.
                form.add_error(None, "Unable to confirm submission. Please contact the recruiter.")
            else:
                return redirect("application_success", job_id=job.id)

    else:
        form = DefaultApplicationForm()
        educationFormset = EducationFormSet(prefix="education")
        workFormset = WorkExperienceFormSet(prefix="work")

    context = {
        "job": job,
        "form": form,
        "educationFormset": educationFormset,
        "workFormset": workFormset
    }

    return render(request, "orgview/job_application.html", context=context)
@login_required
def applicationSuccessView(request, job_id):
    job = get_object_or_404(JobOpening, id=job_id)

    return render(request, "orgview/application_success.html", {"job": job})

@login_required
def jobResponsesView(request, job_id):
    job = get_object_or_404(JobOpening, id=job_id)
    responses = list(applications.find({"job_id": job.id}).sort("submitted_at", -1))

    for response in responses:
        response["id"] = str(response["_id"])

    context = {
        "job": job,
        "responses": responses,
        "total": len(responses)
    }

    return render(request, "orgview/job_responses.html", context=context)

@login_required
def downloadResumeView(request, application_id):
    try:
        response = applications.find_one({"_id": ObjectId(application_id)})
    except InvalidId:
        raise Http404("Invalid application ID")

    if not response:
        raise Http404("Application not found")

    resumePath = response["resume_path"]

    if not resume_storage.exists(resumePath):
        raise Http404("Resume not found")

    return FileResponse(
        resume_storage.open(resumePath, "rb"),
        as_attachment=True,
        filename=response["resume_original_name"],
        content_type="application/pdf"
    )