
from django.db import models
import uuid
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from cloudinary_storage.storage import RawMediaCloudinaryStorage
from .validators import (
    validate_required_text,
    validate_safe_text,
    validate_candidate_phone,
    validate_candidate_email,
    validate_resume_file,
)
from django.core.validators import (
    validate_email,
    validate_slug,
)
from cloudinary.models import CloudinaryField

from .resume_utils import process_resume

class JobClassification(models.Model):
    category = models.CharField(
        max_length=150,
        verbose_name="Category",
        validators=[validate_required_text, validate_safe_text]
    )

    department = models.CharField(
        max_length=150,
        verbose_name="Department",
        validators=[validate_required_text, validate_safe_text]
    )

    team = models.CharField(
        max_length=150,
        verbose_name="Team",
        validators=[validate_required_text, validate_safe_text]
    )

    class Meta:
        db_table = "job_classification"
        verbose_name = "Job Classification"
        verbose_name_plural = "Job Classifications"
        ordering = ["category", "department", "team"]
        unique_together = ("category", "department", "team")

    def __str__(self):
        return f"{self.category} - {self.department} - {self.team}"


class EmploymentType(models.Model):
    employment_type = models.CharField(
        max_length=100,
        unique=True,
        verbose_name="Employment Type",
        validators=[validate_required_text, validate_safe_text]
    )

    class Meta:
        db_table = "employment_type"
        verbose_name = "Employment Type"
        verbose_name_plural = "Employment Types"
        ordering = ["employment_type"]

    def __str__(self):
        return self.employment_type


class WorkArrangement(models.Model):
    work_arrangement = models.CharField(
        max_length=100,
        unique=True,
        verbose_name="Work Arrangement",
        validators=[validate_required_text, validate_safe_text]
    )

    class Meta:
        db_table = "work_arrangement"
        verbose_name = "Work Arrangement"
        verbose_name_plural = "Work Arrangements"
        ordering = ["work_arrangement"]

    def __str__(self):
        return self.work_arrangement


class HiringCategory(models.Model):
    hiring_category = models.CharField(
        max_length=150,
        unique=True,
        verbose_name="Hiring Category",
        validators=[validate_required_text, validate_safe_text]
    )

    class Meta:
        db_table = "hiring_category"
        verbose_name = "Hiring Category"
        verbose_name_plural = "Hiring Categories"
        ordering = ["hiring_category"]

    def __str__(self):
        return self.hiring_category


class ExperienceBasedHiringType(models.Model):
    experience_based_hiring_type = models.CharField(
        max_length=150,
        unique=True,
        verbose_name="Experience Based Hiring Type",
        validators=[validate_required_text, validate_safe_text]
    )

    class Meta:
        db_table = "experience_based_hiring_type"
        verbose_name = "Experience Based Hiring Type"
        verbose_name_plural = "Experience Based Hiring Types"
        ordering = ["experience_based_hiring_type"]

    def __str__(self):
        return self.experience_based_hiring_type


class WorkFlexibilityType(models.Model):
    work_flexibility_type = models.CharField(
        max_length=150,
        unique=True,
        verbose_name="Work Flexibility Type",
        validators=[validate_required_text, validate_safe_text]
    )

    class Meta:
        db_table = "work_flexibility_type"
        verbose_name = "Work Flexibility Type"
        verbose_name_plural = "Work Flexibility Types"
        ordering = ["work_flexibility_type"]

    def __str__(self):
        return self.work_flexibility_type


class JobSeniorityLevel(models.Model):
    job_seniority_level = models.CharField(
        max_length=150,
        unique=True,
        verbose_name="Job Seniority Level",
        validators=[validate_required_text, validate_safe_text]
    )

    class Meta:
        db_table = "job_seniority_level"
        verbose_name = "Job Seniority Level"
        verbose_name_plural = "Job Seniority Levels"
        ordering = ["job_seniority_level"]

    def __str__(self):
        return self.job_seniority_level


