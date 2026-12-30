from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.shortcuts import render, redirect
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import csrf_protect
from django.contrib.auth.decorators import user_passes_test
from django.db.models.deletion import ProtectedError
from django.db.models import Q
from .models import *
from .forms import *

def base(request):
    return render(request,"base.html")

def is_master_superuser(user):
    return (
        user.is_authenticated
        and user.is_active
        and user.is_superuser
    )

@never_cache
@csrf_protect
def master_admin_login(request):

    # Redirect already authenticated superusers to dashboard
    if request.user.is_authenticated:
        if request.user.is_active and request.user.is_superuser:
            return redirect("master_dashboard")

        # Log out authenticated users who are not superusers
        logout(request)

    if request.method == "POST":

        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")

        if not username or not password:
            messages.error(
                request,
                "Please enter username and password."
            )

        else:
            user = authenticate(
                request,
                username=username,
                password=password
            )

            if user is not None:

                # Allow only active superusers
                if user.is_active and user.is_superuser:

                    login(request, user)

                    # Session expires after 1 hour
                    request.session.set_expiry(3600)

                    return redirect("master_dashboard")

                else:
                    messages.error(
                        request,
                        "You are not authorized to access the Master Admin."
                    )

            else:
                messages.error(
                    request,
                    "Invalid username or password."
                )

    return render(
        request,
        "login.html"
    )


# MASTER ADMIN LOGOUT

@never_cache
def master_admin_logout(request):

    if request.method == "POST":

        logout(request)

        messages.success(
            request,
            "You have successfully logged out."
        )

        return redirect("master_admin_login")

    return redirect("master_dashboard")

@user_passes_test(
    is_master_superuser,
    login_url="master_admin_login"
)
@never_cache
def master_dashboard(request):

    return render(
        request,
        "dashboard.html"
    )


from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
from django.views.decorators.cache import never_cache
from django.db.models import Q
from django.db.models.deletion import ProtectedError

from .models import (
    JobClassification,
    EmploymentType,
    WorkArrangement,
    HiringCategory,
    ExperienceBasedHiringType,
    WorkFlexibilityType,
    JobSeniorityLevel,
    SeniorityLabel,
    SpecializationLabel,
    HiringStatus,
)

from .forms import (
    JobClassificationForm,
    EmploymentTypeForm,
    WorkArrangementForm,
    HiringCategoryForm,
    ExperienceBasedHiringTypeForm,
    WorkFlexibilityTypeForm,
    JobSeniorityLevelForm,
    SeniorityLabelForm,
    SpecializationLabelForm,
    HiringStatusForm,
)


def is_master_superuser(user):
    return (
        user.is_authenticated
        and user.is_active
        and user.is_superuser
    )


# All job master models and their forms
JOB_MASTER_CONFIG = {
    "job-classification": {
        "title": "Job Classification",
        "model": JobClassification,
        "form": JobClassificationForm,
        "search_fields": ["category", "department", "team"],
    },
    "employment-type": {
        "title": "Employment Type",
        "model": EmploymentType,
        "form": EmploymentTypeForm,
        "search_fields": ["employment_type"],
    },
    "work-arrangement": {
        "title": "Work Arrangement",
        "model": WorkArrangement,
        "form": WorkArrangementForm,
        "search_fields": ["work_arrangement"],
    },
    "hiring-category": {
        "title": "Hiring Category",
        "model": HiringCategory,
        "form": HiringCategoryForm,
        "search_fields": ["hiring_category"],
    },
    "experience-based-hiring-type": {
        "title": "Experience Based Hiring Type",
        "model": ExperienceBasedHiringType,
        "form": ExperienceBasedHiringTypeForm,
        "search_fields": ["experience_based_hiring_type"],
    },
    "work-flexibility-type": {
        "title": "Work Flexibility Type",
        "model": WorkFlexibilityType,
        "form": WorkFlexibilityTypeForm,
        "search_fields": ["work_flexibility_type"],
    },
    "job-seniority-level": {
        "title": "Job Seniority Level",
        "model": JobSeniorityLevel,
        "form": JobSeniorityLevelForm,
        "search_fields": ["job_seniority_level"],
    },
    "seniority-label": {
        "title": "Seniority Label",
        "model": SeniorityLabel,
        "form": SeniorityLabelForm,
        "search_fields": ["seniority_label"],
    },
    "specialization-label": {
        "title": "Specialization Label",
        "model": SpecializationLabel,
        "form": SpecializationLabelForm,
        "search_fields": ["specialization_label"],
    },
    "hiring-status": {
        "title": "Hiring Status",
        "model": HiringStatus,
        "form": HiringStatusForm,
        "search_fields": ["status"],
    },
    "core-in-development": {
        "title": "Core in Development",
        "model": CoreInDevelopment,
        "form": CoreInDevelopmentForm,
        "search_fields": ["name"],
    },
    "job-category": {
        "title": "Job Category",
        "model": JobCategory,
        "form": JobCategoryForm,
        "search_fields": ["name"],
    },
}


