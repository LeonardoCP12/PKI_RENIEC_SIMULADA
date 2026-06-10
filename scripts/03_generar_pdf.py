"""
03_generar_pdf.py

Genera un PDF estilo formulario institucional
para posteriormente firmarlo con pyHanko.
"""

from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.pdfgen import canvas
from reportlab.lib.units import cm


BASE_DIR = Path(__file__).resolve().parent.parent

PDF_DIR = BASE_DIR / "pdf"
PDF_DIR.mkdir(exist_ok=True)

PDF_FILE = PDF_DIR / "documento.pdf"


def generar_pdf():

    c = canvas.Canvas(str(PDF_FILE), pagesize=A4)

    width, height = A4

    # ==================================================
    # FONDO
    # ==================================================

    c.setFillColor(colors.whitesmoke)
    c.rect(0, 0, width, height, fill=1, stroke=0)

    # ==================================================
    # ENCABEZADO
    # ==================================================

    header_y = height - 2.5 * cm

    # Bloque tipo ministerio
    c.setFillColor(colors.red)
    c.rect(2 * cm, header_y, 2 * cm, 1.2 * cm, fill=1)

    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 14)
    c.drawCentredString(3 * cm, header_y + 0.42 * cm, "PERÚ")

    c.setFillColor(colors.darkgray)
    c.rect(4 * cm, header_y, 6 * cm, 1.2 * cm, fill=1)

    c.setFillColor(colors.white)
    c.setFont("Helvetica", 10)
    c.drawString(4.2 * cm, header_y + 0.7 * cm, "Universidad Nacional")
    c.drawString(4.2 * cm, header_y + 0.3 * cm, "de Ingeniería")

    # Logo derecho (texto)
    c.setFillColor(colors.black)

    c.setFont("Helvetica-Bold", 24)
    c.drawRightString(width - 2 * cm, header_y + 0.4 * cm, "PKI")

    c.setFont("Helvetica", 9)
    c.drawRightString(width - 2 * cm, header_y + 0.05 * cm,
                      "Infraestructura de Clave Pública")

    # ==================================================
    # TITULO
    # ==================================================

    c.setFont("Helvetica-Bold", 24)

    c.drawCentredString(
        width / 2,
        height - 4.2 * cm,
        "FORMULARIO PKI-F01"
    )

    c.setFont("Helvetica-Bold", 14)

    c.drawCentredString(
        width / 2,
        height - 5.0 * cm,
        "L0011"
    )

    # ==================================================
    # DATOS PRINCIPALES
    # ==================================================

    inicio_y = height - 7 * cm

    datos = [
        ("ORGANISMO PÚBLICO", "Universidad Nacional de Ingeniería"),
        ("NÚMERO DE RUC", "20131367008"),
        ("TELÉFONO", "5823699"),
        ("DIRECCIÓN", "Av. Túpac Amaru 210 - Rimac"),
    ]

    y = inicio_y

    for etiqueta, valor in datos:

        c.setFont("Helvetica-Bold", 11)

        c.drawString(
            2 * cm,
            y,
            f"{etiqueta}:"
        )

        c.setFont(
            "Helvetica",
            11
        )

        c.drawString(
            7 * cm,
            y,
            valor
        )

        y -= 0.9 * cm

    # ==================================================
    # COORDINADOR
    # ==================================================

    y -= 0.3 * cm

    c.setFont(
        "Helvetica-Bold",
        12
    )

    c.drawString(
        2 * cm,
        y,
        "COORDINADOR TÉCNICO:"
    )

    y -= 1 * cm

    coordinador = [
        "NOMBRE: Juan Gonzales Rivas",
        "DOCUMENTO DE IDENTIDAD: 12345678",
        "CORREO ELECTRÓNICO: jgonzales@uni.edu.pe"
    ]

    c.setFont(
        "Helvetica",
        11
    )

    for item in coordinador:

        c.drawString(
            2.7 * cm,
            y,
            f"• {item}"
        )

        y -= 0.7 * cm

    # ==================================================
    # BLOQUE VISUAL DE FIRMA
    # ==================================================

    firma_x = 10.85 * cm
    firma_y = 10.85 * cm

    firma_w = 9 * cm
    firma_h = 3 * cm

    # borde punteado morado
    c.setStrokeColor(colors.purple)
    c.setDash(6, 4)

    c.rect(
        firma_x,
        firma_y,
        firma_w,
        firma_h
    )

    c.setDash()

    # fondo
    c.setFillColorRGB(
        0.95,
        0.90,
        0.95
    )

    c.rect(
        firma_x + 0.3 * cm,
        firma_y + 0.3 * cm,
        firma_w - 0.6 * cm,
        firma_h - 0.6 * cm,
        fill=1,
        stroke=0
    )

    # ==================================================
    # LINEA INFERIOR
    # ==================================================

    c.setStrokeColor(colors.grey)

    c.line(
        2 * cm,
        2.5 * cm,
        width - 2 * cm,
        2.5 * cm
    )

    c.setFont(
        "Helvetica-Oblique",
        8
    )

    c.drawString(
        2 * cm,
        2 * cm,
        "Documento generado automáticamente para firma digital PKCS#7/CMS"
    )

    c.save()

    print(f"PDF generado: {PDF_FILE}")


if __name__ == "__main__":
    generar_pdf()