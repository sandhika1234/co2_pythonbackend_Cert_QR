import io
import datetime
from django.http import FileResponse, JsonResponse, HttpResponseBadRequest
from django.shortcuts import get_object_or_404
from django.conf import settings

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm

import qrcode
from qrcode.image.pil import PilImage
import jwt

from .models import Certificate

def _generate_jwt_for_certificate(cert):
    payload = cert.jwt_payload()
    now = datetime.datetime.utcnow()
    exp = now + datetime.timedelta(minutes=getattr(settings, "JWT_EXP_MINUTES", 60))
    payload.update({"iat": now, "exp": exp})
    token = jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm="HS256")
    return token.decode("utf-8") if isinstance(token, bytes) else token

def _build_verification_url(request, token):
    base = request.build_absolute_uri("/certificates/verify/")
    return f"{base}?token={token}"

def certificate_pdf_view(request, pk):
    cert = get_object_or_404(Certificate, pk=pk)
    token = _generate_jwt_for_certificate(cert)
    verify_url = _build_verification_url(request, token)

    qr = qrcode.QRCode(version=1, box_size=10, border=4)
    qr.add_data(verify_url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")

    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    p.setFont("Helvetica-Bold", 20)
    p.drawString(50 * mm, height - 40 * mm, "Carbon Offset Certificate")
    p.setFont("Helvetica", 12)
    y = height - 60 * mm
    p.drawString(30 * mm, y, f"ID: {cert.id}"); y -= 8 * mm
    p.drawString(30 * mm, y, f"Booking: {cert.booking_ref}"); y -= 8 * mm
    p.drawString(30 * mm, y, f"Passenger: {cert.passenger_name}"); y -= 8 * mm
    p.drawString(30 * mm, y, f"Flight: {cert.flight_number}"); y -= 8 * mm
    p.drawString(30 * mm, y, f"CO2: {cert.co2_tons} tons"); y -= 8 * mm

    img_buffer = io.BytesIO()
    img.save(img_buffer, format="PNG")
    img_buffer.seek(0)
    from reportlab.lib.utils import ImageReader
    qr_image = ImageReader(img_buffer)
    qr_size_mm = 40 * mm
    p.drawImage(qr_image, width - qr_size_mm - 20 * mm, 20 * mm, qr_size_mm, qr_size_mm)

    p.showPage()
    p.save()
    buffer.seek(0)
    return FileResponse(buffer, filename=f"cert_{cert.id}.pdf")

def verify_token_view(request):
    token = request.GET.get("token")
    if not token:
        return HttpResponseBadRequest("Missing token")

    try:
        payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=["HS256"])
        cert = get_object_or_404(Certificate, id=payload["cert_id"], booking_ref=payload["booking_ref"])
        return JsonResponse({"valid": True, "data": {
            "id": cert.id, "booking_ref": cert.booking_ref, "co2_tons": float(cert.co2_tons),
            "passenger_name": cert.passenger_name, "flight_number": cert.flight_number
        }})
    except jwt.ExpiredSignatureError:
        return JsonResponse({"valid": False, "reason": "Expired"}, status=401)
    except (jwt.InvalidTokenError, Certificate.DoesNotExist):
        return JsonResponse({"valid": False, "reason": "Invalid"}, status=400)
