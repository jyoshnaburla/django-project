from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Doctor, Appointment, Patient
from datetime import datetime

@login_required
def book_appointment(request, doctor_id):
    doctor = get_object_or_404(Doctor, pk=doctor_id)
    
    if request.method == 'POST':
        date_str = request.POST.get('date')
        time_slot = request.POST.get('time_slot')
        
        # Basic validation
        if not date_str or not time_slot:
            messages.error(request, "Please select both date and time.")
            return redirect('book_appointment', doctor_id=doctor_id)

        try:
            appointment_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            messages.error(request, "Invalid date format.")
            return redirect('book_appointment', doctor_id=doctor_id)

        # Check availability
        if Appointment.objects.filter(doctor=doctor, date=appointment_date, time_slot=time_slot).exclude(status='Cancelled').exists():
            messages.error(request, "This slot is already booked. Please choose another.")
            return redirect('book_appointment', doctor_id=doctor_id)

        # Create appointment
        try:
            patient = Patient.objects.get(user=request.user)
        except Patient.DoesNotExist:
            # Should handle this better, maybe redirect to profile completion
            messages.error(request, "Please complete your profile first.")
            return redirect('profile')

        appointment = Appointment.objects.create(
            patient=patient,
            doctor=doctor,
            date=appointment_date,
            time_slot=time_slot,
            status='Confirmed' # Auto-confirm for now as per requirements simplified flow
        )
        
        # messages.success(request, "Appointment booked successfully!")
        return redirect('booking_success', appointment_id=appointment.id)

    # Parsing available slots
    morning_slots = [s.strip() for s in doctor.morning_slots.split(',') if s.strip()]
    evening_slots = [s.strip() for s in doctor.evening_slots.split(',') if s.strip()]
    
    return render(request, 'booking_form.html', {
        'doctor': doctor,
        'morning_slots': morning_slots,
        'evening_slots': evening_slots
    })

@login_required
def booking_success(request, appointment_id):
    appointment = get_object_or_404(Appointment, pk=appointment_id, patient__user=request.user)
    return render(request, 'booking_success.html', {'appointment': appointment})

@login_required
def cancel_appointment(request, appointment_id):
    appointment = get_object_or_404(Appointment, pk=appointment_id, patient__user=request.user)
    if appointment.status != 'Cancelled':
        appointment.status = 'Cancelled'
        appointment.save()
        messages.success(request, "Appointment cancelled successfully.")
    return redirect('profile')
