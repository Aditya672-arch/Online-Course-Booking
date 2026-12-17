from django.contrib import admin
from .models import Admission, Batch, Category, Course, Student


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "duration_weeks", "fees", "is_active")
    list_filter = ("category", "is_active")
    search_fields = ("name", "description")


@admin.register(Batch)
class BatchAdmin(admin.ModelAdmin):
    list_display = ("name", "course", "start_date", "end_date", "timing", "seats", "remaining", "status")
    list_filter = ("status", "course", "start_date")
    search_fields = ("name", "course__name")

    @admin.display(description="Seats remaining")
    def remaining(self, obj):
        return obj.seats_remaining


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("student_name", "user", "email", "mobile", "occupation")
    list_filter = ("occupation",)
    search_fields = ("user__username", "user__first_name", "user__last_name", "user__email", "mobile")

    @admin.display(description="Name")
    def student_name(self, obj):
        return str(obj)

    @admin.display(description="Email")
    def email(self, obj):
        return obj.user.email


@admin.register(Admission)
class AdmissionAdmin(admin.ModelAdmin):
    list_display = ("student", "batch", "applied_at", "status")
    list_filter = ("status", "batch__course")
    search_fields = ("student__user__username", "student__user__first_name", "batch__name")
    readonly_fields = ("applied_at",)

    def get_readonly_fields(self, request, obj=None):
        if obj:
            return self.readonly_fields + ("student", "batch")
        return self.readonly_fields
