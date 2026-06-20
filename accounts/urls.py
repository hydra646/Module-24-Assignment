from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import MeAPIView, RegisterAPIView, UserViewSet

router = DefaultRouter()
router.register(r"users", UserViewSet, basename="user")

urlpatterns = [
    path("register/", RegisterAPIView.as_view(), name="register"),
    path("me/", MeAPIView.as_view(), name="me"),
    path("", include(router.urls)),
]
