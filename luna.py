#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
🌙 SISTEMA DE LUNAS - ULTIMATE XNOVA
- Creación de lunas a partir de escombros de batalla (1% por 100k, tope 20%)
- Cada luna tiene sus propios recursos (Metal, Cristal, Deuterio) sin límite de almacenamiento
- NXT-20 y Materia Oscura son globales (compartidos con el planeta)
- Edificios exclusivos: Base Lunar, Phalanx, Salto Cuántico
- Flota y defensas propias (bases de datos separadas)
- Menú completo de luna (igual que el menú principal)
- Integración con misiones.py para transporte de recursos y misiones desde la luna
- Multi-universo: cada universo tiene sus propias lunas
📸 MODIFICADO: Menús con imágenes personalizadas
   - luna_select.jpg: selector de lunas (1)
   - luna_menu.jpg: menú principal de la luna (2)
   - luna_edificios.jpg: edificios de la luna (3)
   - luna_flota.jpg: flota de la luna (4)
   - luna_defensas.jpg: defensas de la luna (5)
   - luna_misiones.jpg: misiones desde la luna (6)
🔧 CORREGIDO: Separadores ajustados a 20 caracteres
🔒 FIX: safe_answer() para evitar crashes por "Query is too old"
🔒 FIX: API flexible en obtener_recursos_luna/guardar_recursos_luna/etc. para compatibilidad con mercado.py
         (acepta ambas firmas: (luna_id, universo_id) y (user_id, luna_id, universo_id))
