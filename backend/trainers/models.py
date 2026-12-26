from django.conf import settings
from django.db import models


class TrainerProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="trainer_profile")
    mobile = models.CharField(max_length=15, blank=True)
    qualification = models.CharField(max_length=120, blank=True)
    experience_years = models.PositiveSmallIntegerField(default=0)
    skills = models.TextField(blank=True)
    specialization = models.CharField(max_length=120, blank=True)
    image = models.ImageField(upload_to="trainers/", blank=True)
    availability = models.CharField(max_length=120, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.user.full_name