class SeniorityLabel(models.Model):
    seniority_label = models.CharField(
        max_length=150,
        unique=True,
        verbose_name="Seniority Label",
        validators=[validate_required_text, validate_safe_text]
    )

    class Meta:
        db_table = "seniority_label"
        verbose_name = "Seniority Label"
        verbose_name_plural = "Seniority Labels"
        ordering = ["seniority_label"]

    def __str__(self):
        return self.seniority_label


class SpecializationLabel(models.Model):
    specialization_label = models.CharField(
        max_length=150,
        unique=True,
        verbose_name="Specialization Label",
        validators=[validate_required_text, validate_safe_text]
    )

    class Meta:
        db_table = "specialization_label"
        verbose_name = "Specialization Label"
        verbose_name_plural = "Specialization Labels"
        ordering = ["specialization_label"]

    def __str__(self):
        return self.specialization_label

class CoreInDevelopment(models.Model):

    name = models.CharField(
        max_length=150,
        unique=True,
        verbose_name="Core in Development",
        validators=[
            validate_required_text,
            validate_safe_text
        ]
    )

    class Meta:
        db_table = "core_in_development"
        verbose_name = "Core in Development"
        verbose_name_plural = "Cores in Development"
        ordering = ["name"]

    def __str__(self):
        return self.name

class JobCategory(models.Model):

    name = models.CharField(
        max_length=150,
        unique=True,
        verbose_name="Job Category",
        validators=[
            validate_required_text,
            validate_safe_text
        ]
    )

    class Meta:
        db_table = "job_category"
        verbose_name = "Job Category"
        verbose_name_plural = "Job Categories"
        ordering = ["name"]

    def __str__(self):
        return self.name

class HiringStatus(models.Model):

    status = models.CharField(
        max_length=100,
        unique=True,
        verbose_name="Hiring Status",
        validators=[
            validate_required_text,
            validate_safe_text,
        ]
    )

    class Meta:
        db_table = "hiring_status"
        verbose_name = "Hiring Status"
        verbose_name_plural = "Hiring Statuses"
        ordering = ["status"]

    def save(self, *args, **kwargs):
        self.status = self.status.strip()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.status