🔒 FIX: parseo robusto de callbacks de construcción (edificio/nave/defensa con underscores)
🔒 FIX: obtener_lunas_usuario ya no muta el dict original
🔒 FIX: AuthSystem.obtener_username envuelto en try/except con fallback
🔒 FIX: import de login envuelto en try/except con fallback a auth_system
🔒 FIX: guards `if not query: return` en handlers de callback
"""

import os
import random
import logging
from pathlib import Path
from datetime import datetime, timedelta
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.error import BadRequest
from telegram.ext import ContextTypes, ConversationHandler, CallbackQueryHandler, CommandHandler, MessageHandler, filters

from log_config import setup_module_logger
logger = setup_module_logger(__name__)

# ========== IMPORTS CON FALLBACK ==========
# 🔒 FIX: intentar importar de login (retro-compat) y si falla, de auth_system
try:
    from login import AuthSystem, requiere_login, requiere_admin
except ImportError:
    try:
        from auth_system import requiere_login, requiere_admin
    except ImportError:
        # Último fallback: decoradores nulos
        def requiere_login(func):
            return func
        def requiere_admin(func):
            return func
    class _AuthSystemFallback:
        @staticmethod
        def obtener_username(user_id):
            try:
                from auth_system import obtener_username
                return obtener_username(user_id)
            except Exception:
                return f"Usuario_{user_id}"
    AuthSystem = _AuthSystemFallback
    logger.warning("⚠️ [luna] login.AuthSystem no disponible, usando fallback")

from database import load_json, save_json, set_current_universo, get_current_universo, clear_current_universo
from utils import abreviar_numero, formatear_tiempo_corto, barra_progreso_3c
from auth_system import es_admin_global, obtener_usuario_global, obtener_universos, obtener_universo, enviar_menu_con_foto

# ========== RUTAS DE IMÁGENES ==========
BASE_DIR = Path(__file__).resolve().parent
IMAGEN_LUNA_SELECT = os.path.join(BASE_DIR, "themas", "luna_select.jpg")
IMAGEN_LUNA_MENU = os.path.join(BASE_DIR, "themas", "luna_menu.jpg")
IMAGEN_LUNA_EDIFICIOS = os.path.join(BASE_DIR, "themas", "luna_edificios.jpg")
IMAGEN_LUNA_FLOTA = os.path.join(BASE_DIR, "themas", "luna_flota.jpg")
IMAGEN_LUNA_DEFENSAS = os.path.join(BASE_DIR, "themas", "luna_defensas.jpg")
IMAGEN_LUNA_MISIONES = os.path.join(BASE_DIR, "themas", "luna_misiones.jpg")

# ========== IMPORTAR MÓDULOS EXISTENTES ==========
from galaxia import (
    obtener_datos_galaxia,
    guardar_datos_galaxia,
    clave_coordenada,
    coordenada_ocupada,
    registrar_coordenada,
    obtener_planeta_principal,
    obtener_planetas_usuario,
    obtener_info_orbita,
    SISTEMAS_POR_GALAXIA,
    ORBITAS_POR_SISTEMA
)

# ========== CONSTANTES ==========
LUNA_FILE = "lunas.json"
FLOTA_LUNA_FILE = "flota_luna.json"
DEFENSA_LUNA_FILE = "defensa_luna.json"
COLAS_LUNA_FILE = "colas_luna.json"

# Probabilidad de creación de luna
PROB_BASE_POR_ESCOMBROS = 0.01  # 1% por cada 100k escombros
MAX_PROB_LUNA = 0.20           # 20% máximo

# Campos de la luna
CAMPOS_BASE_LUNA = 3
CAMPOS_POR_NIVEL_BASE_LUNAR = 3

# Costos de edificios (nivel 1)
COSTOS_BASE_LUNAR = {"metal": 2000, "cristal": 4000, "deuterio": 0}
COSTOS_PHALANX = {"metal": 20000, "cristal": 40000, "deuterio": 0}
COSTOS_SALTO_CUANTICO = {"metal": 50000, "cristal": 100000, "deuterio": 20000}

# Factores de crecimiento de costos
FACTOR_COSTO_BASE_LUNAR = 1.5
FACTOR_COSTO_PHALANX = 1.6
FACTOR_COSTO_SALTO = 1.7

# Tiempos base de construcción (segundos)
TIEMPO_BASE_LUNAR = 1800   # 30 minutos
TIEMPO_PHALANX = 3600      # 1 hora
TIEMPO_SALTO = 7200        # 2 horas


# ================= 🔒 HELPER: safe_answer =================

async def safe_answer(query, text=None, show_alert=False):
    """
    🔒 FIX: responde el callback_query de forma segura.
    Evita crashes por: Query is too old, query id invalid, already answered.
    """
    if not query:
        return False
    try:
        if text is not None:
            await query.answer(text=text, show_alert=show_alert)
        else:
            await query.answer()
        return True
    except BadRequest as e:
        s = str(e)
        if "Query is too old" in s or "query id is invalid" in s or "query is too old" in s.lower():
            logger.warning("⚠️ [luna] Query expirado, ignorando answer()")
            return False
        elif "already answered" in s.lower() or "query is already" in s.lower():
            logger.debug("ℹ️ [luna] Query ya respondido, ignorando answer()")
            return False
        else:
            logger.error(f"❌ [luna] Error al responder query: {e}")
            return False
    except Exception as e:
        logger.error(f"❌ [luna] Error inesperado al responder query: {e}")
        return False


# ================= 🔒 HELPER: obtener username seguro =================

def _obtener_username_seguro(user_id: int) -> str:
    """🔒 FIX: obtiene el username con fallbacks para no crashear."""
    try:
        # Intentar AuthSystem primero (compatibilidad)
        if hasattr(AuthSystem, 'obtener_username'):
            username = AuthSystem.obtener_username(user_id)
            if username:
                return username
    except Exception as e:
        logger.debug(f"AuthSystem.obtener_username falló: {e}")

    try:
        from auth_system import obtener_username as auth_obtener_username
        username = auth_obtener_username(user_id)
        if username:
            return username
    except Exception as e:
        logger.debug(f"auth_system.obtener_username falló: {e}")

    return f"Usuario_{user_id}"


# ================= 🔒 HELPER: parsear callbacks de construcción =================

def _parsear_callback_construccion(data: str, prefijo: str) -> tuple:
    """
    🔒 FIX: parsea callbacks donde el ID del ítem puede contener guiones bajos.
    
    Prefijo ej: "luna_construir_nave_"
    Data ej: "luna_construir_nave_cazador_ligero_luna_123_456"
    Retorna: (item_id, luna_id) → ("cazador_ligero", "luna_123_456")
    Retorna (None, None) si no se puede parsear.
    """
    if not data.startswith(prefijo):
        return None, None
    resto = data[len(prefijo):]
    # El luna_id SIEMPRE empieza con "luna_"
    idx = resto.rfind("_luna_")
    if idx == -1:
        # Intentar si empieza directamente con "luna_"
        if resto.startswith("luna_"):
            return None, resto
        return None, None
    item_id = resto[:idx]
    luna_id = resto[idx + 1:]  # skip el "_" inicial de "_luna_"
    return item_id, luna_id


# ================= FUNCIONES DE RUTAS =================

def get_universe_path(universo_id: int) -> str:
    """🌍 Obtiene la ruta de la carpeta data del universo"""
    from database import UNIVERSOS_DIR
    return os.path.join(UNIVERSOS_DIR, f"universo_{universo_id}", "data")

def get_luna_file_path(universo_id: int) -> str:
    """📁 Obtiene la ruta del archivo de lunas del universo"""
    return os.path.join(get_universe_path(universo_id), LUNA_FILE)

def get_flota_luna_file_path(universo_id: int) -> str:
    """📁 Obtiene la ruta del archivo de flota de lunas del universo"""
    return os.path.join(get_universe_path(universo_id), FLOTA_LUNA_FILE)

def get_defensa_luna_file_path(universo_id: int) -> str:
    """📁 Obtiene la ruta del archivo de defensas de lunas del universo"""
    return os.path.join(get_universe_path(universo_id), DEFENSA_LUNA_FILE)

def get_colas_luna_file_path(universo_id: int) -> str:
    """📁 Obtiene la ruta del archivo de colas de lunas del universo"""
    return os.path.join(get_universe_path(universo_id), COLAS_LUNA_FILE)

# ================= FUNCIONES DE DATOS =================

def inicializar_archivos_luna(universo_id: int):
    """📁 Inicializa los archivos de lunas para un universo"""
    os.makedirs(get_universe_path(universo_id), exist_ok=True)
    
    # lunas.json
    path = get_luna_file_path(universo_id)
    if not os.path.exists(path):
        save_json(LUNA_FILE, {}, universo_id=universo_id)
        logger.info(f"✅ Archivo de lunas inicializado para universo {universo_id}")
    
    # flota_luna.json
    path = get_flota_luna_file_path(universo_id)
    if not os.path.exists(path):
        save_json(FLOTA_LUNA_FILE, {}, universo_id=universo_id)
        logger.info(f"✅ Archivo de flota de lunas inicializado para universo {universo_id}")
    
    # defensa_luna.json
    path = get_defensa_luna_file_path(universo_id)
    if not os.path.exists(path):
        save_json(DEFENSA_LUNA_FILE, {}, universo_id=universo_id)
        logger.info(f"✅ Archivo de defensas de lunas inicializado para universo {universo_id}")
    
    # colas_luna.json
    path = get_colas_luna_file_path(universo_id)
    if not os.path.exists(path):
        save_json(COLAS_LUNA_FILE, {}, universo_id=universo_id)
        logger.info(f"✅ Archivo de colas de lunas inicializado para universo {universo_id}")

def obtener_lunas_usuario(user_id: int, universo_id: int = None) -> list:
    """🌙 Obtiene todas las lunas de un usuario en el universo"""
    if universo_id is None:
        universo_id = get_current_universo()
    data = load_json(LUNA_FILE, {}, universo_id=universo_id)
    lunas = []
    for luna_id, luna in data.items():
        if luna.get("usuario_id") == user_id:
            # 🔒 FIX: no mutar el dict original
            luna_copia = dict(luna)
            luna_copia["id"] = luna_id
            lunas.append(luna_copia)
    return lunas

def obtener_luna_por_coordenadas(galaxia: int, sistema: int, orbita: int, universo_id: int = None) -> dict:
    """🌙 Obtiene una luna por sus coordenadas"""
    if universo_id is None:
        universo_id = get_current_universo()
    data = load_json(LUNA_FILE, {}, universo_id=universo_id)
    for luna_id, luna in data.items():
        coords = luna.get("coordenadas", {})
        if (coords.get("galaxia") == galaxia and 
            coords.get("sistema") == sistema and 
            coords.get("orbita") == orbita):
            # 🔒 FIX: no mutar el dict original
            luna_copia = dict(luna)
            luna_copia["id"] = luna_id
            return luna_copia
    return None

def obtener_luna_por_id(luna_id: str, universo_id: int = None) -> dict:
    """🌙 Obtiene una luna por su ID"""
    if universo_id is None:
        universo_id = get_current_universo()
    data = load_json(LUNA_FILE, {}, universo_id=universo_id)
    luna = data.get(luna_id, {})
    if luna:
        # 🔒 FIX: no mutar el dict original
        luna_copia = dict(luna)
        luna_copia["id"] = luna_id
        return luna_copia
    return {}

def guardar_luna(luna_id: str, luna_data: dict, universo_id: int = None) -> bool:
    """💾 Guarda los datos de una luna"""
    if universo_id is None:
        universo_id = get_current_universo()
    data = load_json(LUNA_FILE, {}, universo_id=universo_id)
    # 🔒 FIX: no guardar la clave 'id' dentro del dict de la luna
    luna_a_guardar = {k: v for k, v in luna_data.items() if k != "id"}
    data[luna_id] = luna_a_guardar
    return save_json(LUNA_FILE, data, universo_id=universo_id)

def crear_luna(user_id: int, galaxia: int, sistema: int, orbita: int, universo_id: int = None) -> dict:
    """
    🌙 Crea una nueva luna en las coordenadas especificadas.
    Retorna la luna creada o None si ya existe una.
    """
    if universo_id is None:
        universo_id = get_current_universo()
    
    # Verificar que no haya ya una luna en esa coordenada
    if obtener_luna_por_coordenadas(galaxia, sistema, orbita, universo_id):
        logger.warning(f"⚠️ Ya existe una luna en {galaxia}:{sistema}:{orbita}")
        return None
    
    inicializar_archivos_luna(universo_id)
    
    # Generar ID único
    data = load_json(LUNA_FILE, {}, universo_id=universo_id)
    luna_id = f"luna_{int(datetime.now().timestamp())}_{random.randint(1000, 9999)}"
    
    ahora = datetime.now().isoformat()
    luna = {
        "usuario_id": user_id,
        "coordenadas": {
            "galaxia": galaxia,
            "sistema": sistema,
            "orbita": orbita
        },
        "recursos": {
            "metal": 0,
            "cristal": 0,
            "deuterio": 0
        },
        "edificios": {
            "base_lunar": 0,      # Nivel 0 = 3 campos base
            "phalanx": 0,
            "salto_cuantico": 0
        },
        "campos_usados": 0,
        "flota": {},              # Se guarda en flota_luna.json
        "defensas": {},           # Se guarda en defensa_luna.json
        "fecha_creacion": ahora,
        "ultima_actualizacion": ahora
    }
    
    data[luna_id] = luna
    save_json(LUNA_FILE, data, universo_id=universo_id)
    
    logger.info(f"🌙 Luna creada en {galaxia}:{sistema}:{orbita} para usuario {user_id} (universo {universo_id})")
    luna_resultado = dict(luna)
    luna_resultado["id"] = luna_id
    return luna_resultado

# ================= FUNCIONES DE RECURSOS DE LUNA (API FLEXIBLE) =================

def obtener_recursos_luna(*args, **kwargs) -> dict:
    """
    💰 Obtiene los recursos de una luna.
    
    🔒 FIX: acepta DOS firmas para compatibilidad:
    - obtener_recursos_luna(luna_id, universo_id=None)
    - obtener_recursos_luna(user_id, luna_id, universo_id=None)  # compat con mercado.py
    """
    universo_id = kwargs.get('universo_id')

    # Detectar patrón
    if len(args) >= 3:
        # (user_id, luna_id, universo_id)
        _, luna_id, universo_id = args[0], args[1], args[2]
    elif len(args) == 2:
        if isinstance(args[0], int):
            # (user_id, luna_id)
            _, luna_id = args
        else:
            # (luna_id, universo_id)
            luna_id, universo_id = args
    elif len(args) == 1:
        luna_id = args[0]
    else:
        return {"metal": 0, "cristal": 0, "deuterio": 0}

    luna = obtener_luna_por_id(luna_id, universo_id)
    if not luna:
        return {"metal": 0, "cristal": 0, "deuterio": 0}
    return luna.get("recursos", {"metal": 0, "cristal": 0, "deuterio": 0})


def guardar_recursos_luna(*args, **kwargs) -> bool:
    """
    💾 Guarda los recursos de una luna.
    
    🔒 FIX: acepta DOS firmas:
    - guardar_recursos_luna(luna_id, recursos, universo_id=None)
    - guardar_recursos_luna(user_id, luna_id, recursos, universo_id=None)  # compat con mercado.py
    """
    universo_id = kwargs.get('universo_id')

    if len(args) >= 4:
        # (user_id, luna_id, recursos, universo_id)
        _, luna_id, recursos, universo_id = args[0], args[1], args[2], args[3]
    elif len(args) == 3:
        if isinstance(args[0], int):
            # (user_id, luna_id, recursos)
            _, luna_id, recursos = args
        else:
            # (luna_id, recursos, universo_id)
            luna_id, recursos, universo_id = args
    elif len(args) == 2:
        luna_id, recursos = args
    else:
        return False

    luna = obtener_luna_por_id(luna_id, universo_id)
    if not luna:
        return False
    luna["recursos"] = recursos
    return guardar_luna(luna_id, luna, universo_id)


def obtener_edificios_luna(luna_id: str, universo_id: int = None) -> dict:
    """🏗️ Obtiene los niveles de edificios de una luna"""
    luna = obtener_luna_por_id(luna_id, universo_id)
    if not luna:
        return {"base_lunar": 0, "phalanx": 0, "salto_cuantico": 0}
    return luna.get("edificios", {"base_lunar": 0, "phalanx": 0, "salto_cuantico": 0})

def obtener_campos_luna(luna_id: str, universo_id: int = None) -> dict:
    """🌍 Obtiene los campos de una luna"""
    luna = obtener_luna_por_id(luna_id, universo_id)
    if not luna:
        return {"total": CAMPOS_BASE_LUNA, "usados": 0}
    
    nivel_base = luna.get("edificios", {}).get("base_lunar", 0)
    total = CAMPOS_BASE_LUNA + (nivel_base * CAMPOS_POR_NIVEL_BASE_LUNAR)
    usados = luna.get("campos_usados", 0)
    return {"total": total, "usados": usados}

def calcular_campos_usados_luna(luna_id: str, universo_id: int = None) -> int:
    """📊 Calcula los campos usados en una luna (edificios + defensas + flota?)"""
    # Por simplicidad, los campos se usan para edificios y defensas
    # En XNOVA, los edificios ocupan 1 campo cada uno, y las defensas no ocupan
    edificios = obtener_edificios_luna(luna_id, universo_id)
    usados = 0
    for nivel in edificios.values():
        if nivel > 0:
            usados += 1
    return usados

# ================= FUNCIONES DE FLOTA Y DEFENSA DE LUNA (API FLEXIBLE) =================

def obtener_flota_luna(*args, **kwargs) -> dict:
    """
    🚀 Obtiene la flota estacionada en una luna.
    
    🔒 FIX: acepta DOS firmas:
    - obtener_flota_luna(luna_id, universo_id=None)
    - obtener_flota_luna(user_id, luna_id, universo_id=None)  # compat con mercado.py
    """
    universo_id = kwargs.get('universo_id')

    if len(args) >= 3:
        _, luna_id, universo_id = args[0], args[1], args[2]
    elif len(args) == 2:
        if isinstance(args[0], int):
            _, luna_id = args
        else:
            luna_id, universo_id = args
    elif len(args) == 1:
        luna_id = args[0]
    else:
        return {}

    if universo_id is None:
        universo_id = get_current_universo()
    data = load_json(FLOTA_LUNA_FILE, {}, universo_id=universo_id)
    return data.get(luna_id, {})


def guardar_flota_luna(*args, **kwargs) -> bool:
    """
    💾 Guarda la flota de una luna.
    
    🔒 FIX: acepta DOS firmas:
    - guardar_flota_luna(luna_id, flota, universo_id=None)
    - guardar_flota_luna(user_id, luna_id, flota, universo_id=None)  # compat con mercado.py
    """
    universo_id = kwargs.get('universo_id')

    if len(args) >= 4:
        _, luna_id, flota, universo_id = args[0], args[1], args[2], args[3]
    elif len(args) == 3:
        if isinstance(args[0], int):
            _, luna_id, flota = args
        else:
            luna_id, flota, universo_id = args
    elif len(args) == 2:
        luna_id, flota = args
    else:
        return False

    if universo_id is None:
        universo_id = get_current_universo()
    data = load_json(FLOTA_LUNA_FILE, {}, universo_id=universo_id)
    data[luna_id] = flota
    return save_json(FLOTA_LUNA_FILE, data, universo_id=universo_id)


def obtener_defensas_luna(*args, **kwargs) -> dict:
    """
    🛡️ Obtiene las defensas de una luna.
    
    🔒 FIX: acepta DOS firmas:
    - obtener_defensas_luna(luna_id, universo_id=None)
    - obtener_defensas_luna(user_id, luna_id, universo_id=None)  # compat con mercado.py
    """
    universo_id = kwargs.get('universo_id')

    if len(args) >= 3:
        _, luna_id, universo_id = args[0], args[1], args[2]
    elif len(args) == 2:
        if isinstance(args[0], int):
            _, luna_id = args
        else:
            luna_id, universo_id = args
    elif len(args) == 1:
        luna_id = args[0]
    else:
        return {}

    if universo_id is None:
        universo_id = get_current_universo()
    data = load_json(DEFENSA_LUNA_FILE, {}, universo_id=universo_id)
    return data.get(luna_id, {})


def guardar_defensas_luna(*args, **kwargs) -> bool:
    """
    💾 Guarda las defensas de una luna.
    
    🔒 FIX: acepta DOS firmas:
    - guardar_defensas_luna(luna_id, defensas, universo_id=None)
    - guardar_defensas_luna(user_id, luna_id, defensas, universo_id=None)  # compat con mercado.py
    """
    universo_id = kwargs.get('universo_id')

    if len(args) >= 4:
        _, luna_id, defensas, universo_id = args[0], args[1], args[2], args[3]
    elif len(args) == 3:
        if isinstance(args[0], int):
            _, luna_id, defensas = args
        else:
            luna_id, defensas, universo_id = args
    elif len(args) == 2:
        luna_id, defensas = args
    else:
        return False

    if universo_id is None:
        universo_id = get_current_universo()
    data = load_json(DEFENSA_LUNA_FILE, {}, universo_id=universo_id)
    data[luna_id] = defensas
    return save_json(DEFENSA_LUNA_FILE, data, universo_id=universo_id)


# ================= SISTEMA DE COLAS PARA LUNA =================

def obtener_cola_luna(luna_id: str, universo_id: int = None) -> list:
    """📋 Obtiene la cola de construcción de una luna"""
    if universo_id is None:
        universo_id = get_current_universo()
    data = load_json(COLAS_LUNA_FILE, {}, universo_id=universo_id)
    return data.get(luna_id, [])

def guardar_cola_luna(luna_id: str, cola: list, universo_id: int = None) -> bool:
    """💾 Guarda la cola de construcción de una luna"""
    if universo_id is None:
        universo_id = get_current_universo()
    data = load_json(COLAS_LUNA_FILE, {}, universo_id=universo_id)
    data[luna_id] = cola
    return save_json(COLAS_LUNA_FILE, data, universo_id=universo_id)

def procesar_cola_luna(luna_id: str, universo_id: int = None) -> list:
    """⚙️ Procesa las construcciones completadas en la luna"""
    if universo_id is None:
        universo_id = get_current_universo()
    
    cola = obtener_cola_luna(luna_id, universo_id)
    if not cola:
        return []
    
    ahora = datetime.now()
    completados = []
    nueva_cola = []
    
    luna = obtener_luna_por_id(luna_id, universo_id)
    if not luna:
        return []
    
    for item in cola:
        try:
            fin = datetime.strptime(item["fin"], "%Y-%m-%d %H:%M:%S")
            if ahora >= fin:
                # Completar construcción
                edificio = item["edificio"]
                nuevo_nivel = item["nivel_objetivo"]
                
                # Actualizar nivel del edificio
                if "edificios" not in luna:
                    luna["edificios"] = {}
                luna["edificios"][edificio] = nuevo_nivel
                
                # 🔒 FIX: recalcular campos usados sin recursión problemática
                usados = 0
                for nivel in luna["edificios"].values():
                    if nivel > 0:
                        usados += 1
                luna["campos_usados"] = usados
                
                guardar_luna(luna_id, luna, universo_id)
                completados.append(item)
                logger.info(f"✅ Construcción completada en luna {luna_id}: {edificio} nivel {nuevo_nivel}")
            else:
                item["tiempo_restante"] = max(0, (fin - ahora).total_seconds())
                nueva_cola.append(item)
        except Exception as e:
            logger.error(f"❌ Error procesando cola de luna: {e}")
            nueva_cola.append(item)
    
    guardar_cola_luna(luna_id, nueva_cola, universo_id)
    return completados

def agregar_a_cola_luna(luna_id: str, edificio: str, nivel_objetivo: int, costo: dict, tiempo: int, universo_id: int = None) -> tuple:
    """➕ Agrega una construcción a la cola de la luna"""
    if universo_id is None:
        universo_id = get_current_universo()
    
    cola = obtener_cola_luna(luna_id, universo_id)
    if len(cola) >= 3:  # Máximo 3 construcciones en cola
        return False, "❌ Límite de 3 construcciones en cola alcanzado"
    
    ahora = datetime.now()
    fin = ahora + timedelta(seconds=tiempo)
    
    item = {
        "edificio": edificio,
        "nivel_objetivo": nivel_objetivo,
        "inicio": ahora.strftime("%Y-%m-%d %H:%M:%S"),
        "fin": fin.strftime("%Y-%m-%d %H:%M:%S"),
        "tiempo_total": tiempo,
        "tiempo_restante": tiempo,
        "costo": costo
    }
    
    cola.append(item)
    guardar_cola_luna(luna_id, cola, universo_id)
    return True, f"✅ Construcción añadida a la cola (finaliza {fin.strftime('%H:%M:%S')})"

# ================= CÁLCULOS DE EDIFICIOS =================

def calcular_costo_edificio_luna(edificio: str, nivel_actual: int) -> dict:
    """💰 Calcula el costo del siguiente nivel de un edificio de la luna"""
    if edificio == "base_lunar":
        base = COSTOS_BASE_LUNAR
        factor = FACTOR_COSTO_BASE_LUNAR
    elif edificio == "phalanx":
        base = COSTOS_PHALANX
        factor = FACTOR_COSTO_PHALANX
    elif edificio == "salto_cuantico":
        base = COSTOS_SALTO_CUANTICO
        factor = FACTOR_COSTO_SALTO
    else:
        return {}
    
    costo = {}
    for recurso, valor in base.items():
        if valor > 0:
            costo[recurso] = int(valor * (factor ** nivel_actual))
        else:
            costo[recurso] = 0
    return costo

def calcular_tiempo_edificio_luna(edificio: str, nivel_actual: int) -> int:
    """⏱️ Calcula el tiempo de construcción del siguiente nivel de un edificio de la luna"""
    if edificio == "base_lunar":
        base = TIEMPO_BASE_LUNAR
        factor = 1.3
    elif edificio == "phalanx":
        base = TIEMPO_PHALANX
        factor = 1.4
    elif edificio == "salto_cuantico":
        base = TIEMPO_SALTO
        factor = 1.5
    else:
        return 0
    
    return int(base * (factor ** nivel_actual))

def verificar_recursos_luna_suficientes(luna_id: str, costo: dict, universo_id: int = None) -> tuple:
    """💰 Verifica si la luna tiene recursos suficientes para el costo"""
    recursos = obtener_recursos_luna(luna_id, universo_id)
    faltantes = {}
    total_faltante = 0
    
    for recurso, cantidad in costo.items():
        if cantidad > 0:
            disponible = recursos.get(recurso, 0)
            if disponible < cantidad:
                faltantes[recurso] = cantidad - disponible
                total_faltante += cantidad - disponible
    
    if faltantes:
        return False, faltantes, total_faltante
    return True, {}, 0

def descontar_recursos_luna(luna_id: str, costo: dict, universo_id: int = None) -> bool:
    """💸 Descuenta recursos de la luna"""
    recursos = obtener_recursos_luna(luna_id, universo_id)
    for recurso, cantidad in costo.items():
        if cantidad > 0:
            recursos[recurso] = recursos.get(recurso, 0) - cantidad
    return guardar_recursos_luna(luna_id, recursos, universo_id)

# ================= FUNCIÓN DE CREACIÓN DE LUNA POR ESCOMBROS =================

def intentar_crear_luna_por_escombros(user_id: int, galaxia: int, sistema: int, orbita: int, escombros: dict, universo_id: int = None) -> dict:
    """
    🌙 Intenta crear una luna a partir de escombros.
    Retorna la luna creada o None si no se creó.
    """
    if universo_id is None:
        universo_id = get_current_universo()
    
    # Calcular total de escombros (Metal + Cristal)
    total_escombros = escombros.get("metal", 0) + escombros.get("cristal", 0)
    if total_escombros <= 0:
        return None
    
    # Calcular probabilidad: 1% por cada 100k escombros, tope 20%
    probabilidad = (total_escombros / 100000) * PROB_BASE_POR_ESCOMBROS
    probabilidad = min(probabilidad, MAX_PROB_LUNA)
    
    # Tirar dado
    if random.random() > probabilidad:
        logger.info(f"🎲 No se creó luna en {galaxia}:{sistema}:{orbita} (prob: {probabilidad*100:.1f}%)")
        return None
    
    # Crear la luna
    luna = crear_luna(user_id, galaxia, sistema, orbita, universo_id)
    if luna:
        logger.info(f"🌙 ¡LUNA CREADA! en {galaxia}:{sistema}:{orbita} (prob: {probabilidad*100:.1f}%)")
        return luna
    
    return None

# ================= MENÚ PRINCIPAL DE LA LUNA =================

@requiere_login
async def menu_luna_principal(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🌙 Menú principal de la luna"""
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)
    
    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id')
    if not universo_id:
        await enviar_menu_con_foto(
            update,
            "❌ No se pudo determinar el universo.",
            None,
            "HTML",
            IMAGEN_LUNA_SELECT
        )
        return
    
    old_universo = get_current_universo()
    set_current_universo(universo_id)
    
    try:
        # Obtener lunas del usuario
        lunas = obtener_lunas_usuario(user_id, universo_id)
        if not lunas:
            await enviar_menu_con_foto(
                update,
                "🌙 No tienes lunas.\n\n"
                "Las lunas se crean aleatoriamente a partir de los escombros de grandes batallas.\n"
                "¡Participa en combates para tener oportunidad de conseguir una!",
                [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal")]],
                "HTML",
                IMAGEN_LUNA_SELECT
            )
            return
        
        # Si tiene una sola luna, ir directamente a ella
        if len(lunas) == 1:
            luna_id = lunas[0].get("id")
            await mostrar_menu_luna(update, context, luna_id)
            return
        
        # Si tiene varias, mostrar selector
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"🌙 <b>SELECCIONAR LUNA</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"Tienes {len(lunas)} lunas:\n\n"
        )
        
        keyboard = []
        for luna in lunas:
            coords = luna.get("coordenadas", {})
            coords_str = f"{coords.get('galaxia', 1)}:{coords.get('sistema', 1)}:{coords.get('orbita', 1)}"
            keyboard.append([
                InlineKeyboardButton(
                    f"🌙 Luna {coords_str}",
                    callback_data=f"luna_selector_{luna.get('id')}"
                )
            ])
        
        keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal")])
        
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LUNA_SELECT)
    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()

