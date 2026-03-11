def build_doc(tipo: str, titulo: str, cliente: str, datos: dict):
    return {
        "tipo": tipo,
        "titulo": titulo,
        "cliente": cliente,
        "cabecera": datos.get("cabecera"),
        "pie": datos.get("pie"),
        "secciones": datos.get("secciones")
    }