from django.core.validators import MinValueValidator
from django.db import models


class Category(models.Model):
    name = models.CharField(max_length=80, unique=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name


class Course(models.Model):
    class Level(models.TextChoices):
        BEGINNER = "beginner", "Beginner"
        INTERMEDIATE = "intermediate", "Intermediate"
        ADVANCED = "advanced", "Advanced"

    name = models.CharField(max_length=120, unique=True)
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="courses")
    description = models.TextField()
    image = models.ImageField(upload_to="courses/", blank=True)
    duration_weeks = models.PositiveSmallIntegerField(validators=[MinValueValidator(1)])
    fee = models.DecimalField(max_digits=9, decimal_places=2, validators=[MinValueValidator(0)])
    level = models.CharField(max_length=12, choices=Level.choices, default=Level.BEGINNER)
    prerequisites = models.TextField(blank=True)
    trainers = models.ManyToManyField("trainers.TrainerProfile", blank=True, related_name="courses")
    is_published = models.BooleanField(default=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class SyllabusModule(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="syllabus")
    order = models.PositiveSmallIntegerField()
    title = models.CharField(max_length=150)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["order"]
        constraints = [models.UniqueConstraint(fields=["course", "order"], name="unique_module_order")]
