from django.contrib import admin

from students.models import StudentProfile
from trainers.models import TrainerProfile

from .models import Category, Course, SyllabusModule


class ModuleInline(admin.TabularInline):
    model = SyllabusModule
    extra = 1


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ["name", "category", "fee", "duration_weeks", "is_published"]
    filter_horizontal = ["trainers"]
    inlines = [ModuleInline]


admin.site.register([Category, StudentProfile, TrainerProfile])
