from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from datetime import datetime
from .forms import PatientRegistrationForm
from .models import Patient, Doctor, Hospital, Appointment

def home(request):
    return render(request, 'home.html')

def register_view(request):
    if request.method == 'POST':
        form = PatientRegistrationForm(request.POST)
        if form.is_valid():
            try:
                user = User.objects.create_user(
                    username=form.cleaned_data['username'],
                    email=form.cleaned_data['email'],
                    password=form.cleaned_data['password'],
                    first_name=form.cleaned_data['first_name'],
                    last_name=form.cleaned_data['last_name']
                )
                patient = form.save(commit=False)
                patient.user = user
                patient.save()
                messages.success(request, "Registration successful. Please login.")
                return redirect('login')
            except Exception as e:
                messages.error(request, f"Error creating account: {e}")
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = PatientRegistrationForm()
    return render(request, 'register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.info(request, f"You are now logged in as {username}.")
                return redirect('home')
            else:
                messages.error(request, "Invalid username or password.")
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.info(request, "You have successfully logged out.")
    return redirect('home')

def profile_view(request):
    if not request.user.is_authenticated:
        return redirect('login')
    
    patient, created = Patient.objects.get_or_create(user=request.user)
    appointments = patient.appointments.all().order_by('-date', '-time_slot')
    
    if request.method == 'POST':
        form = PatientRegistrationForm(request.POST, instance=patient)
        # We need to handle user fields separately or update the form to support instance updates logic better
        # For simplicity, let's just update patient fields here, usually we'd have a separate ProfileForm
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully.")
            return redirect('profile')
    else:
        # Populate initial data from user
        initial_data = {
            'username': request.user.username,
            'email': request.user.email,
            'first_name': request.user.first_name,
            'last_name': request.user.last_name,
        }
        form = PatientRegistrationForm(instance=patient, initial=initial_data)
        # Make username/email read-only or handle duplicate checks carefully if editable
        form.fields['username'].disabled = True
        form.fields['email'].disabled = True

    return render(request, 'profile.html', {'form': form})

@login_required
def my_appointments_view(request):
    try:
        patient = Patient.objects.get(user=request.user)
        appointments = patient.appointments.all().order_by('-date', '-time_slot')
    except Patient.DoesNotExist:
        appointments = []
    
    return render(request, 'my_appointments.html', {'appointments': appointments})

def doctor_list(request):
    doctors = Doctor.objects.all()
    query = request.GET.get('q')
    specialization = request.GET.get('specialization')

    if query:
        doctors = doctors.filter(name__icontains=query)
    
    if specialization:
        doctors = doctors.filter(specialization__icontains=specialization)

    # Get distinct specializations for filter dropdown
    specializations = Doctor.objects.values_list('specialization', flat=True).distinct()

    return render(request, 'doctor_list.html', {
        'doctors': doctors,
        'specializations': specializations,
        'selected_spec': specialization
    })

def doctor_detail(request, doctor_id):
    doctor = get_object_or_404(Doctor, pk=doctor_id)
    return render(request, 'doctor_detail.html', {'doctor': doctor})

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
            if appointment_date < datetime.now().date():
                 messages.error(request, "Cannot book appointments in the past.")
                 return redirect('book_appointment', doctor_id=doctor_id)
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
            messages.error(request, "Please complete your profile first.")
            return redirect('profile')

        appointment = Appointment.objects.create(
            patient=patient,
            doctor=doctor,
            date=appointment_date,
            time_slot=time_slot,
            status='Confirmed'
        )
        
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

