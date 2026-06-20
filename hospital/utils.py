from django.contrib.auth import get_user_model

from .models import Doctor, Patient

User = get_user_model()


def get_user_role(user):
    if not user or not user.is_authenticated:
        return None
    return getattr(user, "role", None)


def get_doctor_profile(user):
    if not user or not user.is_authenticated:
        return None
    if get_user_role(user) == "doctor":
        return Doctor.objects.filter(user=user).select_related("user", "department").first()
    return None


def get_patient_profile(user):
    if not user or not user.is_authenticated:
        return None
    if get_user_role(user) == "patient":
        return Patient.objects.filter(user=user).select_related("user").first()
    return None
