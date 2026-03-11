from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib.utils import ImageReader
from datetime import date
import io
import textwrap

class PDFBuilderAuren:
    """
    Motor de PDF Auren (sin marca de agua).
    - Logo anclado a esquina superior derecha en portada y resto de páginas.
    - Tamaño de logo proporcional, con márgenes corporativos.
    - Cabecera/pie homogéneos y paginación.
    """

    # ====== Parámetros corporativos (ajusta si lo necesitas) ======
    TOP_MARGIN = 2.0 * cm          # margen superior
    SIDE_MARGIN = 2.0 * cm         # margen izquierdo/derecho
    LOGO_WIDTH_CM = 3.0            # ancho del logo (cm). Mantiene proporción
    BODY_LINE_HEIGHT = 14          # interlineado del cuerpo
    TITLE_GAP = 1.2 * cm           # separación vertical tras el título
    HEADER_GAP = 0.9 * cm          # separación vertical tras cabecera en páginas interiores

    def __init__(self, logo_path, marca_agua_path=None):
        self.logo_path = logo_path
        self.page_width, self.page_height = A4

    # ---------- Utilidad: dibujar logo arriba-derecha ----------
    def _draw_logo_top_right(self, c, y_from_top_cm=1.0):
        """
        Dibuja el logo en la esquina superior derecha, respetando LOGO_WIDTH_CM.
        y_from_top_cm controla la distancia desde el borde superior.
        """
        if not self.logo_path or not Path(self.logo_path).exists():
            return
        img = ImageReader(self.logo_path)
        iw, ih = img.getSize()
        # Escalado proporcional al ancho deseado
        logo_w = self.LOGO_WIDTH_CM * cm
        scale = logo_w / float(iw)
        logo_h = ih * scale

        # Coordenadas: esquina superior derecha
        x = self.page_width - self.SIDE_MARGIN - logo_w
        y = self.page_height - (y_from_top_cm * cm) - logo_h
        c.drawImage(img, x, y, width=logo_w, height=logo_h, preserveAspectRatio=True, mask='auto')

        # Devuelve Y base del logo (parte inferior del logo) por si quieres alinear texto respecto al logo
        return y

    # ---------- PORTADA ----------
    def portada(self, c, titulo, cliente):
        # Logo arriba-derecha portada (un poco más separado del borde)
        logo_bottom_y = self._draw_logo_top_right(c, y_from_top_cm=1.2)

        # Título grande en la banda superior izquierda
        c.setFont("Helvetica-Bold", 28)
        c.drawString(self.SIDE_MARGIN, self.page_height - self.TOP_MARGIN - 1.2*cm, titulo)

        # Metadatos (cliente/fecha) bajo el título
        c.setFont("Helvetica", 16)
        c.drawString(self.SIDE_MARGIN, self.page_height - self.TOP_MARGIN - 1.2*cm - 1.6*cm, f"Cliente: {cliente}")

        c.setFont("Helvetica-Oblique", 12)
        c.drawString(self.SIDE_MARGIN, self.page_height - self.TOP_MARGIN - 1.2*cm - 1.6*cm - 1.0*cm,
                     f"Fecha: {date.today().strftime('%d/%m/%Y')}")

        c.showPage()

    # ---------- CABECERA / PIE PÁGINAS INTERIORES ----------
    def cabecera_pie(self, c, page_number):
        # Logo arriba-derecha
        self._draw_logo_top_right(c, y_from_top_cm=0.9)

        # “Auren Consultores” arriba-izquierda
        c.setFont("Helvetica", 10)
        c.drawString(self.SIDE_MARGIN, self.page_height - self.TOP_MARGIN, "Auren Consultores")

        # Pie con copyright y número de página
        c.setFont("Helvetica-Oblique", 9)
        c.drawString(self.SIDE_MARGIN, 1.5*cm, "© Auren – Documento Confidencial")
        c.drawRightString(self.page_width - self.SIDE_MARGIN, 1.5*cm, f"Página {page_number}")

        # Línea separadora (opcional)
        c.setLineWidth(0.4)
        c.setStrokeGray(0.8)
        y_line = self.page_height - self.TOP_MARGIN - self.HEADER_GAP
        c.line(self.SIDE_MARGIN, y_line, self.page_width - self.SIDE_MARGIN, y_line)

        # Devuelve la Y inicial para el contenido de la página
        return y_line - 0.6*cm

    # ---------- ESCRIBIR SECCIÓN ----------
    def escribir_seccion(self, c, page_number, titulo, texto):
        # Cabecera y posición inicial del contenido
        y = self.cabecera_pie(c, page_number)

        # Título de sección
        c.setFont("Helvetica-Bold", 14)
        c.drawString(self.SIDE_MARGIN, y, titulo)
        y -= self.TITLE_GAP

        # Cuerpo de sección
        c.setFont("Helvetica", 10)
        for line in texto.split("\n"):
            wrapped_lines = textwrap.wrap(line, width=100) if line else [""]
            for w in wrapped_lines:
                if y < 2.3*cm:  # salto de página
                    c.showPage()
                    page_number += 1
                    y = self.cabecera_pie(c, page_number)
                    c.setFont("Helvetica", 10)
                c.drawString(self.SIDE_MARGIN, y, w)
                y -= self.BODY_LINE_HEIGHT

        # Cierre de página de la sección
        c.showPage()
        page_number += 1
        return page_number

    # ---------- GENERAR PDF ----------
    def generar_pdf(self, titulo, cliente, secciones):
        buffer = io.BytesIO()
        c = canvas.Canvas(buffer, pagesize=A4)

        # 1) Portada
        self.portada(c, titulo, cliente)

        # 2) Índice
        page_number = 2  # la siguiente página tras portada es la 2
        indice_texto = "\n".join([f"- {s}" for s in secciones.keys()])
        page_number = self.escribir_seccion(c, page_number, "ÍNDICE", indice_texto)

        # 3) Secciones
        for titulo_seccion, texto in secciones.items():
            page_number = self.escribir_seccion(c, page_number, titulo_seccion, texto)

        c.save()
        buffer.seek(0)
        return buffer