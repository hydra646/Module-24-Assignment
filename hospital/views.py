from django.utils import timezone
from rest_framework import filters, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response

from .models import Appointment, Bill, Department, Doctor, Medicine, Patient, Prescription
from .permissions import IsAdminOrDoctor, IsAdminOrReceptionist
from .serializers import (
    AppointmentSerializer,
    BillSerializer,
    DepartmentSerializer,
    DoctorSerializer,
    MedicineSerializer,
    PatientSerializer,
    PrescriptionSerializer,
)
from .utils import get_doctor_profile, get_patient_profile


class DepartmentViewSet(viewsets.ModelViewSet):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["name", "description"]
    ordering_fields = ["name"]

    def get_permissions(self):
        if self.action in ["create", "update", "partial_update", "destroy"]:
            return [IsAdminOrReceptionist()]
        return [permissions.IsAuthenticated()]


class DoctorViewSet(viewsets.ModelViewSet):
    queryset = Doctor.objects.select_related("user", "department").all()
    serializer_class = DoctorSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["user__first_name", "user__last_name", "specialization", "department__name"]
    ordering_fields = ["user__first_name", "user__last_name", "specialization"]

    def get_permissions(self):
        if self.action in ["create", "update", "partial_update", "destroy"]:
            return [IsAdminOrReceptionist()]
        return [permissions.IsAuthenticated()]

    @action(detail=False, methods=["get"])
    def available(self, request):
        doctors = self.get_queryset().filter(is_available=True)
        serializer = self.get_serializer(doctors, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=["post"])
    def set_availability(self, request, pk=None):
        doctor = self.get_object()
        if not request.user.is_staff and getattr(request.user, "role", None) not in {"admin", "receptionist"}:
            raise PermissionDenied("Only staff can change doctor availability.")
        doctor.is_available = bool(request.data.get("is_available", True))
        doctor.save(update_fields=["is_available"])
        return Response(self.get_serializer(doctor).data)


class PatientViewSet(viewsets.ModelViewSet):
    queryset = Patient.objects.select_related("user").all()
    serializer_class = PatientSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["user__first_name", "user__last_name", "phone", "emergency_contact"]
    ordering_fields = ["user__first_name", "user__last_name"]

    def get_permissions(self):
        if self.action in ["create", "update", "partial_update", "destroy"]:
            return [IsAdminOrReceptionist()]
        return [permissions.IsAuthenticated()]

    @action(detail=False, methods=["get"])
    def me(self, request):
        patient = get_patient_profile(request.user)
        if not patient:
            raise PermissionDenied("Patient profile not found.")
        return Response(self.get_serializer(patient).data)


class MedicineViewSet(viewsets.ModelViewSet):
    queryset = Medicine.objects.all()
    serializer_class = MedicineSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["name", "description"]
    ordering_fields = ["name", "price", "stock_quantity"]

    def get_permissions(self):
        if self.action in ["create", "update", "partial_update", "destroy"]:
            return [IsAdminOrReceptionist()]
        return [permissions.IsAuthenticated()]


class AppointmentViewSet(viewsets.ModelViewSet):
    queryset = Appointment.objects.select_related("doctor__user", "doctor__department", "patient__user").all()
    serializer_class = AppointmentSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["doctor__user__first_name", "doctor__user__last_name", "patient__user__first_name", "patient__user__last_name"]
    ordering_fields = ["appointment_date", "status"]
    filterset_fields = ["doctor", "patient", "appointment_date", "status"]

    def get_permissions(self):
        if self.action in ["create"]:
            return [permissions.IsAuthenticated()]
        if self.action in ["update", "partial_update", "destroy", "cancel"]:
            return [IsAdminOrReceptionist()]
        return [permissions.IsAuthenticated()]

    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        if not user.is_authenticated or user.is_staff:
            return queryset
        role = getattr(user, "role", None)
        if role == "doctor":
            doctor = get_doctor_profile(user)
            return queryset.filter(doctor=doctor) if doctor else queryset.none()
        if role == "patient":
            patient = get_patient_profile(user)
            return queryset.filter(patient=patient) if patient else queryset.none()
        return queryset.none()

    def perform_create(self, serializer):
        if getattr(self.request.user, "role", None) == "patient":
            patient = get_patient_profile(self.request.user)
            if not patient:
                raise PermissionDenied("Patient profile not found.")
            serializer.save(patient=patient)
            return
        serializer.save()

    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        appointment = self.get_object()
        appointment.status = Appointment.Status.CANCELLED
        appointment.save(update_fields=["status", "updated_at"])
        return Response(self.get_serializer(appointment).data)


class PrescriptionViewSet(viewsets.ModelViewSet):
    queryset = Prescription.objects.select_related("appointment", "doctor__user", "patient__user").prefetch_related("medicines__medicine").all()
    serializer_class = PrescriptionSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["diagnosis", "notes", "doctor__user__first_name", "patient__user__first_name"]
    ordering_fields = ["created_at"]

    def get_permissions(self):
        if self.action in ["create", "update", "partial_update", "destroy"]:
            return [IsAdminOrDoctor()]
        return [permissions.IsAuthenticated()]

    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        if not user.is_authenticated or user.is_staff:
            return queryset
        role = getattr(user, "role", None)
        if role == "doctor":
            doctor = get_doctor_profile(user)
            return queryset.filter(doctor=doctor) if doctor else queryset.none()
        if role == "patient":
            patient = get_patient_profile(user)
            return queryset.filter(patient=patient) if patient else queryset.none()
        return queryset.none()

    def perform_create(self, serializer):
        if getattr(self.request.user, "role", None) == "doctor":
            doctor = get_doctor_profile(self.request.user)
            if not doctor:
                raise PermissionDenied("Doctor profile not found.")
            serializer.save(doctor=doctor)
            return
        serializer.save()


class BillViewSet(viewsets.ModelViewSet):
    queryset = Bill.objects.select_related("appointment", "patient__user").all()
    serializer_class = BillSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["patient__user__first_name", "patient__user__last_name"]
    ordering_fields = ["created_at", "amount", "paid"]

    def get_permissions(self):
        if self.action in ["create", "update", "partial_update", "destroy", "generate", "mark_paid"]:
            return [IsAdminOrReceptionist()]
        return [permissions.IsAuthenticated()]

    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        if not user.is_authenticated or user.is_staff:
            return queryset
        role = getattr(user, "role", None)
        if role == "patient":
            patient = get_patient_profile(user)
            return queryset.filter(patient=patient) if patient else queryset.none()
        if role == "doctor":
            doctor = get_doctor_profile(user)
            return queryset.filter(appointment__doctor=doctor) if doctor else queryset.none()
        return queryset.none()

    @action(detail=False, methods=["post"])
    def generate(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        bill = serializer.save()
        return Response(self.get_serializer(bill).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"])
    def mark_paid(self, request, pk=None):
        bill = self.get_object()
        bill.paid = True
        bill.save(update_fields=["paid"])
        return Response(self.get_serializer(bill).data)
