from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import AppointmentViewSet, BillViewSet, DepartmentViewSet, DoctorViewSet, MedicineViewSet, PatientViewSet, PrescriptionViewSet

router = DefaultRouter()
router.register(r"departments", DepartmentViewSet, basename="department")
router.register(r"doctors", DoctorViewSet, basename="doctor")
router.register(r"patients", PatientViewSet, basename="patient")
router.register(r"appointments", AppointmentViewSet, basename="appointment")
router.register(r"prescriptions", PrescriptionViewSet, basename="prescription")
router.register(r"medicines", MedicineViewSet, basename="medicine")
router.register(r"bills", BillViewSet, basename="bill")

urlpatterns = [path("", include(router.urls))]
