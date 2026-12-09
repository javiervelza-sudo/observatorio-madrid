from __future__ import annotations

import re
from pathlib import Path
from typing import Optional, Tuple

import pandas as pd
import streamlit as st

GOOGLE_SHEET_URL = (
    "https://docs.google.com/spreadsheets/d/"
    "1MDyLjcQdH5AnaW1x05w75Yl2nQbr8CVMVMHn1q69I1k/edit"
)

COORD_RE = re.compile(r"(-?\d+(?:\.\d+)?)\s*[,;\s]\s*(-?\d+(?:\.\d+)?)")


def parsear_coordenadas(valor: object) -> Tuple[Optional[float], Optional[float]]:
    if pd.isna(valor):
        return None, None
    texto = str(valor).strip()
    if not texto:
        return None, None
    match = COORD_RE.search(texto)
    if not match:
        return None, None
    lat, lon = float(match.group(1)), float(match.group(2))
    # Rango razonable alrededor de Cundinamarca / Colombia
    if -5.0 <= lat <= 14.0 and -82.0 <= lon <= -66.0:
        return lat, lon
    return None, None


def _leer_tabla(carpeta_datos: Path, nombre_hoja: str) -> pd.DataFrame:
    ruta_csv = carpeta_datos / f"{nombre_hoja}.csv"
    ruta_xlsx = carpeta_datos / "base_datos_observatorio.xlsx"

    if ruta_csv.is_file():
        df = pd.read_csv(ruta_csv, dtype=str)
    elif ruta_xlsx.is_file():
        df = pd.read_excel(ruta_xlsx, sheet_name=nombre_hoja, dtype=str)
    else:
        return pd.DataFrame()

    df = df.dropna(how="all").copy()
    df.columns = [str(c).strip() for c in df.columns]
    for col in df.columns:
        df[col] = df[col].fillna("").astype(str).str.strip()
    return df


def _agregar_coords(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty or "Coordenadas" not in df.columns:
        df["lat"] = pd.Series(dtype="float64")
        df["lon"] = pd.Series(dtype="float64")
        return df
    coords = df["Coordenadas"].apply(parsear_coordenadas)
    df["lat"] = [c[0] for c in coords]
    df["lon"] = [c[1] for c in coords]
    return df


def resolver_foto(carpeta_fotos: Path, valor_foto: str) -> Optional[Path]:
    if not valor_foto:
        return None
    limpio = valor_foto.replace("\\", "/").strip()
    candidatos = [
        carpeta_fotos / limpio,
        carpeta_fotos / "HUECOS_Images" / Path(limpio).name,
        carpeta_fotos / Path(limpio).name,
    ]
    for ruta in candidatos:
        if ruta.is_file():
            return ruta
    return None


@st.cache_data(show_spinner=False)
def cargar_huecos(carpeta_datos: str, carpeta_fotos: str) -> pd.DataFrame:
    base_datos = Path(carpeta_datos)
    base_fotos = Path(carpeta_fotos)
    df = _leer_tabla(base_datos, "HUECOS")
    if df.empty:
        return df

    df = _agregar_coords(df)

    if "barrio" in df.columns:
        df["Barrio"] = (
            df["barrio"]
            .replace("", "Sin especificar")
            .apply(lambda x: x.title() if x.isupper() else x)
        )
    else:
        df["Barrio"] = "Sin especificar"

    if "Material" in df.columns:
        df["Material_Limpio"] = (
            df["Material"]
            .replace("", "Sin especificar")
            .apply(lambda x: x.capitalize() if x != "Sin especificar" else x)
        )
    else:
        df["Material_Limpio"] = "Sin especificar"

    if "Fecha" in df.columns:
        df["Fecha_dt"] = pd.to_datetime(df["Fecha"], dayfirst=True, errors="coerce")
    else:
        df["Fecha_dt"] = pd.NaT

    if "Foto" in df.columns:
        df["Foto_Local"] = df["Foto"].apply(
            lambda v: str(r) if (r := resolver_foto(base_fotos, v)) else ""
        )
    else:
        df["Foto_Local"] = ""

    return df


@st.cache_data(show_spinner=False)
def cargar_colegios(carpeta_datos: str) -> pd.DataFrame:
    df = _leer_tabla(Path(carpeta_datos), "COLEGIOS")
    if df.empty:
        return df
    df = _agregar_coords(df)
    if "Tipo" in df.columns:
        df["Tipo_Limpio"] = df["Tipo"].replace("", "Sin especificar").str.upper()
    else:
        df["Tipo_Limpio"] = "Sin especificar"
    if "Número de estudiantes" in df.columns:
        df["Estudiantes_num"] = pd.to_numeric(
            df["Número de estudiantes"], errors="coerce"
        ).fillna(0).astype(int)
    else:
        df["Estudiantes_num"] = 0
    return df


@st.cache_data(show_spinner=False)
def cargar_equipamiento(carpeta_datos: str) -> pd.DataFrame:
    df = _leer_tabla(Path(carpeta_datos), "EQUIPAMIENTO")
    if df.empty:
        return df
    df = _agregar_coords(df)
    if "Tipo" in df.columns:
        df["Tipo_Limpio"] = df["Tipo"].replace({"": "Sin especificar", "N/A": "Sin especificar"})
    else:
        df["Tipo_Limpio"] = "Sin especificar"
    if "Estado" in df.columns:
        df["Estado_Limpio"] = df["Estado"].replace("", "Sin especificar")
    else:
        df["Estado_Limpio"] = "Sin especificar"
    return df