async def mostrar_menu_luna(update: Update, context: ContextTypes.DEFAULT_TYPE, luna_id: str = None):
    """🌙 Muestra el menú de una luna específica"""
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)
    
    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id')
    if not universo_id:
        await enviar_menu_con_foto(
            update,
            "❌ No se pudo determinar el universo.",
            None,
            "HTML",
            IMAGEN_LUNA_MENU
        )
        return
    
    if not luna_id:
        # Si no se pasa luna_id, intentar obtener del callback
        data = query.data
        if data.startswith("luna_selector_"):
            luna_id = data.replace("luna_selector_", "")
        else:
            lunas = obtener_lunas_usuario(user_id, universo_id)
            if lunas:
                luna_id = lunas[0].get("id")
            else:
                await enviar_menu_con_foto(
                    update,
                    "❌ No tienes lunas.",
                    None,
                    "HTML",
                    IMAGEN_LUNA_MENU
                )
                return
    
    old_universo = get_current_universo()
    set_current_universo(universo_id)
    
    try:
        # Procesar colas pendientes
        procesar_cola_luna(luna_id, universo_id)
        
        luna = obtener_luna_por_id(luna_id, universo_id)
        if not luna:
            await enviar_menu_con_foto(
                update,
                "❌ Luna no encontrada.",
                None,
                "HTML",
                IMAGEN_LUNA_MENU
            )
            return
        
        # Guardar luna actual en contexto
        context.user_data['luna_actual'] = luna_id
        
        coords = luna.get("coordenadas", {})
        coords_str = f"{coords.get('galaxia', 1)}:{coords.get('sistema', 1)}:{coords.get('orbita', 1)}"
        recursos = obtener_recursos_luna(luna_id, universo_id)
        edificios = obtener_edificios_luna(luna_id, universo_id)
        campos = obtener_campos_luna(luna_id, universo_id)
        flota = obtener_flota_luna(luna_id, universo_id)
        defensas = obtener_defensas_luna(luna_id, universo_id)
        cola = obtener_cola_luna(luna_id, universo_id)
        
        # Recursos globales (NXT-20 y MO)
        from recursos import obtener_recursos_usuario
        recursos_globales = obtener_recursos_usuario(user_id, universo_id)
        nxt20 = recursos_globales.get("nxt20", 0)
        mo = recursos_globales.get("materia_oscura", 0)
        
        total_naves = sum(flota.values())
        total_defensas = sum(defensas.values())
        
        # 🔒 FIX: obtener username con fallback seguro
        username_tag = _obtener_username_seguro(user_id)
        
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"🌙 <b>BASE LUNAR</b> - {username_tag}\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"📍 Coordenadas: {coords_str}\n"
            f"📅 Creada: {luna.get('fecha_creacion', '')[:10]}\n\n"
            f"💰 <b>RECURSOS DE LA LUNA</b>\n"
            f"🔩 Metal: {abreviar_numero(recursos.get('metal', 0))}\n"
            f"💎 Cristal: {abreviar_numero(recursos.get('cristal', 0))}\n"
            f"🧪 Deuterio: {abreviar_numero(recursos.get('deuterio', 0))}\n\n"
            f"🪙 <b>RECURSOS GLOBALES</b>\n"
            f"🪙 NXT-20: {abreviar_numero(nxt20)}  🌑 MO: {abreviar_numero(mo)}\n\n"
            f"🏗️ <b>EDIFICIOS</b>\n"
            f"🌙 Base Lunar: Nv. {edificios.get('base_lunar', 0)} (Campos: {campos['usados']}/{campos['total']})\n"
            f"📡 Phalanx: Nv. {edificios.get('phalanx', 0)}\n"
            f"🌀 Salto Cuántico: Nv. {edificios.get('salto_cuantico', 0)}\n\n"
            f"🚀 <b>FLOTA ESTACIONADA</b>: {total_naves} naves\n"
            f"🛡️ <b>DEFENSAS</b>: {total_defensas} unidades\n"
        )
        
        if cola:
            mensaje += f"\n⏳ <b>EN CONSTRUCCIÓN:</b>\n"
            ahora = datetime.now()
            for idx, item in enumerate(cola[:2], 1):
                fin = datetime.strptime(item["fin"], "%Y-%m-%d %H:%M:%S")
                seg = max(0, (fin - ahora).total_seconds())
                progreso = item["tiempo_total"] - item["tiempo_restante"]
                barra = barra_progreso_3c(progreso, item["tiempo_total"])
                edificio = item["edificio"]
                niveles = {
                    "base_lunar": "🌙 Base Lunar",
                    "phalanx": "📡 Phalanx",
                    "salto_cuantico": "🌀 Salto Cuántico"
                }
                nombre = niveles.get(edificio, edificio)
                mensaje += f"   {idx}. {nombre} → Nv.{item['nivel_objetivo']} {barra} {formatear_tiempo_corto(int(seg))}\n"
        
        mensaje += f"\n🌀 ──────────────── 🌀"
        
        keyboard = [
            [InlineKeyboardButton("🏗️ EDIFICIOS", callback_data=f"luna_edificios_{luna_id}"),
             InlineKeyboardButton("🚀 BASE DE FLOTA", callback_data=f"luna_flota_{luna_id}")],
            [InlineKeyboardButton("🛡️ DEFENSAS", callback_data=f"luna_defensas_{luna_id}"),
             InlineKeyboardButton("📤 ENVIAR MISIONES", callback_data=f"luna_misiones_{luna_id}")],
            [InlineKeyboardButton("🏨 MOP", callback_data="menu_mop"),
             InlineKeyboardButton("🗽 OFICIALES", callback_data="menu_oficiales")],
            [InlineKeyboardButton("📚 MISIONES", callback_data="menu_misiones"),
             InlineKeyboardButton("⚔️ WAR", callback_data="menu_guerra")],
            [InlineKeyboardButton("🎎 ALIANZA", callback_data="menu_alianza"),
             InlineKeyboardButton("☣️ RAZAS", callback_data="menu_razas")],
            [InlineKeyboardButton("⚜️ FACCIONES", callback_data="menu_facciones"),
             InlineKeyboardButton("🏆 RANKING", callback_data="menu_puntuacion")],
            [InlineKeyboardButton("🌌 GALAXIA", callback_data="menu_galaxia"),
             InlineKeyboardButton("👤 MI CUENTA", callback_data="cuenta_menu")],
            [InlineKeyboardButton("◀️ VOLVER AL PLANETA", callback_data="menu_principal")]
        ]
        
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LUNA_MENU)
    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()

