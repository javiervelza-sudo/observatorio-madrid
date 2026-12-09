from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from modulos.estilo import estilizar_plotly


def mostrar_huecos(df: pd.DataFrame) -> None:
    st.title("Diagnóstico de Huecos")
    if df.empty:
        st.warning("No hay datos de HUECOS cargados en `1. Datos/`.")
        return

    with st.expander("Filtros", expanded=True):
        c1, c2, c3 = st.columns(3)
        barrios = sorted(df["Barrio"].unique())
        barrios_sel = c1.multiselect("Barrio", barrios)

        materiales = sorted(df["Material_Limpio"].unique())
        mat_sel = c2.multiselect("Material", materiales)

        busqueda = c3.text_input("Buscar (ID, dirección u observación)").strip().casefold()

    filtrado = df.copy()
    if barrios_sel:
        filtrado = filtrado[filtrado["Barrio"].isin(barrios_sel)]
    if mat_sel:
        filtrado = filtrado[filtrado["Material_Limpio"].isin(mat_sel)]
    if busqueda:
        mask = (
            filtrado["ID"].str.casefold().str.contains(busqueda, na=False)
            | filtrado["Barrio"].str.casefold().str.contains(busqueda, na=False)
            | filtrado.get("Dirección", pd.Series("", index=filtrado.index))
            .str.casefold()
            .str.contains(busqueda, na=False)
            | filtrado.get("Observaciones", pd.Series("", index=filtrado.index))
            .str.casefold()
            .str.contains(busqueda, na=False)
        )
        filtrado = filtrado[mask]

    con_geo = int(filtrado["lat"].notna().sum())
    con_foto = int((filtrado["Foto_Local"] != "").sum())
    barrios_unicos = int(
        filtrado.loc[filtrado["Barrio"] != "Sin especificar", "Barrio"].nunique()
    )

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total huecos", len(filtrado))
    k2.metric("Georreferenciados", con_geo)
    k3.metric("Barrios registrados", barrios_unicos)
    k4.metric("Con foto disponible", con_foto)

    g1, g2 = st.columns([3, 2])
    with g1:
        top_barrios = (
            filtrado[filtrado["Barrio"] != "Sin especificar"]["Barrio"]
            .value_counts()
            .head(12)
            .reset_index()
        )
        top_barrios.columns = ["Barrio", "Cantidad"]
        if not top_barrios.empty:
            fig_b = px.bar(
                top_barrios.sort_values("Cantidad"),
                x="Cantidad",
                y="Barrio",
                orientation="h",
                text="Cantidad",
                title="Top barrios con mayor número de huecos",
                color_discrete_sequence=["#F97316"],
            )
            fig_b.update_traces(textposition="outside", cliponaxis=False)
            estilizar_plotly(fig_b, altura=360)
            st.plotly_chart(fig_b, use_container_width=True)

    with g2:
        mat_counts = filtrado["Material_Limpio"].value_counts().reset_index()
        mat_counts.columns = ["Material", "Cantidad"]
        if not mat_counts.empty:
            fig_m = px.pie(
                mat_counts,
                names="Material",
                values="Cantidad",
                hole=0.5,
                title="Distribución por material",
                color="Material",
                color_discrete_map={
                    "Asfalto": "#EF4444",
                    "Concreto": "#F97316",
                    "Afirmado": "#A16207",
                    "Sin especificar": "#64748B",
                },
            )
            estilizar_plotly(fig_m, altura=360)
            st.plotly_chart(fig_m, use_container_width=True)

    tab_tabla, tab_fotos = st.tabs(["Tabla de registros", f"Galería de fotos ({con_foto})"])

    with tab_tabla:
        cols_mostrar = [
            c
            for c in [
                "ID",
                "Fecha",
                "Barrio",
                "Material_Limpio",
                "Tamaño (b x L x h)",
                "Dirección",
                "Observaciones",
                "Coordenadas",
            ]
            if c in filtrado.columns
        ]
        tabla = filtrado[cols_mostrar].rename(columns={"Material_Limpio": "Material"})
        st.dataframe(tabla, use_container_width=True, hide_index=True)
        st.download_button(
            "Descargar tabla filtrada (CSV)",
            tabla.to_csv(index=False).encode("utf-8-sig"),
            file_name="huecos_madrid_filtrado.csv",
            mime="text/csv",
        )

    with tab_fotos:
        df_fotos = filtrado[filtrado["Foto_Local"] != ""]
        if df_fotos.empty:
            st.info(
                "No hay fotos locales asociadas a los filtros actuales. "
                "Puedes subir más fotos en **Cargar información** o copiarlas a `4. Fotos/HUECOS_Images`."
            )
        else:
            cols = st.columns(3)
            for idx, (_, row) in enumerate(df_fotos.iterrows()):
                ruta = Path(row["Foto_Local"])
                if not ruta.is_file():
                    continue
                with cols[idx % 3]:
                    st.image(str(ruta), use_container_width=True)
                    st.caption(
                        f"**ID {row.get('ID', '')}** · {row.get('Barrio', '')} · "
                        f"{row.get('Material_Limpio', '')} · "
                        f"{row.get('Tamaño (b x L x h)', '') or 'Sin medida'}"
                    )
