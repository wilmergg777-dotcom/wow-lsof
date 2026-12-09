#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
🔘 CONFIGURACIÓN DE BOTONES POR UNIVERSO
- Permite activar/desactivar botones específicos en cada universo.
- Los botones desactivados muestran un mensaje de "no disponible".
- Por defecto, todos los botones están desactivados (false).
🔒 FIX: cargar_config y guardar_config ahora pasan universo_id explícito a load_json/save_json.
🔒 FIX: get_config_path usa UNIVERSOS_DIR de config (no ruta relativa manual).
🔒 FIX: toggle_boton verifica el guardado y valida el callback.
"""

import os
import logging

from database import load_json, save_json, get_current_universo
from config import UNIVERSOS_DIR

logger = logging.getLogger(__name__)

BOTONES_CONFIG_FILE = "botones_config.json"

# Lista de todos los botones que pueden ser gestionados
BOTONES_DISPONIBLES = {
    "menu_misiones_diarias": "📚 MISIONES GALÁCTICAS",
    "menu_misiones": "✈️ BASE DE FLOTA",
    "menu_guerra": "⚔️ WAR",
    "menu_razas": "☣️ RAZAS",
    "menu_facciones": "⚜️ FACCIONES",
    "menu_galaxia": "🌌 GALAXIA",
    "menu_luna": "🌙 IR A LA LUNA",
    "menu_banco": "🏦 BANCO",
    "mercado_principal": "💰 MERCADO NEGRO",
    "menu_recompensa_diaria": "🎁 REGALO DIARIO",
    "rifa_actualizar": "🎰 RIFA"
}

def get_config_path(universo_id: int = None) -> str:
    """Devuelve la ruta ABSOLUTA del archivo de configuración de botones para un universo.
    🔒 FIX: usa UNIVERSOS_DIR de config en lugar de ruta relativa manual."""
    if universo_id is None:
        universo_id = get_current_universo()

    try:
        universo_id = int(universo_id)
    except (ValueError, TypeError):
        logger.warning(f"⚠️ get_config_path: universo_id no válido '{universo_id}', usando 1")
        universo_id = 1

    universo_dir = os.path.join(UNIVERSOS_DIR, f"universo_{universo_id}", "data")
    os.makedirs(universo_dir, exist_ok=True)
    return os.path.join(universo_dir, BOTONES_CONFIG_FILE)

def cargar_config(universo_id: int = None) -> dict:
    """Carga la configuración de botones del universo.
    🔒 FIX: pasa universo_id explícito a load_json para que NO se pierda."""
    if universo_id is None:
        universo_id = get_current_universo()

    # 🔒 FIX: pasar solo el basename + universo_id explícito.
    # load_json usa os.path.basename(filename) y get_current_universo() si
    # no se le pasa universo_id. Aquí SÍ se lo pasamos, así que respeta
    # el universo solicitado independientemente del thread-local.
    config = load_json(BOTONES_CONFIG_FILE, {}, universo_id=universo_id)

    # Sanear: asegurar que todos los botones existan (por defecto false)
    # y que los valores sean booleanos
    if not isinstance(config, dict):
        config = {}
    for callback in BOTONES_DISPONIBLES.keys():
        if callback not in config:
            config[callback] = False
        elif not isinstance(config[callback], bool):
            # Convertir valores no booleanos a bool (por robustez)
            config[callback] = bool(config[callback])
    return config

def guardar_config(config: dict, universo_id: int = None) -> bool:
    """Guarda la configuración de botones del universo.
    🔒 FIX: pasa universo_id explícito a save_json para que NO se pierda."""
    if universo_id is None:
        universo_id = get_current_universo()
    return save_json(BOTONES_CONFIG_FILE, config, universo_id=universo_id)

def esta_activo(callback: str, universo_id: int = None) -> bool:
    """Devuelve True si el botón está activo en el universo."""
    config = cargar_config(universo_id)
    return config.get(callback, False)

def toggle_boton(callback: str, universo_id: int = None) -> bool:
    """Cambia el estado de un botón y devuelve el nuevo estado.
    🔒 FIX: valida el callback y verifica que el guardado haya tenido éxito."""
    if callback not in BOTONES_DISPONIBLES:
        logger.warning(f"⚠️ toggle_boton: callback '{callback}' no está en BOTONES_DISPONIBLES")
        return False

    config = cargar_config(universo_id)
    nuevo_estado = not config.get(callback, False)
    config[callback] = nuevo_estado

    # 🔒 FIX: verificar el retorno del guardado
    if not guardar_config(config, universo_id):
        logger.error(f"❌ toggle_boton: no se pudo guardar la config para '{callback}'")
        # Revertir el cambio en memoria (no afecta al archivo porque falló el guardado)
        return not nuevo_estado  # devolvemos el estado previo (no cambió realmente)
    return nuevo_estado

# ================= EXPORTAR =================
__all__ = [
    'BOTONES_CONFIG_FILE',
    'BOTONES_DISPONIBLES',
    'get_config_path',
    'cargar_config',
    'guardar_config',
    'esta_activo',
    'toggle_boton',
]
