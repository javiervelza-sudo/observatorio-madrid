from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from modulos.estilo import estilizar_plotly


def mostrar_infraestructura(df_colegios: pd.DataFrame, df_equip: pd.DataFrame) -> None:
    st.title("Colegios y Equipamiento")

    tab_col, tab_eq = st.tabs(
        [f"Colegios ({len(df_colegios)})", f"Equipamiento ({len(df_equip)})"]
    )

    with tab_col:
        if df_colegios.empty:
            st.warning("No hay datos de COLEGIOS en `1. Datos/`.")
        else:
            c1, c2 = st.columns(2)
            tipos = sorted(df_colegios["Tipo_Limpio"].unique())
            tipo_sel = c1.multiselect("Tipo de institución", tipos, key="col_tipo")
            buscar_c = c2.text_input("Buscar colegio u oferta", key="col_buscar").strip().casefold()

            f_col = df_colegios.copy()
            if tipo_sel:
                f_col = f_col[f_col["Tipo_Limpio"].isin(tipo_sel)]
            if buscar_c:
                f_col = f_col[
                    f_col["Nombre"].str.casefold().str.contains(buscar_c, na=False)
                    | f_col.get("Oferta", pd.Series("", index=f_col.index))
                    .str.casefold()
                    .str.contains(buscar_c, na=False)
                ]

            k1, k2, k3 = st.columns(3)
            k1.metric("Total colegios", len(f_col))
            k2.metric("Públicos", int((f_col["Tipo_Limpio"] == "PUBLICA").sum()))
            k3.metric("Privados", int((f_col["Tipo_Limpio"] == "PRIVADA").sum()))

            g1, g2 = st.columns(2)
            with g1:
                conteo_tipo = f_col["Tipo_Limpio"].value_counts().reset_index()
                conteo_tipo.columns = ["Tipo", "Cantidad"]
                if not conteo_tipo.empty:
                    fig = px.pie(
                        conteo_tipo,
                        names="Tipo",
                        values="Cantidad",
                        hole=0.5,
                        title="Colegios por tipo",
                        color="Tipo",
                        color_discrete_map={"PUBLICA": "#38BDF8", "PRIVADA": "#A78BFA"},
                    )
                    estilizar_plotly(fig, altura=330)
                    st.plotly_chart(fig, use_container_width=True)

            with g2:
                if "Oferta" in f_col.columns:
                    conteo_of = (
                        f_col["Oferta"].replace("", "Sin especificar").value_counts().head(8).reset_index()
                    )
                    conteo_of.columns = ["Oferta", "Cantidad"]
                    if not conteo_of.empty:
                        fig2 = px.bar(
                            conteo_of.sort_values("Cantidad"),
                            x="Cantidad",
                            y="Oferta",
                            orientation="h",
                            text="Cantidad",
                            title="Principales ofertas educativas",
                            color_discrete_sequence=["#38BDF8"],
                        )
                        fig2.update_traces(textposition="outside", cliponaxis=False)
                        estilizar_plotly(fig2, altura=330)
                        st.plotly_chart(fig2, use_container_width=True)

            cols = [
                c
                for c in ["ID", "Nombre", "Tipo_Limpio", "Oferta", "Número de estudiantes", "Coordenadas", "Fecha"]
                if c in f_col.columns
            ]
            tabla_c = f_col[cols].rename(columns={"Tipo_Limpio": "Tipo"})
            st.dataframe(tabla_c, use_container_width=True, hide_index=True)
            st.download_button(
                "Descargar colegios (CSV)",
                tabla_c.to_csv(index=False).encode("utf-8-sig"),
                file_name="colegios_madrid.csv",
                mime="text/csv",
            )

    with tab_eq:
        if df_equip.empty:
            st.warning("No hay datos de EQUIPAMIENTO en `1. Datos/`.")
        else:
            e1, e2, e3 = st.columns(3)
            tipos_e = sorted(df_equip["Tipo_Limpio"].unique())
            tipo_e_sel = e1.multiselect("Tipo de equipamiento", tipos_e, key="eq_tipo")
            estados_e = sorted(df_equip["Estado_Limpio"].unique())
            est_e_sel = e2.multiselect("Estado", estados_e, key="eq_estado")
            buscar_e = e3.text_input("Buscar por nombre", key="eq_buscar").strip().casefold()

            f_eq = df_equip.copy()
            if tipo_e_sel:
                f_eq = f_eq[f_eq["Tipo_Limpio"].isin(tipo_e_sel)]
            if est_e_sel:
                f_eq = f_eq[f_eq["Estado_Limpio"].isin(est_e_sel)]
            if buscar_e:
                f_eq = f_eq[f_eq["Nombre"].str.casefold().str.contains(buscar_e, na=False)]

            k1, k2, k3 = st.columns(3)
            k1.metric("Total equipamientos", len(f_eq))
            k2.metric("Georreferenciados", int(f_eq["lat"].notna().sum()))
            k3.metric(
                "Con estado reportado",
                int((f_eq["Estado_Limpio"] != "Sin especificar").sum()),
            )

            g1, g2 = st.columns(2)
            with g1:
                top_t = (
                    f_eq[f_eq["Tipo_Limpio"] != "Sin especificar"]["Tipo_Limpio"]
                    .value_counts()
                    .head(10)
                    .reset_index()
                )
                top_t.columns = ["Tipo", "Cantidad"]
                if not top_t.empty:
                    fig_t = px.bar(
                        top_t.sort_values("Cantidad"),
                        x="Cantidad",
                        y="Tipo",
                        orientation="h",
                        text="Cantidad",
                        title="Equipamiento por tipo",
                        color_discrete_sequence=["#8CC63F"],
                    )
                    fig_t.update_traces(textposition="outside", cliponaxis=False)
                    estilizar_plotly(fig_t, altura=340)
                    st.plotly_chart(fig_t, use_container_width=True)

            with g2:
                top_est = f_eq["Estado_Limpio"].value_counts().head(10).reset_index()
                top_est.columns = ["Estado", "Cantidad"]
                if not top_est.empty:
                    fig_e = px.bar(
                        top_est.sort_values("Cantidad"),
                        x="Cantidad",
                        y="Estado",
                        orientation="h",
                        text="Cantidad",
                        title="Distribución por estado",
                        color_discrete_sequence=["#2DD4BF"],
                    )
                    fig_e.update_traces(textposition="outside", cliponaxis=False)
                    estilizar_plotly(fig_e, altura=340)
                    st.plotly_chart(fig_e, use_container_width=True)

            cols_e = [
                c
                for c in ["ID", "Nombre", "Tipo_Limpio", "Estado_Limpio", "Coordenadas", "Fecha"]
                if c in f_eq.columns
            ]
            tabla_e = f_eq[cols_e].rename(
                columns={"Tipo_Limpio": "Tipo", "Estado_Limpio": "Estado"}
            )
            st.dataframe(tabla_e, use_container_width=True, hide_index=True)
            st.download_button(
                "Descargar equipamiento (CSV)",
                tabla_e.to_csv(index=False).encode("utf-8-sig"),
                file_name="equipamiento_madrid.csv",
                mime="text/csv",
            )
