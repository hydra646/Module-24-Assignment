from django.contrib.auth import get_user_model
from rest_framework import serializers

from accounts.serializers import UserSerializer

from .models import Appointment, Bill, Department, Doctor, Medicine, Patient, Prescription, PrescriptionMedicine

User = get_user_model()


class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = ["id", "name", "description"]


class DoctorSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    user_id = serializers.PrimaryKeyRelatedField(source="user", queryset=User.objects.filter(role="doctor"), write_only=True)
    department = DepartmentSerializer(read_only=True)
    department_id = serializers.PrimaryKeyRelatedField(source="department", queryset=Department.objects.all(), write_only=True)

    class Meta:
        model = Doctor
        fields = ["id", "user", "user_id", "department", "department_id", "specialization", "phone", "experience", "room_number", "is_available"]


class PatientSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    user_id = serializers.PrimaryKeyRelatedField(source="user", queryset=User.objects.filter(role="patient"), write_only=True)

    class Meta:
        model = Patient
        fields = ["id", "user", "user_id", "age", "gender", "blood_group", "date_of_birth", "phone", "address", "emergency_contact"]


class MedicineSerializer(serializers.ModelSerializer):
    class Meta:
        model = Medicine
        fields = ["id", "name", "description", "unit", "price", "stock_quantity"]


class AppointmentSerializer(serializers.ModelSerializer):
    doctor = DoctorSerializer(read_only=True)
    doctor_id = serializers.PrimaryKeyRelatedField(source="doctor", queryset=Doctor.objects.all(), write_only=True)
    patient = PatientSerializer(read_only=True)
    patient_id = serializers.PrimaryKeyRelatedField(source="patient", queryset=Patient.objects.all(), write_only=True, required=False)

    class Meta:
        model = Appointment
        fields = ["id", "doctor", "doctor_id", "patient", "patient_id", "appointment_date", "status", "created_at", "updated_at"]
        read_only_fields = ["created_at", "updated_at"]

    def validate(self, attrs):
        doctor = attrs.get("doctor", getattr(self.instance, "doctor", None))
        appointment_date = attrs.get("appointment_date", getattr(self.instance, "appointment_date", None))
        if doctor and appointment_date:
            exists = Appointment.objects.filter(
                doctor=doctor,
                appointment_date=appointment_date,
            )
            if self.instance:
                exists = exists.exclude(pk=self.instance.pk)
            if exists.exists():
                raise serializers.ValidationError("This doctor already has an appointment at the selected time.")
        return attrs


class PrescriptionMedicineSerializer(serializers.ModelSerializer):
    medicine = MedicineSerializer(read_only=True)
    medicine_id = serializers.PrimaryKeyRelatedField(source="medicine", queryset=Medicine.objects.all(), write_only=True)

    class Meta:
        model = PrescriptionMedicine
        fields = ["id", "medicine", "medicine_id", "dosage", "duration"]


class PrescriptionSerializer(serializers.ModelSerializer):
    doctor = DoctorSerializer(read_only=True)
    doctor_id = serializers.PrimaryKeyRelatedField(source="doctor", queryset=Doctor.objects.all(), write_only=True, required=False)
    patient = PatientSerializer(read_only=True)
    patient_id = serializers.PrimaryKeyRelatedField(source="patient", queryset=Patient.objects.all(), write_only=True, required=False)
    appointment = AppointmentSerializer(read_only=True)
    appointment_id = serializers.PrimaryKeyRelatedField(source="appointment", queryset=Appointment.objects.all(), write_only=True, required=False, allow_null=True)
    medicines = PrescriptionMedicineSerializer(many=True, read_only=True)
    prescribed_medicines = PrescriptionMedicineSerializer(many=True, write_only=True, required=False)

    class Meta:
        model = Prescription
        fields = ["id", "appointment", "appointment_id", "doctor", "doctor_id", "patient", "patient_id", "diagnosis", "notes", "created_at", "medicines", "prescribed_medicines"]
        read_only_fields = ["created_at"]

    def validate(self, attrs):
        appointment = attrs.get("appointment", getattr(self.instance, "appointment", None))
        doctor = attrs.get("doctor", getattr(self.instance, "doctor", None))
        patient = attrs.get("patient", getattr(self.instance, "patient", None))
        if appointment and doctor and appointment.doctor_id != doctor.id:
            raise serializers.ValidationError("The appointment doctor must match the prescription doctor.")
        if appointment and patient and appointment.patient_id != patient.id:
            raise serializers.ValidationError("The appointment patient must match the prescription patient.")
        return attrs

    def create(self, validated_data):
        medicines_data = validated_data.pop("prescribed_medicines", [])
        appointment = validated_data.get("appointment")
        if appointment is not None:
            validated_data.setdefault("doctor", appointment.doctor)
            validated_data.setdefault("patient", appointment.patient)
        prescription = Prescription.objects.create(**validated_data)
        for medicine_data in medicines_data:
            PrescriptionMedicine.objects.create(prescription=prescription, **medicine_data)
        return prescription

    def update(self, instance, validated_data):
        medicines_data = validated_data.pop("prescribed_medicines", None)
        instance = super().update(instance, validated_data)
        if medicines_data is not None:
            instance.medicines.all().delete()
            for medicine_data in medicines_data:
                PrescriptionMedicine.objects.create(prescription=instance, **medicine_data)
        return instance


class BillSerializer(serializers.ModelSerializer):
    appointment = AppointmentSerializer(read_only=True)
    appointment_id = serializers.PrimaryKeyRelatedField(source="appointment", queryset=Appointment.objects.all(), write_only=True, required=False)
    patient = PatientSerializer(read_only=True)
    patient_id = serializers.PrimaryKeyRelatedField(source="patient", queryset=Patient.objects.all(), write_only=True, required=False)

    class Meta:
        model = Bill
        fields = ["id", "appointment", "appointment_id", "patient", "patient_id", "amount", "paid", "due_date", "created_at"]
        read_only_fields = ["created_at"]

    def validate(self, attrs):
        appointment = attrs.get("appointment", getattr(self.instance, "appointment", None))
        patient = attrs.get("patient", getattr(self.instance, "patient", None))
        if appointment is not None:
            attrs.setdefault("patient", appointment.patient)
        if appointment and patient and appointment.patient_id != patient.id:
            raise serializers.ValidationError("The bill patient must match the appointment patient.")
        return attrs