class Job(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        unique=True,
        verbose_name="Job ID"
    )

    class JobStatus(models.TextChoices):
        ACTIVE = "active", "Active"
        INACTIVE = "inactive", "Inactive"

    # Job Classification
    classification = models.ForeignKey(
        JobClassification,
        on_delete=models.PROTECT,
        related_name="jobs",
        verbose_name="Category / Department / Team"
    )

    # Core in Development
    core_in_development = models.ForeignKey(
        CoreInDevelopment,
        on_delete=models.PROTECT,
        related_name="jobs",
        verbose_name="Core in Development",
        null=True,
        blank=True
    )

    # Job Category
    job_category = models.ForeignKey(
        JobCategory,
        on_delete=models.PROTECT,
        related_name="jobs",
        verbose_name="Job Category",
        null=True,
        blank=True
    )

    # Employment Details
    employment_type = models.ForeignKey(
        EmploymentType,
        on_delete=models.PROTECT,
        related_name="jobs"
    )

    work_arrangement = models.ForeignKey(
        WorkArrangement,
        on_delete=models.PROTECT,
        related_name="jobs"
    )

    hiring_category = models.ForeignKey(
        HiringCategory,
        on_delete=models.PROTECT,
        related_name="jobs"
    )

    experience_based_hiring_type = models.ForeignKey(
        ExperienceBasedHiringType,
        on_delete=models.PROTECT,
        related_name="jobs"
    )

    work_flexibility_type = models.ForeignKey(
        WorkFlexibilityType,
        on_delete=models.PROTECT,
        related_name="jobs"
    )

    job_seniority_level = models.ForeignKey(
        JobSeniorityLevel,
        on_delete=models.PROTECT,
        related_name="jobs"
    )

    seniority_label = models.ForeignKey(
        SeniorityLabel,
        on_delete=models.PROTECT,
        related_name="jobs"
    )

    specialization_label = models.ForeignKey(
        SpecializationLabel,
        on_delete=models.PROTECT,
        related_name="jobs"
    )

    hiring_status = models.ForeignKey(
        HiringStatus,
        on_delete=models.PROTECT,
        related_name="jobs"
    )

    # Basic Job Information
    job_title = models.CharField(
        max_length=200,
        verbose_name="Job Title",
        validators=[
            validate_required_text,
            validate_safe_text
        ]
    )

    experience = models.CharField(
        max_length=100,
        verbose_name="Experience",
        validators=[
            validate_required_text,
            validate_safe_text
        ]
    )

    location = models.CharField(
        max_length=255,
        verbose_name="Location",
        validators=[
            validate_required_text,
            validate_safe_text
        ]
    )

    description = models.TextField(
        verbose_name="Job Description",
        validators=[validate_required_text]
    )

    # JSON Fields
    responsibilities = models.JSONField(
        default=list,
        verbose_name="Responsibilities"
    )

    skills = models.JSONField(
        default=list,
        verbose_name="Required Skills"
    )

    # Working Hours
    working_hours = models.CharField(
        max_length=100,
        verbose_name="Working Hours",
        validators=[
            validate_required_text,
            validate_safe_text
        ]
    )

    # Salary Negotiability
    is_salary_negotiable = models.BooleanField(
        default=False,
        verbose_name="Salary Negotiable"
    )

    # Job Active / Inactive Status
    job_status = models.CharField(
        max_length=20,
        choices=JobStatus.choices,
        default=JobStatus.ACTIVE,
        verbose_name="Job Status"
    )
    # Soft Delete
    is_deleted = models.BooleanField(
        default=False,
        verbose_name="Soft Deleted"
    )
    # Timestamps
    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        db_table = "job"
        verbose_name = "Job"
        verbose_name_plural = "Jobs"
        ordering = ["-created_at"]
    def delete(self, using=None, keep_parents=False):
        self.is_deleted = True
        self.save(
            using=using,
            update_fields=["is_deleted", "updated_at"]
        )

    def __str__(self):
        return self.job_title

    def clean(self):
        super().clean()

        for field_name in ["responsibilities", "skills"]:
            values = getattr(self, field_name)

            if not isinstance(values, list):
                raise ValidationError({
                    field_name: f"{field_name.replace('_', ' ').title()} must be a list."
                })

            if not all(
                isinstance(item, str) and item.strip()
                for item in values
            ):
                raise ValidationError({
                    field_name: "Each item must be a non-empty text value."
                })

            setattr(
                self,
                field_name,
                [item.strip() for item in values]
            )





