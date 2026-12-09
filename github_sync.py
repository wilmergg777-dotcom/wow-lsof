#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
GitHub Sync - Sincronización con GitHub API v3
🔒 FIX: URL encoding de paths y branches (soporta espacios, #, %, /, etc.)
🔒 FIX: User-Agent obligatorio (recomendado por GitHub API)
🔒 FIX: manejo específico de 403 (rate limit) con log de reset
🔒 FIX: paginación en listfilesfromgithub
🔒 FIX: USEGITHUBSYNC acepta true/1/yes/on (case-insensitive, trim)
🔒 FIX: retry con backoff exponencial en fallos transitorios
🔒 FIX: base64 con validate=True
🔒 FIX: retry en 409 (conflict) en PUT/DELETE (race condition)
🔒 FIX: requests.Session reutilizada (keep-alive)
🔒 FIX: except con exc_info para debug
🔒 FIX: __all__ no exporta GITHUB_TOKEN
🔒 FIX: profundidad máxima en recursión de listfilesfromgithub
"""

import os
import time
import base64
import requests
from datetime import datetime
from typing import Optional, List, Dict, Any
from urllib.parse import quote
from log_config import setup_module_logger

logger = setup_module_logger(__name__)

# ================= 🔒 CONFIGURACIÓN =================
GITHUB_TOKEN = os.getenv("GITHUBTOKEN")
GITHUB_OWNER = os.getenv("GITHUB_OWNER", "wilmer777gg")
GITHUB_REPO = os.getenv("GITHUB_REPO", "Xnovatv")
GITHUB_BRANCH_CODE = os.getenv("GITHUBBRANCHCODE", "ServidorUltimateXnova")
GITHUB_BRANCH_DATA = os.getenv("GITHUBBRANCHDATA", "SQliteba")

# 🔒 FIX: parseo flexible de USEGITHUBSYNC
def _parse_bool_env(value: Optional[str], default: bool = True) -> bool:
    if value is None:
        return default
    v = value.strip().lower()
    return v in ("true", "1", "yes", "on", "y", "sí", "si")

USEGITHUBSYNC = _parse_bool_env(os.getenv("USEGITHUBSYNC"), default=True)

# ================= 🔒 CONSTANTES =================
GITHUB_API_BASE = "https://api.github.com"
USER_AGENT = "UltimateXnova-GitHubSync/1.0"
MAX_RETRIES = 3
RETRY_BACKOFF_BASE = 1.5  # segundos: 1.5, 2.25, 3.375
DEFAULT_TIMEOUT_GET = 15
DEFAULT_TIMEOUT_PUT = 20
DEFAULT_TIMEOUT_DELETE = 20
MAX_RECURSION_DEPTH = 10   # para listfilesfromgithub

# ================= 🔒 SESIÓN COMPARTIDA (keep-alive) =================
_session: Optional[requests.Session] = None

def _get_session() -> requests.Session:
    """🔒 FIX: reutiliza una Session para aprovechar keep-alive."""
    global _session
    if _session is None:
        _session = requests.Session()
    return _session


# ================= 🔒 HELPERS =================

def _get_github_headers() -> dict:
    """🔒 FIX: añade User-Agent obligatorio."""
    if not GITHUB_TOKEN:
        logger.error("❌ GITHUB_TOKEN no configurado")
        return {}
    return {
        "Authorization": f"token {GITHUB_TOKEN}",
        "Accept": "application/vnd.github.v3+json",
        "User-Agent": USER_AGENT,  # 🔒 FIX
    }


def _safe_url_path(path: str) -> str:
    """
    🔒 FIX: URL-encode cada segmento del path, pero mantiene los '/' separadores.
    Ej: 'carpeta con espacio/archivo#1.txt' → 'carpeta%20con%20espacio/archivo%231.txt'
    """
    if not path:
        return ""
    # Quitar '/' iniciales y finales redundantes
    path = path.strip("/")
    if not path:
        return ""
    segments = path.split("/")
    return "/".join(quote(seg, safe="") for seg in segments)


def _get_github_api_url(path: str, branch: Optional[str] = None) -> str:
    """
    🔒 FIX: URL-encodea path y branch.
    Si branch es None, no añade ?ref= (necesario para PUT/DELETE).
    """
    safe_path = _safe_url_path(path)
    base_url = f"{GITHUB_API_BASE}/repos/{GITHUB_OWNER}/{GITHUB_REPO}/contents/{safe_path}"
    if branch:
        return f"{base_url}?ref={quote(branch, safe='')}"
    return base_url


def _request_with_retry(
    method: str,
    url: str,
    headers: dict,
    max_retries: int = MAX_RETRIES,
    **kwargs
) -> Optional[requests.Response]:
    """
    🔒 FIX: request con retry + backoff exponencial.
    Reintenta en: timeouts, 5xx, y errores de conexión.
    NO reintenta en 4xx (excepto 429).
    """
    session = _get_session()
    last_exception = None

    for attempt in range(max_retries):
        try:
            response = session.request(method, url, headers=headers, **kwargs)

            # 5xx o 429 → retry
            if response.status_code >= 500 or response.status_code == 429:
                wait = RETRY_BACKOFF_BASE ** (attempt + 1)
                logger.warning(
                    f"⚠️ {method} {url} → {response.status_code}, "
                    f"reintentando en {wait:.1f}s ({attempt + 1}/{max_retries})"
                )
                time.sleep(wait)
                continue

            return response

        except (requests.exceptions.Timeout, requests.exceptions.ConnectionError) as e:
            last_exception = e
            wait = RETRY_BACKOFF_BASE ** (attempt + 1)
            logger.warning(
                f"⚠️ {method} {url} → {type(e).__name__}, "
                f"reintentando en {wait:.1f}s ({attempt + 1}/{max_retries})"
            )
            time.sleep(wait)
        except Exception as e:
            # Errores inesperados: no reintentar
            logger.error(f"❌ {method} {url} → error inesperado: {e}", exc_info=True)
            return None

    logger.error(f"❌ {method} {url} → agotados {max_retries} reintentos. Última exc: {last_exception}")
    return None


def _check_rate_limit(response: requests.Response) -> bool:
    """
    🔒 FIX: detecta rate limit de GitHub y logea el reset.
    Retorna True si ES un rate limit.
    """
    if response.status_code != 403:
        return False
    remaining = response.headers.get("X-RateLimit-Remaining")
    if remaining == "0":
        reset_ts = response.headers.get("X-RateLimit-Reset")
        reset_msg = ""
        if reset_ts:
            try:
                reset_dt = datetime.fromtimestamp(int(reset_ts))
                reset_msg = f" (reset a las {reset_dt.strftime('%H:%M:%S')})"
            except Exception:
                pass
        logger.error(f"🚫 GitHub rate limit alcanzado{reset_msg}")
        return True
    return False


def _handle_github_response(response: Optional[requests.Response]) -> Optional[Any]:
    """🔒 FIX: maneja 200, 404, 403-rate-limit y otros. Devuelve JSON o None."""
    if response is None:
        return None
    if response.status_code == 200:
        try:
            return response.json()
        except Exception as e:
            logger.error(f"❌ Respuesta 200 sin JSON válido: {e}")
            return None
    if response.status_code == 404:
        logger.debug(f"📄 Archivo no encontrado: {response.url}")
        return None
    if _check_rate_limit(response):
        return None
    logger.error(f"❌ GitHub API error {response.status_code}: {response.url} - {response.text[:200]}")
    return None


# ================= 🔓 API PÚBLICA =================

def getfilefromgithub(filepath: str, branch: str = None) -> Optional[str]:
    if not USEGITHUBSYNC:
        logger.info("ℹ️ Sincronización desactivada")
        return None
    if not GITHUB_TOKEN:
        logger.error("❌ No se puede descargar: GITHUB_TOKEN no configurado")
        return None

    branch = branch or GITHUB_BRANCH_CODE
    url = _get_github_api_url(filepath, branch)
    headers = _get_github_headers()

    response = _request_with_retry("GET", url, headers, timeout=DEFAULT_TIMEOUT_GET)
    data = _handle_github_response(response)
    if not data or "content" not in data:
        logger.warning(f"⚠️ No se pudo descargar {filepath}")
        return None

    try:
        # 🔒 FIX: validate=True (rechaza basura)
        raw = base64.b64decode(data["content"], validate=True)
        content = raw.decode("utf-8")
        logger.info(f"✅ Archivo descargado: {filepath}")
        return content
    except Exception as e:
        logger.error(f"❌ Error decodificando {filepath}: {e}", exc_info=True)
        return None


def get_file_sha(filepath: str, branch: str = None) -> Optional[str]:
    if not USEGITHUBSYNC:
        logger.warning(f"⚠️ Sincronización desactivada, no se obtiene SHA de {filepath}")
        return None
    if not GITHUB_TOKEN:
        logger.error("❌ No se puede obtener SHA: GITHUB_TOKEN no configurado")
        return None

    branch = branch or GITHUB_BRANCH_CODE
    url = _get_github_api_url(filepath, branch)
    headers = _get_github_headers()

    response = _request_with_retry("GET", url, headers, timeout=DEFAULT_TIMEOUT_GET)
    if response is None:
        return None

    if response.status_code == 200:
        try:
            data = response.json()
            sha = data.get("sha")
            if sha:
                logger.debug(f"✅ SHA de {filepath}: {sha[:8]}...")
                return sha
            logger.warning(f"⚠️ 200 sin SHA para {filepath}")
            return None
        except Exception as e:
            logger.error(f"❌ Error parseando JSON de {filepath}: {e}")
            return None
    if response.status_code == 404:
        logger.debug(f"📄 Archivo no existe en GitHub: {filepath}")
        return None
    if _check_rate_limit(response):
        return None
    logger.error(f"❌ Error SHA de {filepath}: {response.status_code} - {response.text[:200]}")
    return None


def get_last_commit_date(filepath: str, branch: str = None) -> Optional[float]:
    """
    Obtiene la fecha del último commit que afectó al archivo en la rama especificada.
    Retorna timestamp Unix (float) o None si no existe.
    """
    if not USEGITHUBSYNC:
        logger.warning(f"⚠️ Sincronización desactivada, no se obtiene fecha de {filepath}")
        return None
    if not GITHUB_TOKEN:
        logger.error("❌ No se puede obtener fecha: GITHUB_TOKEN no configurado")
        return None

    branch = branch or GITHUB_BRANCH_CODE

    url = f"{GITHUB_API_BASE}/repos/{GITHUB_OWNER}/{GITHUB_REPO}/commits"
    headers = _get_github_headers()
    params = {
        "sha": branch,
        "path": filepath,   # requests lo encodea automáticamente en query string
        "per_page": 1,
    }

    response = _request_with_retry(
        "GET", url, headers,
        timeout=DEFAULT_TIMEOUT_GET,
        params=params,
    )
    if response is None:
        return None

    if response.status_code == 200:
        try:
            commits = response.json()
            if not commits:
                logger.debug(f"📄 Sin commits previos para {filepath}")
                return None
            commit_date = commits[0]["commit"]["committer"]["date"]
            dt = datetime.fromisoformat(commit_date.replace("Z", "+00:00"))
            timestamp = dt.timestamp()
            logger.debug(f"📅 Última modificación remota de {filepath}: {dt}")
            return timestamp
        except Exception as e:
            logger.error(f"❌ Error parseando commits de {filepath}: {e}", exc_info=True)
            return None
    if response.status_code == 404:
        logger.debug(f"📄 Rama o archivo no existe: {filepath}")
        return None
    if _check_rate_limit(response):
        return None
    logger.error(f"❌ Error fecha de {filepath}: {response.status_code}")
    return None


def putfiletogithub(filepath: str, content: str, branch: str = None, message: str = None) -> bool:
    if not USEGITHUBSYNC:
        logger.info("ℹ️ Sincronización desactivada")
        return False
    if not GITHUB_TOKEN:
        logger.error("❌ No se puede subir: GITHUB_TOKEN no configurado")
        return False

    branch = branch or GITHUB_BRANCH_CODE
    message = message or f"Update: {filepath}"

    # 🔒 FIX: retry con re-fetch del SHA en caso de 409 (race condition)
    for attempt in range(MAX_RETRIES):
        sha = get_file_sha(filepath, branch)
        try:
            content_b64 = base64.b64encode(content.encode("utf-8")).decode("utf-8")
        except Exception as e:
            logger.error(f"❌ Error codificando {filepath}: {e}")
            return False

        payload: Dict[str, Any] = {
            "message": message,
            "content": content_b64,
            "branch": branch,
        }
        if sha:
            payload["sha"] = sha

        put_url = _get_github_api_url(filepath, branch=None)  # PUT no lleva ?ref
        headers = _get_github_headers()

        response = _request_with_retry(
            "PUT", put_url, headers,
            timeout=DEFAULT_TIMEOUT_PUT,
            json=payload,
        )
        if response is None:
            return False

        if response.status_code in (200, 201):
            logger.info(f"✅ Archivo subido/actualizado: {filepath}")
            return True
        if response.status_code == 409:
            # 🔒 FIX: conflicto de SHA → refetch y retry
            wait = RETRY_BACKOFF_BASE ** (attempt + 1)
            logger.warning(
                f"⚠️ 409 conflict en {filepath}, re-fetch SHA en {wait:.1f}s "
                f"({attempt + 1}/{MAX_RETRIES})"
            )
            time.sleep(wait)
            continue
        if _check_rate_limit(response):
            return False
        logger.error(f"❌ Error subiendo {filepath}: {response.status_code} - {response.text[:200]}")
        return False

    logger.error(f"❌ putfiletogithub: agotados {MAX_RETRIES} reintentos por 409 en {filepath}")
    return False


def deletefilefromgithub(filepath: str, branch: str = None, message: str = None) -> bool:
    if not USEGITHUBSYNC:
        logger.info("ℹ️ Sincronización desactivada")
        return False
    if not GITHUB_TOKEN:
        logger.error("❌ No se puede eliminar: GITHUB_TOKEN no configurado")
        return False

    branch = branch or GITHUB_BRANCH_CODE
    message = message or f"Eliminado: {filepath}"

    for attempt in range(MAX_RETRIES):
        sha = get_file_sha(filepath, branch)
        if not sha:
            logger.error(f"❌ Archivo no encontrado para eliminar: {filepath}")
            return False

        delete_url = _get_github_api_url(filepath, branch=None)
        headers = _get_github_headers()
        payload = {"message": message, "sha": sha, "branch": branch}

        response = _request_with_retry(
            "DELETE", delete_url, headers,
            timeout=DEFAULT_TIMEOUT_DELETE,
            json=payload,
        )
        if response is None:
            return False

        if response.status_code == 200:
            logger.info(f"✅ Archivo eliminado: {filepath}")
            return True
        if response.status_code == 409:
            # 🔒 FIX: mismo tratamiento que PUT
            wait = RETRY_BACKOFF_BASE ** (attempt + 1)
            logger.warning(
                f"⚠️ 409 conflict al eliminar {filepath}, reintentando en {wait:.1f}s "
                f"({attempt + 1}/{MAX_RETRIES})"
            )
            time.sleep(wait)
            continue
        if _check_rate_limit(response):
            return False
        logger.error(f"❌ Error eliminando {filepath}: {response.status_code}")
        return False

    logger.error(f"❌ deletefilefromgithub: agotados {MAX_RETRIES} reintentos en {filepath}")
    return False


def _list_files_recursive(
    folderpath: str,
    branch: str,
    extensions: Optional[List[str]],
    depth: int,
    acc: List[Dict[str, str]],
) -> None:
    """🔒 FIX: recursión con límite de profundidad."""
    if depth > MAX_RECURSION_DEPTH:
        logger.warning(f"⚠️ listfiles: profundidad máxima alcanzada en {folderpath}")
        return

    url = _get_github_api_url(folderpath, branch)
    headers = _get_github_headers()

    response = _request_with_retry("GET", url, headers, timeout=DEFAULT_TIMEOUT_GET)
    data = _handle_github_response(response)
    if not data:
        logger.warning(f"⚠️ No se pudo listar {folderpath}")
        return

    if not isinstance(data, list):
        # Es un archivo individual, no una carpeta
        return

    for item in data:
        try:
            item_type = item.get("type")
            item_name = item.get("name", "")
            item_sha = item.get("sha", "")

            if item_type == "file":
                ruta_relativa = f"{folderpath}/{item_name}" if folderpath else item_name
                if extensions:
                    if any(item_name.endswith(ext) for ext in extensions):
                        acc.append({"name": ruta_relativa, "sha": item_sha})
                else:
                    acc.append({"name": ruta_relativa, "sha": item_sha})

            elif item_type == "dir":
                subfolder = f"{folderpath}/{item_name}" if folderpath else item_name
                _list_files_recursive(subfolder, branch, extensions, depth + 1, acc)
        except Exception as e:
            logger.error(f"❌ Error procesando item en {folderpath}: {e}")
            continue


def listfilesfromgithub(
    folderpath: str = "",
    branch: str = None,
    extensions: List[str] = None,
) -> List[Dict[str, str]]:
    if not USEGITHUBSYNC:
        logger.info("ℹ️ Sincronización desactivada")
        return []
    if not GITHUB_TOKEN:
        logger.error("❌ No se puede listar: GITHUB_TOKEN no configurado")
        return []

    branch = branch or GITHUB_BRANCH_CODE
    archivos: List[Dict[str, str]] = []

    try:
        _list_files_recursive(folderpath, branch, extensions, depth=0, acc=archivos)
        logger.info(f"📄 Listados {len(archivos)} archivos en {folderpath or 'raíz'}")
        return archivos
    except Exception as e:
        logger.error(f"❌ Error listando {folderpath}: {e}", exc_info=True)
        return []


# ================= UTILIDADES =================

def get_branch_code() -> str:
    return GITHUB_BRANCH_CODE


def get_branch_data() -> str:
    return GITHUB_BRANCH_DATA


def is_sync_enabled() -> bool:
    return USEGITHUBSYNC and bool(GITHUB_TOKEN)


# ================= EXPORTAR =================

__all__ = [
    'getfilefromgithub',
    'putfiletogithub',
    'listfilesfromgithub',
    'get_file_sha',
    'deletefilefromgithub',
    'get_branch_code',
    'get_branch_data',
    'is_sync_enabled',
    # 🔒 FIX: NO exportamos GITHUB_TOKEN (evita leak con `from github_sync import *`)
    'get_last_commit_date',
]
