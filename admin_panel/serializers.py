from rest_framework import serializers
from .models import *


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
