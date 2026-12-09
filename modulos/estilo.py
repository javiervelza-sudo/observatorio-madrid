from __future__ import annotations

import base64
from pathlib import Path

import streamlit as st

PALETA = {
    "bg": "#111520",
    "surface": "#181E2E",
    "surface_alt": "#1E263B",
    "border": "#2A3550",
    "verde": "#8CC63F",
    "verde_oscuro": "#5FA82F",
    "azul_acento": "#38BDF8",
    "texto": "#F1F5F9",
    "texto_suave": "#94A3B8",
    "alerta": "#F97316",
    "rojo": "#EF4444",
}


def img_a_base64(ruta: Path) -> str:
    if not ruta.is_file():
        return ""
    ext = ruta.suffix.lower().lstrip(".") or "jpeg"
    if ext == "jpg":
        ext = "jpeg"
    b64 = base64.b64encode(ruta.read_bytes()).decode("ascii")
    return f"data:image/{ext};base64,{b64}"


def aplicar_estilos() -> None:
    st.markdown(
        """
        <style>
        /* Layout general y tipografía */
        .block-container {
            padding-top: 1.4rem;
            padding-bottom: 2.5rem;
            max-width: 1380px;
        }

        /* Sidebar oscuro elegante */
        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #0D111B 0%, #141B2D 100%);
            border-right: 1px solid #24304A;
        }
        section[data-testid="stSidebar"] .stRadio > div {
            gap: 0.3rem;
        }
        section[data-testid="stSidebar"] .stRadio label {
            background: rgba(255, 255, 255, 0.02);
            border: 1px solid transparent;
            border-radius: 10px;
            padding: 0.55rem 0.75rem;
            transition: all 0.15s ease;
        }
        section[data-testid="stSidebar"] .stRadio label:hover {
            background: rgba(140, 198, 63, 0.10);
            border-color: rgba(140, 198, 63, 0.35);
        }

        /* Hero ejecutivo */
        .hero-card {
            background: linear-gradient(135deg, #161D2E 0%, #0F172A 65%, #1A2A22 100%);
            border: 1px solid #2A3550;
            border-left: 5px solid #8CC63F;
            border-radius: 16px;
            padding: 1.5rem 1.8rem;
            margin-bottom: 1.3rem;
            box-shadow: 0 10px 28px rgba(0, 0, 0, 0.35);
        }
        .hero-badge {
            display: inline-block;
            background: rgba(140, 198, 63, 0.16);
            color: #A3E635;
            border: 1px solid rgba(140, 198, 63, 0.4);
            border-radius: 999px;
            padding: 0.22rem 0.75rem;
            font-size: 0.78rem;
            font-weight: 600;
            letter-spacing: 0.04em;
            text-transform: uppercase;
            margin-bottom: 0.65rem;
        }
        .hero-title {
            font-size: 2rem;
            font-weight: 800;
            color: #F8FAFC;
            margin: 0 0 0.45rem 0;
            line-height: 1.15;
        }
        .hero-sub {
            color: #CBD5E1;
            font-size: 0.98rem;
            margin: 0;
            line-height: 1.5;
        }

        /* Tarjetas KPI */
        .kpi-card {
            background: linear-gradient(180deg, #1A2235 0%, #151B2B 100%);
            border: 1px solid #2A3550;
            border-top: 3px solid var(--kpi-accent, #8CC63F);
            border-radius: 14px;
            padding: 1rem 1.05rem;
            min-height: 126px;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            box-shadow: 0 6px 18px rgba(0, 0, 0, 0.28);
            margin-bottom: 0.75rem;
        }
        .kpi-label {
            color: #94A3B8;
            font-size: 0.74rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.03em;
            margin-bottom: 0.3rem;
        }
        .kpi-value {
            color: #F8FAFC;
            font-size: 2rem;
            font-weight: 800;
            line-height: 1.1;
            margin-bottom: 0.25rem;
        }
        .kpi-foot {
            color: #A3E635;
            font-size: 0.8rem;
        }

        /* Tarjetas de acceso directo */
        .shortcut-box {
            background: #181E2E;
            border: 1px solid #2A3550;
            border-radius: 14px;
            padding: 1rem 1.1rem 0.6rem 1.1rem;
            margin-bottom: 0.4rem;
        }
        .shortcut-title {
            color: #F8FAFC;
            font-size: 1.02rem;
            font-weight: 700;
            margin-bottom: 0.25rem;
        }
        .shortcut-desc {
            color: #94A3B8;
            font-size: 0.85rem;
            min-height: 2.4rem;
            margin-bottom: 0.5rem;
        }

        /* Métricas nativas en otros módulos */
        div[data-testid="stMetric"] {
            background: #181E2E;
            border: 1px solid #2A3550;
            border-radius: 12px;
            padding: 0.85rem 1rem;
        }
        div[data-testid="stMetricLabel"] {
            color: #94A3B8;
        }
        div[data-testid="stMetricValue"] {
            color: #F8FAFC;
        }

        /* Botones */
        .stButton > button {
            border-radius: 10px;
            border: 1px solid rgba(140, 198, 63, 0.45);
            background: rgba(140, 198, 63, 0.12);
            color: #E2F7C5;
            font-weight: 600;
            transition: all 0.15s ease;
        }
        .stButton > button:hover {
            background: #8CC63F;
            color: #0F172A;
            border-color: #8CC63F;
        }

        /* Tabs */
        button[data-baseweb="tab"] {
            font-weight: 600;
        }

        /* Contenedor de secciones */
        .section-heading {
            color: #F8FAFC;
            font-size: 1.15rem;
            font-weight: 700;
            margin: 0.6rem 0 0.7rem 0;
            padding-left: 0.65rem;
            border-left: 3px solid #8CC63F;
        }

        /* Ocultar marca de deploy de Streamlit para look más limpio */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        </style>
        """,
        unsafe_allow_html=True,
    )


def tarjeta_kpi(etiqueta: str, valor: str | int, subtitulo: str, color: str = "#8CC63F") -> None:
    st.markdown(
        f"""
        <div class="kpi-card" style="--kpi-accent: {color};">
            <div class="kpi-label">{etiqueta}</div>
            <div class="kpi-value">{valor}</div>
            <div class="kpi-foot" style="color: {color};">{subtitulo}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def estilizar_plotly(fig, altura: int = 340):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(24, 30, 46, 0.85)",
        plot_bgcolor="rgba(24, 30, 46, 0.0)",
        font=dict(color="#E2E8F0", family="sans-serif"),
        title_font=dict(size=15, color="#F8FAFC"),
        height=altura,
        margin=dict(l=14, r=14, t=46, b=14),
        xaxis=dict(gridcolor="rgba(148, 163, 184, 0.14)", zerolinecolor="rgba(148, 163, 184, 0.2)"),
        yaxis=dict(gridcolor="rgba(148, 163, 184, 0.14)"),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color="#CBD5E1")),
    )
    return fig
