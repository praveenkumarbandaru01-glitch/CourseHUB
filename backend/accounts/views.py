from django.conf import settings
from django.contrib.auth import authenticate
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.serializers import TokenRefreshSerializer
from rest_framework_simplejwt.tokens import RefreshToken

from .serializers import LoginSerializer, RegisterSerializer, UserSerializer

COOKIE = "refresh_token"
COOKIE_PATH = "/api/v1/auth/"


def set_refresh_cookie(response, token):
    response.set_cookie(
        COOKIE, token, httponly=True, secure=not settings.DEBUG, samesite="Lax",
        path=COOKIE_PATH, max_age=int(settings.SIMPLE_JWT["REFRESH_TOKEN_LIFETIME"].total_seconds()),
    )


class PublicView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]


@method_decorator(ensure_csrf_cookie, name="dispatch")
class CsrfView(PublicView):
    def get(self, request):
        return Response(status=204)


class RegisterView(PublicView):
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response(UserSerializer(serializer.save()).data, status=201)


@method_decorator(csrf_protect, name="dispatch")
class LoginView(PublicView):
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "login"

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = authenticate(
            request,
            email=serializer.validated_data["email"].lower(),
            password=serializer.validated_data["password"],
        )
        if user is None:
            return Response({"detail": "Wrong email or password."}, status=401)
        refresh = RefreshToken.for_user(user)
        response = Response({"access": str(refresh.access_token), "user": UserSerializer(user).data})
        set_refresh_cookie(response, str(refresh))
        return response


@method_decorator(csrf_protect, name="dispatch")
class RefreshView(PublicView):
    def post(self, request):
        serializer = TokenRefreshSerializer(data={"refresh": request.COOKIES.get(COOKIE, "")})
        try:
            valid = serializer.is_valid()
        except TokenError:
            valid = False
        if not valid:
            return Response({"detail": "Please log in again."}, status=401)
        response = Response({"access": serializer.validated_data["access"]})
        set_refresh_cookie(response, serializer.validated_data["refresh"])
        return response


@method_decorator(csrf_protect, name="dispatch")
class LogoutView(PublicView):
    def post(self, request):
        try:
            RefreshToken(request.COOKIES.get(COOKIE, "")).blacklist()
        except TokenError:
            pass  # already expired or revoked
        response = Response(status=204)
        response.delete_cookie(COOKIE, path=COOKIE_PATH)
        return response


class MeView(APIView):
    def get(self, request):
        return Response(UserSerializer(request.user).data)
