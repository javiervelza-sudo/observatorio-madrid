from __future__ import annotations

import hmac
from pathlib import Path

import pandas as pd
import streamlit as st

from modulos.datos import GOOGLE_SHEET_URL
from modulos.seguridad import obtener_secreto


def _verificar_pin() -> bool:
    pin_config = obtener_secreto("ADMIN_PIN", "OBSERVATORIO_ADMIN_PIN")

    if not pin_config:
        return True

    if st.session_state.get("admin_ok"):
        return True

    st.info("Sección protegida: ingresa el PIN de administrador para cargar o actualizar información.")
    with st.form("form_pin_admin"):
        pin_ingresado = st.text_input("PIN de administrador", type="password")
        if st.form_submit_button("Desbloquear carga"):
            if hmac.compare_digest(pin_ingresado.strip(), pin_config):
                st.session_state["admin_ok"] = True
                st.rerun()
            else:
                st.error("PIN incorrecto.")
    return False


def mostrar_carga(raiz: Path) -> None:
    st.title("Cargar información y compartir")
    st.caption(
        "Todo lo que subas aquí se guarda automáticamente en tu carpeta organizada de Google Drive."
    )

    if not _verificar_pin():
        return

    carpeta_datos = raiz / "1. Datos"
    carpeta_planos = raiz / "2. Planos_Colab"
    carpeta_actas = raiz / "3. Documentos" / "reuniones"
    carpeta_fotos = raiz / "4. Fotos" / "HUECOS_Images"

    for c in (carpeta_datos, carpeta_planos, carpeta_actas, carpeta_fotos):
        c.mkdir(parents=True, exist_ok=True)

    st.markdown(
        f"**Fuente Google Sheets (AppSheet):** [Abrir hoja COLEGIOS]({GOOGLE_SHEET_URL})"
    )

    if st.button("Recargar datos desde la carpeta `1. Datos`"):
        st.cache_data.clear()
        st.success("Caché actualizada. Los tableros ya muestran la versión más reciente.")
        st.rerun()

    st.divider()

    t1, t2, t3, t4 = st.tabs(
        ["1. Datos (Excel/CSV)", "2. Planos (Colab)", "3. Actas y documentos", "4. Fotos de campo"]
    )

    with t1:
        st.subheader("Actualizar bases de datos (Huecos, Colegios, Equipamiento)")
        st.write(
            "Puedes subir el archivo Excel completo (`base_datos_observatorio.xlsx`) descargado "
            "desde Google Sheets, o archivos CSV individuales (`HUECOS.csv`, `COLEGIOS.csv`, `EQUIPAMIENTO.csv`)."
        )
        archivo_excel = st.file_uploader(
            "Subir Excel maestro (.xlsx con hojas HUECOS, COLEGIOS, EQUIPAMIENTO)",
            type=["xlsx"],
            key="up_xlsx",
        )
        if archivo_excel is not None and st.button("Guardar Excel y actualizar tablas"):
            destino = carpeta_datos / "base_datos_observatorio.xlsx"
            destino.write_bytes(archivo_excel.getvalue())
            try:
                xl = pd.ExcelFile(destino)
                exportadas = []
                for hoja in ("HUECOS", "COLEGIOS", "EQUIPAMIENTO"):
                    if hoja in xl.sheet_names:
                        df_h = xl.parse(hoja, dtype=str)
                        df_h.to_csv(carpeta_datos / f"{hoja}.csv", index=False, encoding="utf-8-sig")
                        exportadas.append(hoja)
                st.cache_data.clear()
                st.success(f"Excel guardado y sincronizado ({', '.join(exportadas) or 'archivo base'}).")
            except Exception as exc:
                st.error(f"Se guardó el Excel, pero hubo un error leyendo sus hojas: {exc}")

        st.markdown("---")
        hoja_destino = st.selectbox(
            "O subir un CSV individual para reemplazar una tabla:",
            ["HUECOS", "COLEGIOS", "EQUIPAMIENTO"],
        )
        archivo_csv = st.file_uploader(
            f"Subir CSV para {hoja_destino}", type=["csv"], key="up_csv"
        )
        if archivo_csv is not None and st.button(f"Guardar {hoja_destino}.csv"):
            (carpeta_datos / f"{hoja_destino}.csv").write_bytes(archivo_csv.getvalue())
            st.cache_data.clear()
            st.success(f"Tabla {hoja_destino} actualizada correctamente.")

    with t2:
        st.subheader("Subir planos generados en Colab")
        archivos_planos = st.file_uploader(
            "Formatos soportados: PDF, PNG, JPG, HTML (Folium/Plotly), GeoJSON, DXF, SVG",
            type=["pdf", "png", "jpg", "jpeg", "html", "htm", "geojson", "json", "dxf", "svg"],
            accept_multiple_files=True,
            key="up_planos",
        )
        if archivos_planos and st.button("Guardar planos en `2. Planos_Colab`"):
            for f in archivos_planos:
                (carpeta_planos / f.name).write_bytes(f.getvalue())
            st.success(f"Se guardaron {len(archivos_planos)} plano(s) en `2. Planos_Colab/`.")

    with t3:
        st.subheader("Subir actas o transcripciones")
        archivos_actas = st.file_uploader(
            "Formatos soportados: PDF, DOCX, TXT, MD, SRT, VTT",
            type=["pdf", "docx", "txt", "md", "srt", "vtt"],
            accept_multiple_files=True,
            key="up_actas",
        )
        if archivos_actas and st.button("Guardar actas en `3. Documentos/reuniones`"):
            for f in archivos_actas:
                (carpeta_actas / f.name).write_bytes(f.getvalue())
            st.success(f"Se guardaron {len(archivos_actas)} documento(s) en `3. Documentos/reuniones/`.")

    with t4:
        st.subheader("Subir fotos de campo")
        archivos_fotos = st.file_uploader(
            "Sube fotos JPG o PNG (se guardarán en `4. Fotos/HUECOS_Images`)",
            type=["jpg", "jpeg", "png"],
            accept_multiple_files=True,
            key="up_fotos",
        )
        if archivos_fotos and st.button("Guardar fotos"):
            for f in archivos_fotos:
                (carpeta_fotos / f.name).write_bytes(f.getvalue())
            st.cache_data.clear()
            st.success(f"Se guardaron {len(archivos_fotos)} foto(s).")

    st.divider()
    with st.expander("¿Cómo compartir con Hugo para que lo vea desde su equipo?"):
        st.markdown(
            """
            1. **Compartir la carpeta de Google Drive:** En tu Google Drive, haz clic derecho en la carpeta **`OBSERVATORIO_MADRID`** → **Compartir** → agrega el correo de Hugo (como *Lector* si solo consulta, o *Editor* si también carga archivos).
            2. **Para que Hugo lo vea en la web (sin instalar nada):** Publica esta carpeta en un repositorio privado de GitHub y conéctalo a **Streamlit Community Cloud** (gratis). Puedes definir `ADMIN_PIN` en *Secrets* para que Hugo vea todos los tableros y mapas, pero solo tú puedas cargar información.
            """
        )
