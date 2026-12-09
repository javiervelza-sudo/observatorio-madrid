from pathlib import Path

import streamlit as st

FORMATOS = {".txt", ".md", ".srt", ".vtt", ".docx", ".pdf"}


def mostrar_actas(carpeta: Path) -> None:
    st.title("Actas y transcripciones")
    carpeta.mkdir(parents=True, exist_ok=True)

    archivos = sorted(
        (
            archivo
            for archivo in carpeta.rglob("*")
            if archivo.is_file() and archivo.suffix.lower() in FORMATOS
        ),
        key=lambda archivo: archivo.relative_to(carpeta).as_posix().casefold(),
    )
    if not archivos:
        st.info(
            "Aún no hay actas cargadas. Puedes subir archivos desde **Cargar información** "
            "o copiarlos en `3. Documentos/reuniones`."
        )
        return

    filtro = st.text_input("Buscar por reunión o nombre de archivo").strip().casefold()
    opciones = [
        archivo
        for archivo in archivos
        if filtro in archivo.relative_to(carpeta).as_posix().casefold()
    ]
    if not opciones:
        st.info("No hay archivos que coincidan con la búsqueda.")
        return

    archivo = st.selectbox(
        "Documento",
        opciones,
        format_func=lambda ruta: ruta.relative_to(carpeta).as_posix(),
    )
    try:
        contenido = archivo.read_bytes()
    except OSError:
        st.error("No se pudo leer el archivo. Comprueba que esté disponible en Google Drive.")
        return

    st.download_button("Descargar documento", contenido, file_name=archivo.name)

    ext = archivo.suffix.lower()
    if ext in {".txt", ".md", ".srt", ".vtt"}:
        codificacion = (
            "utf-16" if contenido.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
        )
        try:
            transcripcion = contenido.decode(codificacion)
        except UnicodeDecodeError:
            transcripcion = contenido.decode("cp1252", errors="replace")
        st.text_area("Contenido", transcripcion, height=450)
    elif ext == ".docx":
        try:
            from io import BytesIO
            import docx

            doc = docx.Document(BytesIO(contenido))
            texto = "\n".join(p.text for p in doc.paragraphs if p.text.strip())
            st.text_area("Vista previa (.docx)", texto, height=450)
        except Exception:
            st.info("Usa el botón **Descargar documento** para abrir este archivo Word.")
    elif ext == ".pdf":
        st.info("Archivo PDF listo para descargar con el botón superior.")
