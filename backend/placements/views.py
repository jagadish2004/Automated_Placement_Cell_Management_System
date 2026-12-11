from rest_framework import generics, viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.utils import timezone
from .models import StudentProfile, Company, Job, Application
from .serializers import RegisterSerializer, StudentProfileSerializer, CompanySerializer, JobSerializer, ApplicationSerializer
from .permissions import IsStaffOrReadOnly

class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]

class ProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = StudentProfileSerializer
    permission_classes = [IsAuthenticated]
    def get_object(self):
        profile, _ = StudentProfile.objects.get_or_create(user=self.request.user)
        return profile

class CompanyViewSet(viewsets.ModelViewSet):
    queryset = Company.objects.all().order_by("name")
    serializer_class = CompanySerializer
    permission_classes = [IsStaffOrReadOnly]

class JobViewSet(viewsets.ModelViewSet):
    serializer_class = JobSerializer
    permission_classes = [IsStaffOrReadOnly]
    def get_queryset(self):
        qs = Job.objects.select_related("company").all()
        if not self.request.user.is_staff:
            qs = qs.filter(is_active=True, deadline__gte=timezone.localdate())
        return qs

class ApplicationViewSet(viewsets.ModelViewSet):
    serializer_class = ApplicationSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ["get", "post", "head", "options", "patch"]
    def get_queryset(self):
        qs = Application.objects.select_related("student", "job", "job__company")
        if self.request.user.is_staff:
            return qs
        return qs.filter(student=self.request.user)
    def perform_create(self, serializer):
        serializer.save(student=self.request.user)
    def create(self, request, *args, **kwargs):
        if request.user.is_staff:
            return Response({"detail": "Admin accounts cannot apply for jobs."}, status=400)
        job_id = request.data.get("job")
        try:
            job = Job.objects.get(pk=job_id, is_active=True, deadline__gte=timezone.localdate())
        except (Job.DoesNotExist, TypeError, ValueError):
            return Response({"detail": "Job not found or application deadline has passed."}, status=400)
        profile, _ = StudentProfile.objects.get_or_create(user=request.user)
        if profile.cgpa is not None and profile.cgpa < job.eligibility_cgpa:
            return Response({"detail": "Your CGPA does not meet the eligibility requirement."}, status=400)
        if job.eligible_departments:
            allowed = [d.strip().lower() for d in job.eligible_departments.split(",")]
            if profile.department.lower() not in allowed:
                return Response({"detail": "Your department is not eligible for this job."}, status=400)
        if Application.objects.filter(student=request.user, job=job).exists():
            return Response({"detail": "You have already applied for this job."}, status=400)
        return super().create(request, *args, **kwargs)
    def partial_update(self, request, *args, **kwargs):
        if not request.user.is_staff:
            return Response({"detail": "Only staff can update application status."}, status=403)
        instance = self.get_object()
        allowed = {"APPLIED", "SHORTLISTED", "REJECTED", "SELECTED"}
        new_status = request.data.get("status")
        if new_status not in allowed:
            return Response({"detail": "Invalid status."}, status=400)
        instance.status = new_status
        instance.save(update_fields=["status"])
        return Response(self.get_serializer(instance).data)

class DashboardView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        if request.user.is_staff:
            data = {
                "role": "ADMIN",
                "students": StudentProfile.objects.count(),
                "companies": Company.objects.count(),
                "jobs": Job.objects.count(),
                "applications": Application.objects.count(),
            }
        else:
            data = {
                "role": "STUDENT",
                "available_jobs": Job.objects.filter(is_active=True, deadline__gte=timezone.localdate()).count(),
                "my_applications": Application.objects.filter(student=request.user).count(),
            }
        return Response(data)
