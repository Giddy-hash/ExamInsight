from django.urls import path
from .views import *
from . import views

urlpatterns = [
    path("register/", register, name="register"),
    path("login/", login_user, name="login"),
    path("logout/", logout_user, name="logout"),
    path("teacher/dashboard/", teacher_dashboard, name="teacher_dashboard"),
    path("student/dashboard/", student_dashboard, name="student_dashboard"),
    path("teacher/post-results/", post_results, name="post_results"),
    path("teacher/view-results/", view_results, name="view_results"),
    path('teacher/register-students/', views.register_students, name='register_students'),  # <-- IMPORTANT
]
