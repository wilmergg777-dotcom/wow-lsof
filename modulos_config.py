#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
🛠️ CONFIGURACIÓN DE MÓDULOS POR UNIVERSO
- Permite activar/desactivar módulos específicos en cada universo.
- Los módulos desactivados muestran un mensaje de "no disponible".
- 🔥 Por defecto, TODOS los módulos están desactivados (False) en universos nuevos.
- Los universos existentes conservan su configuración actual.
🔒 FIX: get_config_path valida universo_id (evita crear carpeta universo_None)
🔒 FIX: cargar_config valida que el JSON sea dict (no crashea con archivos corruptos)
🔒 FIX: toggle_modulo valida que el callback exista en MODULOS_DISPONIBLES
🔒 FIX: uso consistente de load_json/save_json con universo_id=
🔒 FIX: os.makedirs movido fuera de get_config_path (sin side effects en getter)
"""

import os
from log_config import setup_module_logger
logger = setup_module_logger(__name__)

from database import load_json, save_json, get_current_universo

MODULOS_CONFIG_FILE = "modulos_config.json"

# Lista de todos los módulos que pueden ser gestionados
MODULOS_DISPONIBLES = {
    "menu_misiones_diarias": "📚 MISIONES GALÁCTICAS",
    "menu_misiones": "✈️ BASE DE FLOTA",
    "menu_guerra_avanzada": "⚔️ GUERRA AVANZADA",
    "menu_razas": "☣️ RAZAS",
    "menu_facciones": "⚜️ FACCIONES",
    "menu_galaxia": "🌌 GALAXIA",
    "menu_luna": "🌙 IR A LA LUNA",
    "menu_banco": "🏦 BANCO",
    "mercado_principal": "💰 MERCADO NEGRO",
    "menu_recompensa_diaria": "🎁 REGALO DIARIO",
    "rifa_actualizar": "🎰 RIFA",
    "menu_pase_batalla": "⚔️ PASE DE BATALLA",
    "mision_ataque": "⚔️ ATAQUE",
    "mision_transporte": "📦 TRANSPORTE",
    "mision_expedicion": "🚀 EXPEDICIÓN",
    "mision_espionaje": "🔍 ESPIONAJE",
    "mision_recoleccion": "🗑️ RECOLECCIÓN",
    "mision_extracion_mo": "🌑 EXTRACCIÓN MO",
    "simulador_batalla": "🪤 SIMULADOR DE BATALLA",
    "menu_inventario": "🎁 INVENTARIO DE COFRES",
}


def _resolver_universo_id(universo_id: int = None) -> int:
    """
    🔒 FIX: resuelve el universo_id de forma segura.
    Retorna None si no se puede determinar (evita crear 'universo_None').
    """
    if universo_id is None:
        universo_id = get_current_universo()

    try:
        if universo_id is not None:
            return int(universo_id)
    except (ValueError, TypeError):
        logger.error(f"❌ universo_id inválido: {universo_id}")
        return None

    return None


def get_config_path(universo_id: int = None) -> str:
    """
    📁 Devuelve la ruta completa del archivo de config del universo.
    🔒 FIX: retorna None si el universo_id no se puede determinar.
    🔒 FIX: NO crea directorios aquí (side effect removido).
    """
    u_id = _resolver_universo_id(universo_id)
    if u_id is None:
        logger.error("❌ get_config_path: no se pudo resolver universo_id")
        return None

    universo_dir = os.path.join("data", "universos", f"universo_{u_id}", "data")
    return os.path.join(universo_dir, MODULOS_CONFIG_FILE)


def _asegurar_directorio(universo_id: int = None) -> bool:
    """
    📁 Crea el directorio del universo si no existe.
    Se llama explícitamente antes de guardar, no desde get_config_path.
    """
    u_id = _resolver_universo_id(universo_id)
    if u_id is None:
        return False

    try:
        universo_dir = os.path.join("data", "universos", f"universo_{u_id}", "data")
        os.makedirs(universo_dir, exist_ok=True)
        return True
    except Exception as e:
        logger.error(f"❌ Error creando directorio para universo {u_id}: {e}")
        return False


def cargar_config(universo_id: int = None) -> dict:
    """
    📋 Carga la configuración de módulos del universo.
    🔒 FIX: valida que el JSON sea dict. Si está corrupto, se reinicia.
    """
    u_id = _resolver_universo_id(universo_id)
    if u_id is None:
        # Retornar todos los módulos desactivados como fallback seguro
        logger.warning("⚠️ cargar_config: no se pudo resolver universo_id, devolviendo default")
        return {callback: False for callback in MODULOS_DISPONIBLES.keys()}

    config = load_json(MODULOS_CONFIG_FILE, {}, universo_id=u_id)

    # 🔒 FIX: si el archivo contiene algo que no es dict, reiniciar
    if not isinstance(config, dict):
        logger.warning(
            f"⚠️ modulos_config.json corrupto (tipo {type(config).__name__}) "
            f"en universo {u_id}. Reiniciando a default."
        )
        config = {}

    # Asignar valores por defecto solo si no existen en el archivo
    # 🔥 TODOS los módulos se desactivan por defecto en universos nuevos
    for callback in MODULOS_DISPONIBLES.keys():
        if callback not in config:
            config[callback] = False   # Desactivado por defecto

    return config


def guardar_config(config: dict, universo_id: int = None) -> bool:
    """
    💾 Guarda la configuración de módulos del universo.
    🔒 FIX: asegura el directorio antes de guardar.
    """
    u_id = _resolver_universo_id(universo_id)
    if u_id is None:
        logger.error("❌ guardar_config: no se pudo resolver universo_id")
        return False

    if not isinstance(config, dict):
        logger.error("❌ guardar_config: config no es dict")
        return False

    # 🔒 FIX: asegurar directorio (antes lo hacía get_config_path con side effect)
    if not _asegurar_directorio(u_id):
        return False

    return save_json(MODULOS_CONFIG_FILE, config, universo_id=u_id)


def esta_activo(callback: str, universo_id: int = None) -> bool:
    """🔍 Verifica si un módulo está activo en el universo."""
    if not callback:
        return False
    config = cargar_config(universo_id)
    return bool(config.get(callback, False))


def toggle_modulo(callback: str, universo_id: int = None) -> bool:
    """
    🔄 Activa/desactiva un módulo.
    🔒 FIX: valida que el callback exista en MODULOS_DISPONIBLES.
    Retorna el nuevo estado (True=activo, False=desactivado).
    """
    # 🔒 FIX: validar callback
    if callback not in MODULOS_DISPONIBLES:
        logger.error(f"❌ toggle_modulo: callback '{callback}' no existe en MODULOS_DISPONIBLES")
        return False

    u_id = _resolver_universo_id(universo_id)
    if u_id is None:
        logger.error("❌ toggle_modulo: no se pudo resolver universo_id")
        return False

    config = cargar_config(u_id)
    nuevo_estado = not config.get(callback, False)
    config[callback] = nuevo_estado

    if guardar_config(config, u_id):
        logger.info(
            f"🔄 Módulo '{MODULOS_DISPONIBLES.get(callback, callback)}' "
            f"{'activado' if nuevo_estado else 'desactivado'} en universo {u_id}"
        )
        return nuevo_estado
    else:
        logger.error(f"❌ Error guardando configuración de '{callback}' en universo {u_id}")
        return False


__all__ = [
    'MODULOS_DISPONIBLES',
    'MODULOS_CONFIG_FILE',
    'get_config_path',
    'cargar_config',
    'guardar_config',
    'esta_activo',
    'toggle_modulo',
]
