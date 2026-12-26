from rest_framework import serializers

from students.models import StudentProfile
from trainers.models import TrainerProfile

from .models import Category, Course, SyllabusModule


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name"]


class ModuleSerializer(serializers.ModelSerializer):
    class Meta:
        model = SyllabusModule
        fields = ["order", "title", "description"]


class CourseSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    syllabus = ModuleSerializer(many=True, read_only=True)

    class Meta:
        model = Course
        fields = ["id", "name", "category", "category_name", "description", "image",
                  "duration_weeks", "fee", "level", "prerequisites", "trainers",
                  "syllabus", "is_published"]


class PublicTrainerSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(source="user.full_name", read_only=True)
    courses = serializers.SerializerMethodField()

    class Meta:
        model = TrainerProfile
        fields = ["id", "full_name", "image", "specialization", "experience_years", "courses"]

    def get_courses(self, obj) -> list[str]:
        return [c.name for c in obj.courses.all() if c.is_published]


class TrainerSerializer(PublicTrainerSerializer):
    email = serializers.EmailField(source="user.email", read_only=True)

    class Meta(PublicTrainerSerializer.Meta):
        fields = PublicTrainerSerializer.Meta.fields + [
            "email", "mobile", "qualification", "skills", "availability", "is_active"]


class OwnTrainerSerializer(TrainerSerializer):
    class Meta(TrainerSerializer.Meta):
        read_only_fields = ["is_active"]


class StudentSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(source="user.full_name", read_only=True)
    email = serializers.EmailField(source="user.email", read_only=True)

    class Meta:
        model = StudentProfile
        fields = ["id", "full_name", "email", "mobile", "address", "qualification",
                  "college", "graduation_year", "image"]
