from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pathlib import Path

from .models import DocPayload
from .services.pdf_engine import PDFBuilderAuren
from .services.word_engine import WordBuilderAuren

LOGO = str(Path("app/static/img/logo_auren.png"))

app = FastAPI(title="Auren Document Generator")

@app.post("/pdf")
def generar_pdf(payload: DocPayload):
    try:
        builder = PDFBuilderAuren(logo_path=LOGO)
        pdf_bytes = builder.generar_pdf(
            titulo=payload.titulo,
            cliente=payload.cliente,
            secciones=payload.secciones
        )
        return StreamingResponse(pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename={payload.titulo}.pdf"}
        )

    except Exception as e:
        raise HTTPException(500, str(e))


@app.post("/word")
def generar_word(payload: DocPayload):
    try:
        builder = WordBuilderAuren(logo_path=LOGO)
        word_bytes = builder.generar_word(
            titulo=payload.titulo,
            cliente=payload.cliente,
            secciones=payload.secciones
)
        return StreamingResponse(
            word_bytes,
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            headers={"Content-Disposition": f"attachment; filename={payload.titulo}.docx"}
        )

    except Exception as e:
        raise HTTPException(500, str(e))