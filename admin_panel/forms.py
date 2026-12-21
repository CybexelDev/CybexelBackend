from django import forms
from .models import *

class JobClassificationForm(forms.ModelForm):

    class Meta:
        model = JobClassification
        fields = [
            "category",
            "department",
            "team",
        ]

        widgets = {
            "category": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter category"
            }),
            "department": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter department"
            }),
            "team": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter team"
            }),
        }

    def clean(self):
        cleaned_data = super().clean()

        category = cleaned_data.get("category")
        department = cleaned_data.get("department")
        team = cleaned_data.get("team")

        if category and department and team:

            duplicate = JobClassification.objects.filter(
                category__iexact=category.strip(),
                department__iexact=department.strip(),
                team__iexact=team.strip()
            )

            if self.instance.pk:
                duplicate = duplicate.exclude(pk=self.instance.pk)

            if duplicate.exists():
                raise forms.ValidationError(
                    "This Category, Department and Team combination already exists."
                )

        return cleaned_data

class EmploymentTypeForm(forms.ModelForm):
    class Meta:
        model = EmploymentType
        fields = ["employment_type"]

        widgets = {
            "employment_type": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter employment type"
            }),
        }


class WorkArrangementForm(forms.ModelForm):
    class Meta:
        model = WorkArrangement
        fields = ["work_arrangement"]

        widgets = {
            "work_arrangement": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter work arrangement"
            }),
        }


class HiringCategoryForm(forms.ModelForm):
    class Meta:
        model = HiringCategory
        fields = ["hiring_category"]

        widgets = {
            "hiring_category": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter hiring category"
            }),
        }


class ExperienceBasedHiringTypeForm(forms.ModelForm):
    class Meta:
        model = ExperienceBasedHiringType
        fields = ["experience_based_hiring_type"]

        widgets = {
            "experience_based_hiring_type": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter experience based hiring type"
            }),
        }


class WorkFlexibilityTypeForm(forms.ModelForm):
    class Meta:
        model = WorkFlexibilityType
        fields = ["work_flexibility_type"]

        widgets = {
            "work_flexibility_type": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter work flexibility type"
            }),
        }


class JobSeniorityLevelForm(forms.ModelForm):
    class Meta:
        model = JobSeniorityLevel
        fields = ["job_seniority_level"]

        widgets = {
            "job_seniority_level": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter job seniority level"
            }),
        }


class SeniorityLabelForm(forms.ModelForm):
    class Meta:
        model = SeniorityLabel
        fields = ["seniority_label"]

        widgets = {
            "seniority_label": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter seniority label"
            }),
        }


class SpecializationLabelForm(forms.ModelForm):
    class Meta:
        model = SpecializationLabel
        fields = ["specialization_label"]

        widgets = {
            "specialization_label": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter specialization label"
            }),
        }


class HiringStatusForm(forms.ModelForm):
    class Meta:
        model = HiringStatus
        fields = ["status"]

        widgets = {
            "status": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter hiring status"
            }),
        }

class CoreInDevelopmentForm(forms.ModelForm):

    class Meta:
        model = CoreInDevelopment
        fields = ["name"]

        widgets = {
            "name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter Core in Development",
            }),
        }

class JobCategoryForm(forms.ModelForm):

    class Meta:
        model = JobCategory
        fields = ["name"]

        widgets = {
            "name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter Job Category",
            }),
        }

class JobForm(forms.ModelForm):

    responsibilities = forms.CharField(
        label="Responsibilities",
        required=False,
        widget=forms.Textarea(attrs={
            "class": "form-control",
            "rows": 5,
            "placeholder": "Enter each responsibility on a new line"
        }),
        help_text="Enter one responsibility per line."
    )

    skills = forms.CharField(
        label="Required Skills",
        required=False,
        widget=forms.Textarea(attrs={
            "class": "form-control",
            "rows": 5,
            "placeholder": "Enter each skill on a new line"
        }),
        help_text="Enter one skill per line."
    )

    class Meta:
        model = Job

        fields = [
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
        ]

        widgets = {
            "classification": forms.Select(attrs={
                "class": "form-select"
            }),
            "employment_type": forms.Select(attrs={
                "class": "form-select"
            }),
            "work_arrangement": forms.Select(attrs={
                "class": "form-select"
            }),
            "hiring_category": forms.Select(attrs={
                "class": "form-select"
            }),
            "experience_based_hiring_type": forms.Select(attrs={
                "class": "form-select"
            }),
            "work_flexibility_type": forms.Select(attrs={
                "class": "form-select"
            }),
            "job_seniority_level": forms.Select(attrs={
                "class": "form-select"
            }),
            "seniority_label": forms.Select(attrs={
                "class": "form-select"
            }),
            "specialization_label": forms.Select(attrs={
                "class": "form-select"
            }),
            "hiring_status": forms.Select(attrs={
                "class": "form-select"
            }),
            "job_category": forms.Select(attrs={
                "class": "form-select"
            }),
            "job_title": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter job title"
            }),
            "experience": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "e.g. 2-4 Years"
            }),
            "location": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter job location"
            }),
            "description": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 5,
                "placeholder": "Enter job description"
            }),
            "working_hours": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "e.g. 9 AM - 6 PM"
            }),
            "is_salary_negotiable": forms.CheckboxInput(attrs={
                "class": "form-check-input"
            }),
            "job_status": forms.Select(attrs={
                "class": "form-select"
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Convert saved JSON lists into one item per line for editing.
        if self.instance and self.instance.pk:
            self.initial["responsibilities"] = "\n".join(
                self.instance.responsibilities or []
            )
            self.initial["skills"] = "\n".join(
                self.instance.skills or []
            )

    def clean_responsibilities(self):
        value = self.cleaned_data.get("responsibilities", "")

        return [
            item.strip()
            for item in value.splitlines()
            if item.strip()
        ]

    def clean_skills(self):
        value = self.cleaned_data.get("skills", "")

        return [
            item.strip()
            for item in value.splitlines()
            if item.strip()
        ]