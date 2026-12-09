from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from modulos.actas import mostrar_actas
from modulos.carga import mostrar_carga
from modulos.datos import cargar_colegios, cargar_equipamiento, cargar_huecos
from modulos.estilo import aplicar_estilos, estilizar_plotly, img_a_base64, tarjeta_kpi
from modulos.huecos import mostrar_huecos
from modulos.infraestructura import mostrar_infraestructura
from modulos.mapa import mostrar_mapa
from modulos.planos import mostrar_planos
from modulos.seguridad import boton_cerrar_sesion, requerir_acceso

RAIZ = Path(__file__).resolve().parent
RECURSOS = RAIZ / "recursos"
CARPETA_DATOS = RAIZ / "1. Datos"
CARPETA_PLANOS = RAIZ / "2. Planos_Colab"
CARPETA_ACTAS = RAIZ / "3. Documentos" / "reuniones"
CARPETA_FOTOS = RAIZ / "4. Fotos"

MODULOS = [
    "Inicio",
    "Mapa Territorial",
    "Huecos",
    "Colegios y Equipamiento",
    "Planos (Colab)",
    "Actas y transcripciones",
    "Cargar información",
]

ETIQUETAS_MENU = {
    "Inicio": "🏠  Inicio",
    "Mapa Territorial": "🗺️  Mapa Territorial",
    "Huecos": "🚧  Huecos",
    "Colegios y Equipamiento": "🏫  Colegios y Equipamiento",
    "Planos (Colab)": "📐  Planos (Colab)",
    "Actas y transcripciones": "📄  Actas y transcripciones",
    "Cargar información": "⬆️  Cargar información",
}

st.set_page_config(
    page_title="Observatorio Territorial de Madrid",
    page_icon="📍",
    layout="wide",
)

aplicar_estilos()

logo_path = RECURSOS / "mas_madrid.jpg"
if not requerir_acceso(logo_path):
    st.stop()

if "modulo_activo" not in st.session_state:
    st.session_state["modulo_activo"] = "Inicio"


def ir_a(modulo: str) -> None:
    st.session_state["modulo_activo"] = modulo


# --- Barra lateral ---
if logo_path.is_file():
    logo_b64 = img_a_base64(logo_path)
    st.sidebar.markdown(
        f"""
        <div style="text-align:center; padding: 0.4rem 0 0.6rem 0;">
            <img src="{logo_b64}" style="width:155px; border-radius:14px; border:2px solid #2A3550; box-shadow:0 6px 16px rgba(0,0,0,0.4);" />
        </div>
        """,
        unsafe_allow_html=True,
    )

st.sidebar.markdown(
    """
    <div style="text-align:center; margin-bottom:0.8rem;">
        <div style="font-size:1.1rem; font-weight:800; color:#F8FAFC;">Observatorio Territorial</div>
        <div style="font-size:0.8rem; color:#8CC63F; font-weight:600;">Madrid, Cundinamarca</div>
    </div>
    """,
    unsafe_allow_html=True,
)

pagina = st.sidebar.radio(
    "Navegación",
    MODULOS,
    format_func=lambda m: ETIQUETAS_MENU[m],
    key="modulo_activo",
    label_visibility="collapsed",
)

st.sidebar.divider()
st.sidebar.caption("Equipo Hugo Sierra · Datos conectados a `OBSERVATORIO_MADRID`")
boton_cerrar_sesion()

# --- Carga de datos ---
df_huecos = cargar_huecos(str(CARPETA_DATOS), str(CARPETA_FOTOS))
df_colegios = cargar_colegios(str(CARPETA_DATOS))
df_equip = cargar_equipamiento(str(CARPETA_DATOS))

planos_count = (
    sum(1 for a in CARPETA_PLANOS.rglob("*") if a.is_file())
    if CARPETA_PLANOS.exists()
    else 0
)
actas_count = (
    sum(1 for a in CARPETA_ACTAS.rglob("*") if a.is_file())
    if CARPETA_ACTAS.exists()
    else 0
)

