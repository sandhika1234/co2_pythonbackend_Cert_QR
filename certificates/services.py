# certificates/services.py
import requests
from django.utils.timezone import now


def issue_vc_for_certificate(cert):
  """
  Call Node /sign, store full VC (including proof) in cert.vc_data.
  """

  credential = {
      "@context": ["https://www.w3.org/2018/credentials/v1"],
      "type": ["VerifiableCredential", "CarbonOffsetCertificate"],
      "issuer": "did:example:issuer-did",
      "issuanceDate": now().isoformat(),
      "credentialSubject": {
          "bookingRef": cert.booking_ref,
          "passengerName": cert.passenger_name,
          "co2Tonnes": str(cert.co2_tonnes),
          "projectName": cert.project_name,
          "amountPaid": str(cert.amount_paid) if cert.amount_paid else None,
          "dateOfTravel": cert.date_of_travel.isoformat() if cert.date_of_travel else None,
      },
  }

  resp = requests.post(
      "http://localhost:3000/sign",
      json={"credential": credential},
      timeout=5,
  )

  print("DEBUG /sign status:", resp.status_code)
  print("DEBUG /sign body:", resp.text)

  resp.raise_for_status()
  data = resp.json()  # expected: {"credential": { ..., "proof": {...} }}

  cert.vc_data = data          # store whole response, do not strip anything
  cert.vc_data_set = True      # if you have such a flag
  cert.save()
