from django.urls import path
from . import views

app_name = "certificates"

urlpatterns = [
    path("certificate/pdf/<int:pk>/", views.certificate_pdf_view, name="certificate_pdf"),
    path("verify/", views.verify_token_view, name="verify_token"),
]
