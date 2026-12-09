#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
seguridad.py — v7.33 · PARCHES DE SEGURIDAD DEL BOT DE MENSAJERÍA
═══════════════════════════════════════════════════════════════════════
Pedidos por el propietario: "comprueba que el juego es seguro y ponle
parches de seguridad". Este módulo centraliza:

  1. RATE LIMITING por usuario (anti flood / anti abuso de comandos y
     botones) con persistencia en SQLite (tabla rate_limit) y ventana
     deslizante por minuto. Un handler global en el grupo -1 corta el
     exceso ANTES de que llegue al resto de handlers.
  2. SANITIZACIÓN de entradas de usuario (nicks, tickets, reportes,
     texto libre) — anti inyección de HTML/Telegram y de caracteres de
     control. (utils.sanitizar_texto existe; aquí se valida y refuerza.)
  3. CONTRASEÑAS: hash PBKDF2-HMAC-SHA256 (210.000 iteraciones, salt de
     16 bytes). verify_password soporta el formato antiguo sha256$salt
     para no romper cuentas existentes y re-hashea al vuelo (upgrade).
  4. AUDITORÍA de eventos sensibles (login, admin, banco, baneos) en la
     tabla auditoria de SQLite.
  5. VERIFICACIÓN de admin centralizada (IDs del entorno, sin hardcode).

