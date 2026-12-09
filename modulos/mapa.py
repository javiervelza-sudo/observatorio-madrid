from __future__ import annotations

import base64
from html import escape
from pathlib import Path

import folium
import pandas as pd
import streamlit as st
from streamlit_folium import st_folium

COLOR_MATERIAL = {
    "Asfalto": "#E53935",
    "Concreto": "#FB8C00",
    "Afirmado": "#8D6E63",
    "Sin especificar": "#757575",
}


def _img_tag(ruta_str: str) -> str:
    if not ruta_str:
        return ""
    ruta = Path(ruta_str)
    if not ruta.is_file():
        return ""
    try:
        datos = base64.b64encode(ruta.read_bytes()).decode("ascii")
        ext = ruta.suffix.lower().lstrip(".") or "jpeg"
        if ext == "jpg":
            ext = "jpeg"
        return (
            f'<div style="margin-top:6px;">'
            f'<img src="data:image/{ext};base64,{datos}" '
            f'style="width:200px;border-radius:6px;border:1px solid #ddd;"/>'
            f"</div>"
        )
    except OSError:
        return ""


def mostrar_mapa(
    df_huecos: pd.DataFrame,
    df_colegios: pd.DataFrame,
    df_equip: pd.DataFrame,
) -> None:
    st.title("Mapa Territorial de Madrid")
    st.caption(
        "Visualización georreferenciada de Huecos, Colegios y Equipamiento en Madrid, Cundinamarca."
    )

    c1, c2, c3, c4 = st.columns(4)
    ver_huecos = c1.checkbox("Mostrar Huecos", value=True)
    ver_colegios = c2.checkbox("Mostrar Colegios", value=True)
    ver_equip = c3.checkbox("Mostrar Equipamiento", value=True)
    mapa_base = c4.selectbox(
        "Mapa base",
        [
            "Google Calles",
            "Google Híbrido (Satélite)",
            "Esri Calles",
            "Esri Satélite",
            "OpenStreetMap",
        ],
        label_visibility="collapsed",
    )

    with st.expander("Filtros del mapa", expanded=False):
        f1, f2, f3 = st.columns(3)
        barrios_disp = sorted(df_huecos["Barrio"].unique()) if not df_huecos.empty else []
        barrios_sel = f1.multiselect("Barrio (Huecos)", barrios_disp)

        mat_disp = sorted(df_huecos["Material_Limpio"].unique()) if not df_huecos.empty else []
        mat_sel = f2.multiselect("Material (Huecos)", mat_disp)

        tipo_col_disp = sorted(df_colegios["Tipo_Limpio"].unique()) if not df_colegios.empty else []
        tipo_col_sel = f3.multiselect("Tipo de colegio", tipo_col_disp)

    h_geo = df_huecos.dropna(subset=["lat", "lon"]).copy() if not df_huecos.empty else pd.DataFrame()
    if not h_geo.empty:
        if barrios_sel:
            h_geo = h_geo[h_geo["Barrio"].isin(barrios_sel)]
        if mat_sel:
            h_geo = h_geo[h_geo["Material_Limpio"].isin(mat_sel)]

    c_geo = (
        df_colegios.dropna(subset=["lat", "lon"]).copy()
        if not df_colegios.empty
        else pd.DataFrame()
    )
    if not c_geo.empty and tipo_col_sel:
        c_geo = c_geo[c_geo["Tipo_Limpio"].isin(tipo_col_sel)]

    e_geo = (
        df_equip.dropna(subset=["lat", "lon"]).copy()
        if not df_equip.empty
        else pd.DataFrame()
    )

    k1, k2, k3 = st.columns(3)
    k1.metric("Huecos en mapa", len(h_geo) if ver_huecos else 0)
    k2.metric("Colegios en mapa", len(c_geo) if ver_colegios else 0)
    k3.metric("Equipamientos en mapa", len(e_geo) if ver_equip else 0)

    # Centro del mapa
    lats, lons = [], []
    if ver_huecos and not h_geo.empty:
        lats.extend(h_geo["lat"].tolist())
        lons.extend(h_geo["lon"].tolist())
    if ver_colegios and not c_geo.empty:
        lats.extend(c_geo["lat"].tolist())
        lons.extend(c_geo["lon"].tolist())
    if ver_equip and not e_geo.empty:
        lats.extend(e_geo["lat"].tolist())
        lons.extend(e_geo["lon"].tolist())

    centro = [sum(lats) / len(lats), sum(lons) / len(lons)] if lats else [4.733, -74.265]

    m = folium.Map(location=centro, zoom_start=14, tiles=None)
    if mapa_base == "Google Calles":
        folium.TileLayer(
            tiles="https://mt1.google.com/vt/lyrs=m&x={x}&y={y}&z={z}",
            attr="Google Maps",
            name="Google Calles",
        ).add_to(m)
    elif mapa_base == "Google Híbrido (Satélite)":
        folium.TileLayer(
            tiles="https://mt1.google.com/vt/lyrs=y&x={x}&y={y}&z={z}",
            attr="Google Satellite Hybrid",
            name="Google Híbrido",
        ).add_to(m)
    elif mapa_base == "Esri Calles":
        folium.TileLayer(
            tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}",
            attr="Esri World Street Map",
            name="Esri Calles",
        ).add_to(m)
    elif mapa_base == "Esri Satélite":
        folium.TileLayer(
            tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
            attr="Esri World Imagery",
            name="Esri Satélite",
        ).add_to(m)
    else:
        folium.TileLayer("OpenStreetMap", name="OpenStreetMap").add_to(m)

    if ver_huecos and not h_geo.empty:
        fg_h = folium.FeatureGroup(name="Huecos")
        for _, row in h_geo.iterrows():
            mat = row.get("Material_Limpio", "Sin especificar")
            color = COLOR_MATERIAL.get(mat, "#E53935")
            html = (
                f"<div style='font-family:sans-serif;font-size:12px;min-width:190px;'>"
                f"<b>Hueco ID {escape(str(row.get('ID', '')))}</b><br/>"
                f"<b>Barrio:</b> {escape(str(row.get('Barrio', '')))}<br/>"
                f"<b>Material:</b> {escape(str(mat))}<br/>"
                f"<b>Tamaño:</b> {escape(str(row.get('Tamaño (b x L x h)', '') or 'N/D'))}<br/>"
                f"<b>Dirección:</b> {escape(str(row.get('Dirección', '') or 'N/D'))}<br/>"
                f"<b>Fecha:</b> {escape(str(row.get('Fecha', '') or 'N/D'))}<br/>"
                f"<b>Obs.:</b> {escape(str(row.get('Observaciones', '') or 'N/D'))}"
                f"{_img_tag(str(row.get('Foto_Local', '')))}"
                f"</div>"
            )
            folium.CircleMarker(
                location=[row["lat"], row["lon"]],
                radius=6,
                color=color,
                fill=True,
                fill_color=color,
                fill_opacity=0.85,
                popup=folium.Popup(html, max_width=250),
                tooltip=f"Hueco {row.get('ID', '')} - {row.get('Barrio', '')}",
            ).add_to(fg_h)
        fg_h.add_to(m)

    if ver_colegios and not c_geo.empty:
        fg_c = folium.FeatureGroup(name="Colegios")
        for _, row in c_geo.iterrows():
            tipo = row.get("Tipo_Limpio", "Sin especificar")
            color = "#1E88E5" if tipo == "PUBLICA" else "#5E35B1"
            html = (
                f"<div style='font-family:sans-serif;font-size:12px;min-width:200px;'>"
                f"<b>{escape(str(row.get('Nombre', '')))}</b><br/>"
                f"<b>Tipo:</b> {escape(str(tipo))}<br/>"
                f"<b>Oferta:</b> {escape(str(row.get('Oferta', '') or 'N/D'))}<br/>"
                f"<b>Estudiantes:</b> {escape(str(row.get('Número de estudiantes', '') or '0'))}"
                f"</div>"
            )
            folium.CircleMarker(
                location=[row["lat"], row["lon"]],
                radius=7,
                color=color,
                fill=True,
                fill_color=color,
                fill_opacity=0.9,
                popup=folium.Popup(html, max_width=260),
                tooltip=f"Colegio: {row.get('Nombre', '')}",
            ).add_to(fg_c)
        fg_c.add_to(m)

    if ver_equip and not e_geo.empty:
        fg_e = folium.FeatureGroup(name="Equipamiento")
        for _, row in e_geo.iterrows():
            html = (
                f"<div style='font-family:sans-serif;font-size:12px;min-width:200px;'>"
                f"<b>{escape(str(row.get('Nombre', '')))}</b><br/>"
                f"<b>Tipo:</b> {escape(str(row.get('Tipo_Limpio', '')))}<br/>"
                f"<b>Estado:</b> {escape(str(row.get('Estado_Limpio', '')))}<br/>"
                f"<b>Fecha:</b> {escape(str(row.get('Fecha', '') or 'N/D'))}"
                f"</div>"
            )
            folium.CircleMarker(
                location=[row["lat"], row["lon"]],
                radius=7,
                color="#2E7D32",
                fill=True,
                fill_color="#43A047",
                fill_opacity=0.9,
                popup=folium.Popup(html, max_width=260),
                tooltip=f"Equipamiento: {row.get('Nombre', '')}",
            ).add_to(fg_e)
        fg_e.add_to(m)

    folium.LayerControl(collapsed=False).add_to(m)

    st_folium(
        m,
        use_container_width=True,
        height=580,
        returned_objects=[],
        key=f"mapa_territorial_{mapa_base}",
    )

    st.markdown(
        "**Convenciones:** "
        "🔴 Hueco Asfalto · 🟠 Hueco Concreto · 🟤 Hueco Afirmado · ⚪ Hueco Sin material · "
        "🔵 Colegio Público · 🟣 Colegio Privado · 🟢 Equipamiento"
    )
