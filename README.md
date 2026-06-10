# 🔐 PKI RENIEC Simulada

> Implementación académica de una Infraestructura de Clave Pública (PKI) que replica los estándares técnicos de RENIEC para generar certificados digitales X.509 v3 y firmar documentos PDF con PKCS#7/CMS (PAdES).

**Curso:** SI904U — Seguridad de Sistemas  
**Facultad:** FIIS — Universidad Nacional de Ingeniería  
**Entrega:** PC02 / Monografía 02

---

## 👥 Integrantes

| Apellidos y Nombres | Código |
|---|---|
| Alvarez Casas, Julio César | 20224036C |
| Cárdenas Palacios, Leonardo Gustavo | 20222029J |
| Espinoza Cerna, Alex | 20222048D |

---

## 📋 Descripción

Este proyecto implementa una PKI jerárquica de un solo nivel compuesta por:

- **Root CA** autofirmada con DN estilo RENIEC (`RENIEC SIMULADO` / `PKI ACADEMICA`)
- **Certificado de usuario** X.509 v3 firmado por la Root CA, con atributos que replican los certificados reales de RENIEC (DNI en `serialNumber`, nombre en `CN`, etc.)
- **Documento PDF** institucional generado programáticamente con ReportLab
- **Firma digital PAdES** incrustada en el PDF usando pyHanko (PKCS#7/CMS)
- **Verificación** criptográfica de integridad, validez y cadena de confianza

---

## 🗂️ Estructura del Proyecto

```
PKI_RENIEC_SIMULADA/
├── ca/
│   ├── root_ca_key.pem          # Clave privada Root CA (RSA-4096, cifrada AES)
│   └── root_ca_cert.pem         # Certificado X.509 v3 autofirmado (validez 10 años)
├── usuarios/
│   ├── usuario_key.pem          # Clave privada del usuario (RSA-4096, cifrada AES)
│   └── usuario_cert.pem         # Certificado X.509 v3 emitido por la Root CA
├── pdf/
│   ├── documento.pdf            # PDF institucional sin firmar
│   └── documento_firmado.pdf    # PDF con firma digital PAdES incrustada
├── image/
│   ├── escudo.png               # Escudo Nacional del Perú (para el sello)
│   └── fondo_oficial_temp.png   # Imagen del sello generada en tiempo de ejecución
└── scripts/
    ├── 01_generar_ca.py         # Genera la Root CA
    ├── 02_emitir_certificado.py # Emite certificado de usuario
    ├── 03_generar_pdf.py        # Genera el PDF institucional
    ├── 04_firmar_pdf.py         # Firma digitalmente el PDF
    └── 05_verificar_firma.py    # Verifica la firma digital
```

---

## ⚙️ Requisitos

- Python 3.10 o superior

Instalar dependencias:

```bash
pip install cryptography pyhanko pyhanko-certvalidator reportlab pillow asn1crypto
```

---

## 🚀 Ejecución

Ejecutar los scripts en orden desde la raíz del proyecto:

```bash
# 1. Generar la Autoridad Certificadora Raíz
python scripts/01_generar_ca.py

# 2. Emitir el certificado de usuario firmado por la CA
python scripts/02_emitir_certificado.py

# 3. Generar el documento PDF institucional
python scripts/03_generar_pdf.py

# 4. Firmar digitalmente el PDF
python scripts/04_firmar_pdf.py

# 5. Verificar la firma digital
python scripts/05_verificar_firma.py
```

---

## 🔬 Detalles Técnicos

### Root CA

| Parámetro | Valor |
|---|---|
| Algoritmo | RSA-4096 + SHA-256 |
| Validez | 10 años |
| O | RENIEC SIMULADO |
| OU | PKI ACADEMICA |
| CN | RENIEC ROOT CA |
| Key Usage | Digital Signature, Certificate Sign, CRL Sign |
| Basic Constraints | CA:TRUE (critical) |

### Certificado de Usuario

| Parámetro | Valor |
|---|---|
| Algoritmo | RSA-4096 + SHA-256 |
| Validez | 3 años |
| O | UNIVERSIDAD NACIONAL DE INGENIERIA |
| OU | FIIS |
| CN | 45678912 JUAN CARLOS GARCIA QUISPE |
| serialNumber | RENIEC-45678912 |
| Key Usage | Digital Signature, Non Repudiation (critical) |
| Extended Key Usage | Email Protection, Client Authentication |
| SAN | email:jcgarcia@uni.edu.pe |
| CRL | http://pki.local/crl/root.crl |
| OCSP | http://pki.local/ocsp |

### Firma Digital

La firma se aplica en formato **PAdES** (PDF Advanced Electronic Signatures) usando **PKCS#7/CMS** mediante la biblioteca pyHanko. El sello visual incluye el Escudo Nacional del Perú, el nombre del firmante, DNI, entidad emisora y marca de tiempo.

---

## 🛡️ Tecnologías

| Biblioteca | Uso |
|---|---|
| `cryptography` | Generación RSA, construcción X.509 v3 |
| `pyHanko` | Firma PAdES/PKCS#7 en PDF |
| `pyhanko-certvalidator` | Validación de cadena de confianza |
| `ReportLab` | Generación del documento PDF |
| `Pillow` | Composición del sello de firma |
| `asn1crypto` | Carga de certificados DER/PEM para verificación |

---

## ⚠️ Aviso

Este proyecto es de uso **exclusivamente académico**. Los certificados generados no tienen validez legal ni están registrados ante el INDECOPI. Las URLs de CRL y OCSP (`http://pki.local/...`) son locales y no operativas.

---

## 📄 Referencias

- [RFC 5280](https://www.rfc-editor.org/rfc/rfc5280) — X.509 PKI Certificate Profile
- [RFC 5652](https://www.rfc-editor.org/rfc/rfc5652) — Cryptographic Message Syntax (CMS)
- [ETSI EN 319 122](https://www.etsi.org/) — PAdES Signatures
- Ley N.° 27269 — Ley de Firmas y Certificados Digitales del Perú
- D.S. 052-2008-PCM — Reglamento de la Ley de Firmas y Certificados Digitales
