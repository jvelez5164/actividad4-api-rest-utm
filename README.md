# Actividad 4 · Explorador de API REST pública (UTM)

Aplicación web académica construida con **Python, Flask, HTML, CSS y JavaScript**. El navegador consulta el backend propio, y el backend obtiene datos JSON desde [Rick and Morty API](https://rickandmortyapi.com/documentation).

## Funcionalidades

- Tres recursos externos: personajes (`/character`), episodios (`/episode`) y ubicaciones (`/location`).
- Búsqueda por nombre y, para personajes, filtros por estado y especie.
- Vista de respuestas HTTP y JSON (útil para documentar la Actividad 4).
- Paginación, manejo de errores, validación de parámetros y tarjeta por registro.
- API local: `GET /api/explore`, `GET /api/detail/<resource>/<id>`, `GET /health`.
- **No requiere Supabase ni contraseñas**: se consulta una API pública de solo lectura.

## Origen de esta adaptación

Se utilizó como punto de partida el prototipo `rick-webapp.zip` suministrado para esta tarea, cuya versión base ya incluía Flask, un buscador de personajes y consumo de Rick and Morty API. Esta versión reorganiza la interfaz y los archivos, añade soporte para tres recursos, validación explícita, estados HTTP de error, respuesta JSON inspeccionable, tests y configuración Render. El código entregado no incluye el entorno `venv` original.

La autoría del prototipo de partida debe reconocerse en el informe si corresponde; los integrantes deben indicar únicamente los aportes que hayan realizado o comprobado.

## Ejecutar en Windows desde el disco D

```powershell
cd D:\actividad4-api-rest-utm
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Abrir `http://127.0.0.1:5000`.

## Pruebas automatizadas (sin conexión a Internet)

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Estas pruebas usan objetos simulados para la API externa. Se debe realizar **por separado** una prueba real de conectividad y capturar la respuesta antes de incluirla en el informe.

## Consultas de ejemplo

- `/api/explore?resource=character&name=rick&status=alive&page=1`
- `/api/explore?resource=character&species=Human&page=1`
- `/api/explore?resource=episode&name=Pilot&page=1`
- `/api/explore?resource=location&name=Earth&page=1`
- `/api/detail/character/1`
- `/health`

## GitHub y Render

Guía para publicar usando **`gh` (sin ejecutar `git`)**: [`docs/GITHUB_RENDER.md`](docs/GITHUB_RENDER.md).

Se incluye `render.yaml` para crear **un Web Service Python** en Render. A diferencia de la Actividad 6 de microservicios, esta actividad necesita un único servidor Flask; el frontend está servido por Flask y no requiere Static Site adicional.

## Fuentes

- [Documentación oficial Rick and Morty API](https://rickandmortyapi.com/documentation)
- [Desplegar Flask en Render](https://render.com/docs/deploy-flask)
- [Configuración Render Blueprint](https://render.com/docs/blueprint-spec)
