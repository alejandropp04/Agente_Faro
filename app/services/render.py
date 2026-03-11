from weasyprint import HTML, CSS
import io

def html_to_pdf(html: str, css_path: str):
    buf = io.BytesIO()
    HTML(string=html).write_pdf(buf, stylesheets=[CSS(css_path)])
    buf.seek(0)
    return buf
