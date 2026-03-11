from pydantic import BaseModel
from typing import Dict

class DocPayload(BaseModel):
    titulo: str
    cliente: str
    secciones: Dict[str, str]