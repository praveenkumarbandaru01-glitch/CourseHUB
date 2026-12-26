from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver

from students.models import StudentProfile
from trainers.models import TrainerProfile


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_profile(sender, instance, raw=False, **kwargs):
    if raw:
        return
    model = {"student": StudentProfile, "trainer": TrainerProfile}.get(instance.role)
    if model:
        model.objects.get_or_create(user=instance)
