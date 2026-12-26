from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from accounts.models import User
from courses.models import Category, Course
from enrollments.models import Batch

COURSES = [
    ("Python Full Stack Development", "Software Development", 24, 30000),
    ("Java Full Stack Development", "Software Development", 24, 30000),
    ("MERN Stack Development", "Software Development", 20, 28000),
    ("Data Analytics", "Data Analytics", 16, 22000),
    ("Data Science", "Data Science", 24, 35000),
    ("Artificial Intelligence and Machine Learning", "AI/ML", 24, 40000),
    ("AWS Cloud Computing", "Cloud Computing", 12, 20000),
    ("Digital Marketing", "Marketing", 12, 15000),
    ("DevOps Engineering", "Cloud and DevOps", 16, 28000),
    ("Software Testing", "Quality Assurance", 12, 18000),
    ("UI/UX Design", "Design", 12, 18000),
    ("Cybersecurity Fundamentals", "IT Fundamentals", 12, 20000),
]


class Command(BaseCommand):
    help = "Add the 12 sample courses (safe to run again)."

    def handle(self, *args, **options):
        for name, category_name, weeks, fee in COURSES:
            category, _ = Category.objects.get_or_create(name=category_name)
            course, _ = Course.objects.get_or_create(name=name, defaults={
                "category": category, "duration_weeks": weeks, "fee": fee,
                "description": f"Practical training in {name}.",
            })
            start = timezone.localdate() + timedelta(days=14)
            Batch.objects.get_or_create(course=course, name="Morning batch", defaults={
                "start_date": start, "end_date": start + timedelta(weeks=weeks),
                "timing": "Mon-Fri, 9:00-11:00"})
        trainers = [("Ravi Kumar", "Software Development", 6), ("Anita Sharma", "Data and AI", 8),
                    ("Imran Ali", "Cloud and DevOps", 5), ("Sneha Reddy", "Design and Marketing", 4)]
        groups = [COURSES[:3], COURSES[3:6], [COURSES[6], COURSES[8], COURSES[9], COURSES[11]],
                  [COURSES[7], COURSES[10]]]
        for number, ((full_name, area, years), group) in enumerate(zip(trainers, groups), 1):
            email = f"trainer{number}@coursehub.example"
            user = User.objects.filter(email=email).first() or User.objects.create_user(
                email, full_name=full_name, role="trainer")
            profile = user.trainer_profile
            profile.specialization, profile.experience_years = area, years
            profile.save()
            for course in Course.objects.filter(name__in=[c[0] for c in group]):
                course.trainers.add(profile)
                course.batches.filter(trainer=None).update(trainer=profile)
        self.stdout.write("Sample courses are ready.")
