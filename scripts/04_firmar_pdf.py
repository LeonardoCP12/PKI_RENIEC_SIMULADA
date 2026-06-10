"""
04_firmar_pdf.py
Firma digitalmente un PDF utilizando PKCS#7/CMS mediante pyHanko.
Permite ubicar la firma de forma exacta mediante un punto de inicio (X, Y).
"""
from pathlib import Path
from pyhanko.sign import signers
from pyhanko.sign import fields
from pyhanko.sign.fields import SigFieldSpec
from pyhanko.sign.signers.pdf_signer import (
    PdfSigner,
    PdfSignatureMetadata
)
from pyhanko.pdf_utils.incremental_writer import (
    IncrementalPdfFileWriter
)

# --- IMPORTACIONES PARA LA APARIENCIA VISUAL ---
from pyhanko.stamp import TextStampStyle
from pyhanko.pdf_utils.layout import SimpleBoxLayoutRule, Margins, AxisAlignment
from pyhanko.pdf_utils.images import PdfImage

# --- IMPORTACIONES PARA GENERAR EL FONDO OFICIAL ---
from PIL import Image, ImageDraw, ImageFont

# ==========================================
# RUTAS
# ==========================================
BASE_DIR = Path(__file__).resolve().parent.parent
PDF_DIR = BASE_DIR / "pdf"
USER_DIR = BASE_DIR / "usuarios"
IMAGE_DIR = BASE_DIR / "image"

INPUT_PDF = PDF_DIR / "documento.pdf"
SIGNED_PDF = PDF_DIR / "documento_firmado.pdf"
USER_KEY = USER_DIR / "usuario_key.pem"
USER_CERT = USER_DIR / "usuario_cert.pem"

# Tu imagen del escudo
ESCUDO_IMG = IMAGE_DIR / "escudo.png" 
# Archivo temporal del fondo construido
FONDO_CONSTRUIDO_IMG = IMAGE_DIR / "fondo_oficial_temp.png"

# Contraseña del certificado
USER_PASSWORD = b"USUARIO_2026"

# ==========================================
# DATOS DEL TITULAR
# ==========================================
NOMBRE = "JUAN CARLOS GARCIA QUISPE"
DNI = "45678912"
EMISOR = "RENIEC ROOT CA"

# ==========================================
# CARGAR FIRMANTE
# ==========================================
def cargar_firmante():
    return signers.SimpleSigner.load(
        key_file=str(USER_KEY),
        cert_file=str(USER_CERT),
        key_passphrase=USER_PASSWORD
    )

# ==========================================
# CONFIGURAR METADATOS
# ==========================================
def crear_metadata():
    return PdfSignatureMetadata(
        field_name="FirmaDigital",
        reason="Soy el autor del documento",
        location="Lima, Peru",
        name=NOMBRE,
        certify=False
    )

# ==========================================
# APARIENCIA VISIBLE (GENERACIÓN DINÁMICA CHATA)
# ==========================================
def crear_stamp():
    ancho_canvas, alto_canvas = 260, 60
    fondo_canvas = Image.new("RGBA", (ancho_canvas, alto_canvas), (255, 255, 255, 0))
    draw = ImageDraw.Draw(fondo_canvas)
    
    # Recuadro rojo oficial
    rojo_oficial = (204, 0, 0, 255) 
    draw.rectangle([2, 2, 92, 57], outline=rojo_oficial, width=2)
    
    # Escudo peruano
    if ESCUDO_IMG.exists():
        escudo_orig = Image.open(ESCUDO_IMG).convert("RGBA")
        escudo_redim = escudo_orig.resize((35, 35), Image.Resampling.LANCZOS)
        fondo_canvas.paste(escudo_redim, (6, 12), escudo_redim)
    else:
        print(f"⚠️ Alerta: No se encontró tu archivo base en: {ESCUDO_IMG}")
        
    # Texto FIRMA DIGITAL dentro del recuadro
    try:
        font_firma = ImageFont.truetype("arialbd.ttf", 8)
    except IOError:
        font_firma = ImageFont.load_default()
        
    draw.text((46, 18), "FIRMA", fill=(0, 0, 0), font=font_firma)
    draw.text((46, 30), "DIGITAL", fill=(0, 0, 0), font=font_firma)
    
    IMAGE_DIR.mkdir(parents=True, exist_ok=True)
    fondo_canvas.save(FONDO_CONSTRUIDO_IMG, "PNG")

    texto = (
        "Firmado digitalmente por:\n"
        f"{NOMBRE}\n"
        f"DNI {DNI} - {EMISOR}\n"
        "Motivo: Soy el autor del documento\n"
        "Fecha: %(ts)s"
    )

    return TextStampStyle(
        stamp_text=texto,
        background=PdfImage(str(FONDO_CONSTRUIDO_IMG)),
        border_width=0, 
        inner_content_layout=SimpleBoxLayoutRule(
            x_align=AxisAlignment.ALIGN_MIN, 
            y_align=AxisAlignment.ALIGN_MID, 
            margins=Margins(left=100, right=5, top=2, bottom=2)
        )
    )

# ==========================================
# EJECUTAR PROCESO DE FIRMA
# ==========================================
def firmar_pdf():
    signer = cargar_firmante()
    metadata = crear_metadata()
    stamp_style = crear_stamp()
    
    with open(INPUT_PDF, "rb") as infile:
        writer = IncrementalPdfFileWriter(infile)
        
        # =================================================================
        # 🎯 CONTROL DE UBICACIÓN (MODIFICA ESTOS DOS VALORES)
        # =================================================================
        # Una página A4 mide 595 de ancho (X) por 842 de alto (Y).
        # (0,0) es la esquina inferior izquierda del documento.
        
        X_INICIO = 300   # Distancia desde el borde izquierdo del PDF
        Y_INICIO = 320   # Distancia desde el borde inferior del PDF
        
        # Dimensiones fijas de la firma para mantener la proporción exacta
        ANCHO_FIRMA = 260
        ALTO_FIRMA = 60
        
        # Calcula automáticamente las coordenadas finales eliminando deformaciones
        box_coords = (X_INICIO, Y_INICIO, X_INICIO + ANCHO_FIRMA, Y_INICIO + ALTO_FIRMA) 
        # =================================================================
        
        fields.append_signature_field(
            writer,
            SigFieldSpec(
                sig_field_name="FirmaDigital",
                on_page=0,
                box=box_coords
            )
        )
        
        pdf_signer = PdfSigner(
            signature_meta=metadata,
            signer=signer,
            stamp_style=stamp_style
        )
        
        with open(SIGNED_PDF, "wb") as outfile:
            pdf_signer.sign_pdf(
                writer,
                output=outfile
            )
            
    print("\nPDF firmado correctamente")
    print(f"Ruta: {SIGNED_PDF}")

if __name__ == "__main__":
    firmar_pdf()