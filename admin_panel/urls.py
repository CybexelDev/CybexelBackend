
from django.urls import path, include
from rest_framework.routers import DefaultRouter

from . import views


# ==========================================
# CRUD API ROUTER
# ==========================================

router = DefaultRouter()

router.register(
    "job-classifications",
    views.JobClassificationViewSet,
    basename="job-classification"
)

router.register(
    "employment-types",
    views.EmploymentTypeViewSet,
    basename="employment-type"
)

router.register(
    "work-arrangements",
    views.WorkArrangementViewSet,
    basename="work-arrangement"
)

router.register(
    "hiring-categories",
    views.HiringCategoryViewSet,
    basename="hiring-category"
)

router.register(
    "experience-based-hiring-types",
    views.ExperienceBasedHiringTypeViewSet,
    basename="experience-based-hiring-type"
)

router.register(
    "work-flexibility-types",
    views.WorkFlexibilityTypeViewSet,
    basename="work-flexibility-type"
)

router.register(
    "job-seniority-levels",
    views.JobSeniorityLevelViewSet,
    basename="job-seniority-level"
)

router.register(
    "seniority-labels",
    views.SeniorityLabelViewSet,
    basename="seniority-label"
)

router.register(
    "specialization-labels",
    views.SpecializationLabelViewSet,
    basename="specialization-label"
)

router.register(
    "cores-in-development",
    views.CoreInDevelopmentViewSet,
    basename="core-in-development"
)

router.register(
    "job-categories",
    views.JobCategoryViewSet,
    basename="job-category"
)

router.register(
    "hiring-statuses",
    views.HiringStatusViewSet,
    basename="hiring-status"
)


# ==========================================
# URL PATTERNS
# ==========================================

urlpatterns = [

    # --------------------------------------
    # MASTER ADMIN TEMPLATE URLS
    # --------------------------------------

    path(
        "base/",
        views.base,
        name="base"
    ),

    path(
        "login/",
        views.master_admin_login,
        name="master_admin_login"
    ),

    path(
        "logout/",
        views.master_admin_logout,
        name="master_admin_logout"
    ),

    path(
        "dashboard/",
        views.master_dashboard,
        name="master_dashboard"
    ),

    # --------------------------------------
    # JOB MANAGEMENT TEMPLATE URLS
    # --------------------------------------

    path(
        "job-masters/",
        views.job_master_crud,
        name="job_master_crud"
    ),

    path(
        "jobs/",
        views.job_crud,
        name="job_crud"
    ),

    path(
        "jobs/<uuid:pk>/",
        views.job_crud,
        name="job_edit"
    ),

    # --------------------------------------
    # SUPERUSER SESSION AUTHENTICATION APIs
    # --------------------------------------

    path(
        "csrf/",
        views.get_csrf_token,
        name="get_csrf_token"
    ),

    path(
        "superuser-login/",
        views.SuperuserSessionLoginAPIView.as_view(),
        name="superuser_session_login"
    ),

    path(
        "superuser-logout/",
        views.SuperuserSessionLogoutAPIView.as_view(),
        name="superuser_session_logout"
    ),

    # --------------------------------------
    # MASTER DATA CRUD APIs
    # --------------------------------------

    path(
        "",
        include(router.urls)
    ),

]
