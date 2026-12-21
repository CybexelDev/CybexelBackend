from django.urls import path
from . import views

urlpatterns = [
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
        "dashboard",
        views.master_dashboard,
        name="master_dashboard"
    ),
    path(
        "job-masters/",
        views.job_master_crud,
        name="job_master_crud"
    ),
    # Job Management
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

]