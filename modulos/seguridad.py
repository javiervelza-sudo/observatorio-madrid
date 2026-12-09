from __future__ import annotations

import hmac
import os
from pathlib import Path

import streamlit as st

from modulos.estilo import img_a_base64


def obtener_secreto(clave_secret: str, clave_env: str = "") -> str:
    valor = ""
    if clave_env:
        valor = os.environ.get(clave_env, "").strip()
    if not valor:
        try:
            valor = str(st.secrets.get(clave_secret, "")).strip()
        except Exception:
            valor = ""
    return valor


def requerir_acceso(ruta_logo: Path) -> bool:
    """Si existe APP_PASSWORD (en Streamlit Cloud Secrets o env), solicita acceso."""
    clave_esperada = obtener_secreto("APP_PASSWORD", "OBSERVATORIO_APP_PASSWORD")
    if not clave_esperada:
        return True

    if st.session_state.get("acceso_autorizado"):
        return True

    logo_html = ""
    if ruta_logo.is_file():
        b64 = img_a_base64(ruta_logo)
        logo_html = (
            f'<div style="text-align:center; margin-bottom:1rem;">'
            f'<img src="{b64}" style="width:140px; border-radius:14px; border:2px solid #2A3550;" />'
            f"</div>"
        )

    _, centro, _ = st.columns([1.2, 1.6, 1.2])
    with centro:
        st.markdown(
            f"""
            <div style="
                background: linear-gradient(160deg, #181E2E 0%, #111520 100%);
                border: 1px solid #2A3550;
                border-top: 4px solid #8CC63F;
                border-radius: 18px;
                padding: 2rem 1.8rem 1.4rem 1.8rem;
                margin-top: 3rem;
                box-shadow: 0 16px 36px rgba(0,0,0,0.45);
                text-align: center;
            ">
                {logo_html}
                <div style="color:#8CC63F; font-size:0.78rem; font-weight:700; letter-spacing:0.06em; text-transform:uppercase;">
                    Más Madrid · Movimiento Ciudadano
                </div>
                <h2 style="color:#F8FAFC; margin:0.35rem 0 0.35rem 0; font-size:1.55rem;">
                    Observatorio Territorial de Madrid
                </h2>
                <p style="color:#94A3B8; font-size:0.9rem; margin-bottom:1rem;">
                    Acceso privado para visualización y consulta del equipo.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        with st.form("form_acceso_observatorio", clear_on_submit=False):
            clave = st.text_input(
                "Contraseña de acceso",
                type="password",
                placeholder="Ingresa la contraseña compartida",
            )
            enviar = st.form_submit_button("Ingresar al Observatorio", use_container_width=True)
            if enviar:
                if hmac.compare_digest(clave.strip(), clave_esperada):
                    st.session_state["acceso_autorizado"] = True
                    st.rerun()
                else:
                    st.error("Contraseña incorrecta. Verifica con el administrador.")
    return False


def boton_cerrar_sesion() -> None:
    clave_esperada = obtener_secreto("APP_PASSWORD", "OBSERVATORIO_APP_PASSWORD")
    if clave_esperada and st.session_state.get("acceso_autorizado"):
        if st.sidebar.button("Cerrar sesión", use_container_width=True):
            st.session_state["acceso_autorizado"] = False
            st.session_state["admin_ok"] = False
            st.rerun()
