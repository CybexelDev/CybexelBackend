from rest_framework import serializers
from admin_panel.models import *
from django.utils import timezone


class JobSerializer(serializers.ModelSerializer):

    employment_type_name = serializers.CharField(
        source="employment_type.employment_type",
        read_only=True
    )

    class Meta:
        model = Job
        fields = [
            "id",
            "job_title",
            "experience",
            "skills",
            "employment_type",
            "employment_type_name",
        ]


def serialize_related_object(obj):
    """
    Return all fields of a related master model.
    """

    if obj is None:
        return None

    data = {
        "id": obj.pk,
        "value": str(obj)
    }

    for field in obj._meta.concrete_fields:

        if field.primary_key:
            continue

        if field.is_relation:
            data[field.name] = getattr(obj, field.attname)
        else:
            data[field.name] = getattr(obj, field.name)

    return data




class JobFullDetailSerializer(serializers.ModelSerializer):

    job_status_display = serializers.CharField(
        source="get_job_status_display",
        read_only=True
    )

    posted_ago = serializers.SerializerMethodField()

    def get_posted_ago(self, obj):
        now = timezone.now()
        created_at = obj.created_at

        if not created_at:
            return None

        difference = now - created_at
        seconds = int(difference.total_seconds())

        if seconds < 60:
            return "Posted just now"

        minutes = seconds // 60
        if minutes < 60:
            return f"Posted {minutes} minute{'s' if minutes != 1 else ''} ago"

        hours = minutes // 60
        if hours < 24:
            return f"Posted {hours} hour{'s' if hours != 1 else ''} ago"

        days = hours // 24
        if days < 30:
            return f"Posted {days} day{'s' if days != 1 else ''} ago"

        months = days // 30
        if months < 12:
            return f"Posted {months} month{'s' if months != 1 else ''} ago"

        years = days // 365
        return f"Posted {years} year{'s' if years != 1 else ''} ago"

    class Meta:
        model = Job
        fields = [
            "id",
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
            "job_title",
            "experience",
            "location",
            "description",
            "responsibilities",
            "skills",
            "working_hours",
            "is_salary_negotiable",
            "job_status",
            "job_status_display",
            "created_at",
            "posted_ago",
            "updated_at",
        ]

class CandidateProfileSerializer(serializers.ModelSerializer):

    class Meta:
        model = CandidateProfile

        fields = [
            "id",
            "name",
            "email",
            "phone",
            "location",
            "resume",
            "linkedin_profile_url",
            "current_role_title",
            "experience",
            "working_company",
            "salary_expected",
            "notice_period",
            "earliest_start_date",
            "portfolio_website_url",
            "behance_gallery_url",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
        ]

    def validate_name(self, value):
        value = value.strip()

        if not value:
            raise serializers.ValidationError(
                "Candidate name is required."
            )

        return value

    def validate_email(self, value):
        return value.strip().lower()

    def validate_location(self, value):
        return value.strip()

    def validate_phone(self, value):
        return value.strip()

class BlogSerializer(serializers.ModelSerializer):

    image = serializers.ImageField(
        required=False,
        allow_null=True
    )
    date_of_add = serializers.DateField(
        format="%B %d, %Y",
        read_only=True
    )

    class Meta:
        model = Blog
        fields = [
            "id",
            "header",
            "blog_header",
            "blog_paragraph",
            "image",
            "date_of_add"
        ]

        read_only_fields = [
            "id",
            "date_of_add"
        ]

class ContactSerializer(serializers.ModelSerializer):

    class Meta:
        model = Contact
        fields = [
            "id",
            "name",
            "email",
            "subject",
        ]
        read_only_fields = ["id"]

    def validate_name(self, value):
        value = value.strip()

        if not value:
            raise serializers.ValidationError("Name is required.")

        return value

    def validate_subject(self, value):
        value = value.strip()

        if not value:
            raise serializers.ValidationError("Subject is required.")

        return value

class NewsletterSubscriptionSerializer(serializers.ModelSerializer):

    class Meta:
        model = NewsletterSubscription
        fields = [
            "id",
            "email",
            "created_at"
        ]
        read_only_fields = ["id", "created_at"]

    def validate_email(self, value):

        existing_subscription = NewsletterSubscription.objects.filter(
            email=value,
            is_deleted=False
        ).exists()

        if existing_subscription:
            raise serializers.ValidationError(
                "This email is already subscribed to the newsletter."
            )

        return value