@user_passes_test(
    is_master_superuser,
    login_url="master_admin_login"
)
@never_cache
def job_master_crud(request):

    selected_type = (
        request.POST.get("master_type")
        if request.method == "POST"
        else request.GET.get("type", "job-classification")
    )

    # Validate selected master type
    if selected_type not in JOB_MASTER_CONFIG:
        selected_type = "job-classification"

    config = JOB_MASTER_CONFIG[selected_type]

    model = config["model"]
    form_class = config["form"]
    page_title = config["title"]

    edit_record = None
    form = None

    # Handle POST requests
    if request.method == "POST":

        action = request.POST.get("action")

        if action == "save":

            record_id = request.POST.get("record_id")
            instance = None

            if record_id:
                instance = get_object_or_404(
                    model,
                    pk=record_id
                )

            form = form_class(
                request.POST,
                instance=instance
            )

            if form.is_valid():

                form.save()

                messages.success(
                    request,
                    f"{page_title} "
                    f"{'updated' if instance else 'added'} successfully."
                )

                return redirect(
                    f"/admin-panel/job-masters/?type={selected_type}"
                )

            edit_record = instance

        elif action == "delete":

            record_id = request.POST.get("record_id")

            record = get_object_or_404(
                model,
                pk=record_id
            )

            try:
                record.delete()

                messages.success(
                    request,
                    f"{page_title} deleted successfully."
                )

            except ProtectedError:
                messages.error(
                    request,
                    f"This {page_title} cannot be deleted because it is being used elsewhere."
                )

            return redirect(
                f"/admin-panel/job-masters/?type={selected_type}"
            )

    # Handle GET requests and edit selection
    else:

        edit_id = request.GET.get("edit")

        if edit_id:
            edit_record = get_object_or_404(
                model,
                pk=edit_id
            )

        form = (
            form_class(instance=edit_record)
            if edit_record
            else form_class()
        )

    # Search records
    records = model.objects.all()

    search_query = (
        request.POST.get("search", "")
        if request.method == "POST"
        else request.GET.get("search", "")
    ).strip()

    if search_query:
        search_filter = Q()

        for field in config["search_fields"]:
            search_filter |= Q(
                **{f"{field}__icontains": search_query}
            )

        records = records.filter(search_filter)

    context = {
        "page_title": page_title,
        "form": form,
        "records": records,
        "edit_record": edit_record,
        "search_query": search_query,
        "selected_type": selected_type,
        "master_types": JOB_MASTER_CONFIG,
    }

    return render(
        request,
        "crud.html",
        context
    )


