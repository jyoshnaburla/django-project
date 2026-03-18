import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'appointmentProject.settings')
django.setup()

from appointmentApp.models import Hospital, Doctor

def seed_data():
    if Hospital.objects.count() > 0:
        print("Data already exists. Skipping.")
        return

    print("Creating Hospitals...")
    h1 = Hospital.objects.create(name="City General Hospital", location="New York", contact_number="1234567890")
    h2 = Hospital.objects.create(name="Sunrise Medical Center", location="California", contact_number="0987654321")

    print("Creating Doctors...")
    Doctor.objects.create(
        name="John Doe",
        specialization="Cardiologist",
        hospital=h1,
        consultation_fee=150.00,
        qualification="MBBS, MD",
        experience=10,
        available_days="Mon, Wed, Fri",
        morning_slots="09:00 AM, 10:00 AM, 11:00 AM",
        evening_slots="04:00 PM, 05:00 PM"
    )
    
    Doctor.objects.create(
        name="Jane Smith",
        specialization="Dermatologist",
        hospital=h1,
        consultation_fee=120.00,
        qualification="MBBS, DVD",
        experience=8,
        available_days="Tue, Thu, Sat",
        morning_slots="10:00 AM, 11:00 AM",
        evening_slots="02:00 PM, 03:00 PM"
    )

    Doctor.objects.create(
        name="Alice Brown",
        specialization="Pediatrician",
        hospital=h2,
        consultation_fee=100.00,
        qualification="MBBS, MD",
        experience=5,
        available_days="Mon - Fri",
        morning_slots="09:00 AM, 11:30 AM",
        evening_slots="05:00 PM, 06:00 PM"
    )

    Doctor.objects.create(
        name="Bob Wilson",
        specialization="Neurologist",
        hospital=h2,
        consultation_fee=200.00,
        qualification="MBBS, DM",
        experience=15,
        available_days="Wed, Fri",
        morning_slots="11:00 AM",
        evening_slots="04:00 PM"
    )

    print("Database populated successfully!")

if __name__ == '__main__':
    seed_data()
