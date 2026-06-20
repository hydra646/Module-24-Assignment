from django.contrib import admin

from .models import Appointment, Bill, Department, Doctor, Medicine, Patient, Prescription, PrescriptionMedicine


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
	list_display = ("name",)
	search_fields = ("name",)


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
	list_display = ("user", "department", "specialization", "experience", "is_available")
	list_filter = ("department", "is_available")
	search_fields = ("user__username", "user__first_name", "user__last_name", "specialization")


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
	list_display = ("user", "age", "gender", "blood_group", "phone")
	search_fields = ("user__username", "user__first_name", "user__last_name", "phone")


@admin.register(Medicine)
class MedicineAdmin(admin.ModelAdmin):
	list_display = ("name", "unit", "price", "stock_quantity")
	search_fields = ("name",)


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
	list_display = ("patient", "doctor", "appointment_date", "status")
	list_filter = ("status", "appointment_date")
	search_fields = ("patient__user__username", "doctor__user__username")


class PrescriptionMedicineInline(admin.TabularInline):
	model = PrescriptionMedicine
	extra = 0


@admin.register(Prescription)
class PrescriptionAdmin(admin.ModelAdmin):
	list_display = ("doctor", "patient", "appointment", "created_at")
	search_fields = ("doctor__user__username", "patient__user__username", "diagnosis")
	inlines = [PrescriptionMedicineInline]


@admin.register(PrescriptionMedicine)
class PrescriptionMedicineAdmin(admin.ModelAdmin):
	list_display = ("prescription", "medicine", "dosage", "duration")


@admin.register(Bill)
class BillAdmin(admin.ModelAdmin):
	list_display = ("appointment", "patient", "amount", "paid")
	list_filter = ("paid",)
	search_fields = ("patient__user__username",)
