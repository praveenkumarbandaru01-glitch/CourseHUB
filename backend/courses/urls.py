from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("categories", views.CategoryViewSet)
router.register("courses", views.CourseViewSet, basename="course")
router.register("trainers", views.TrainerViewSet, basename="trainer")
router.register("students", views.StudentViewSet)
urlpatterns = router.urls
