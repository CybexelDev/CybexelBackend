from rest_framework import serializers
from .models import *
from django.core.exceptions import ValidationError as DjangoValidationError


class JobClassificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = JobClassification
        fields = "__all__"


class EmploymentTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = EmploymentType
        fields = "__all__"


class WorkArrangementSerializer(serializers.ModelSerializer):
    class Meta:
        model = WorkArrangement
        fields = "__all__"


class HiringCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = HiringCategory
        fields = "__all__"


class ExperienceBasedHiringTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExperienceBasedHiringType
        fields = "__all__"


class WorkFlexibilityTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = WorkFlexibilityType
        fields = "__all__"


class JobSeniorityLevelSerializer(serializers.ModelSerializer):
    class Meta:
        model = JobSeniorityLevel
        fields = "__all__"


class SeniorityLabelSerializer(serializers.ModelSerializer):
    class Meta:
        model = SeniorityLabel
        fields = "__all__"


class SpecializationLabelSerializer(serializers.ModelSerializer):
    class Meta:
        model = SpecializationLabel
        fields = "__all__"


class CoreInDevelopmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = CoreInDevelopment
        fields = "__all__"


class JobCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = JobCategory
        fields = "__all__"


class HiringStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = HiringStatus
        fields = "__all__"


class JobSerializer(serializers.ModelSerializer):

    class Meta:
        model = Job
        fields = "__all__"

        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
        ]

    def validate_responsibilities(self, value):

        if not isinstance(value, list):
            raise serializers.ValidationError(
                "Responsibilities must be a list."
            )

        if not all(
            isinstance(item, str) and item.strip()
            for item in value
        ):
            raise serializers.ValidationError(
                "Each responsibility must be a non-empty text value."
            )

        return [item.strip() for item in value]

    def validate_skills(self, value):

        if not isinstance(value, list):
            raise serializers.ValidationError(
                "Skills must be a list."
            )

        if not all(
            isinstance(item, str) and item.strip()
            for item in value
        ):
            raise serializers.ValidationError(
                "Each skill must be a non-empty text value."
            )

        return [item.strip() for item in value]

    def validate(self, attrs):

        # Validate the complete model, including model.clean().
        instance = self.instance or Job()

        for field_name, value in attrs.items():
            setattr(instance, field_name, value)

        try:
            instance.full_clean()

        except DjangoValidationError as exc:
            if hasattr(exc, "message_dict"):
                raise serializers.ValidationError(exc.message_dict)

            raise serializers.ValidationError(exc.messages)

        return attrs

    def create(self, validated_data):

        instance = Job(**validated_data)
        instance.full_clean()
        instance.save()

        return instance

    def update(self, instance, validated_data):

        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        instance.full_clean()
        instance.save()

        return instance

class CandidateProfileSerializer(serializers.ModelSerializer):

    resume = serializers.FileField(read_only=True)

    class Meta:
        model = CandidateProfile

        fields = "__all__"

        read_only_fields = [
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

from .utils import compress_blog_image


class BlogSerializer(serializers.ModelSerializer):

    image = serializers.ImageField(
        required=False,
        allow_null=True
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

        read_only_fields = ["id", "date_of_add"]

    def validate_image(self, value):

        if value:
            return compress_blog_image(value)

        return value

    def to_representation(self, instance):

        data = super().to_representation(instance)

        if instance.image:
            data["image"] = instance.image.build_url(
                transformation=[
                    {"quality": "auto:good"},
                    {"fetch_format": "webp"}
                ]
            )

        return data

class ContactSerializer(serializers.ModelSerializer):

    class Meta:
        model = Contact
        fields = "__all__"

        read_only_fields = [
            "id",
            "name",
            "email",
            "subject",
        ]

class NewsletterSubscriptionSerializer(serializers.ModelSerializer):

    class Meta:
        model = NewsletterSubscription
        fields = "__all__"

        read_only_fields = [
            "id",
            "email",
            "created_at",
        ]