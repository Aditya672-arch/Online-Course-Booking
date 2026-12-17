from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from courses.models import Category, Course, Batch


class Command(BaseCommand):
    help = "Create optional sample categories, courses and upcoming batches."

    def handle(self, *args, **options):
        items = [
            ("Programming", "Python Programming", "Learn Python fundamentals, functions, object-oriented programming and practical exercises.", 8, 2999),
            ("Web Development", "Django Development", "Build database-driven websites with Django models, templates, forms and authentication.", 10, 4999),
            ("Programming", "Java Programming", "Practice Java fundamentals, object-oriented concepts and collections.", 8, 3499),
            ("Data Science", "Machine Learning Basics", "Explore Python-based data analysis and supervised learning.", 12, 5999),
        ]
        for index, (cat_name, name, description, weeks, fees) in enumerate(items):
            category, _ = Category.objects.get_or_create(name=cat_name)
            course, _ = Course.objects.get_or_create(category=category, name=name, defaults={
                "description": description, "duration_weeks": weeks, "fees": fees,
            })
            start = timezone.localdate() + timedelta(days=7 + index * 3)
            Batch.objects.get_or_create(course=course, name="Next intake", defaults={
                "start_date": start, "end_date": start + timedelta(weeks=weeks),
                "timing": "Mon–Fri, 5:00–6:00 PM", "seats": 30,
            })
        self.stdout.write(self.style.SUCCESS("Sample courses and batches are ready."))
