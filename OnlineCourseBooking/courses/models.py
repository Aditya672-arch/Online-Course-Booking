from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, RegexValidator
from django.db import models
from django.utils import timezone


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Course(models.Model):
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="courses")
    name = models.CharField(max_length=120)
    description = models.TextField()
    duration_weeks = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    fees = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]
        constraints = [models.UniqueConstraint(fields=["category", "name"], name="unique_course_category")]

    def __str__(self):
        return self.name


class Batch(models.Model):
    class Status(models.TextChoices):
        OPEN = "open", "Open"
        CLOSED = "closed", "Closed"
        COMPLETED = "completed", "Completed"

    course = models.ForeignKey(Course, on_delete=models.PROTECT, related_name="batches")
    name = models.CharField(max_length=120)
    start_date = models.DateField()
    end_date = models.DateField()
    timing = models.CharField(max_length=100, help_text="For example: Mon–Fri, 5–6 PM")
    seats = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.OPEN)

    class Meta:
        ordering = ["start_date", "name"]
        constraints = [models.UniqueConstraint(fields=["course", "name"], name="unique_batch_course")]

    def __str__(self):
        return f"{self.course.name} — {self.name}"

    def clean(self):
        super().clean()
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValidationError({"end_date": "End date cannot be before start date."})
        if self.pk and self.seats is not None and self.seats < self.admissions.filter(status="approved").count():
            raise ValidationError({"seats": "Seats cannot be less than the number of approved students."})

    @property
    def seats_remaining(self):
        return max(0, self.seats - self.admissions.filter(status="approved").count())

    @property
    def can_apply(self):
        return (self.course.is_active and self.status == self.Status.OPEN
                and self.start_date >= timezone.localdate() and self.seats_remaining > 0)


class Student(models.Model):
    class Occupation(models.TextChoices):
        STUDENT = "student", "Student"
        PROFESSIONAL = "professional", "Professional"

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="student")
    mobile = models.CharField(max_length=15, validators=[RegexValidator(r"^\+?\d{10,15}$", "Enter 10–15 digits, optionally beginning with +.")])
    occupation = models.CharField(max_length=16, choices=Occupation.choices, default=Occupation.STUDENT)
    qualification = models.CharField(max_length=150, blank=True)
    address = models.TextField(blank=True)

    def __str__(self):
        return self.user.get_full_name() or self.user.username


class Admission(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"

    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="admissions")
    batch = models.ForeignKey(Batch, on_delete=models.PROTECT, related_name="admissions")
    applied_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    owner_note = models.TextField(blank=True)

    class Meta:
        ordering = ["-applied_at"]
        constraints = [models.UniqueConstraint(fields=["student", "batch"], name="unique_student_batch")]

    def __str__(self):
        return f"{self.student} — {self.batch}"

    def clean(self):
        super().clean()
        if self.status == self.Status.APPROVED and self.batch_id:
            count = self.batch.admissions.filter(status=self.Status.APPROVED).exclude(pk=self.pk).count()
            if count >= self.batch.seats:
                raise ValidationError({"status": "No seats remain in this batch."})
