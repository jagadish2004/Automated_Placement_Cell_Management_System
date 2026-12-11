from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    ROLE_CHOICES = (("STUDENT", "Student"), ("ADMIN", "Admin"))
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default="STUDENT")

class StudentProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="student_profile")
    phone = models.CharField(max_length=20, blank=True)
    department = models.CharField(max_length=100, blank=True)
    graduation_year = models.PositiveIntegerField(null=True, blank=True)
    cgpa = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True)
    skills = models.TextField(blank=True)
    resume = models.FileField(upload_to="resumes/", blank=True, null=True)

    def __str__(self):
        return self.user.username

class Company(models.Model):
    name = models.CharField(max_length=150, unique=True)
    website = models.URLField(blank=True)
    description = models.TextField(blank=True)
    location = models.CharField(max_length=150, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class Job(models.Model):
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name="jobs")
    title = models.CharField(max_length=150)
    description = models.TextField()
    eligibility_cgpa = models.DecimalField(max_digits=4, decimal_places=2, default=0)
    eligible_departments = models.CharField(max_length=255, blank=True, help_text="Comma-separated departments; blank means all")
    package_lpa = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    deadline = models.DateField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["deadline"]

    def __str__(self):
        return f"{self.title} - {self.company.name}"

class Application(models.Model):
    STATUS_CHOICES = (
        ("APPLIED", "Applied"), ("SHORTLISTED", "Shortlisted"),
        ("REJECTED", "Rejected"), ("SELECTED", "Selected"),
    )
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name="applications")
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name="applications")
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default="APPLIED")
    applied_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("student", "job")
        ordering = ["-applied_at"]

    def __str__(self):
        return f"{self.student.username} - {self.job.title}"