@user_passes_test(
    is_master_superuser,
    login_url="master_admin_login"
)
@never_cache
def job_crud(request, pk=None):

    edit_record = None

    # Get existing job for editing
    if pk:
        edit_record = get_object_or_404(
            Job,
            pk=pk
        )

    # CREATE / UPDATE
    if request.method == "POST":

        action = request.POST.get("action")

        if action == "save":

            record_id = request.POST.get("record_id")

            instance = None

            if record_id:
                instance = get_object_or_404(
                    Job,
                    pk=record_id
                )

            form = JobForm(
                request.POST,
                instance=instance
            )

            if form.is_valid():

                job = form.save()

                messages.success(
                    request,
                    f"Job '{job.job_title}' "
                    f"{'updated' if instance else 'created'} successfully."
                )

                return redirect("job_crud")

            edit_record = instance

        # DELETE
        elif action == "delete":

            record_id = request.POST.get("record_id")

            job = get_object_or_404(
                Job,
                pk=record_id
            )

            try:
                job_title = job.job_title
                job.delete()

                messages.success(
                    request,
                    f"Job '{job_title}' deleted successfully."
                )

            except ProtectedError:
                messages.error(
                    request,
                    "This job cannot be deleted because it is being used by other records."
                )

            return redirect("job_crud")

    else:

        # EDIT FORM
        if edit_record:
            form = JobForm(instance=edit_record)
        else:
            form = JobForm()

    # JOB LIST
    jobs = Job.objects.select_related(
        "classification",
        "core_in_development",
        "job_category",
        "employment_type",
        "work_arrangement",
        "hiring_category",
        "experience_based_hiring_type",
        "work_flexibility_type",
        "job_seniority_level",
        "seniority_label",
        "specialization_label",
        "hiring_status",
    ).all()

    # SEARCH
    search_query = request.GET.get("search", "").strip()

    if search_query:
        jobs = jobs.filter(
            Q(job_title__icontains=search_query)
            | Q(experience__icontains=search_query)
            | Q(location__icontains=search_query)
            | Q(description__icontains=search_query)
            | Q(core_in_development__name__icontains=search_query)
        )

    # STATUS FILTER
    selected_status = request.GET.get("status", "").strip()

    if selected_status in [
        Job.JobStatus.ACTIVE,
        Job.JobStatus.INACTIVE,
    ]:
        jobs = jobs.filter(
            job_status=selected_status
        )

    context = {
        "form": form,
        "jobs": jobs,
        "edit_record": edit_record,
        "search_query": search_query,
        "selected_status": selected_status,
        "total_jobs": Job.objects.count(),
        "active_jobs": Job.objects.filter(
            job_status=Job.JobStatus.ACTIVE
        ).count(),
        "inactive_jobs": Job.objects.filter(
            job_status=Job.JobStatus.INACTIVE
        ).count(),
    }

    return render(
        request,
        "jobs.html",
        context
    )









from django.contrib.auth import authenticate, login, logout
from django.http import JsonResponse
from django.middleware.csrf import get_token
from django.views.decorators.csrf import ensure_csrf_cookie, csrf_protect
from django.utils.decorators import method_decorator

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.authentication import SessionAuthentication
from rest_framework.authentication import TokenAuthentication
from rest_framework.authtoken.models import Token

# ==========================================
# GENERATE CSRF TOKEN
# ==========================================

@ensure_csrf_cookie
def get_csrf_token(request):

    return JsonResponse({
        "status": True,
        "message": "CSRF token generated successfully.",
        "csrfToken": get_token(request)
    })



from django.contrib.auth import authenticate, login, logout
from django.middleware.csrf import get_token
from django.views.decorators.csrf import ensure_csrf_cookie
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.authentication import SessionAuthentication
from rest_framework.response import Response
from rest_framework import status
from django.db import transaction

class SuperuserSessionLoginAPIView(APIView):

    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):

        username = request.data.get("username")
        password = request.data.get("password")

        if not username or not password:
            return Response({
                "status": False,
                "message": "Username and password are required."
            }, status=status.HTTP_400_BAD_REQUEST)

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is None:
            return Response({
                "status": False,
                "message": "Invalid username or password."
            }, status=status.HTTP_401_UNAUTHORIZED)

        if not user.is_active:
            return Response({
                "status": False,
                "message": "Your account is inactive."
            }, status=status.HTTP_403_FORBIDDEN)

        if not user.is_superuser:
            return Response({
                "status": False,
                "message": "Superuser access required."
            }, status=status.HTTP_403_FORBIDDEN)

        # Create authenticated Django session
        login(request, user)

        # Session expires after one hour
        request.session.set_expiry(3600)

        return Response({
            "status": True,
            "message": "Superuser login successful.",
            "data": {
                "user_id": user.pk,
                "username": user.username,
                "is_superuser": user.is_superuser,
                "is_active": user.is_active,
                "session_expiry": 3600
            }
        }, status=status.HTTP_200_OK)



