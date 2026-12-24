# from django.contrib import admin
# from .models import *

# admin.site.register(JobClassification)
# admin.site.register(EmploymentType)
# admin.site.register(WorkArrangement)
# admin.site.register(HiringCategory)
# admin.site.register(ExperienceBasedHiringType)
# admin.site.register(WorkFlexibilityType)
# admin.site.register(SeniorityLabel)
# admin.site.register(JobSeniorityLevel)
# admin.site.register(SpecializationLabel)
# admin.site.register(HiringStatus)
# admin.site.register(CoreInDevelopment)
# admin.site.register(JobCategory)
# admin.site.register(Job)
# admin.site.register(CandidateProfile)
# admin.site.register(Blog)
# admin.site.register(Contact)
# admin.site.register(NewsletterSubscription)


from django.contrib import admin
from django import forms

from .models import (
    JobClassification,
    EmploymentType,
    WorkArrangement,
    HiringCategory,
    ExperienceBasedHiringType,
    WorkFlexibilityType,
    SeniorityLabel,
    JobSeniorityLevel,
    SpecializationLabel,
    HiringStatus,
    CoreInDevelopment,
    JobCategory,
    Job,
    CandidateProfile,
    Blog,
    Contact,
    NewsletterSubscription,
)


# ==========================================
# SAFE RESUME WIDGET
# ==========================================

class SafeResumeWidget(forms.ClearableFileInput):

    def is_initial(self, value):

        if not value:
            return False

        try:
            return (
                bool(value.name)
                and value.storage.exists(value.name)
            )

        except (OSError, ValueError):
            return False


# ==========================================
# CANDIDATE PROFILE ADMIN FORM
# ==========================================

class CandidateProfileAdminForm(forms.ModelForm):

    class Meta:
        model = CandidateProfile
        fields = "__all__"
        widgets = {
            "resume": SafeResumeWidget(),
        }


# ==========================================
# CANDIDATE PROFILE ADMIN
# ==========================================

@admin.register(CandidateProfile)
class CandidateProfileAdmin(admin.ModelAdmin):

    form = CandidateProfileAdminForm

    list_display = (
        "name",
        "email",
        "phone",
        "location",
        "resume_status",
        "is_deleted",
        "created_at",
    )

    list_filter = (
        "is_deleted",
        "created_at",
    )

    search_fields = (
        "name",
        "email",
        "phone",
    )

    readonly_fields = (
        "id",
        "created_at",
        "updated_at",
        "resume_status",
    )

    ordering = (
        "-created_at",
    )

    @admin.display(description="Resume Status")
    def resume_status(self, obj):

        if not obj.resume:
            return "No resume uploaded"

        try:
            if obj.resume.storage.exists(obj.resume.name):
                return "Resume available"

            return "Resume file missing"

        except (OSError, ValueError):
            return "Resume file missing"


# ==========================================
# OTHER MODEL REGISTRATIONS
# ==========================================

admin.site.register(JobClassification)
admin.site.register(EmploymentType)
admin.site.register(WorkArrangement)
admin.site.register(HiringCategory)
admin.site.register(ExperienceBasedHiringType)
admin.site.register(WorkFlexibilityType)
admin.site.register(SeniorityLabel)
admin.site.register(JobSeniorityLevel)
admin.site.register(SpecializationLabel)
admin.site.register(HiringStatus)
admin.site.register(CoreInDevelopment)
admin.site.register(JobCategory)
admin.site.register(Job)
admin.site.register(Blog)
admin.site.register(Contact)
admin.site.register(NewsletterSubscription)