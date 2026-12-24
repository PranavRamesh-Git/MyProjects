from django.contrib import admin
from .models import Location, Department, Skill, Employee, JobOpening

admin.site.register([Location, Department, Skill, Employee, JobOpening])
# Register your models here.
