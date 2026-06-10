"""
02_emitir_certificado.py

Emite un certificado de usuario firmado por la Root CA.
"""

from pathlib import Path
from datetime import datetime, timedelta, timezone

from cryptography import x509
from cryptography.x509.oid import (
    NameOID,
    ExtendedKeyUsageOID,
    AuthorityInformationAccessOID
)

from cryptography.hazmat.primitives import (
    hashes,
    serialization
)

from cryptography.hazmat.primitives.asymmetric import rsa


# =====================================================
# CONFIGURACION
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent

CA_DIR = BASE_DIR / "ca"
USER_DIR = BASE_DIR / "usuarios"

USER_DIR.mkdir(exist_ok=True)

ROOT_KEY_FILE = CA_DIR / "root_ca_key.pem"
ROOT_CERT_FILE = CA_DIR / "root_ca_cert.pem"

USER_KEY_FILE = USER_DIR / "usuario_key.pem"
USER_CERT_FILE = USER_DIR / "usuario_cert.pem"

ROOT_PASSWORD = b"SI904U_ROOT_CA_2026"

USER_PASSWORD = b"USUARIO_2026"


# =====================================================
# DATOS DEL TITULAR
# =====================================================

DNI = "45678912"

NOMBRE_COMPLETO = "JUAN CARLOS GARCIA QUISPE"

EMAIL = "jcgarcia@uni.edu.pe"


# =====================================================
# CARGAR ROOT CA
# =====================================================

def cargar_root_key():

    with open(ROOT_KEY_FILE, "rb") as f:

        return serialization.load_pem_private_key(
            f.read(),
            password=ROOT_PASSWORD
        )


def cargar_root_cert():

    with open(ROOT_CERT_FILE, "rb") as f:

        return x509.load_pem_x509_certificate(
            f.read()
        )


# =====================================================
# GENERAR CLAVE USUARIO
# =====================================================

def generar_clave_usuario():

    return rsa.generate_private_key(
        public_exponent=65537,
        key_size=4096
    )


# =====================================================
# SUBJECT DEL USUARIO
# =====================================================

def construir_subject():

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
            "UNIVERSIDAD NACIONAL DE INGENIERIA"
        ),

        x509.NameAttribute(
            NameOID.ORGANIZATIONAL_UNIT_NAME,
            "FIIS"
        ),

        x509.NameAttribute(
            NameOID.COMMON_NAME,
            f"{DNI} {NOMBRE_COMPLETO}"
        ),

        x509.NameAttribute(
            NameOID.EMAIL_ADDRESS,
            EMAIL
        ),

        x509.NameAttribute(
            NameOID.SERIAL_NUMBER,
            f"RENIEC-{DNI}"
        )
    ])


# =====================================================
# CERTIFICADO
# =====================================================

def emitir_certificado(
        user_key,
        root_key,
        root_cert
):

    now = datetime.now(timezone.utc)

    builder = (

        x509.CertificateBuilder()

        .subject_name(
            construir_subject()
        )

        .issuer_name(
            root_cert.subject
        )

        .public_key(
            user_key.public_key()
        )

        .serial_number(
            x509.random_serial_number()
        )

        .not_valid_before(
            now
        )

        .not_valid_after(
            now + timedelta(days=1095)
        )
    )

    # =================================================
    # SKI
    # =================================================

    builder = builder.add_extension(

        x509.SubjectKeyIdentifier.from_public_key(
            user_key.public_key()
        ),

        critical=False
    )

    # =================================================
    # AKI
    # =================================================

    builder = builder.add_extension(

        x509.AuthorityKeyIdentifier.from_issuer_public_key(
            root_key.public_key()
        ),

        critical=False
    )

    # =================================================
    # BASIC CONSTRAINTS
    # =================================================

    builder = builder.add_extension(

        x509.BasicConstraints(
            ca=False,
            path_length=None
        ),

        critical=True
    )

    # =================================================
    # KEY USAGE
    # =================================================

    builder = builder.add_extension(

        x509.KeyUsage(

            digital_signature=True,

            content_commitment=True,

            key_encipherment=False,

            data_encipherment=False,

            key_agreement=False,

            key_cert_sign=False,

            crl_sign=False,

            encipher_only=False,

            decipher_only=False

        ),

        critical=True
    )

    # =================================================
    # EKU
    # =================================================

    builder = builder.add_extension(

        x509.ExtendedKeyUsage([

            ExtendedKeyUsageOID.EMAIL_PROTECTION,

            ExtendedKeyUsageOID.CLIENT_AUTH

        ]),

        critical=False
    )

    # =================================================
    # SAN
    # =================================================

    builder = builder.add_extension(

        x509.SubjectAlternativeName([

            x509.RFC822Name(
                EMAIL
            )

        ]),

        critical=False
    )

    # =================================================
    # CRL
    # =================================================

    builder = builder.add_extension(

        x509.CRLDistributionPoints([

            x509.DistributionPoint(

                full_name=[

                    x509.UniformResourceIdentifier(
                        "http://pki.local/crl/root.crl"
                    )

                ],

                relative_name=None,

                reasons=None,

                crl_issuer=None
            )

        ]),

        critical=False
    )

    # =================================================
    # AIA
    # =================================================

    builder = builder.add_extension(

        x509.AuthorityInformationAccess([

            x509.AccessDescription(

                AuthorityInformationAccessOID.CA_ISSUERS,

                x509.UniformResourceIdentifier(
                    "http://pki.local/ca/root_ca_cert.pem"
                )

            ),

            x509.AccessDescription(

                AuthorityInformationAccessOID.OCSP,

                x509.UniformResourceIdentifier(
                    "http://pki.local/ocsp"
                )

            )

        ]),

        critical=False
    )

    cert = builder.sign(

        private_key=root_key,

        algorithm=hashes.SHA256()
    )

    return cert


# =====================================================
# GUARDAR
# =====================================================

def guardar_usuario(
        private_key,
        cert
):

    with open(USER_KEY_FILE, "wb") as f:

        f.write(

            private_key.private_bytes(

                serialization.Encoding.PEM,

                serialization.PrivateFormat.PKCS8,

                serialization.BestAvailableEncryption(
                    USER_PASSWORD
                )
            )
        )

    with open(USER_CERT_FILE, "wb") as f:

        f.write(

            cert.public_bytes(
                serialization.Encoding.PEM
            )
        )


# =====================================================
# MAIN
# =====================================================

def main():

    print("Cargando Root CA...")

    root_key = cargar_root_key()

    root_cert = cargar_root_cert()

    print("Generando clave usuario...")

    user_key = generar_clave_usuario()

    print("Emitiendo certificado...")

    user_cert = emitir_certificado(
        user_key,
        root_key,
        root_cert
    )

    guardar_usuario(
        user_key,
        user_cert
    )

    print("Certificado emitido correctamente")
    print(USER_KEY_FILE)
    print(USER_CERT_FILE)


if __name__ == "__main__":
    main()