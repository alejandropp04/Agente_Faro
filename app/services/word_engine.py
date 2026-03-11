from docx import Document
from docx.shared import Cm
from pathlib import Path
from datetime import date
import io

class WordBuilderAuren:
    def __init__(self, logo_path=None):
        self.logo_path = logo_path

    def _clean_text(self, text: str) -> str:
        if not text:
            return ""

        replacements = {
            "–": "-",
            "—": "-",
            "•": "-",
            "·": "-",
            "→": "->",
            "“": "\"",
            "”": "\"",
            "‘": "'",
            "’": "'",
            "\u00A0": " ",   # NBSP
            "\u2028": " ",   # line sep
            "\u2029": " ",   # paragraph sep
            "\u200B": "",    # zero-width
            "\uFEFF": ""     # BOM
        }

        for k, v in replacements.items():
            text = text.replace(k, v)

        return text.encode("utf-8", "replace").decode("utf-8")

    def _add_header_logo(self, doc):
        if not self.logo_path or not Path(self.logo_path).exists():
            return

        header = doc.sections[0].header
        run = header.paragraphs[0].add_run()
        run.add_picture(self.logo_path, width=Cm(2.6))

    def generar_word(self, titulo, cliente, secciones):
        # LIMPIEZA DE TÍTULO Y CLIENTE
        titulo = self._clean_text(titulo)
        cliente = self._clean_text(cliente)

        doc = Document()

        # Header
        self._add_header_logo(doc)

        # PORTADA
        doc.add_heading(titulo, level=1)
        doc.add_paragraph(f"Cliente: {cliente}")
        doc.add_paragraph(f"Fecha: {date.today().strftime('%d/%m/%Y')}")
        doc.add_page_break()

        # ÍNDICE
        doc.add_heading("ÍNDICE", level=2)
        for name in secciones.keys():
            clean_name = self._clean_text(name)
            doc.add_paragraph(f"- {clean_name}")
        doc.add_page_break()

        # SECCIONES
        for section_title, section_text in secciones.items():
            clean_title = self._clean_text(section_title)
            clean_body = self._clean_text(section_text)

            doc.add_heading(clean_title, level=2)
            for paragraph in clean_body.split("\n"):
                doc.add_paragraph(paragraph)
            doc.add_page_break()

        buffer = io.BytesIO()
        doc.save(buffer)
        buffer.seek(0)
        return buffer