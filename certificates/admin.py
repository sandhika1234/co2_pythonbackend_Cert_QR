from django.contrib import admin
from .models import Certificate

@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = ['booking_ref', 'passenger_name', 'flight_number', 'co2_tons', 'issued_at']
    list_filter = ['issued_at']
    search_fields = ['booking_ref', 'passenger_name']
    ordering = ['-issued_at']