# ================= SUBMENÚ DE EDIFICIOS DE LA LUNA =================

@requiere_login
async def menu_edificios_luna(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🏗️ Menú de edificios de la luna"""
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)
    
    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id')
    luna_id = context.user_data.get('luna_actual')
    
    if not luna_id:
        await enviar_menu_con_foto(
            update,
            "❌ No hay luna seleccionada.",
            None,
            "HTML",
            IMAGEN_LUNA_EDIFICIOS
        )
        return
    
    old_universo = get_current_universo()
    set_current_universo(universo_id)
    
    try:
        procesar_cola_luna(luna_id, universo_id)
        
        luna = obtener_luna_por_id(luna_id, universo_id)
        if not luna:
            await enviar_menu_con_foto(
                update,
                "❌ Luna no encontrada.",
                None,
                "HTML",
                IMAGEN_LUNA_EDIFICIOS
            )
            return
        
        recursos = obtener_recursos_luna(luna_id, universo_id)
        edificios = obtener_edificios_luna(luna_id, universo_id)
        campos = obtener_campos_luna(luna_id, universo_id)
        cola = obtener_cola_luna(luna_id, universo_id)
        
        # Recursos globales
        from recursos import obtener_recursos_usuario
        recursos_globales = obtener_recursos_usuario(user_id, universo_id)
        nxt20 = recursos_globales.get("nxt20", 0)
        mo = recursos_globales.get("materia_oscura", 0)
        
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"🏗️ <b>EDIFICIOS DE LA LUNA</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"💰 Recursos Luna: 🔩 {abreviar_numero(recursos.get('metal', 0))}  💎 {abreviar_numero(recursos.get('cristal', 0))}  🧪 {abreviar_numero(recursos.get('deuterio', 0))}\n"
            f"🪙 Globales: NXT-20 {abreviar_numero(nxt20)}  |  MO {abreviar_numero(mo)}\n"
            f"📊 Campos: {campos['usados']}/{campos['total']}\n\n"
        )
        
        keyboard = []
        
        # Base Lunar
        nivel_base = edificios.get("base_lunar", 0)
        costo_base = calcular_costo_edificio_luna("base_lunar", nivel_base)
        tiempo_base = calcular_tiempo_edificio_luna("base_lunar", nivel_base)
        campos_total = CAMPOS_BASE_LUNA + ((nivel_base + 1) * CAMPOS_POR_NIVEL_BASE_LUNAR)
        
        mensaje += (
            f"🌙 <b>Base Lunar</b> (Nv. {nivel_base})\n"
            f"Campos: {campos['usados']}/{campos['total']} → {campos_total} (próximo nivel)\n"
            f"Coste: 🔩 {abreviar_numero(costo_base.get('metal', 0))}  💎 {abreviar_numero(costo_base.get('cristal', 0))}  🧪 {abreviar_numero(costo_base.get('deuterio', 0))}\n"
            f"⏱️ Tiempo: {formatear_tiempo_corto(tiempo_base)}\n"
        )
        
        if nivel_base < 50:
            puede = verificar_recursos_luna_suficientes(luna_id, costo_base, universo_id)
            if puede[0] and len(cola) < 3:
                keyboard.append([InlineKeyboardButton("🔨 CONSTRUIR", callback_data=f"luna_construir_base_lunar_{luna_id}")])
            else:
                razon = "sin recursos" if not puede[0] else "cola llena"
                keyboard.append([InlineKeyboardButton(f"🔒 {razon.upper()}", callback_data="noop")])
        else:
            keyboard.append([InlineKeyboardButton("🏆 NIVEL MAXIMO", callback_data="noop")])
        
        mensaje += f"\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        
        # Phalanx
        nivel_phalanx = edificios.get("phalanx", 0)
        costo_phalanx = calcular_costo_edificio_luna("phalanx", nivel_phalanx)
        tiempo_phalanx = calcular_tiempo_edificio_luna("phalanx", nivel_phalanx)
        alcance = nivel_phalanx * 5  # 5 sistemas por nivel
        
        mensaje += (
            f"📡 <b>Sensor Phalanx</b> (Nv. {nivel_phalanx})\n"
            f"Alcance: {alcance} sistemas\n"
            f"Coste: 🔩 {abreviar_numero(costo_phalanx.get('metal', 0))}  💎 {abreviar_numero(costo_phalanx.get('cristal', 0))}  🧪 {abreviar_numero(costo_phalanx.get('deuterio', 0))}\n"
            f"⏱️ Tiempo: {formatear_tiempo_corto(tiempo_phalanx)}\n"
        )
        
        if nivel_phalanx < 20:
            puede = verificar_recursos_luna_suficientes(luna_id, costo_phalanx, universo_id)
            if puede[0] and len(cola) < 3:
                keyboard.append([InlineKeyboardButton("🔨 CONSTRUIR", callback_data=f"luna_construir_phalanx_{luna_id}")])
            else:
                razon = "sin recursos" if not puede[0] else "cola llena"
                keyboard.append([InlineKeyboardButton(f"🔒 {razon.upper()}", callback_data="noop")])
        else:
            keyboard.append([InlineKeyboardButton("🏆 NIVEL MAXIMO", callback_data="noop")])
        
        mensaje += f"\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        
        # Salto Cuántico
        nivel_salto = edificios.get("salto_cuantico", 0)
        costo_salto = calcular_costo_edificio_luna("salto_cuantico", nivel_salto)
        tiempo_salto = calcular_tiempo_edificio_luna("salto_cuantico", nivel_salto)
        enfriamiento = max(5, 60 - (nivel_salto * 2))  # 60 minutos base, -2 por nivel
        
        mensaje += (
            f"🌀 <b>Salto Cuántico</b> (Nv. {nivel_salto})\n"
            f"Enfriamiento: {enfriamiento}m\n"
            f"Coste: 🔩 {abreviar_numero(costo_salto.get('metal', 0))}  💎 {abreviar_numero(costo_salto.get('cristal', 0))}  🧪 {abreviar_numero(costo_salto.get('deuterio', 0))}\n"
            f"⏱️ Tiempo: {formatear_tiempo_corto(tiempo_salto)}\n"
        )
        
        if nivel_salto < 20:
            puede = verificar_recursos_luna_suficientes(luna_id, costo_salto, universo_id)
            if puede[0] and len(cola) < 3:
                keyboard.append([InlineKeyboardButton("🔨 CONSTRUIR", callback_data=f"luna_construir_salto_cuantico_{luna_id}")])
            else:
                razon = "sin recursos" if not puede[0] else "cola llena"
                keyboard.append([InlineKeyboardButton(f"🔒 {razon.upper()}", callback_data="noop")])
        else:
            keyboard.append([InlineKeyboardButton("🏆 NIVEL MAXIMO", callback_data="noop")])
        
        mensaje += f"\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        
        if cola:
            mensaje += f"📋 <b>COLA:</b> {len(cola)}/3 construcciones\n"
        
        keyboard.append([InlineKeyboardButton("◀️ VOLVER A LA LUNA", callback_data=f"luna_volver_{luna_id}")])
        
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LUNA_EDIFICIOS)
    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()

@requiere_login
async def construir_edificio_luna(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🔨 Construye un edificio en la luna"""
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)
    
    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id')
    
    data = query.data
    # 🔒 FIX: parseo robusto (edificios con guión bajo como base_lunar, salto_cuantico)
    edificio, luna_id = _parsear_callback_construccion(data, "luna_construir_")
    
    if not edificio or not luna_id:
        logger.error(f"❌ [luna] No se pudo parsear callback: {data}")
        await enviar_menu_con_foto(
            update,
            "❌ Error al procesar la construcción.",
            None,
            "HTML",
            IMAGEN_LUNA_EDIFICIOS
        )
        return
    
    old_universo = get_current_universo()
    set_current_universo(universo_id)
    
    try:
        luna = obtener_luna_por_id(luna_id, universo_id)
        if not luna:
            await enviar_menu_con_foto(
                update,
                "❌ Luna no encontrada.",
                None,
                "HTML",
                IMAGEN_LUNA_EDIFICIOS
            )
            return
        
        edificios = obtener_edificios_luna(luna_id, universo_id)
        nivel_actual = edificios.get(edificio, 0)
        
        # Verificar nivel máximo
        max_niveles = {
            "base_lunar": 50,
            "phalanx": 20,
            "salto_cuantico": 20
        }
        if nivel_actual >= max_niveles.get(edificio, 50):
            await enviar_menu_con_foto(
                update,
                "🏆 Nivel máximo alcanzado.",
                None,
                "HTML",
                IMAGEN_LUNA_EDIFICIOS
            )
            return
        
        # Calcular costo y tiempo
        costo = calcular_costo_edificio_luna(edificio, nivel_actual)
        tiempo = calcular_tiempo_edificio_luna(edificio, nivel_actual)
        
        # Verificar recursos
        puede, faltantes, total_faltante = verificar_recursos_luna_suficientes(luna_id, costo, universo_id)
        if not puede:
            mensaje = f"❌ Recursos insuficientes.\n\nFaltan:\n"
            for recurso, cantidad in faltantes.items():
                icono = "🔩" if recurso == "metal" else "💎" if recurso == "cristal" else "🧪"
                mensaje += f"{icono} {recurso.capitalize()}: {abreviar_numero(cantidad)}\n"
            await enviar_menu_con_foto(update, mensaje, None, "HTML", IMAGEN_LUNA_EDIFICIOS)
            return
        
        # Verificar cola
        cola = obtener_cola_luna(luna_id, universo_id)
        if len(cola) >= 3:
            await enviar_menu_con_foto(
                update,
                "❌ Cola llena (máximo 3 construcciones).",
                None,
                "HTML",
                IMAGEN_LUNA_EDIFICIOS
            )
            return
        
        # Descontar recursos
        descontar_recursos_luna(luna_id, costo, universo_id)
        
        # Agregar a cola
        exito, msg = agregar_a_cola_luna(luna_id, edificio, nivel_actual + 1, costo, tiempo, universo_id)
        
        if exito:
            nombres = {
                "base_lunar": "🌙 Base Lunar",
                "phalanx": "📡 Phalanx",
                "salto_cuantico": "🌀 Salto Cuántico"
            }
            nombre = nombres.get(edificio, edificio)
            await enviar_menu_con_foto(
                update,
                f"✅ {nombre} en construcción.\n\n"
                f"{msg}\n\n"
                f"⏱️ Tiempo: {formatear_tiempo_corto(tiempo)}",
                [
                    [InlineKeyboardButton("📋 VER COLA", callback_data=f"luna_edificios_{luna_id}")],
                    [InlineKeyboardButton("◀️ VOLVER", callback_data=f"luna_volver_{luna_id}")]
                ],
                "HTML",
                IMAGEN_LUNA_EDIFICIOS
            )
        else:
            await enviar_menu_con_foto(update, f"❌ {msg}", None, "HTML", IMAGEN_LUNA_EDIFICIOS)
    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()

