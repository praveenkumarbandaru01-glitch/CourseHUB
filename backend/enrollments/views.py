from django.db import IntegrityError, transaction
from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from accounts.permissions import IsAdmin, IsStudent
from courses.views import AdminWrite, is_admin
from students.models import StudentProfile

from .models import Batch, Enrollment
from .serializers import BatchSerializer, EnrollmentSerializer


class BatchViewSet(AdminWrite, viewsets.ModelViewSet):
    serializer_class = BatchSerializer
    filterset_fields = ["course", "trainer"]

    def get_queryset(self):
        batches = Batch.objects.select_related("course", "trainer__user")
        return batches if is_admin(self.request.user) else batches.filter(course__is_published=True)


class EnrollmentViewSet(mixins.CreateModelMixin, mixins.ListModelMixin,
                        mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    serializer_class = EnrollmentSerializer
    filterset_fields = ["status", "batch", "course"]

    def get_queryset(self):
        rows = Enrollment.objects.select_related("student__user", "course", "batch")
        user = self.request.user
        if user.role == "admin":
            return rows
        if user.role == "trainer":
            return rows.filter(batch__trainer__user=user, status__in=["approved", "completed"])
        return rows.filter(student__user=user)

    def get_permissions(self):
        if self.action in ("create", "cancel", "my_enrollments"):
            return [IsStudent()]
        if self.action in ("approve", "reject", "complete"):
            return [IsAdmin()]
        return super().get_permissions()

    def perform_create(self, serializer):
        student, _ = StudentProfile.objects.get_or_create(user=self.request.user)
        batch = serializer.validated_data["batch"]
        try:
            with transaction.atomic():
                serializer.save(student=student, course=batch.course)
        except IntegrityError:
            raise ValidationError({"detail": "You already have an active enrollment in this course."})

    def change(self, new_status, allowed_from):
        with transaction.atomic():
            row = self.get_object()
            batch = Batch.objects.select_for_update().get(pk=row.batch_id)
            row.refresh_from_db()
            if row.status != allowed_from:
                raise ValidationError({"detail": f"Only {allowed_from} enrollments can become {new_status}."})
            if new_status == "approved" and batch.seats_left() == 0:
                raise ValidationError({"detail": "This batch is full."})
            row.status = new_status
            row.save(update_fields=["status", "updated_at"])
        return Response(self.get_serializer(row).data)

    @action(detail=False, url_path="my-enrollments")
    def my_enrollments(self, request):
        return self.list(request)

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        return self.change("approved", "pending")

    @action(detail=True, methods=["post"])
    def reject(self, request, pk=None):
        return self.change("rejected", "pending")

    @action(detail=True, methods=["post"])
    def complete(self, request, pk=None):
        return self.change("completed", "approved")

    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        return self.change("cancelled", "pending")
