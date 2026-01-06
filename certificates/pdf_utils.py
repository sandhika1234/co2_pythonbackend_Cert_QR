from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
import qrcode
import hashlib
import json
from django.core import signing

def build_certificate_pdf(certificate, blockchain_hash=None):
    """
    Build PDF with:
    - Certificate details
    - QR containing full VC JSON + optional blockchain hash
    """

    # -------------------
    # Prepare VC JSON
    # -------------------
    vc_data = {
        "certificate_id": certificate.id,
        "user": certificate.user.username,
        "carbon_kg": certificate.carbon_kg,
        "amount_paid": float(certificate.amount_paid),
        "status": certificate.status,
        "issued_on": certificate.created_at.strftime("%Y-%m-%d"),
    }

    # Include blockchain hash if provided
    if blockchain_hash:
        vc_data["blockchain_hash"] = blockchain_hash
    else:
        # fallback: generate hash of JSON
        vc_data["blockchain_hash"] = hashlib.sha256(json.dumps(vc_data, sort_keys=True).encode()).hexdigest()

    # Sign the VC JSON to prevent tampering
    signed_vc = signing.dumps(vc_data, salt="certificate-vc")

    # -------------------
    # PDF generation
    # -------------------
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    # Title
    pdf.setFont("Helvetica-Bold", 20)
    pdf.drawCentredString(width / 2, height - 50, "Carbon Offset Certificate")

    # Certificate details
    pdf.setFont("Helvetica", 12)
    y = height - 120
    line_gap = 25

    pdf.drawString(50, y, f"Certificate ID: {certificate.id}")
    y -= line_gap
    pdf.drawString(50, y, f"Issued To: {certificate.user.username}")
    y -= line_gap
    pdf.drawString(50, y, f"Carbon Offset: {certificate.carbon_kg} kg CO₂")
    y -= line_gap
    pdf.drawString(50, y, f"Amount Paid: ₹{certificate.amount_paid}")
    y -= line_gap
    pdf.drawString(50, y, f"Status: {certificate.status}")
    y -= line_gap
    pdf.drawString(50, y, f"Issued On: {certificate.created_at.strftime('%d %b %Y')}")
    y -= line_gap
    pdf.drawString(50, y, f"Blockchain Hash: {vc_data['blockchain_hash'][:12]}...")  # show shortened

    # -------------------
    # QR Code
    # -------------------
    qr = qrcode.make(signed_vc)
    qr_buffer = BytesIO()
    qr.save(qr_buffer)
    qr_buffer.seek(0)

    pdf.drawInlineImage(qr_buffer, width - 160, 80, 120, 120)
    pdf.setFont("Helvetica", 9)
    pdf.drawString(width - 180, 60, "Scan to verify certificate")

    pdf.showPage()
    pdf.save()
    buffer.seek(0)
    return buffer.getvalue()
