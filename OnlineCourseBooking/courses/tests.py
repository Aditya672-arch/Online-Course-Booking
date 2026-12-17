from datetime import timedelta
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from .models import Admission, Batch, Category, Course, Student


class BookingTests(TestCase):
    def setUp(self):
        cat = Category.objects.create(name="Programming")
        course = Course.objects.create(category=cat, name="Python", description="Python basics", duration_weeks=5, fees=1000)
        self.batch = Batch.objects.create(course=course, name="Morning", start_date=timezone.localdate() + timedelta(days=1),
                                          end_date=timezone.localdate()+timedelta(days=36), timing="9 AM", seats=2)
        self.user = User.objects.create_user(username="teststudent", password="TestPassword832!")
        self.student = Student.objects.create(user=self.user, mobile="9876543210")

    def test_visitor_can_view_but_not_apply(self):
        self.assertContains(self.client.get(reverse("course_list")), "Python")
        self.assertContains(self.client.get(reverse("batch_list")), "Morning")
        self.assertEqual(self.client.post(reverse("apply", args=[self.batch.pk])).status_code, 302)
        self.assertEqual(Admission.objects.count(), 0)

    def test_student_registration(self):
        response = self.client.post(reverse("register"), {
            "username": "newstudent", "first_name": "New", "last_name": "Student",
            "email": "new@example.com", "mobile": "9876543211", "occupation": "student",
            "password1": "StrongNewPass42!", "password2": "StrongNewPass42!",
        })
        self.assertRedirects(response, reverse("dashboard"))
        self.assertTrue(Student.objects.filter(user__username="newstudent").exists())

    def test_student_can_apply_only_once(self):
        self.client.force_login(self.user)
        for _ in range(2):
            self.assertRedirects(self.client.post(reverse("apply", args=[self.batch.pk])), reverse("dashboard"))
        self.assertEqual(Admission.objects.count(), 1)
        self.assertEqual(Admission.objects.first().status, "pending")

    def test_student_cannot_open_admin(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse("admin:index")).status_code, 302)

    def test_owner_can_open_admin(self):
        owner = User.objects.create_superuser(username="owner", password="OwnerPassword832!")
        self.client.force_login(owner)
        self.assertEqual(self.client.get(reverse("admin:index")).status_code, 200)
        self.assertEqual(self.client.post(reverse("apply", args=[self.batch.pk])).status_code, 403)

    def test_closed_batch_rejects_application(self):
        self.batch.status = Batch.Status.CLOSED
        self.batch.save()
        self.client.force_login(self.user)
        self.client.post(reverse("apply", args=[self.batch.pk]))
        self.assertEqual(Admission.objects.count(), 0)
