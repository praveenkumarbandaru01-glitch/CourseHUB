from django.utils import timezone
from rest_framework import serializers

from .models import Batch, Enrollment


class BatchSerializer(serializers.ModelSerializer):
    course_name = serializers.CharField(source="course.name", read_only=True)
    trainer_name = serializers.CharField(source="trainer.user.full_name", read_only=True, default=None)
    seats_left = serializers.IntegerField(read_only=True)

    class Meta:
        model = Batch
        fields = ["id", "name", "course", "course_name", "trainer", "trainer_name",
                  "start_date", "end_date", "timing", "capacity", "seats_left"]

    def validate(self, data):
        start = data.get("start_date", getattr(self.instance, "start_date", None))
        end = data.get("end_date", getattr(self.instance, "end_date", None))
        if end <= start:
            raise serializers.ValidationError({"end_date": "Must be after the start date."})
        course = data.get("course")
        if self.instance and course and course != self.instance.course and self.instance.enrollments.exists():
            raise serializers.ValidationError({"course": "This batch already has applications."})
        return data


class EnrollmentSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source="student.user.full_name", read_only=True)
    course_name = serializers.CharField(source="course.name", read_only=True)
    batch_name = serializers.CharField(source="batch.name", read_only=True)

    timing = serializers.CharField(source="batch.timing", read_only=True)
    start_date = serializers.DateField(source="batch.start_date", read_only=True)

    class Meta:
        model = Enrollment
        fields = ["id", "student_name", "course", "course_name", "batch", "batch_name",
                  "status", "applied_at", "timing", "start_date"]
        read_only_fields = ["course", "status"]

    def validate_batch(self, batch):
        if not batch.course.is_published or batch.end_date < timezone.localdate():
            raise serializers.ValidationError("This batch is not open.")
        if batch.seats_left() == 0:
            raise serializers.ValidationError("This batch is full.")
        return batch
