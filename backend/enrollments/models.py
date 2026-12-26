from django.core.validators import MinValueValidator
from django.db import models


class Batch(models.Model):
    name = models.CharField(max_length=80)
    course = models.ForeignKey("courses.Course", on_delete=models.CASCADE, related_name="batches")
    trainer = models.ForeignKey("trainers.TrainerProfile", null=True, blank=True,
                                on_delete=models.SET_NULL, related_name="batches")
    start_date = models.DateField()
    end_date = models.DateField()
    timing = models.CharField(max_length=80)
    capacity = models.PositiveSmallIntegerField(default=30, validators=[MinValueValidator(1)])

    class Meta:
        ordering = ["start_date", "id"]

    def __str__(self):
        return f"{self.course} - {self.name}"

    def seats_left(self):
        taken = self.enrollments.filter(status="approved").count()
        return max(self.capacity - taken, 0)


class Enrollment(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"

    student = models.ForeignKey("students.StudentProfile", on_delete=models.CASCADE, related_name="enrollments")
    course = models.ForeignKey("courses.Course", on_delete=models.PROTECT, related_name="enrollments")
    batch = models.ForeignKey(Batch, on_delete=models.PROTECT, related_name="enrollments")
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    applied_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-applied_at"]
        constraints = [models.UniqueConstraint(
            fields=["student", "course"],
            condition=models.Q(status__in=["pending", "approved"]),
            name="one_active_enrollment_per_course")]
