from django.db import models
from django.contrib.auth.models import AbstractUser

# =============================
# CUSTOM USER MODEL
# =============================
class User(AbstractUser):
    ROLE_CHOICES = (
        ('teacher', 'Teacher'),
        ('student', 'Student'),
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='student')

    def __str__(self):
        return self.username  # Only username shown


# =============================
# REGISTERED STUDENTS TABLE
# =============================
class RegisteredStudent(models.Model):
    full_name = models.CharField(max_length=100)
    grade = models.CharField(max_length=20)

    def __str__(self):
        return self.full_name   # Grade removed here — dropdown will now show only name


# =============================
# STORED RESULTS
# =============================
class StudentResult(models.Model):
    student_name = models.CharField(max_length=100)
    grade = models.CharField(max_length=20)
    subjects = models.JSONField(default=dict)
    total_marks = models.IntegerField(default=0)

    def __str__(self):
        return self.student_name  # Clean, only student name shown
