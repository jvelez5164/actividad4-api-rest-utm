"""Explorador académico de API REST pública; adaptación técnica del prototipo proporcionado.
El cliente solo consulta rutas locales: todas las solicitudes externas salen desde Flask.
"""
import os
from urllib.parse import parse_qs, urlparse

import requests
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)
API_BASE = "https://rickandmortyapi.com/api"
RESOURCES = {"character", "episode", "location"}
VALID_STATES = {"alive", "dead", "unknown"}


def read_page(url):
    if not url:
        return None
    try:
        value = parse_qs(urlparse(url).query).get("page", [None])[0]
        return int(value) if value and int(value) > 0 else None
    except (TypeError, ValueError):
        return None


def request_external(path, params=None):
    """Retorna (cuerpo, estado HTTP) para respuestas y errores de la API pública."""
    try:
        response = requests.get(f"{API_BASE}/{path}", params=params, timeout=8)
    except requests.Timeout:
        return {"ok": False, "error": "Tiempo de espera agotado al consultar la API pública."}, 504
    except requests.RequestException:
        return {"ok": False, "error": "No fue posible conectar con la API pública."}, 502

    if response.status_code == 404:
        return {"ok": False, "error": "No se encontraron registros para la consulta."}, 404
    if not response.ok:
        return {"ok": False, "error": "El proveedor de la API no respondió correctamente.",
                "upstream_status": response.status_code}, 502
    try:
        payload = response.json()
    except ValueError:
        return {"ok": False, "error": "El proveedor devolvió información que no es JSON válido."}, 502
    if not isinstance(payload, dict):
        return {"ok": False, "error": "La estructura recibida no es válida."}, 502
    return payload, 200


def validate_query(args):
    resource = args.get("resource", "character").strip().lower()
    if resource not in RESOURCES:
        return None, {"ok": False, "error": "Recurso no permitido. Use character, episode o location."}
    name = args.get("name", "").strip()
    if len(name) > 80:
        return None, {"ok": False, "error": "El nombre debe tener como máximo 80 caracteres."}
    try:
        page = int(args.get("page", "1"))
    except (ValueError, TypeError):
        page = 0
    if not 1 <= page <= 1000:
        return None, {"ok": False, "error": "La página debe ser un entero entre 1 y 1000."}
    status = args.get("status", "all").strip().lower()
    if resource == "character" and status not in (VALID_STATES | {"all"}):
        return None, {"ok": False, "error": "El estado debe ser all, alive, dead o unknown."}
    species = args.get("species", "").strip()
    if len(species) > 50:
        return None, {"ok": False, "error": "La especie debe tener como máximo 50 caracteres."}
    params = {"page": page}
    if name:
        params["name"] = name
    if resource == "character":
        if status != "all":
            params["status"] = status
        if species:
            params["species"] = species
    return (resource, page, params), None


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/health")
def health():
    # Estado del servidor, NO verifica disponibilidad del proveedor externo.
    return jsonify({"estado": "ok", "servicio": "explorador-api-rest", "proveedor_externo": "no_verificado"})


@app.get("/api/explore")
def explore():
    normalized, error = validate_query(request.args)
    if error:
        return jsonify(error), 400
    resource, page, params = normalized
    payload, http_status = request_external(resource, params)
    if http_status != 200:
        return jsonify(payload), http_status
    info, records = payload.get("info"), payload.get("results")
    if not isinstance(info, dict) or not isinstance(records, list):
        return jsonify({"ok": False, "error": "El proveedor envió una respuesta incompleta."}), 502
    return jsonify({
        "ok": True, "resource": resource,
        "results": records,
        "pagination": {
            "page": page, "pages": info.get("pages", 0), "count": info.get("count", 0),
            "next": read_page(info.get("next")), "prev": read_page(info.get("prev")),
        },
        "upstream": f"{API_BASE}/{resource}",
    })


@app.get("/api/detail/<resource>/<int:record_id>")
def detail(resource, record_id):
    if resource not in RESOURCES or not 1 <= record_id <= 1000000:
        return jsonify({"ok": False, "error": "Recurso o identificador no válido."}), 400
    payload, status = request_external(f"{resource}/{record_id}")
    if status != 200:
        return jsonify(payload), status
    return jsonify({"ok": True, "resource": resource, "item": payload})


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.getenv("PORT", "5000")), debug=False)