# --- Páginas ---
if pagina == "Inicio":
    banner_path = RECURSOS / "sumar.jpg"
    hero_col1, hero_col2 = st.columns([3, 1.35], vertical_alignment="center")
    with hero_col1:
        st.markdown(
            """
            <div class="hero-card">
                <div class="hero-badge">Más Madrid · Movimiento Ciudadano</div>
                <div class="hero-title">Observatorio Territorial de Madrid</div>
                <p class="hero-sub">
                    Centro ejecutivo de diagnóstico vial, infraestructura educativa, equipamiento municipal,
                    planos técnicos y seguimiento de campo en Madrid, Cundinamarca.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with hero_col2:
        if banner_path.is_file():
            banner_b64 = img_a_base64(banner_path)
            st.markdown(
                f"""
                <div style="text-align:center; margin-bottom:1.3rem; border-radius:14px; overflow:hidden; border:1px solid #2A3550; box-shadow:0 10px 24px rgba(0,0,0,0.4);">
                    <img src="{banner_b64}" style="width:100%; display:block; margin-bottom:-6%;" />
                </div>
                """,
                unsafe_allow_html=True,
            )

    # KPIs ejecutivos
    barrios_unicos = (
        int(df_huecos.loc[df_huecos["Barrio"] != "Sin especificar", "Barrio"].nunique())
        if not df_huecos.empty
        else 0
    )
    fotos_huecos = int((df_huecos["Foto_Local"] != "").sum()) if not df_huecos.empty else 0
    col_pub = int((df_colegios["Tipo_Limpio"] == "PUBLICA").sum()) if not df_colegios.empty else 0
    col_priv = int((df_colegios["Tipo_Limpio"] == "PRIVADA").sum()) if not df_colegios.empty else 0
    total_geo = (
        (int(df_huecos["lat"].notna().sum()) if not df_huecos.empty else 0)
        + (int(df_colegios["lat"].notna().sum()) if not df_colegios.empty else 0)
        + (int(df_equip["lat"].notna().sum()) if not df_equip.empty else 0)
    )

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        tarjeta_kpi(
            "Huecos levantados",
            len(df_huecos),
            f"{barrios_unicos} barrios · {fotos_huecos} fotos",
            color="#F97316",
        )
    with k2:
        tarjeta_kpi(
            "Colegios registrados",
            len(df_colegios),
            f"{col_pub} públicos · {col_priv} privados",
            color="#38BDF8",
        )
    with k3:
        tarjeta_kpi(
            "Equipamientos",
            len(df_equip),
            f"{total_geo} puntos totales en mapa",
            color="#8CC63F",
        )
    with k4:
        tarjeta_kpi(
            "Planos y Actas",
            planos_count + actas_count,
            f"{planos_count} planos · {actas_count} actas",
            color="#A78BFA",
        )

    # Panel ejecutivo: Top barrios + resumen territorial
    st.markdown('<div class="section-heading">Panorama territorial</div>', unsafe_allow_html=True)
    g1, g2 = st.columns([3, 2])
    with g1:
        if not df_huecos.empty:
            top_b = (
                df_huecos[df_huecos["Barrio"] != "Sin especificar"]["Barrio"]
                .value_counts()
                .head(7)
                .reset_index()
            )
            top_b.columns = ["Barrio", "Huecos"]
            fig_top = px.bar(
                top_b.sort_values("Huecos"),
                x="Huecos",
                y="Barrio",
                orientation="h",
                text="Huecos",
                title="Top barrios con mayor registro de huecos",
                color="Huecos",
                color_continuous_scale=["#5FA82F", "#8CC63F", "#F97316"],
            )
            fig_top.update_traces(textposition="outside", cliponaxis=False)
            fig_top.update_coloraxes(showscale=False)
            estilizar_plotly(fig_top, altura=330)
            st.plotly_chart(fig_top, use_container_width=True)

    with g2:
        resumen_df = pd.DataFrame(
            {
                "Categoría": ["Huecos", "Colegios", "Equipamiento"],
                "Registros": [len(df_huecos), len(df_colegios), len(df_equip)],
            }
        )
        fig_res = px.pie(
            resumen_df,
            names="Categoría",
            values="Registros",
            hole=0.50,
            title="Inventario territorial",
            color="Categoría",
            color_discrete_map={
                "Huecos": "#F97316",
                "Colegios": "#38BDF8",
                "Equipamiento": "#8CC63F",
            },
        )
        fig_res.update_traces(textposition="inside", textinfo="percent")
        estilizar_plotly(fig_res, altura=330)
        st.plotly_chart(fig_res, use_container_width=True)

    # Accesos directos a módulos
    st.markdown('<div class="section-heading">Accesos directos</div>', unsafe_allow_html=True)
    accesos = [
        (
            "🗺️ Mapa Territorial",
            "Explora los 307 puntos georreferenciados sobre Google Maps o vista Satélite con fotos y filtros.",
            "Mapa Territorial",
            "Abrir Mapa",
        ),
        (
            "🚧 Diagnóstico de Huecos",
            "Analiza barrios críticos, tipo de material, tabla descargable y galería de fotos de campo.",
            "Huecos",
            "Ver Huecos",
        ),
        (
            "🏫 Colegios y Equipamiento",
            "Consulta el inventario de instituciones educativas y el estado del equipamiento municipal.",
            "Colegios y Equipamiento",
            "Ver Infraestructura",
        ),
        (
            "📐 Planos (Colab)",
            "Visualiza y descarga planos en PDF, imagen, HTML interactivo, GeoJSON o DXF.",
            "Planos (Colab)",
            "Abrir Planos",
        ),
        (
            "📄 Actas y transcripciones",
            "Busca, lee y descarga actas y soportes de las reuniones del equipo.",
            "Actas y transcripciones",
            "Abrir Actas",
        ),
        (
            "⬆️ Cargar información",
            "Actualiza Excel/CSV, sube nuevos planos de Colab, actas o fotos directo a tu Drive.",
            "Cargar información",
            "Ir a Carga",
        ),
    ]

    for fila_idx in range(0, len(accesos), 3):
        cols = st.columns(3)
        for col, (titulo, desc, destino, texto_btn) in zip(cols, accesos[fila_idx : fila_idx + 3]):
            with col:
                st.markdown(
                    f"""
                    <div class="shortcut-box">
                        <div class="shortcut-title">{titulo}</div>
                        <div class="shortcut-desc">{desc}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                st.button(
                    texto_btn,
                    key=f"btn_ir_{destino}",
                    on_click=ir_a,
                    args=(destino,),
                    use_container_width=True,
                )

elif pagina == "Mapa Territorial":
    mostrar_mapa(df_huecos, df_colegios, df_equip)
elif pagina == "Huecos":
    mostrar_huecos(df_huecos)
elif pagina == "Colegios y Equipamiento":
    mostrar_infraestructura(df_colegios, df_equip)
elif pagina == "Planos (Colab)":
    mostrar_planos(CARPETA_PLANOS)
elif pagina == "Actas y transcripciones":
    mostrar_actas(CARPETA_ACTAS)
elif pagina == "Cargar información":
    mostrar_carga(RAIZ)
