from rest_framework import generics
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny
from django.shortcuts import get_object_or_404
from rest_framework.parsers import MultiPartParser, FormParser
from admin_panel.models import *
from .serializers import *
from .email_utils import send_contact_notification, send_candidate_notification

class JobAPIView(APIView):

    permission_classes = [AllowAny]

    def get(self, request, pk=None):

        if pk:
            job = get_object_or_404(Job, id=pk)

            serializer = JobSerializer(job)

            return Response({
                "status": True,
                "message": "Job retrieved successfully.",
                "data": serializer.data
            }, status=status.HTTP_200_OK)

        jobs = Job.objects.select_related(
            "employment_type"
        ).all()

        serializer = JobSerializer(jobs, many=True)

        return Response({
            "status": True,
            "message": "Jobs retrieved successfully.",
            "count": jobs.count(),
            "data": serializer.data
        }, status=status.HTTP_200_OK)



class JobFullDetailAPIView(APIView):

    permission_classes = [AllowAny]

    def get_queryset(self):

        return Job.objects.select_related(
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
            "hiring_status"
        )

    # GET ALL JOBS
    def get(self, request, pk=None):

        if pk:

            job = get_object_or_404(
                self.get_queryset(),
                id=pk
            )

            serializer = JobFullDetailSerializer(job)

            return Response({
                "status": True,
                "message": "Job details retrieved successfully.",
                "data": serializer.data
            }, status=status.HTTP_200_OK)

        jobs = self.get_queryset()

        serializer = JobFullDetailSerializer(
            jobs,
            many=True
        )

        return Response({
            "status": True,
            "message": "All job details retrieved successfully.",
            "count": jobs.count(),
            "data": serializer.data
        }, status=status.HTTP_200_OK)


class CandidateProfileCreateAPIView(APIView):

    permission_classes = [AllowAny]

    parser_classes = [
        MultiPartParser,
        FormParser
    ]

    def post(self, request):

        serializer = CandidateProfileSerializer(
            data=request.data
        )

        if serializer.is_valid():

            candidate = serializer.save()
            send_candidate_notification(candidate)
            return Response(
                {
                    "status": True,
                    "message": "Candidate profile created successfully.",
                    "data": CandidateProfileSerializer(candidate).data
                },
                status=status.HTTP_201_CREATED
            )

        return Response(
            {
                "status": False,
                "message": "Candidate profile creation failed.",
                "errors": serializer.errors
            },
            status=status.HTTP_400_BAD_REQUEST
        )

class BlogListAPIView(generics.ListAPIView):
    queryset = Blog.objects.all()
    serializer_class = BlogSerializer
    permission_classes = [AllowAny]


class BlogDetailAPIView(generics.RetrieveAPIView):
    queryset = Blog.objects.all()
    serializer_class = BlogSerializer
    permission_classes = [AllowAny]

    lookup_field = "id"

class ContactCreateAPIView(generics.CreateAPIView):

    queryset = Contact.objects.all()
    serializer_class = ContactSerializer
    permission_classes = [AllowAny]

    def create(self, request, *args, **kwargs):

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        contact = serializer.save()
        send_contact_notification(contact)
        return Response(
            {
                "status": True,
                "message": "Contact submitted successfully.",
                "data": ContactSerializer(contact).data
            },
            status=status.HTTP_201_CREATED
        )

class NewsletterSubscriptionAPIView(generics.CreateAPIView):

    queryset = NewsletterSubscription.objects.filter(
        is_deleted=False
    )

    serializer_class = NewsletterSubscriptionSerializer
    permission_classes = [AllowAny]

    def create(self, request, *args, **kwargs):

        serializer = self.get_serializer(data=request.data)

        serializer.is_valid(raise_exception=True)

        subscription = serializer.save()

        return Response(
            {
                "status": True,
                "message": "Newsletter subscribed successfully.",
                "data": {
                    "id": str(subscription.id),
                    "email": subscription.email
                }
            },
            status=status.HTTP_201_CREATED
        )