# ================= SUBMENÚ DE FLOTA DE LA LUNA =================

@requiere_login
async def menu_flota_luna(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🚀 Menú de flota de la luna"""
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)
    
    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id')
    luna_id = context.user_data.get('luna_actual')
    
    if not luna_id:
        await enviar_menu_con_foto(
            update,
            "❌ No hay luna seleccionada.",
            None,
            "HTML",
            IMAGEN_LUNA_FLOTA
        )
        return
    
    old_universo = get_current_universo()
    set_current_universo(universo_id)
    
    try:
        recursos = obtener_recursos_luna(luna_id, universo_id)
        flota = obtener_flota_luna(luna_id, universo_id)
        total_naves = sum(flota.values())
        
        # Recursos globales
        from recursos import obtener_recursos_usuario
        recursos_globales = obtener_recursos_usuario(user_id, universo_id)
        nxt20 = recursos_globales.get("nxt20", 0)
        mo = recursos_globales.get("materia_oscura", 0)
        
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"🚀 <b>BASE DE FLOTA - LUNA</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"💰 Recursos Luna: 🔩 {abreviar_numero(recursos.get('metal', 0))}  💎 {abreviar_numero(recursos.get('cristal', 0))}  🧪 {abreviar_numero(recursos.get('deuterio', 0))}\n"
            f"🪙 Globales: NXT-20 {abreviar_numero(nxt20)}  |  MO {abreviar_numero(mo)}\n\n"
            f"📊 <b>NAVES ESTACIONADAS</b>\n"
        )
        
        if total_naves == 0:
            mensaje += "📭 Ninguna nave\n\n"
        else:
            # Mostrar las naves (máximo 8 tipos)
            naves_mostradas = sorted(flota.items(), key=lambda x: -x[1])[:8]
            for nave, cantidad in naves_mostradas:
                # Intentar obtener el nombre de la nave desde CONFIG_NAVES
                try:
                    from flota import CONFIG_NAVES
                    config = CONFIG_NAVES.get(nave, {})
                    icono = config.get("icono", "🚀")
                    nombre = config.get("nombre", nave)
                except Exception:
                    icono = "🚀"
                    nombre = nave.replace("_", " ").title()
                mensaje += f"{icono} {nombre}: {abreviar_numero(cantidad)}\n"
            if len(flota) > 8:
                mensaje += f"... y {len(flota) - 8} tipos más\n"
            mensaje += "\n"
        
        mensaje += f"📋 <b>CONSTRUIR NAVES</b>\n"
        mensaje += f"(Los costes se descuentan de los recursos de la luna)\n\n"
        
        # Importar CONFIG_NAVES desde flota.py
        try:
            from flota import CONFIG_NAVES
            keyboard = []
            # Agrupar naves en filas de 2
            naves_list = list(CONFIG_NAVES.items())
            for i in range(0, len(naves_list), 2):
                fila = []
                for j in range(2):
                    if i + j < len(naves_list):
                        nave_id, config = naves_list[i + j]
                        icono = config.get("icono", "🚀")
                        nombre = config.get("nombre", nave_id)
                        fila.append(InlineKeyboardButton(
                            f"{icono} {nombre[:15]}",
                            callback_data=f"luna_construir_nave_{nave_id}_{luna_id}"
                        ))
                if fila:
                    keyboard.append(fila)
        except Exception as e:
            logger.error(f"Error cargando CONFIG_NAVES: {e}")
            keyboard = []
        
        keyboard.append([InlineKeyboardButton("◀️ VOLVER A LA LUNA", callback_data=f"luna_volver_{luna_id}")])
        
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LUNA_FLOTA)
    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()

@requiere_login
async def construir_nave_luna(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🚀 Construye una nave en la luna"""
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)
    
    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id')
    
    data = query.data
    # 🔒 FIX: parseo robusto (naves con guión bajo como cazador_ligero)
    nave_id, luna_id = _parsear_callback_construccion(data, "luna_construir_nave_")
    
    if not nave_id or not luna_id:
        logger.error(f"❌ [luna] No se pudo parsear callback nave: {data}")
        await enviar_menu_con_foto(
            update,
            "❌ Error al procesar la nave.",
            None,
            "HTML",
            IMAGEN_LUNA_FLOTA
        )
        return
    
    old_universo = get_current_universo()
    set_current_universo(universo_id)
    
    try:
        from flota import CONFIG_NAVES
        config = CONFIG_NAVES.get(nave_id, {})
        if not config:
            await enviar_menu_con_foto(
                update,
                "❌ Nave no encontrada.",
                None,
                "HTML",
                IMAGEN_LUNA_FLOTA
            )
            return
        
        costo = config.get("costo", {})
        tiempo_base = config.get("tiempo_base", 60)
        
        # Verificar recursos de la luna
        puede, faltantes, total_faltante = verificar_recursos_luna_suficientes(luna_id, costo, universo_id)
        if not puede:
            mensaje = f"❌ Recursos insuficientes para construir {config.get('nombre', nave_id)}.\n\nFaltan:\n"
            for recurso, cantidad in faltantes.items():
                icono = "🔩" if recurso == "metal" else "💎" if recurso == "cristal" else "🧪"
                mensaje += f"{icono} {recurso.capitalize()}: {abreviar_numero(cantidad)}\n"
            await enviar_menu_con_foto(update, mensaje, None, "HTML", IMAGEN_LUNA_FLOTA)
            return
        
        # Descontar recursos
        descontar_recursos_luna(luna_id, costo, universo_id)
        
        # Añadir la nave a la flota de la luna
        flota = obtener_flota_luna(luna_id, universo_id)
        flota[nave_id] = flota.get(nave_id, 0) + 1
        guardar_flota_luna(luna_id, flota, universo_id)
        
        nombre = config.get("nombre", nave_id)
        icono = config.get("icono", "🚀")
        
        await enviar_menu_con_foto(
            update,
            f"✅ {icono} <b>{nombre}</b> construida en la luna.\n\n"
            f"💰 Recursos descontados de la luna.\n"
            f"🚀 Nave añadida a la flota estacionada.",
            [
                [InlineKeyboardButton("🚀 VER FLOTA", callback_data=f"luna_flota_{luna_id}")],
                [InlineKeyboardButton("◀️ VOLVER", callback_data=f"luna_volver_{luna_id}")]
            ],
            "HTML",
            IMAGEN_LUNA_FLOTA
        )
    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()

