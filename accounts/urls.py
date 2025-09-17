from django.urls import path
from .views import admin_dashboard, signup_success


urlpatterns = [
    path("admin-dashboard/", admin_dashboard, name="admin_dashboard"),
    path("signup-success/", signup_success, name="signup_success"),
]

