from django.contrib.auth import get_user_model
from rest_framework import serializers
from .models import StudentProfile, Company, Job, Application

User = get_user_model()

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    email = serializers.EmailField(required=True)
    class Meta:
        model = User
        fields = ("id", "username", "first_name", "last_name", "email", "password")
    def create(self, validated_data):
        user = User.objects.create_user(**validated_data, role="STUDENT")
        StudentProfile.objects.create(user=user)
        return user

class StudentProfileSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)
    email = serializers.EmailField(source="user.email", read_only=True)
    first_name = serializers.CharField(source="user.first_name", read_only=True)
    last_name = serializers.CharField(source="user.last_name", read_only=True)
    class Meta:
        model = StudentProfile
        fields = ("id", "username", "email", "first_name", "last_name", "phone",
                  "department", "graduation_year", "cgpa", "skills", "resume")

class CompanySerializer(serializers.ModelSerializer):
    class Meta:
        model = Company
        fields = "__all__"

class JobSerializer(serializers.ModelSerializer):
    company_name = serializers.CharField(source="company.name", read_only=True)
    class Meta:
        model = Job
        fields = "__all__"

class ApplicationSerializer(serializers.ModelSerializer):
    job_title = serializers.CharField(source="job.title", read_only=True)
    company_name = serializers.CharField(source="job.company.name", read_only=True)
    student_name = serializers.CharField(source="student.username", read_only=True)
    class Meta:
        model = Application
        fields = ("id", "student", "student_name", "job", "job_title", "company_name", "status", "applied_at")
        read_only_fields = ("student", "status", "applied_at")