# ================= SUBMENÚ DE DEFENSAS DE LA LUNA =================

@requiere_login
async def menu_defensas_luna(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🛡️ Menú de defensas de la luna"""
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)
    
    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id')
    luna_id = context.user_data.get('luna_actual')
    
    if not luna_id:
        await enviar_menu_con_foto(
            update,
            "❌ No hay luna seleccionada.",
            None,
            "HTML",
            IMAGEN_LUNA_DEFENSAS
        )
        return
    
    old_universo = get_current_universo()
    set_current_universo(universo_id)
    
    try:
        recursos = obtener_recursos_luna(luna_id, universo_id)
        defensas = obtener_defensas_luna(luna_id, universo_id)
        total_defensas = sum(defensas.values())
        
        # Recursos globales
        from recursos import obtener_recursos_usuario
        recursos_globales = obtener_recursos_usuario(user_id, universo_id)
        nxt20 = recursos_globales.get("nxt20", 0)
        mo = recursos_globales.get("materia_oscura", 0)
        
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"🛡️ <b>DEFENSAS DE LA LUNA</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"💰 Recursos Luna: 🔩 {abreviar_numero(recursos.get('metal', 0))}  💎 {abreviar_numero(recursos.get('cristal', 0))}  🧪 {abreviar_numero(recursos.get('deuterio', 0))}\n"
            f"🪙 Globales: NXT-20 {abreviar_numero(nxt20)}  |  MO {abreviar_numero(mo)}\n\n"
            f"📊 <b>DEFENSAS INSTALADAS</b>\n"
        )
        
        if total_defensas == 0:
            mensaje += "📭 Ninguna defensa\n\n"
        else:
            # Mostrar defensas (máximo 8 tipos)
            try:
                from defensa import CONFIG_DEFENSAS
                defensas_mostradas = sorted(defensas.items(), key=lambda x: -x[1])[:8]
                for def_id, cantidad in defensas_mostradas:
                    config = CONFIG_DEFENSAS.get(def_id, {})
                    icono = config.get("icono", "🛡️")
                    nombre = config.get("nombre", def_id)
                    mensaje += f"{icono} {nombre}: {abreviar_numero(cantidad)}\n"
                if len(defensas) > 8:
                    mensaje += f"... y {len(defensas) - 8} tipos más\n"
            except Exception:
                mensaje += f"📊 {total_defensas} unidades\n"
            mensaje += "\n"
        
        mensaje += f"📋 <b>CONSTRUIR DEFENSAS</b>\n"
        mensaje += f"(Los costes se descuentan de los recursos de la luna)\n\n"
        
        # Importar CONFIG_DEFENSAS desde defensa.py
        try:
            from defensa import CONFIG_DEFENSAS
            keyboard = []
            # Agrupar defensas en filas de 2
            def_list = list(CONFIG_DEFENSAS.items())
            for i in range(0, len(def_list), 2):
                fila = []
                for j in range(2):
                    if i + j < len(def_list):
                        def_id, config = def_list[i + j]
                        icono = config.get("icono", "🛡️")
                        nombre = config.get("nombre", def_id)
                        fila.append(InlineKeyboardButton(
                            f"{icono} {nombre[:15]}",
                            callback_data=f"luna_construir_defensa_{def_id}_{luna_id}"
                        ))
                if fila:
                    keyboard.append(fila)
        except Exception as e:
            logger.error(f"Error cargando CONFIG_DEFENSAS: {e}")
            keyboard = []
        
        keyboard.append([InlineKeyboardButton("◀️ VOLVER A LA LUNA", callback_data=f"luna_volver_{luna_id}")])
        
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LUNA_DEFENSAS)
    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()

@requiere_login
async def construir_defensa_luna(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🛡️ Construye una defensa en la luna"""
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)
    
    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id')
    
    data = query.data
    # 🔒 FIX: parseo robusto (defensas con guión bajo como lanza_misiles)
    def_id, luna_id = _parsear_callback_construccion(data, "luna_construir_defensa_")
    
    if not def_id or not luna_id:
        logger.error(f"❌ [luna] No se pudo parsear callback defensa: {data}")
        await enviar_menu_con_foto(
            update,
            "❌ Error al procesar la defensa.",
            None,
            "HTML",
            IMAGEN_LUNA_DEFENSAS
        )
        return
    
    old_universo = get_current_universo()
    set_current_universo(universo_id)
    
    try:
        from defensa import CONFIG_DEFENSAS
        config = CONFIG_DEFENSAS.get(def_id, {})
        if not config:
            await enviar_menu_con_foto(
                update,
                "❌ Defensa no encontrada.",
                None,
                "HTML",
                IMAGEN_LUNA_DEFENSAS
            )
            return
        
        costo = config.get("costo", {})
        
        # Verificar recursos de la luna
        puede, faltantes, total_faltante = verificar_recursos_luna_suficientes(luna_id, costo, universo_id)
        if not puede:
            mensaje = f"❌ Recursos insuficientes para construir {config.get('nombre', def_id)}.\n\nFaltan:\n"
            for recurso, cantidad in faltantes.items():
                icono = "🔩" if recurso == "metal" else "💎" if recurso == "cristal" else "🧪"
                mensaje += f"{icono} {recurso.capitalize()}: {abreviar_numero(cantidad)}\n"
            await enviar_menu_con_foto(update, mensaje, None, "HTML", IMAGEN_LUNA_DEFENSAS)
            return
        
        # Descontar recursos
        descontar_recursos_luna(luna_id, costo, universo_id)
        
        # Añadir la defensa a la luna
        defensas = obtener_defensas_luna(luna_id, universo_id)
        defensas[def_id] = defensas.get(def_id, 0) + 1
        guardar_defensas_luna(luna_id, defensas, universo_id)
        
        nombre = config.get("nombre", def_id)
        icono = config.get("icono", "🛡️")
        
        await enviar_menu_con_foto(
            update,
            f"✅ {icono} <b>{nombre}</b> construida en la luna.\n\n"
            f"💰 Recursos descontados de la luna.\n"
            f"🛡️ Defensa añadida a la luna.",
            [
                [InlineKeyboardButton("🛡️ VER DEFENSAS", callback_data=f"luna_defensas_{luna_id}")],
                [InlineKeyboardButton("◀️ VOLVER", callback_data=f"luna_volver_{luna_id}")]
            ],
            "HTML",
            IMAGEN_LUNA_DEFENSAS
        )
    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()

