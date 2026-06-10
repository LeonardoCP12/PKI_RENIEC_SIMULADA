"""
01_generar_ca.py

Genera una Root CA para la PKI académica.
"""

from pathlib import Path
from datetime import datetime, timedelta, timezone

from cryptography import x509
from cryptography.x509.oid import NameOID
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa


BASE_DIR = Path(__file__).resolve().parent.parent

CA_DIR = BASE_DIR / "ca"
CA_DIR.mkdir(exist_ok=True)

ROOT_KEY = CA_DIR / "root_ca_key.pem"
ROOT_CERT = CA_DIR / "root_ca_cert.pem"

PASSWORD = b"SI904U_ROOT_CA_2026"


def generar_clave():
    return rsa.generate_private_key(
        public_exponent=65537,
        key_size=4096
    )


def construir_dn():

    return x509.Name([
        x509.NameAttribute(
            NameOID.COUNTRY_NAME,
            "PE"
        ),
        x509.NameAttribute(
            NameOID.STATE_OR_PROVINCE_NAME,
            "LIMA"
        ),
        x509.NameAttribute(
            NameOID.LOCALITY_NAME,
            "LIMA"
        ),
        x509.NameAttribute(
            NameOID.ORGANIZATION_NAME,
            "RENIEC SIMULADO"
        ),
        x509.NameAttribute(
            NameOID.ORGANIZATIONAL_UNIT_NAME,
            "PKI ACADEMICA"
        ),
        x509.NameAttribute(
            NameOID.COMMON_NAME,
            "RENIEC ROOT CA"
        ),
    ])


def generar_certificado_raiz(private_key):

    subject = construir_dn()

    now = datetime.now(timezone.utc)

    cert = (
        x509.CertificateBuilder()
        .subject_name(subject)
        .issuer_name(subject)
        .public_key(private_key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now)
        .not_valid_after(
            now + timedelta(days=3650)
        )
        .add_extension(
            x509.BasicConstraints(
                ca=True,
                path_length=None
            ),
            critical=True
        )
        .add_extension(
            x509.SubjectKeyIdentifier.from_public_key(
                private_key.public_key()
            ),
            critical=False
        )
        .add_extension(
            x509.KeyUsage(
                digital_signature=True,
                content_commitment=False,
                key_encipherment=False,
                data_encipherment=False,
                key_agreement=False,
                key_cert_sign=True,
                crl_sign=True,
                encipher_only=False,
                decipher_only=False
            ),
            critical=True
        )
        .sign(
            private_key,
            hashes.SHA256()
        )
    )

    return cert


def guardar(private_key, cert):

    with open(ROOT_KEY, "wb") as f:

        f.write(
            private_key.private_bytes(
                serialization.Encoding.PEM,
                serialization.PrivateFormat.PKCS8,
                serialization.BestAvailableEncryption(
                    PASSWORD
                )
            )
        )

    with open(ROOT_CERT, "wb") as f:

        f.write(
            cert.public_bytes(
                serialization.Encoding.PEM
            )
        )


def main():

    print("Generando Root CA...")

    key = generar_clave()

    cert = generar_certificado_raiz(key)

    guardar(key, cert)

    print("OK")
    print(ROOT_KEY)
    print(ROOT_CERT)


if __name__ == "__main__":
    main()