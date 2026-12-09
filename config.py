# config.py
# -*- coding: utf-8 -*-
import os
import logging

_logger = logging.getLogger(__name__)

# ================= TOKEN DEL BOT =================
# 🔐 SEGURIDAD: El token NO debe estar hardcodeado en el código fuente.
# Cárgalo desde variable de entorno:
#     Linux/Mac:     export BOT_TOKEN="123456:ABC..."
#     Windows CMD:   set BOT_TOKEN=123456:ABC...
#     Windows PS:    $env:BOT_TOKEN="123456:ABC..."
# Si la variable no está definida, se usa el fallback SOLO para desarrollo local.
_FALLBACK_TOKEN = "7985985479:AAFlG5pRLnPHKO6Q29YNubwdyykK1DR4Po0"
TOKEN = os.environ.get("BOT_TOKEN", _FALLBACK_TOKEN)

if TOKEN == _FALLBACK_TOKEN:
    _logger.warning(
        "⚠️ Usando TOKEN hardcodeado (fallback). "
        "Por seguridad, define la variable de entorno BOT_TOKEN con un token renovado."
    )

# ================= ADMIN PRINCIPAL =================
ADMIN_USER_ID = 7470037078
ADMIN_USERNAME = "@Neith07"

# ================= VERSION =================
VERSION = "v3.5.8"

# ================= DIRECTORIOS =================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
UNIVERSOS_DIR = os.path.join(DATA_DIR, "universos")
LOG_DIR = os.path.join(BASE_DIR, "log")

# Crear directorios
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(UNIVERSOS_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)   # 🔒 FIX: se crea LOG_DIR

# ================= CONFIGURACION =================
MAX_UNIVERSOS = 10
DURACION_SESION_HORAS = 24

# ================= TIMEOUTS (para evitar errores de conexion) =================
REQUEST_TIMEOUT = 60
CONNECTION_TIMEOUT = 30
READ_TIMEOUT = 30

# Recursos iniciales
RECURSOS_INICIALES = {
    "metal": 800,
    "cristal": 500,
    "deuterio": 0,
    "nxt20": 0,
    "energia": 50
}

# ================= CLASE CONFIG PARA SINCRONIZACIÓN CON GITHUB =================
class Config:
    # Identidad
    VERSION = VERSION
    TOKEN = TOKEN
    ADMIN_USER_ID = ADMIN_USER_ID
    ADMIN_USERNAME = ADMIN_USERNAME

    # Rutas
    BASE_DIR = BASE_DIR
    DATA_DIR = DATA_DIR
    UNIVERSOS_DIR = UNIVERSOS_DIR
    DB_PATH = os.path.join(BASE_DIR, "bot.db")
    LOG_DIR = LOG_DIR

    # Logging
    LOG_LEVEL = "INFO"

    # Límites / configuración general
    MAX_UNIVERSOS = MAX_UNIVERSOS
    DURACION_SESION_HORAS = DURACION_SESION_HORAS

    # Timeouts
    REQUEST_TIMEOUT = REQUEST_TIMEOUT
    CONNECTION_TIMEOUT = CONNECTION_TIMEOUT
    READ_TIMEOUT = READ_TIMEOUT

    # Recursos iniciales
    RECURSOS_INICIALES = RECURSOS_INICIALES

# ================= EXPORTAR =================
__all__ = [
    "TOKEN",
    "ADMIN_USER_ID",
    "ADMIN_USERNAME",
    "VERSION",
    "BASE_DIR",
    "DATA_DIR",
    "UNIVERSOS_DIR",
    "LOG_DIR",
    "MAX_UNIVERSOS",
    "DURACION_SESION_HORAS",
    "REQUEST_TIMEOUT",
    "CONNECTION_TIMEOUT",
    "READ_TIMEOUT",
    "RECURSOS_INICIALES",
    "Config",
]
