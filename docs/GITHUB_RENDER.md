# Publicación con GitHub CLI (`gh`) y Render

**Este proyecto no se publica automáticamente.** Confirmar el nombre de la cuenta del estudiante antes de crear o actualizar cualquier repositorio. No se usa el comando `git`.

## 1. Extraer y probar en D

1. Extraer el ZIP de modo que exista `D:\actividad4-api-rest-utm\app.py`.
2. Abrir PowerShell en dicha carpeta y ejecutar:

```powershell
cd D:\actividad4-api-rest-utm
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## 2. Preparar repositorio privado

```powershell
gh auth status
gh api user --jq .login
# Solo si el estudiante confirma que la cuenta mostrada es la suya:
gh repo create actividad4-api-rest-utm --private --add-readme --description "Actividad 4 - Analisis y consumo de API REST publica"
```

El `--add-readme` inicializa `main` en GitHub, necesario para que el script de carga consulte el árbol de archivos. No exige Git instalado en Windows.

## 3. Subir archivos desde PowerShell

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\publicar-con-gh.ps1
```

El script muestra la cuenta y pide `PUBLICAR` antes de subir los archivos. Ignora `.env`, `.venv`, cachés y los archivos de medios. Sube cada archivo directamente con `gh api` y utiliza su SHA cuando ya existe. El repositorio contiene commits por archivo; no hay operaciones Git locales.

## 4. Render

- Ir a https://dashboard.render.com/ y seleccionar **New > Blueprint**.
- Autorizar acceso al repositorio del estudiante.
- Elegir `actividad4-api-rest-utm` y rama `main`; archivo `render.yaml`.
- Confirmar el Web Service `utm-actividad4-api-rest` (plan Free si disponible).
- Verificar en Render `Live`; abrir `/health`, `/` y `/api/explore?resource=character&name=rick`.
- Guardar URL pública y capturas para completar el informe Word.

No se requieren variables `SUPABASE_URL` ni claves para este proyecto. La API externa es pública y la app realiza consultas HTTP GET.

## 5. Evidencias a capturar

Capturar: repositorio y árbol, ejecución de pruebas locales, Render en estado Live, página inicial, búsqueda de personajes, filtro vivo, episodios, ubicaciones, JSON y 404 sin coincidencias. Completar el Word solamente con resultados realmente observados.
