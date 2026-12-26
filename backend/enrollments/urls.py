from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("batches", views.BatchViewSet, basename="batch")
router.register("enrollments", views.EnrollmentViewSet, basename="enrollment")
urlpatterns = router.urls
