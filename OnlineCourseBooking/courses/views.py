from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Q
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import RegistrationForm, StudentProfileForm, UserProfileForm
from .models import Admission, Batch, Category, Course, Student


def upcoming_batches():
    return Batch.objects.select_related("course", "course__category").filter(
        start_date__gte=timezone.localdate(), course__is_active=True
    ).exclude(status=Batch.Status.COMPLETED)


def student_for(user):
    if not user.is_authenticated or user.is_staff or user.is_superuser:
        return None
    return Student.objects.filter(user=user).first()


def home(request):
    return render(request, "courses/home.html", {
        "courses": Course.objects.filter(is_active=True).select_related("category")[:3],
        "batches": upcoming_batches()[:5],
        "course_count": Course.objects.filter(is_active=True).count(),
        "batch_count": upcoming_batches().count(),
    })


def course_list(request):
    courses = Course.objects.filter(is_active=True).select_related("category")
    query = request.GET.get("q", "").strip()
    category = request.GET.get("category", "")
    if request.user.is_authenticated and query:
        courses = courses.filter(Q(name__icontains=query) | Q(description__icontains=query) | Q(category__name__icontains=query))
    if request.user.is_authenticated and category.isdecimal():
        courses = courses.filter(category_id=int(category))
    return render(request, "courses/course_list.html", {
        "courses": courses, "categories": Category.objects.all(), "query": query, "selected_category": category,
    })


def batch_list(request):
    batches = upcoming_batches()
    query = request.GET.get("q", "").strip()
    course = request.GET.get("course", "")
    if request.user.is_authenticated and query:
        batches = batches.filter(Q(name__icontains=query) | Q(course__name__icontains=query))
    if course.isdecimal():
        batches = batches.filter(course_id=int(course))
    student = student_for(request.user)
    applied = set(student.admissions.values_list("batch_id", flat=True)) if student else set()
    return render(request, "courses/batch_list.html", {
        "batches": batches, "query": query, "courses": Course.objects.filter(is_active=True),
        "selected_course": course, "student": student, "applied": applied,
    })


def register(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    form = RegistrationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Your free student account has been created.")
        return redirect("dashboard")
    return render(request, "registration/register.html", {"form": form})


@login_required
def dashboard(request):
    if request.user.is_staff or request.user.is_superuser:
        return redirect("admin:index")
    student = student_for(request.user)
    if student is None:
        return HttpResponseForbidden("A student profile is required. Contact the owner.")
    admissions = student.admissions.select_related("batch", "batch__course")
    return render(request, "courses/dashboard.html", {
        "student": student, "admissions": admissions,
        "total": admissions.count(),
        "pending": admissions.filter(status=Admission.Status.PENDING).count(),
        "approved": admissions.filter(status=Admission.Status.APPROVED).count(),
    })


@login_required
def profile(request):
    student = student_for(request.user)
    if student is None:
        return HttpResponseForbidden("Only registered students may edit a student profile.")
    user_form = UserProfileForm(request.POST or None, instance=request.user)
    student_form = StudentProfileForm(request.POST or None, instance=student)
    if request.method == "POST" and user_form.is_valid() and student_form.is_valid():
        with transaction.atomic():
            user_form.save()
            student_form.save()
        messages.success(request, "Your profile has been updated.")
        return redirect("profile")
    return render(request, "courses/profile.html", {"user_form": user_form, "student_form": student_form})


@login_required
@require_POST
def apply(request, batch_id):
    student = student_for(request.user)
    if student is None:
        return HttpResponseForbidden("Only registered students may apply.")
    with transaction.atomic():
        batch = get_object_or_404(Batch.objects.select_for_update().select_related("course"), pk=batch_id)
        if Admission.objects.filter(student=student, batch=batch).exists():
            messages.info(request, "You have already applied for this batch.")
        elif not batch.can_apply:
            messages.error(request, "This batch is no longer accepting applications.")
        else:
            Admission.objects.create(student=student, batch=batch)
            messages.success(request, "Application submitted. The owner will review it.")
    return redirect("dashboard")
