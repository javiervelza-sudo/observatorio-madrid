# Cómo publicar el Observatorio de Madrid en la web para Hugo (Gratis, 24/7)

Sigue estos 3 pasos (toma ~5 minutos y no necesitas instalar nada):

## Paso 1: Subir tu carpeta a GitHub
1. Entra a https://github.com e inicia sesión (o crea una cuenta gratuita).
2. Haz clic en **New** (Nuevo repositorio):
   - **Repository name:** `observatorio-madrid`
   - **Visibility:** elige **Private** (privado) para mayor seguridad.
   - Haz clic en **Create repository**.
3. En la pantalla nueva, haz clic en el enlace **uploading an existing file**.
4. Abre tu carpeta `G:\Mi unidad\OBSERVATORIO_MADRID` y arrastra todo el contenido (excepto `modulos/__pycache__`) a GitHub, o súbelo por carpetas:
   - `app.py`, `requirements.txt`, `.gitignore`
   - `.streamlit/config.toml`
   - `modulos/` (todos los `.py`)
   - `recursos/` (`mas_madrid.jpg`, `sumar.jpg`)
   - `1. Datos/` (`HUECOS.csv`, `COLEGIOS.csv`, `EQUIPAMIENTO.csv`, `base_datos_observatorio.xlsx`)
   - `2. Planos_Colab/`
   - `3. Documentos/reuniones/`
   - `4. Fotos/HUECOS_Images/`
5. Haz clic en **Commit changes**.

## Paso 2: Publicar en Streamlit Community Cloud (Gratis)
1. Entra a https://share.streamlit.io/ e inicia sesión con **Continue with GitHub**.
2. Haz clic en **Create app** → **Deploy a public app from GitHub** (o **Yup, I have an app**).
3. Selecciona:
   - **Repository:** `tu-usuario/observatorio-madrid`
   - **Branch:** `main`
   - **Main file path:** `app.py`
4. Antes de darle Deploy, abre **Advanced settings** → pestaña **Secrets** y pega tus claves:
   ```toml
   APP_PASSWORD = "tu-clave-para-hugo"
   ADMIN_PIN = "tu-pin-solo-tuyo"
   ```
5. Haz clic en **Deploy!**. En 1–2 minutos tendrás tu enlace web permanente (ejemplo: `https://observatorio-madrid.streamlit.app`).

## Paso 3: Compartir con Hugo
* Envíale el enlace web y únicamente la contraseña **`APP_PASSWORD`**.
* Hugo podrá ver el **Inicio**, **Mapa Territorial**, **Huecos**, **Colegios y Equipamiento**, **Planos** y **Actas** desde cualquier PC o celular.
* Si intenta entrar a **Cargar información**, la app pedirá el **`ADMIN_PIN`** que solo conoces tú.