from django.contrib.auth import logout

from rest_framework.views import APIView
from rest_framework.authentication import SessionAuthentication
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status


class SuperuserSessionLogoutAPIView(APIView):

    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request):

        user = request.user

        if not user.is_active or not user.is_superuser:
            return Response({
                "status": False,
                "message": "Superuser access required."
            }, status=status.HTTP_403_FORBIDDEN)

        # Destroy Django authenticated session
        logout(request._request)

        return Response({
            "status": True,
            "message": "Superuser logged out successfully."
        }, status=status.HTTP_200_OK)


from rest_framework import viewsets
from rest_framework.authentication import SessionAuthentication
from rest_framework.permissions import IsAuthenticated

from .permissions import IsActiveSuperuser

from admin_panel.models import (
    JobClassification,
    EmploymentType,
    WorkArrangement,
    HiringCategory,
    ExperienceBasedHiringType,
    WorkFlexibilityType,
    JobSeniorityLevel,
    SeniorityLabel,
    SpecializationLabel,
    CoreInDevelopment,
    JobCategory,
    HiringStatus,
)

from .serializers import *


class BaseMasterDataViewSet(viewsets.ModelViewSet):

    authentication_classes = [SessionAuthentication]

    permission_classes = [
        IsAuthenticated,
        IsActiveSuperuser
    ]


class JobClassificationViewSet(BaseMasterDataViewSet):
    queryset = JobClassification.objects.all()
    serializer_class = JobClassificationSerializer


class EmploymentTypeViewSet(BaseMasterDataViewSet):
    queryset = EmploymentType.objects.all()
    serializer_class = EmploymentTypeSerializer


class WorkArrangementViewSet(BaseMasterDataViewSet):
    queryset = WorkArrangement.objects.all()
    serializer_class = WorkArrangementSerializer


class HiringCategoryViewSet(BaseMasterDataViewSet):
    queryset = HiringCategory.objects.all()
    serializer_class = HiringCategorySerializer


class ExperienceBasedHiringTypeViewSet(BaseMasterDataViewSet):
    queryset = ExperienceBasedHiringType.objects.all()
    serializer_class = ExperienceBasedHiringTypeSerializer


class WorkFlexibilityTypeViewSet(BaseMasterDataViewSet):
    queryset = WorkFlexibilityType.objects.all()
    serializer_class = WorkFlexibilityTypeSerializer


class JobSeniorityLevelViewSet(BaseMasterDataViewSet):
    queryset = JobSeniorityLevel.objects.all()
    serializer_class = JobSeniorityLevelSerializer


class SeniorityLabelViewSet(BaseMasterDataViewSet):
    queryset = SeniorityLabel.objects.all()
    serializer_class = SeniorityLabelSerializer


class SpecializationLabelViewSet(BaseMasterDataViewSet):
    queryset = SpecializationLabel.objects.all()
    serializer_class = SpecializationLabelSerializer


class CoreInDevelopmentViewSet(BaseMasterDataViewSet):
    queryset = CoreInDevelopment.objects.all()
    serializer_class = CoreInDevelopmentSerializer


class JobCategoryViewSet(BaseMasterDataViewSet):
    queryset = JobCategory.objects.all()
    serializer_class = JobCategorySerializer


class HiringStatusViewSet(BaseMasterDataViewSet):
    queryset = HiringStatus.objects.all()
    serializer_class = HiringStatusSerializer

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.authentication import SessionAuthentication

