from django.urls import path
from .views import *

urlpatterns = [
    path(
        "jobs/",
        JobAPIView.as_view(),
        name="job-list-create"
    ),
    path(
        "jobs/full-details/<uuid:pk>/",
        JobFullDetailAPIView.as_view(),
        name="job-full-detail"
    ),
    path(
        "candidate-profile/create/",
        CandidateProfileCreateAPIView.as_view(),
        name="candidate-profile-create"
    ),
    path("blogs/", BlogListAPIView.as_view(), name="blog-list"),
    path("blogs/<uuid:id>/", BlogDetailAPIView.as_view(), name="blog-detail"),
    path(
        "contact/create/",
        ContactCreateAPIView.as_view(),
        name="contact-create"
    ),
    path(
        "newsletter/subscribe/",
        NewsletterSubscriptionAPIView.as_view(),
        name="newsletter-subscribe"
    ),
]