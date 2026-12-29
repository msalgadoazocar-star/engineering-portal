# Engineering Portal V0.1 Alpha

Prototipo visual en español. Proyecto independiente, sin nombres, documentos ni cifras corporativas. Todos los datos son sintéticos.
No usar para estimaciones reales: los montos y gráficos son ejemplos fijos, la edición es temporal, no hay motor de cálculo,
autenticación ni colaboración persistente. Los roles son únicamente ejemplos visuales.

## Ejecutar localmente (Windows)
Python 3.12 recomendado. Extraer ZIP, abrir PowerShell en la carpeta que contiene app.py:
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```
Abrir la dirección local indicada (normalmente http://localhost:8501).

## Publicación de pruebas
Crear repositorio privado `engineering-portal` en GitHub; subir app.py, requirements.txt, README.md, .gitignore y la carpeta .streamlit.
En https://share.streamlit.io/ usar Create app, seleccionar el repositorio privado, rama main y archivo app.py.
Autorizar el acceso al repositorio si es necesario y verificar que la aplicación esté configurada como privada.
No adjuntar el Excel, instructivo, documentos ni datos reales al repositorio.
Guía: https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy

## Siguiente fase
Revisar con el equipo el diseño. Después estudiar el instructivo y las fórmulas originales, definir el modelo de datos,
la lógica de costos, importación/exportación, autenticación, permisos, control de versiones y persistencia multiusuario.