# ================= ENVÍO DE MISIONES DESDE LA LUNA =================

@requiere_login
async def menu_misiones_luna(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📤 Menú de envío de misiones desde la luna"""
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)
    
    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id')
    luna_id = context.user_data.get('luna_actual')
    
    if not luna_id:
        await enviar_menu_con_foto(
            update,
            "❌ No hay luna seleccionada.",
            None,
            "HTML",
            IMAGEN_LUNA_MISIONES
        )
        return
    
    old_universo = get_current_universo()
    set_current_universo(universo_id)
    
    try:
        # Obtener datos de la luna
        luna = obtener_luna_por_id(luna_id, universo_id)
        if not luna:
            await enviar_menu_con_foto(
                update,
                "❌ Luna no encontrada.",
                None,
                "HTML",
                IMAGEN_LUNA_MISIONES
            )
            return
        
        flota = obtener_flota_luna(luna_id, universo_id)
        total_naves = sum(flota.values())
        coords = luna.get("coordenadas", {})
        coords_str = f"{coords.get('galaxia', 1)}:{coords.get('sistema', 1)}:{coords.get('orbita', 1)}"
        
        # Recursos globales
        from recursos import obtener_recursos_usuario
        recursos_globales = obtener_recursos_usuario(user_id, universo_id)
        nxt20 = recursos_globales.get("nxt20", 0)
        mo = recursos_globales.get("materia_oscura", 0)
        
        # 🔒 FIX: obtener username con fallback
        username_tag = _obtener_username_seguro(user_id)
        
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"🚀 <b>COMANDO DE MISIONES - LUNA</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"📍 Origen: Luna ({coords_str})\n"
            f"👤 {username_tag}\n"
            f"🚀 Flota disponible: {total_naves} naves\n"
            f"🪙 NXT-20: {abreviar_numero(nxt20)}  |  MO: {abreviar_numero(mo)}\n\n"
            f"📋 <b>MISIONES DESDE LA LUNA</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
            f"Las misiones desde la luna funcionan igual que desde el planeta,\n"
            f"pero usando la flota estacionada en la luna como origen.\n\n"
            f"💡 Puedes atacar, transportar recursos o realizar expediciones.\n"
        )
        
        keyboard = [
            [InlineKeyboardButton("🚀 EXPEDICIÓN / ATAQUE / TRANSPORTE", callback_data=f"luna_mision_nueva_{luna_id}")],
            [InlineKeyboardButton("✈️ VER MIS FLOTAS EN VUELO", callback_data="mision_ver")],
            [InlineKeyboardButton("💀 HISTORIAL DE BAJAS", callback_data="mision_bajas")],
            [InlineKeyboardButton("◀️ VOLVER A LA LUNA", callback_data=f"luna_volver_{luna_id}")]
        ]
        
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LUNA_MISIONES)
    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()

@requiere_login
async def luna_mision_nueva(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🚀 Inicia una nueva misión desde la luna"""
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)
    
    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id')
    luna_id = context.user_data.get('luna_actual')
    
    if not luna_id:
        await enviar_menu_con_foto(
            update,
            "❌ No hay luna seleccionada.",
            None,
            "HTML",
            IMAGEN_LUNA_MISIONES
        )
        return
    
    # Guardar en contexto que el origen es la luna
    context.user_data['mision_origen_luna'] = luna_id
    
    # Redirigir al sistema de misiones existente (misiones.py)
    # Usamos el callback que inicia la expedición/ataque/transporte
    try:
        from misiones import mision_coordenadas_inicio
        return await mision_coordenadas_inicio(update, context)
    except ImportError as e:
        logger.error(f"❌ [luna] No se pudo importar mision_coordenadas_inicio: {e}")
        await enviar_menu_con_foto(
            update,
            "❌ Sistema de misiones no disponible.",
            None,
            "HTML",
            IMAGEN_LUNA_MISIONES
        )
        return
    except AttributeError as e:
        logger.error(f"❌ [luna] mision_coordenadas_inicio no existe: {e}")
        await enviar_menu_con_foto(
            update,
            "❌ Función de misiones no encontrada.",
            None,
            "HTML",
            IMAGEN_LUNA_MISIONES
        )
        return

