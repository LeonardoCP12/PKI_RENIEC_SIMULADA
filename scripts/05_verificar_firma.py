"""
05_verificar_firma.py

Verifica:

- Integridad del PDF
- Firma PKCS#7/CMS
- Cadena de confianza
- Certificado del firmante
"""

from pathlib import Path

from pyhanko.pdf_utils.reader import PdfFileReader

from pyhanko.sign.validation import (
    validate_pdf_signature
)

from pyhanko_certvalidator import (
    ValidationContext
)

from asn1crypto import pem
from asn1crypto import x509 as asn1_x509

from cryptography import x509
from cryptography.hazmat.primitives import hashes


# ==========================================
# RUTAS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

PDF_FILE = (
    BASE_DIR /
    "pdf" /
    "documento_firmado.pdf"
)

ROOT_CERT_FILE = (
    BASE_DIR /
    "ca" /
    "root_ca_cert.pem"
)


# ==========================================
# ROOT CERTIFICATE
# ==========================================

def cargar_root_as_trust_anchor():

    with open(ROOT_CERT_FILE, "rb") as f:

        data = f.read()

    if pem.detect(data):

        _, _, der_bytes = pem.unarmor(data)

    else:

        der_bytes = data

    cert = asn1_x509.Certificate.load(
        der_bytes
    )

    return cert


# ==========================================
# MOSTRAR CERTIFICADO
# ==========================================

def mostrar_certificado(cert):

    print()
    print("=" * 60)
    print("CERTIFICADO DEL FIRMANTE")
    print("=" * 60)

    print()

    print("SUBJECT:")
    print(cert.subject.rfc4514_string())

    print()

    print("ISSUER:")
    print(cert.issuer.rfc4514_string())

    print()

    print("SERIAL:")
    print(cert.serial_number)

    print()

    print("VALIDO DESDE:")
    print(cert.not_valid_before)

    print()

    print("VALIDO HASTA:")
    print(cert.not_valid_after)

    print()

    sha256 = cert.fingerprint(
        hashes.SHA256()
    )

    print("SHA256 FINGERPRINT:")
    print(
        sha256.hex().upper()
    )

    print()


# ==========================================
# VERIFICAR PDF
# ==========================================

def verificar_pdf():

    trust_anchor = (
        cargar_root_as_trust_anchor()
    )

    vc = ValidationContext(

        trust_roots=[
            trust_anchor
        ]
    )

    with open(
        PDF_FILE,
        "rb"
    ) as f:

        reader = PdfFileReader(f)

        firmas = (
            reader.embedded_signatures
        )

        if not firmas:

            print(
                "No se encontraron firmas"
            )
            return

        for i, sig in enumerate(
            firmas,
            start=1
        ):

            print()
            print("=" * 60)
            print(
                f"FIRMA #{i}"
            )
            print("=" * 60)

            status = (
                validate_pdf_signature(
                    embedded_sig=sig,
                    signer_validation_context=vc
                )
            )

            print()
            print(
                "Integridad:",
                status.intact
            )

            print(
                "Firma valida:",
                status.valid
            )

            print(
                "Confiable:",
                status.trusted
            )

            print()

            signer_cert = (
                sig.signer_cert
            )

            crypto_cert = (
                x509.load_der_x509_certificate(
                    signer_cert.dump()
                )
            )

            mostrar_certificado(
                crypto_cert
            )


# ==========================================
# MAIN
# ==========================================

if __name__ == "__main__":

    verificar_pdf()