from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, StudentProfile, Company, Job, Application

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (("Placement role", {"fields": ("role",)}),)
    list_display = ("username", "email", "role", "is_staff", "is_active")

@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "department", "graduation_year", "cgpa")
    search_fields = ("user__username", "user__email", "department")

@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    search_fields = ("name", "location")

@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ("title", "company", "deadline", "is_active")
    list_filter = ("is_active", "company")

@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ("student", "job", "status", "applied_at")
    list_filter = ("status",)
    search_fields = ("student__username", "job__title")