class CandidateProfile(models.Model):

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        unique=True,
        verbose_name="Candidate ID"
    )

    # Required fields

    name = models.CharField(
        max_length=150,
        validators=[
            validate_required_text,
            validate_safe_text
        ],
        verbose_name="Candidate Name"
    )

    email = models.EmailField(
        max_length=254,
        validators=[
            validate_candidate_email
        ],
        verbose_name="Email Address"
    )

    phone = models.CharField(
        max_length=20,
        validators=[
            validate_candidate_phone
        ],
        verbose_name="Phone Number"
    )

    location = models.CharField(
        max_length=255,
        validators=[
            validate_required_text,
            validate_safe_text
        ],
        verbose_name="Location"
    )

    resume = models.FileField(
        upload_to="candidate_resumes/",
        storage=RawMediaCloudinaryStorage(),
        validators=[
            validate_resume_file
        ],
        verbose_name="Resume"
    )

    # Optional fields

    linkedin_profile_url = models.URLField(
        max_length=500,
        blank=True,
        null=True,
        verbose_name="LinkedIn Profile URL"
    )

    current_role_title = models.CharField(
        max_length=150,
        blank=True,
        null=True,
        validators=[validate_safe_text],
        verbose_name="Current Role Title"
    )

    experience = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        validators=[validate_safe_text],
        verbose_name="Experience"
    )

    working_company = models.CharField(
        max_length=200,
        blank=True,
        null=True,
        validators=[validate_safe_text],
        verbose_name="Current Working Company"
    )

    salary_expected = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        validators=[validate_safe_text],
        verbose_name="Expected Salary"
    )

    notice_period = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        validators=[validate_safe_text],
        verbose_name="Notice Period"
    )

    earliest_start_date = models.CharField(
        blank=True,
        null=True,
        validators=[validate_safe_text],
        verbose_name="Earliest Start Date"
    )

    portfolio_website_url = models.URLField(
        max_length=500,
        blank=True,
        null=True,
        verbose_name="Portfolio Website URL"
    )

    behance_gallery_url = models.URLField(
        max_length=500,
        blank=True,
        null=True,
        verbose_name="Behance Gallery URL"
    )
    is_deleted = models.BooleanField(
        default=False,
        verbose_name="Soft Deleted"
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        db_table = "candidate_profile"
        verbose_name = "Candidate Profile"
        verbose_name_plural = "Candidate Profiles"
        ordering = ["-created_at"]

    def __str__(self):
        return self.name

    def delete(self, using=None, keep_parents=False):

        self.is_deleted = True

        self.save(
            using=using,
            update_fields=["is_deleted", "updated_at"]
        )

    def save(self, *args, **kwargs):

        if self.resume and not self.resume._committed:

            self.resume = process_resume(self.resume)

        super().save(*args, **kwargs)


class Blog(models.Model):

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        verbose_name="Blog ID"
    )

    header = models.CharField(
        max_length=255,
        validators=[
            validate_required_text,
            validate_safe_text
        ],
        verbose_name="Blog Title"
    )

    blog_header = models.CharField(
        max_length=255,
        validators=[
            validate_required_text,
            validate_safe_text
        ],
        verbose_name="Blog Header"
    )

    blog_paragraph = models.TextField(
        validators=[
            validate_required_text,
            validate_safe_text
        ],
        verbose_name="Blog Content"
    )
    image = CloudinaryField(
        folder="blog_images",
        resource_type="image",
        blank=True,
        null=True,
        verbose_name="Blog Image"
    )

    date_of_add = models.DateField(
        auto_now_add=True,
        verbose_name="Date Added"
    )

    class Meta:
        db_table = "blog"
        verbose_name = "Blog"
        verbose_name_plural = "Blogs"
        ordering = ["-date_of_add"]

    def __str__(self):
        return self.header


class Contact(models.Model):

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    name = models.CharField(
        max_length=150,
        verbose_name="Name"
    )

    email = models.EmailField(
        max_length=254,
        validators=[validate_email],
        verbose_name="Email"
    )

    subject = models.CharField(
        max_length=255,
        verbose_name="Subject"
    )
    is_deleted = models.BooleanField(
        default=False,
        verbose_name="Soft Deleted"
    )

    class Meta:
        db_table = "contact"
        verbose_name = "Contact"
        verbose_name_plural = "Contacts"
        ordering = ["-id"]

    def __str__(self):
        return f"{self.name} - {self.subject}"
    
    def delete(self, using=None, keep_parents=False):
        self.is_deleted = True
        self.save(
            using=using,
            update_fields=["is_deleted"]
        )

class NewsletterSubscription(models.Model):

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    email = models.EmailField(
        max_length=254,
        verbose_name="Email Address"
    )
    is_deleted = models.BooleanField(
        default=False,
        verbose_name="Soft Deleted"
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        db_table = "newsletter_subscription"
        verbose_name = "Newsletter Subscription"
        verbose_name_plural = "Newsletter Subscriptions"
        ordering = ["-created_at"]

        constraints = [
            models.UniqueConstraint(
                fields=["email"],
                condition=models.Q(is_deleted=False),
                name="unique_active_newsletter_email"
            )
        ]

    def __str__(self):
        return self.email

    def delete(self, using=None, keep_parents=False):
        self.is_deleted = True
        self.save(
            using=using,
            update_fields=["is_deleted"]
        )
