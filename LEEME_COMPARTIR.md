# Observatorio Territorial de Madrid — Guía de Carpeta

Esta carpeta en Google Drive (`OBSERVATORIO_MADRID`) centraliza todo el proyecto para que sea **fácil de actualizar, copiar y compartir con Hugo**.

## Estructura de carpetas

| Carpeta / Archivo | Qué contiene |
|---|---|
| `1. Datos/` | Bases de datos exportadas de AppSheet/Google Sheets (`base_datos_observatorio.xlsx`, `HUECOS.csv`, `COLEGIOS.csv`, `EQUIPAMIENTO.csv`). |
| `2. Planos_Colab/` | Planos y mapas generados en Google Colab (`.pdf`, `.png`, `.jpg`, `.html`, `.geojson`, `.dxf`, `.svg`). |
| `3. Documentos/reuniones/` | Actas y transcripciones de reuniones (`.pdf`, `.docx`, `.txt`, `.md`, `.srt`, `.vtt`). |
| `4. Fotos/HUECOS_Images/` | Fotos de campo levantadas en AppSheet. |
| `modulos/` y `app.py` | Código del aplicativo web (Streamlit). |
| `recursos/` | Logos e imágenes institucionales (`mas_madrid.jpg`, `sumar.jpg`). |
| `Iniciar_Observatorio.cmd` | Doble clic para abrir el aplicativo en tu computador (`http://localhost:8502`). |

## Cómo actualizar la información

1. **Desde el aplicativo:** Abre el módulo **Cargar información** y sube nuevos archivos Excel/CSV, planos de Colab, actas o fotos.
2. **Directamente en Google Drive:** Copia tus archivos en la carpeta correspondiente (`1. Datos`, `2. Planos_Colab`, `3. Documentos/reuniones` o `4. Fotos/HUECOS_Images`) y haz clic en **Recargar datos** dentro de la app.

## Cómo compartir con Hugo

* **Opción 1 (Carpeta compartida en Drive):** Haz clic derecho en `OBSERVATORIO_MADRID` en Google Drive → **Compartir** con Hugo (Lector o Editor).
* **Opción 2 (Enlace web 24/7 sin instalar nada):** Sube esta carpeta a GitHub y publícala gratis en [Streamlit Community Cloud](https://share.streamlit.io/). En *Secrets* puedes agregar `ADMIN_PIN = "tu_clave"` para que Hugo consulte todo y solo tú cargues información.