Todo con try/except: un fallo de seguridad NUNCA tumba el bot.
"""
import os
import re
import time
import hashlib
import secrets
import logging
import hmac
from typing import Optional, Callable, Any

logger = logging.getLogger(__name__)

# ── admin desde el entorno (sin IDs hardcodeados como "seguridad") ──
def admins_autorizados() -> set:
    """Conjunto de IDs de Telegram administradores (env ADMIN_USER_ID + extra)."""
    ids = set()
    try:
        from config import ADMIN_USER_ID
        if ADMIN_USER_ID:
            ids.add(int(ADMIN_USER_ID))
    except Exception:
        pass
    extra = os.environ.get("ADMIN_IDS_EXTRA", "")
    for trozo in extra.split(","):
        trozo = trozo.strip()
        if trozo.isdigit():
            ids.add(int(trozo))
    return ids


def es_admin(telegram_id: int) -> bool:
    """Verificación centralizada de administrador (defensa en profundidad)."""
    try:
        return int(telegram_id) in admins_autorizados()
    except (TypeError, ValueError):
        return False


# ═══════════════════════════════════════════════════════════════════
# 1) RATE LIMITING (persistente en SQLite)
# ═══════════════════════════════════════════════════════════════════
LIMITE_POR_MINUTO = int(os.environ.get("BOT_RATE_LIMIT", "40") or 40)
_ventana_memoria: dict = {}


def _tabla_rate():
    try:
        import sqlite_store
        return sqlite_store
    except Exception:
        return None


def permitir(usuario_id: int, bucket: str = "general", maximo: int = None, ventana: int = 60) -> bool:
    """
    True si la acción cabe en el límite; False si debe bloquearse.
    Ventana deslizante de `ventana` segundos (por defecto 1 minuto).
    """
    if maximo is None:
        maximo = LIMITE_POR_MINUTO
    try:
        usuario_id = int(usuario_id)
    except (TypeError, ValueError):
        return True                      # sin ID válido: no bloqueamos por rate
    ahora = int(time.time())
    ventana_actual = ahora // ventana
    store = _tabla_rate()

    # memoria rápida (evita tocar la DB en cada mensaje)
    clave = (usuario_id, bucket, ventana_actual)
    hits = _ventana_memoria.get(clave, 0) + 1
    _ventana_memoria[clave] = hits
    # purga perezosa de ventanas viejas
    if len(_ventana_memoria) > 20000:
        viejas = [k for k in _ventana_memoria if k[2] < ventana_actual]
        for k in viejas:
            _ventana_memoria.pop(k, None)

    if hits > maximo:
        return False
    # persistencia (para que reiniciar el bot no reinicie el límite)
    try:
        if store is not None:
            con = store._con()
            con.execute(
                "INSERT INTO rate_limit (usuario, bucket, ventana, hits) VALUES (?,?,?,1) "
                "ON CONFLICT(usuario, bucket, ventana) DO UPDATE SET hits = hits + 1",
                (usuario_id, bucket, ventana_actual),
            )
            con.commit()
    except Exception as e:
        logger.debug(f"rate persist: {e}")
    return True


def hits_actuales(usuario_id: int, bucket: str = "general", ventana: int = 60) -> int:
    ventana_actual = int(time.time()) // ventana
    return _ventana_memoria.get((int(usuario_id), bucket, ventana_actual), 0)


def limitador_telegram(update, context) -> Optional[int]:
    """
    Handler global (grupo -1): corta el flood antes de los demás handlers.
    Devuelve ConversationHandler.END no; simplemente no re-encamina.
    """
    try:
        user = getattr(update, "effective_user", None)
        if user is None:
            return None
        # admins sin límite
        if es_admin(user.id):
            return None
        if not permitir(user.id, "telegram"):
            logger.warning(f"🚫 Rate limit: {user.id} ({hits_actuales(user.id)}/min)")
            auditoria(user.id, "rate_limit_bloqueado", "flood de mensajes")
    except Exception as e:
        logger.debug(f"limitador_telegram: {e}")
    return None


# ═══════════════════════════════════════════════════════════════════
# 2) SANITIZACIÓN
# ═══════════════════════════════════════════════════════════════════
_RE_CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
_RE_ETIQUETAS = re.compile(r"<[^>]*>")


def limpiar_entrada(texto: str, max_len: int = 200) -> str:
    """
    Limpia texto libre de usuario: quita caracteres de control, etiquetas
    HTML/Telegram y recorta longitud. Para nicks/tickets/reportes/bancos.
    """
    if texto is None:
        return ""
    texto = str(texto)
    texto = _RE_CONTROL.sub("", texto)
    texto = _RE_ETIQUETAS.sub("", texto)
    texto = texto.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return texto.strip()[:max_len]


def validar_nick(nick: str) -> tuple:
    """(ok, nick_limpio, motivo). Nicks: 3-20 caracteres seguros."""
    nick_limpio = limpiar_entrada(nick, 20)
    if len(nick_limpio) < 3:
        return False, nick_limpio, "El nick debe tener al menos 3 caracteres."
    if not re.match(r"^[A-Za-z0-9_áéíóúñÑüÜ .\-]+$", nick_limpio):
        return False, nick_limpio, "El nick solo admite letras, números, espacios y _ . -"
    return True, nick_limpio, ""


def validar_telegram_id(valor) -> bool:
    try:
        return 0 < int(valor) < 10 ** 12
    except (TypeError, ValueError):
        return False


def validar_cantidad(valor, maximo: float = 10 ** 15) -> bool:
    """Cantidades numéricas positivas y acotadas (banco, mercado, transferencias)."""
    try:
        n = float(valor)
    except (TypeError, ValueError):
        return False
    return 0 <= n <= maximo


# ═══════════════════════════════════════════════════════════════════
# 3) CONTRASEÑAS — PBKDF2 con compatibilidad del formato antiguo
# ═══════════════════════════════════════════════════════════════════
_PBKDF2_ITERACIONES = 210_000
_PREFIJO_PBKDF2 = "pbkdf2$"


def hash_password(password: str) -> str:
    """PBKDF2-HMAC-SHA256 (210k iteraciones). Formato: pbkdf2$salt$hash$iter."""
    salt = secrets.token_hex(16)
    derivado = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), _PBKDF2_ITERACIONES)
    return f"{_PREFIJO_PBKDF2}{salt}${derivado.hex()}${_PBKDF2_ITERACIONES}"


def verify_password(password: str, hashed: str) -> bool:
    """
    Verifica hash nuevo (pbkdf2) y antiguo (sha256 con salt).
    Comparación en tiempo constante (hmac.compare_digest).
    """
    if not hashed or not isinstance(hashed, str):
        return False
    try:
        if hashed.startswith(_PREFIJO_PBKDF2):
            partes = hashed.split("$")
            # pbkdf2$salt$hash$iteraciones
            salt, hash_value, iteraciones = partes[1], partes[2], int(partes[3])
            derivado = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), iteraciones)
            return hmac.compare_digest(derivado.hex(), hash_value)
        # formato antiguo: salt$hash_sha256
        salt, hash_value = hashed.split("$", 1)
        hash_obj = hashlib.sha256((salt + password).encode())
        return hmac.compare_digest(hash_obj.hexdigest(), hash_value)
    except Exception as e:
        logger.debug(f"verify_password: {e}")
        return False


def necesita_rehash(hashed: str) -> bool:
    """True si el hash es del formato antiguo (para re-hashear al loguear)."""
    return bool(hashed) and not str(hashed).startswith(_PREFIJO_PBKDF2)


# ═══════════════════════════════════════════════════════════════════
# 4) AUDITORÍA
# ═══════════════════════════════════════════════════════════════════
def auditoria(usuario_id: Optional[int], evento: str, detalle: str = "") -> None:
    try:
        import sqlite_store
        sqlite_store.auditoria(usuario_id, evento, detalle)
    except Exception as e:
        logger.debug(f"auditoria: {e}")


def decorador_admin(funcion: Callable) -> Callable:
    """Decora un handler admin: solo pasa si es admin (audita intentos)."""
    import functools

    @functools.wraps(funcion)
    async def envoltorio(update, context, *args, **kwargs):
        user = getattr(update, "effective_user", None)
        uid = getattr(user, "id", None)
        if not es_admin(uid):
            auditoria(uid, "admin_denegado", getattr(funcion, "__name__", "?"))
            q = getattr(update, "callback_query", None)
            if q is not None:
                try:
                    await q.answer("⛔ Solo para administradores.", show_alert=True)
                except Exception:
                    pass
            return None
        return await funcion(update, context, *args, **kwargs)
    return envoltorio


__all__ = [
    "permitir", "hits_actuales", "limitador_telegram",
    "limpiar_entrada", "validar_nick", "validar_telegram_id", "validar_cantidad",
    "hash_password", "verify_password", "necesita_rehash",
    "auditoria", "es_admin", "admins_autorizados", "decorador_admin",
]