from .models import Job
from .serializers import JobSerializer
from .permissions import IsActiveSuperuser


class JobListCreateAPIView(APIView):

    authentication_classes = [
        SessionAuthentication,
    ]

    permission_classes = [
        IsActiveSuperuser,
    ]

    def get(self, request):

        jobs = Job.objects.filter(
            is_deleted=False
        ).select_related(
            "classification",
            "core_in_development",
            "job_category",
            "employment_type",
            "work_arrangement",
            "hiring_category",
            "experience_based_hiring_type",
            "work_flexibility_type",
            "job_seniority_level",
            "seniority_label",
            "specialization_label",
            "hiring_status",
        ).order_by("-created_at")

        serializer = JobSerializer(
            jobs,
            many=True
        )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )

    def post(self, request):

        serializer = JobSerializer(
            data=request.data
        )

        if serializer.is_valid():

            serializer.save()

            return Response(
                serializer.data,
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


class JobDetailAPIView(APIView):

    authentication_classes = [
        SessionAuthentication,
    ]

    permission_classes = [
        IsActiveSuperuser,
    ]

    def get_object(self, pk):

        try:
            return Job.objects.filter(
                is_deleted=False
            ).select_related(
                "classification",
                "core_in_development",
                "job_category",
                "employment_type",
                "work_arrangement",
                "hiring_category",
                "experience_based_hiring_type",
                "work_flexibility_type",
                "job_seniority_level",
                "seniority_label",
                "specialization_label",
                "hiring_status",
            ).get(id=pk)

        except Job.DoesNotExist:
            return None

    def get(self, request, pk):

        job = self.get_object(pk)

        if job is None:
            return Response(
                {"message": "Job not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = JobSerializer(job)

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )

    def put(self, request, pk):

        job = self.get_object(pk)

        if job is None:
            return Response(
                {"message": "Job not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = JobSerializer(
            job,
            data=request.data
        )

        if serializer.is_valid():

            serializer.save()

            return Response(
                serializer.data,
                status=status.HTTP_200_OK
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    def patch(self, request, pk):

        job = self.get_object(pk)

        if job is None:
            return Response(
                {"message": "Job not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = JobSerializer(
            job,
            data=request.data,
            partial=True
        )

        if serializer.is_valid():

            serializer.save()

            return Response(
                serializer.data,
                status=status.HTTP_200_OK
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    def delete(self, request, pk):

        job = self.get_object(pk)

        if job is None:
            return Response(
                {"message": "Job not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        job.delete()

        return Response(
            {"message": "Job deleted successfully."},
            status=status.HTTP_200_OK
        )


class CandidateProfileListAPIView(APIView):

    authentication_classes = [
        SessionAuthentication,
    ]

    permission_classes = [
        IsActiveSuperuser,
    ]

    def get(self, request):

        candidates = CandidateProfile.objects.filter(
            is_deleted=False
        ).order_by(
            "-created_at"
        )

        serializer = CandidateProfileSerializer(
            candidates,
            many=True,
            context={
                "request": request
            }
        )

        return Response(
            {
                "message": "Candidate profiles retrieved successfully.",
                "count": candidates.count(),
                "data": serializer.data
            },
            status=status.HTTP_200_OK
        )


# ==========================================
# CANDIDATE RETRIEVE / VISIT API
# ==========================================

class CandidateProfileDetailAPIView(APIView):

    authentication_classes = [
        SessionAuthentication,
    ]

    permission_classes = [
        IsActiveSuperuser,
    ]

    def get_object(self, pk):

        try:
            return CandidateProfile.objects.get(
                id=pk,
                is_deleted=False
            )

        except CandidateProfile.DoesNotExist:
            return None

    def get(self, request, pk):

        candidate = self.get_object(pk)

        if candidate is None:

            return Response(
                {
                    "message": "Candidate profile not found."
                },
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = CandidateProfileSerializer(
            candidate,
            context={
                "request": request
            }
        )

        return Response(
            {
                "message": "Candidate profile retrieved successfully.",
                "data": serializer.data
            },
            status=status.HTTP_200_OK
        )


# ==========================================
# CANDIDATE DELETE API
# ==========================================

class CandidateProfileDeleteAPIView(APIView):
    authentication_classes = [SessionAuthentication]
    permission_classes = [IsActiveSuperuser]

    def delete(self, request, pk):
        try:
            candidate = CandidateProfile.objects.get(
                id=pk,
                is_deleted=False
            )
        except CandidateProfile.DoesNotExist:
            return Response(
                {"message": "Candidate profile not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        candidate_name = candidate.name

        # Soft delete only. The resume file remains in storage.
        candidate.delete()

        return Response(
            {
                "message": "Candidate profile deleted successfully.",
                "candidate_name": candidate_name,
                "candidate_id": str(candidate.id)
            },
            status=status.HTTP_200_OK
        )

class BlogListCreateAPIView(APIView):

    authentication_classes = [SessionAuthentication]
    permission_classes = [IsActiveSuperuser]

    parser_classes = [
        MultiPartParser,
        FormParser,
        JSONParser
    ]

    # GET - List all blogs
    def get(self, request):

        blogs = Blog.objects.all().order_by("-date_of_add")

        serializer = BlogSerializer(blogs, many=True)

        return Response(
            {
                "message": "Blogs retrieved successfully.",
                "count": blogs.count(),
                "data": serializer.data
            },
            status=status.HTTP_200_OK
        )

    # POST - Create a new blog
    def post(self, request):

        serializer = BlogSerializer(data=request.data)

        if serializer.is_valid():

            serializer.save()

            return Response(
                {
                    "message": "Blog created successfully.",
                    "data": serializer.data
                },
                status=status.HTTP_201_CREATED
            )

        return Response(
            {
                "message": "Blog creation failed.",
                "errors": serializer.errors
            },
            status=status.HTTP_400_BAD_REQUEST
        )


# =====================================================
# BLOG RETRIEVE, UPDATE AND DELETE API
# =====================================================

class BlogDetailAPIView(APIView):

    authentication_classes = [SessionAuthentication]
    permission_classes = [IsActiveSuperuser]

    parser_classes = [
        MultiPartParser,
        FormParser,
        JSONParser
    ]

    def get_object(self, pk):

        return get_object_or_404(Blog, id=pk)

    # GET - Retrieve a single blog
    def get(self, request, pk):

        blog = self.get_object(pk)

        serializer = BlogSerializer(blog)

        return Response(
            {
                "message": "Blog retrieved successfully.",
                "data": serializer.data
            },
            status=status.HTTP_200_OK
        )

    # PUT - Complete update
    def put(self, request, pk):

        blog = self.get_object(pk)

        serializer = BlogSerializer(
            blog,
            data=request.data
        )

        if serializer.is_valid():

            serializer.save()

            return Response(
                {
                    "message": "Blog updated successfully.",
                    "data": serializer.data
                },
                status=status.HTTP_200_OK
            )

        return Response(
            {
                "message": "Blog update failed.",
                "errors": serializer.errors
            },
            status=status.HTTP_400_BAD_REQUEST
        )

    # PATCH - Partial update
    def patch(self, request, pk):

        blog = self.get_object(pk)

        serializer = BlogSerializer(
            blog,
            data=request.data,
            partial=True
        )

        if serializer.is_valid():

            serializer.save()

            return Response(
                {
                    "message": "Blog partially updated successfully.",
                    "data": serializer.data
                },
                status=status.HTTP_200_OK
            )

        return Response(
            {
                "message": "Blog update failed.",
                "errors": serializer.errors
            },
            status=status.HTTP_400_BAD_REQUEST
        )

    # DELETE - Delete a blog
    def delete(self, request, pk):

        blog = self.get_object(pk)

        blog_title = blog.header
        blog_id = str(blog.id)

        blog.delete()

        return Response(
            {
                "message": "Blog deleted successfully.",
                "blog_id": blog_id,
                "blog_title": blog_title
            },
            status=status.HTTP_200_OK
        )

class ContactListAPIView(APIView):

    authentication_classes = [SessionAuthentication]
    permission_classes = [IsActiveSuperuser]

    # GET - Retrieve all contacts
    def get(self, request):

        contacts = Contact.objects.filter(
            is_deleted=False
        ).order_by("-id")

        serializer = ContactSerializer(
            contacts,
            many=True
        )

        return Response(
            {
                "message": "Contacts retrieved successfully.",
                "count": contacts.count(),
                "data": serializer.data
            },
            status=status.HTTP_200_OK
        )


# =====================================================
# CONTACT DETAIL API
# =====================================================

class ContactDetailAPIView(APIView):

    authentication_classes = [SessionAuthentication]
    permission_classes = [IsActiveSuperuser]

    def get_object(self, pk):

        return get_object_or_404(Contact, id=pk,is_deleted=False)

    # GET - Retrieve a single contact
    def get(self, request, pk):

        contact = self.get_object(pk)

        serializer = ContactSerializer(contact)

        return Response(
            {
                "message": "Contact retrieved successfully.",
                "data": serializer.data
            },
            status=status.HTTP_200_OK
        )


# =====================================================
# CONTACT DELETE API
# =====================================================

class ContactDeleteAPIView(APIView):

    authentication_classes = [SessionAuthentication]
    permission_classes = [IsActiveSuperuser]

    # DELETE - Delete a contact
    def delete(self, request, pk):

        contact = get_object_or_404(Contact, id=pk,is_deleted=False)

        contact_id = str(contact.id)
        contact_name = contact.name
        contact_email = contact.email

        contact.delete()

        return Response(
            {
                "message": "Contact deleted successfully.",
                "data": {
                    "id": contact_id,
                    "name": contact_name,
                    "email": contact_email
                }
            },
            status=status.HTTP_200_OK
        )

class NewsletterSubscriptionListAPIView(APIView):

    authentication_classes = [SessionAuthentication]
    permission_classes = [IsActiveSuperuser]

    # GET - Retrieve all newsletter subscriptions
    def get(self, request):

        subscriptions = NewsletterSubscription.objects.filter(
            is_deleted=False
        ).order_by(
            "-created_at"
        )

        serializer = NewsletterSubscriptionSerializer(
            subscriptions,
            many=True
        )

        return Response(
            {
                "message": "Newsletter subscriptions retrieved successfully.",
                "count": subscriptions.count(),
                "data": serializer.data
            },
            status=status.HTTP_200_OK
        )


# =====================================================
# NEWSLETTER SUBSCRIPTION DETAIL API
# =====================================================

class NewsletterSubscriptionDetailAPIView(APIView):

    authentication_classes = [SessionAuthentication]
    permission_classes = [IsActiveSuperuser]

    def get_object(self, pk):

        return get_object_or_404(
            NewsletterSubscription,
            id=pk,
            is_deleted=False
        )

    # GET - Retrieve a single newsletter subscription
    def get(self, request, pk):

        subscription = self.get_object(pk)

        serializer = NewsletterSubscriptionSerializer(subscription)

        return Response(
            {
                "message": "Newsletter subscription retrieved successfully.",
                "data": serializer.data
            },
            status=status.HTTP_200_OK
        )


# =====================================================
# NEWSLETTER SUBSCRIPTION DELETE API
# =====================================================

class NewsletterSubscriptionDeleteAPIView(APIView):

    authentication_classes = [SessionAuthentication]
    permission_classes = [IsActiveSuperuser]

    # DELETE - Delete a newsletter subscription
    def delete(self, request, pk):

        subscription = get_object_or_404(
            NewsletterSubscription,
            id=pk,
            is_deleted=False
        )

        subscription_id = str(subscription.id)
        subscription_email = subscription.email

        subscription.delete()

        return Response(
            {
                "message": "Newsletter subscription deleted successfully.",
                "data": {
                    "id": subscription_id,
                    "email": subscription_email
                }
            },
            status=status.HTTP_200_OK
        )   