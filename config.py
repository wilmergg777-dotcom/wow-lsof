#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Configuraciones centralizadas para el sistema de misiones.

Este módulo define TODAS las constantes usadas por el paquete `misiones`:
- Rutas de archivos JSON (persistencia por universo)
- Límites de colas y tiempos mínimos
- Probabilidades de expediciones
- Pesos de naves para puntos de guerra

🔒 NOTA: `PESOS_NAVES_GUERRA` está duplicado en `guerra.py`. Si cambias uno,
    cambia el otro para evitar divergencias. Idealmente, uno debería importar
    del otro (o moverlo a un `shared_config.py`).
"""

from typing import Dict, Final

# ================= ARCHIVOS (nombres relativos) =================
# Todos se guardan con `load_json(NOMBRE, ..., universo_id=X)`.
MISIONES_FLOTA_FILE: Final[str] = "misiones_flota.json"
BAJAS_FLOTA_FILE: Final[str] = "bajas_flota.json"
FLOTA_DESPLEGADA_FILE: Final[str] = "flota_desplegada.json"
FLOTA_ESTACIONADA_FILE: Final[str] = "flota_estacionada.json"
ESCOMBROS_FILE: Final[str] = "escombros.json"
INVITACIONES_SAC_FILE: Final[str] = "invitaciones_sac.json"
SAC_ACTIVOS_FILE: Final[str] = "sac_activos.json"
ATAQUES_HISTORIAL_FILE: Final[str] = "ataques_historial.json"
MISILES_HISTORIAL_FILE: Final[str] = "misiles_historial.json"

# ================= CONSTANTES DE MISIONES =================
MAX_COLA_SIZE_BASE: Final[int] = 3
TIEMPO_MINIMO_VUELO: Final[int] = 30  # segundos

# ================= TIEMPOS DE ESPIONAJE =================
TIEMPO_ESPIONAJE_IDA: Final[int] = 180     # 3 minutos de ida
TIEMPO_ESPIONAJE_VUELTA: Final[int] = 180  # 3 minutos de vuelta
TIEMPO_ESPIONAJE_TOTAL: Final[int] = 360   # 6 minutos total

# ================= LÍMITE DE ATAQUES CON NAVES =================
LIMITE_ATAQUES_24H: Final[int] = 6

# ================= LÍMITE DE MISILES =================
LIMITE_MISILES_24H: Final[int] = 1000

# ================= TIPOS DE MISIONES =================
TIPOS_MISION: Final[Dict[str, str]] = {
    "ataque": "⚔️ Ataque",
    "ataque_sac": "⚔️ Ataque SAC",
    "expedicion": "🛰️ Expedición",
    "espionaje": "🕵️ Espionaje",
    "transporte": "📦 Transporte",
    "transporte_interno": "📦 Transporte Interno",
    "despliegue": "🚀 Despliegue",
    "despliegue_defensivo": "🛡️ Despliegue Defensivo",
    "despliegue_interno": "🚀 Despliegue Interno"
}

# ================= PROBABILIDADES DE EXPEDICIONES =================
# 🔒 NOTA: la suma debe ser 1.0. Verificado abajo.
PROBABILIDADES_EXPEDICION: Final[Dict[str, float]] = {
    "explosion": 0.25,
    "ataque_pirata": 0.15,
    "perdidos": 0.20,
    "recursos": 0.20,
    "escombros": 0.15,
    "materia_oscura": 0.05
}

# ================= ANCHO DE ANIMACION =================
ANCHO_ANIMACION: Final[int] = 20

# ================= PESOS PARA PUNTOS DE GUERRA =================
# 🔒 ATENCIÓN: duplicado en guerra.py. Mantener sincronizados.
PESOS_NAVES_GUERRA: Final[Dict[str, int]] = {
    "cazador_ligero": 30,
    "cazador_pesado": 60,
    "crucero": 120,
    "nave_batalla": 240,
    "acorazado": 360,
    "destructor": 480,
    "ejecutor": 1500,
    "eclipse": 2500,
    "vengador": 3500,
    "leviatan": 5000,
    "aniquilador": 7000,
    "estrella_muerte": 12000,
    "abantar": 35000,
    "nave_carga_pequena": 18,
    "nave_carga_grande": 36,
    "reciclador": 48,
    "sonda_espionaje": 6,
    "satelite_solar": 12
}


# ================= VALIDACIÓN DE INTEGRIDAD =================
def _validar_config() -> None:
    """
    🔒 Ejecuta validaciones básicas al importar el módulo.
    Si algo está mal, se logea (no crashea la app).
    """
    import logging
    _log = logging.getLogger(__name__)

    # Validar que las probabilidades sumen 1.0 (±0.01 de tolerancia)
    suma = sum(PROBABILIDADES_EXPEDICION.values())
    if abs(suma - 1.0) > 0.01:
        _log.warning(
            f"⚠️ [config misiones] PROBABILIDADES_EXPEDICION suma {suma} "
            f"(esperado 1.0). Revisar."
        )

    # Validar tiempos positivos
    for nombre, valor in [
        ("MAX_COLA_SIZE_BASE", MAX_COLA_SIZE_BASE),
        ("TIEMPO_MINIMO_VUELO", TIEMPO_MINIMO_VUELO),
        ("TIEMPO_ESPIONAJE_IDA", TIEMPO_ESPIONAJE_IDA),
        ("TIEMPO_ESPIONAJE_VUELTA", TIEMPO_ESPIONAJE_VUELTA),
        ("LIMITE_ATAQUES_24H", LIMITE_ATAQUES_24H),
        ("LIMITE_MISILES_24H", LIMITE_MISILES_24H),
        ("ANCHO_ANIMACION", ANCHO_ANIMACION),
    ]:
        if not isinstance(valor, int) or valor <= 0:
            _log.warning(f"⚠️ [config misiones] {nombre} inválido: {valor}")


# Ejecutar validación al importar
_validar_config()


# ================= EXPORTAR =================
__all__ = [
    # Archivos
    "MISIONES_FLOTA_FILE",
    "BAJAS_FLOTA_FILE",
    "FLOTA_DESPLEGADA_FILE",
    "FLOTA_ESTACIONADA_FILE",
    "ESCOMBROS_FILE",
    "INVITACIONES_SAC_FILE",
    "SAC_ACTIVOS_FILE",
    "ATAQUES_HISTORIAL_FILE",
    "MISILES_HISTORIAL_FILE",
    # Constantes
    "MAX_COLA_SIZE_BASE",
    "TIEMPO_MINIMO_VUELO",
    # Espionaje
    "TIEMPO_ESPIONAJE_IDA",
    "TIEMPO_ESPIONAJE_VUELTA",
    "TIEMPO_ESPIONAJE_TOTAL",
    # Límites
    "LIMITE_ATAQUES_24H",
    "LIMITE_MISILES_24H",
    # Tipos y probabilidades
    "TIPOS_MISION",
    "PROBABILIDADES_EXPEDICION",
    # Visual
    "ANCHO_ANIMACION",
    # Guerra
    "PESOS_NAVES_GUERRA",
]


# ═══════════════════════════════════════════════════════════════════
# v7.33 — CONFIGURACIÓN GLOBAL QUE FALTABA
#   Múltiples módulos (database.py, auth_system.py, banco_principal.py,
#   baneo.py, botones_config.py, sync_manager.py…) importaban de config
#   nombres que NO estaban definidos → ImportError al arrancar.
#   Se definen ahora aquí, centralizados y leyendo de variables de entorno
#   cuando aplica (sin secretos hardcodeados).
# ═══════════════════════════════════════════════════════════════════
import os as _os

# ---------- Versión ----------
VERSION = "7.33"

# ---------- Rutas de datos (multi-universo) ----------
DATA_DIR = _os.environ.get("BOT_DATA_DIR", "data")
UNIVERSOS_DIR = _os.path.join(DATA_DIR, "universos")

# ---------- Administrador ----------
# ID de Telegram del dueño del bot. ANTES era un entero en el código;
# ahora se lee del entorno (sin secretos en el repo).
try:
    ADMIN_USER_ID = int(_os.environ.get("ADMIN_USER_ID", "0") or "0")
except ValueError:
    ADMIN_USER_ID = 0

# ---------- Sesiones ----------
DURACION_SESION_HORAS = int(_os.environ.get("DURACION_SESION_HORAS", "72") or "72")

# ---------- Recursos iniciales de una cuenta nueva ----------
# (iguales a los de login.py + campos norio/germanio de la paridad web v7.33)
RECURSOS_INICIALES = {
    "metal": 800,
    "cristal": 500,
    "deuterio": 0,
    "nxt20": 0,
    "energia": 0,
    "norio": 0,
    "germanio": 0,
}


class Config:
    """Configuración de entorno del bot (tokens y secretos por env)."""
    TOKEN = _os.environ.get("TOKEN") or _os.environ.get("BOT_TOKEN") or ""
    # alias compatibles
    BOT_TOKEN = TOKEN
    GITHUB_TOKEN = _os.environ.get("GITHUB_TOKEN") or _os.environ.get("GH_TOKEN") or ""
    GITHUB_REPO = _os.environ.get("GITHUB_REPO", "wilmergg777-dotcom/wow-lsof")
    GITHUB_BRANCH = _os.environ.get("GITHUB_BRANCH", "xnoavamensje")

    @classmethod
    def token_valido(cls) -> bool:
        return bool(cls.TOKEN)
