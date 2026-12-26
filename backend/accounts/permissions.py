from rest_framework.permissions import BasePermission


class HasRole(BasePermission):
    role = None

    def has_permission(self, request, view):
        return bool(request.user.is_authenticated and request.user.role == self.role)


class IsAdmin(HasRole):
    role = "admin"


class IsStudent(HasRole):
    role = "student"


class IsTrainer(HasRole):
    role = "trainer"
