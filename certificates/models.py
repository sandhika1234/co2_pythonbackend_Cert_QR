from django.db import models
import json

class Certificate(models.Model):
    # booking_ref = models.CharField(max_length=64, unique=True , )
    booking_ref = models.CharField(max_length=64, unique=True, blank=True)

    passenger_name = models.CharField(max_length=255)
    flight_number = models.CharField(max_length=32)
    co2_tons = models.DecimalField(max_digits=10, decimal_places=3)
    issued_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.booking_ref} - {self.passenger_name}"

    def jwt_payload(self):
        return {
            "cert_id": self.id,
            "booking_ref": self.booking_ref,
            "co2_tons": float(self.co2_tons),
        }
