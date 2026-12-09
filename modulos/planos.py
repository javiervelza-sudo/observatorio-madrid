from __future__ import annotations

import json
from pathlib import Path

import folium
import streamlit as st
import streamlit.components.v1 as components
from streamlit_folium import st_folium

FORMATOS_PLANOS = {".pdf", ".png", ".jpg", ".jpeg", ".html", ".htm", ".geojson", ".json", ".dxf", ".svg"}


def mostrar_planos(carpeta_planos: Path) -> None:
    st.title("Planos y mapas generados (Colab)")
    carpeta_planos.mkdir(parents=True, exist_ok=True)

    archivos = sorted(
        (
            a
            for a in carpeta_planos.rglob("*")
            if a.is_file() and a.suffix.lower() in FORMATOS_PLANOS
        ),
        key=lambda a: a.relative_to(carpeta_planos).as_posix().casefold(),
    )

    if not archivos:
        st.info(
            "Aún no hay planos en `2. Planos_Colab/`. "
            "Sube tus planos generados en Colab (PDF, PNG, JPG, HTML, GeoJSON o DXF) "
            "desde la sección **Cargar información** o cópialos directamente a esa carpeta en Google Drive."
        )
        return

    filtro = st.text_input("Buscar plano por nombre").strip().casefold()
    opciones = [
        a for a in archivos if filtro in a.relative_to(carpeta_planos).as_posix().casefold()
    ]
    if not opciones:
        st.info("No se encontraron planos con ese filtro.")
        return

    plano = st.selectbox(
        "Selecciona un plano",
        opciones,
        format_func=lambda r: r.relative_to(carpeta_planos).as_posix(),
    )

    contenido = plano.read_bytes()
    st.download_button("Descargar plano", contenido, file_name=plano.name)

    ext = plano.suffix.lower()
    if ext in {".png", ".jpg", ".jpeg"}:
        st.image(str(plano), caption=plano.name, use_container_width=True)
    elif ext == ".pdf":
        try:
            import fitz  # pymupdf

            doc = fitz.open(stream=contenido, filetype="pdf")
            total_pags = len(doc)
            pag_num = 1
            if total_pags > 1:
                pag_num = st.slider("Página", 1, total_pags, 1)
            pagina = doc[pag_num - 1]
            pix = pagina.get_pixmap(dpi=150)
            st.image(pix.tobytes("png"), caption=f"{plano.name} (Página {pag_num}/{total_pags})", use_container_width=True)
            doc.close()
        except Exception as exc:
            st.warning(f"No se pudo renderizar la vista previa del PDF ({exc}). Puedes descargarlo arriba.")
    elif ext in {".html", ".htm"}:
        html_str = contenido.decode("utf-8", errors="replace")
        components.html(html_str, height=620, scrolling=True)
    elif ext in {".geojson", ".json"}:
        try:
            gj = json.loads(contenido.decode("utf-8"))
            m = folium.Map(
                location=[4.733, -74.265],
                zoom_start=14,
                tiles="https://mt1.google.com/vt/lyrs=m&x={x}&y={y}&z={z}",
                attr="Google Maps",
            )
            folium.GeoJson(gj, name=plano.stem).add_to(m)
            folium.LayerControl().add_to(m)
            st_folium(m, use_container_width=True, height=560, returned_objects=[])
        except Exception as exc:
            st.warning(f"No se pudo visualizar como GeoJSON ({exc}).")
    elif ext == ".dxf":
        try:
            import ezdxf

            doc_dxf = ezdxf.readfile(str(plano))
            capas = [layer.dxf.name for layer in doc_dxf.layers]
            entidades = len(list(doc_dxf.modelspace()))
            st.success(f"Archivo CAD DXF válido · **{entidades}** entidades · **{len(capas)}** capas.")
            st.write("**Capas detectadas:**", ", ".join(capas[:30]))
        except Exception as exc:
            st.info(f"Archivo DXF listo para descargar ({exc}).")
    elif ext == ".svg":
        st.image(str(plano), caption=plano.name)
