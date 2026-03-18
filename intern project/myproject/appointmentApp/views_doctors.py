from django.shortcuts import render, get_object_or_404
from .models import Doctor, Hospital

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
