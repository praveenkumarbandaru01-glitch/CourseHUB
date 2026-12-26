from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import SAFE_METHODS, AllowAny
from rest_framework.response import Response

from accounts.permissions import IsAdmin, IsStudent, IsTrainer
from students.models import StudentProfile
from trainers.models import TrainerProfile

from . import serializers as s
from .models import Category, Course


def is_admin(user):
    return user.is_authenticated and user.role == "admin"


class AdminWrite:
    def get_permissions(self):
        return [AllowAny()] if self.request.method in SAFE_METHODS else [IsAdmin()]


class CategoryViewSet(AdminWrite, viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = s.CategorySerializer
    pagination_class = None

    def destroy(self, request, *args, **kwargs):
        if self.get_object().courses.exists():
            return Response({"detail": "Move or delete its courses first."}, status=409)
        return super().destroy(request, *args, **kwargs)


class CourseViewSet(AdminWrite, viewsets.ModelViewSet):
    serializer_class = s.CourseSerializer
    filterset_fields = ["category", "level"]
    search_fields = ["name"]
    ordering_fields = ["name", "fee", "duration_weeks"]

    def get_queryset(self):
        courses = Course.objects.select_related("category").prefetch_related("syllabus", "trainers")
        return courses if is_admin(self.request.user) else courses.filter(is_published=True)


def own_profile(view, model):
    profile, _ = model.objects.get_or_create(user=view.request.user)
    if view.request.method == "PATCH":
        serializer = view.get_serializer(profile, data=view.request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
    else:
        serializer = view.get_serializer(profile)
    return Response(serializer.data)


class TrainerViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin,
                     mixins.UpdateModelMixin, viewsets.GenericViewSet):
    search_fields = ["user__full_name", "specialization"]

    def get_queryset(self):
        trainers = TrainerProfile.objects.select_related("user").prefetch_related("courses")
        if is_admin(self.request.user):
            return trainers
        return trainers.filter(is_active=True, user__is_active=True)

    def get_permissions(self):
        if self.action == "me":
            return [IsTrainer()]
        return [AllowAny()] if self.request.method in SAFE_METHODS else [IsAdmin()]

    def get_serializer_class(self):
        if self.action == "me":
            return s.OwnTrainerSerializer
        return s.TrainerSerializer if is_admin(self.request.user) else s.PublicTrainerSerializer

    @action(detail=False, methods=["get", "patch"])
    def me(self, request):
        return own_profile(self, TrainerProfile)


class StudentViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin,
                     mixins.UpdateModelMixin, viewsets.GenericViewSet):
    queryset = StudentProfile.objects.select_related("user")
    serializer_class = s.StudentSerializer
    search_fields = ["user__full_name", "user__email"]

    def get_permissions(self):
        return [IsStudent()] if self.action == "me" else [IsAdmin()]

    @action(detail=False, methods=["get", "patch"])
    def me(self, request):
        return own_profile(self, StudentProfile)