# ================= FUNCIÓN PARA OBTENER ORIGEN DE MISIÓN =================

def obtener_origen_mision(user_id: int, context: ContextTypes.DEFAULT_TYPE, universo_id: int = None):
    """
    🔍 Determina si la misión se envía desde el planeta o desde una luna.
    Retorna: (tipo_origen, id_origen, coordenadas_origen)
    """
    if universo_id is None:
        universo_id = get_current_universo()
    
    luna_id = context.user_data.get('mision_origen_luna')
    if luna_id:
        luna = obtener_luna_por_id(luna_id, universo_id)
        if luna:
            coords = luna.get("coordenadas", {})
            return ("luna", luna_id, coords)
    
    # Si no hay luna en contexto, usar el planeta principal
    planeta = obtener_planeta_principal(user_id, universo_id)
    if planeta:
        coords = planeta.get("coordenadas", {})
        return ("planeta", user_id, coords)
    
    return (None, None, None)

# ================= VOLVER A LA LUNA =================

@requiere_login
async def luna_volver(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """◀️ Vuelve al menú de la luna"""
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)
    
    data = query.data
    luna_id = data.replace("luna_volver_", "")
    context.user_data['luna_actual'] = luna_id
    
    await mostrar_menu_luna(update, context, luna_id)

# ================= CALLBACK HANDLER PRINCIPAL =================

async def luna_callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🎯 Manejador de callbacks para el sistema de lunas"""
    query = update.callback_query
    if not query:
        return
    data = query.data
    
    logger.info(f"🌙 Luna callback: {data}")
    
    # Menú principal de la luna
    if data == "menu_luna":
        await menu_luna_principal(update, context)
    
    # Selector de luna
    elif data.startswith("luna_selector_"):
        luna_id = data.replace("luna_selector_", "")
        await mostrar_menu_luna(update, context, luna_id)
    
    # Volver a la luna
    elif data.startswith("luna_volver_"):
        await luna_volver(update, context)
    
    # Edificios
    elif data.startswith("luna_edificios_"):
        await menu_edificios_luna(update, context)
    
    elif data.startswith("luna_construir_base_lunar_") or \
         data.startswith("luna_construir_phalanx_") or \
         data.startswith("luna_construir_salto_cuantico_"):
        await construir_edificio_luna(update, context)
    
    # Flota
    elif data.startswith("luna_flota_"):
        await menu_flota_luna(update, context)
    
    elif data.startswith("luna_construir_nave_"):
        await construir_nave_luna(update, context)
    
    # Defensas
    elif data.startswith("luna_defensas_"):
        await menu_defensas_luna(update, context)
    
    elif data.startswith("luna_construir_defensa_"):
        await construir_defensa_luna(update, context)
    
    # Misiones desde la luna
    elif data.startswith("luna_misiones_"):
        await menu_misiones_luna(update, context)
    
    elif data.startswith("luna_mision_nueva_"):
        await luna_mision_nueva(update, context)
    
    # Fallback
    else:
        logger.warning(f"⚠️ Callback de luna no manejado: {data}")
        await safe_answer(query, "Opción no disponible", show_alert=True)

# ================= EXPORTAR =================

__all__ = [
    # Función principal de creación de luna
    'intentar_crear_luna_por_escombros',
    'obtener_luna_por_coordenadas',
    'obtener_lunas_usuario',
    'obtener_origen_mision',
    # Menús
    'menu_luna_principal',
    'luna_callback_handler',
    # Inicialización
    'inicializar_archivos_luna',
    # Datos
    'obtener_flota_luna',
    'guardar_flota_luna',
    'obtener_defensas_luna',
    'guardar_defensas_luna',
    'obtener_recursos_luna',
    'guardar_recursos_luna',
    'obtener_edificios_luna',
    'obtener_campos_luna',
    'obtener_luna_por_id',
    'crear_luna',
    'guardar_luna',
    # Helpers
    'safe_answer',
]
