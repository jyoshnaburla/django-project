from django.contrib import admin
from .models import Patient, Hospital, Doctor, Appointment

@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ('user', 'mobile_number', 'get_email')
    search_fields = ('user__username', 'user__email', 'mobile_number')

    def get_email(self, obj):
        return obj.user.email
    get_email.short_description = 'Email'

@admin.register(Hospital)
class HospitalAdmin(admin.ModelAdmin):
    list_display = ('name', 'location', 'contact_number')
    search_fields = ('name', 'location')

@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ('name', 'specialization', 'hospital', 'consultation_fee')
    list_filter = ('specialization', 'hospital')
    search_fields = ('name', 'specialization', 'hospital__name')

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('patient', 'doctor', 'date', 'time_slot', 'status')
    list_filter = ('status', 'date', 'doctor')
    search_fields = ('patient__user__username', 'doctor__name')
    date_hierarchy = 'date'
