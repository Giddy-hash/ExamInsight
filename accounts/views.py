from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test

from .forms import RegisterForm
from .models import User, StudentResult, RegisteredStudent


# -------------------------
# AUTHENTICATION
# -------------------------
def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("login")
    else:
        form = RegisterForm()
    return render(request, "register.html", {"form": form})


def login_user(request):
    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)
            if user.role == "teacher":
                return redirect("teacher_dashboard")
            return redirect("student_dashboard")

        return render(request, "login.html", {"error": "Invalid credentials"})

    return render(request, "login.html")


def logout_user(request):
    logout(request)
    return redirect("login")


# -------------------------
# PERMISSION CHECK
# -------------------------
def is_teacher(user):
    return getattr(user, "role", "") == "teacher"


# -------------------------
# TEACHER DASHBOARD
# -------------------------
@login_required
@user_passes_test(is_teacher)
def teacher_dashboard(request):
    return render(request, "teacher_dashboard.html")


# -------------------------
# REGISTER STUDENTS PAGE
# -------------------------
@login_required
@user_passes_test(is_teacher)
def register_students(request):
    students = RegisteredStudent.objects.all().order_by("grade", "full_name")

    if request.method == "POST":
        action = request.POST.get("action")

        # SAVE STUDENT
        if action == "save":
            name = request.POST.get("full_name")
            grade = request.POST.get("grade")
            if name and grade:
                RegisteredStudent.objects.create(full_name=name, grade=grade)
            return redirect("register_students")

        # DELETE STUDENT
        elif action == "delete":
            student_id = request.POST.get("student_id")
            RegisteredStudent.objects.filter(id=student_id).delete()
            return redirect("register_students")

    return render(request, "register_students.html", {"students": students})


# -------------------------
# POST RESULTS WITH STUDENT DROPDOWN
# -------------------------
@login_required
@user_passes_test(is_teacher)
def post_results(request):
    students = RegisteredStudent.objects.all().order_by("grade", "full_name")
    grades = [
        "PP1","PP2","Grade 1","Grade 2","Grade 3","Grade 4","Grade 5","Grade 6",
        "Grade 7","Grade 8","Grade 9","Grade 10","Grade 11","Grade 12"
    ]

    message = ""
    selected_student = None
    selected_grade = None
    existing_subjects = {}

    if request.method == "POST":
        student_name = request.POST.get("student_name")
        grade = request.POST.get("grade")
        selected_student = student_name
        selected_grade = grade

        # Extract subjects and marks
        subjects = {}
        total_marks = 0
        for key, value in request.POST.items():
            if key.startswith("subject_"):
                sub = key.replace("subject_", "")
                try:
                    mark = int(value)
                except (ValueError, TypeError):
                    mark = 0
                subjects[sub] = mark
                total_marks += mark

        action = request.POST.get("action")
        record = StudentResult.objects.filter(student_name=student_name, grade=grade).first()

        if action == "save":
            if record:
                message = "Results already exist for this student and grade. Use Update if you want to change them."
            else:
                StudentResult.objects.create(
                    student_name=student_name,
                    grade=grade,
                    subjects=subjects,
                    total_marks=total_marks
                )
                message = "Results saved successfully."

        elif action == "update":
            if record:
                record.subjects = subjects
                record.total_marks = total_marks
                record.save()
                message = "Results updated successfully."
            else:
                message = "No existing record found to update."

        elif action == "delete":
            if record:
                record.delete()
                message = "Record deleted."
            else:
                message = "No record found to delete."

        if record:
            existing_subjects = record.subjects
            selected_student = record.student_name
            selected_grade = record.grade

    return render(request, "post_results.html", {
        "students": students,
        "grades": grades,
        "message": message,
        "selected_student": selected_student,
        "selected_grade": selected_grade,
        "existing_subjects": existing_subjects,
    })


# -------------------------
# VIEW RESULTS PAGE
# -------------------------
@login_required
@user_passes_test(is_teacher)
def view_results(request):
    grades = [
        "PP1","PP2","Grade 1","Grade 2","Grade 3","Grade 4","Grade 5","Grade 6",
        "Grade 7","Grade 8","Grade 9","Grade 10","Grade 11","Grade 12"
    ]

    grade = request.GET.get("grade")
    results = StudentResult.objects.filter(grade=grade).order_by("-total_marks") if grade else []

    return render(request, "view_results.html", {
        "results": results,
        "grade": grade,
        "grades": grades,
    })


# -------------------------
# STUDENT DASHBOARD
# -------------------------
@login_required
def student_dashboard(request):
    results = StudentResult.objects.filter(student_name=request.user.username).order_by("-total_marks")
    return render(request, "student_dashboard.html", {"results": results})
