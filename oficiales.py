#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
👑 SISTEMA DE OFICIALES - ULTIMATE XNOVA v3.0.0
✅ MULTI-UNIVERSO: Cada universo tiene sus propios oficiales
✅ MISIONES DIARIAS: actualiza progreso de "oficiales_mejorados"
✅ RAZAS Y FACCIONES: muestra todos los bonus de raza/faccion en la interfaz
✅ 15 OFICIALES TOTALES (8 nuevos): Constructor, Almacenista, Defensor, Espía, Destructor, General, Conquistador, Descubridor
✅ REQUISITOS ACTUALIZADOS: +4 niveles a todos los requisitos
✅ JERARQUÍA DE DESBLOQUEO: progresión lógica de oficiales
📸 TODOS LOS MENÚS CON IMAGEN (oficiales.jpg)
🔧 SEPARADORES UNIFICADOS (20 caracteres)
🔒 FIX: _safe_edit_oficiales reescrito correctamente (antes usaba type(query).edit_message_text)
🔒 FIX: safe_answer robusto con BadRequest específico
🔒 FIX: query.answer() de oficial_subir_nivel protegido
🔒 FIX: oficial_callback_handler valida callback_query + @requiere_login
🔒 FIX: obtener_materia_oscura / descontar_materia_oscura validan dict
===============================================
"""

import os
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, ConversationHandler, CallbackQueryHandler, MessageHandler, filters, CommandHandler
from telegram.error import BadRequest

from log_config import setup_module_logger
logger = setup_module_logger(__name__)

from auth_system import (
    requiere_login,
    obtener_username,
    enviar_menu_con_foto
)
from database import load_json, save_json, set_current_universo, get_current_universo, clear_current_universo
from utils import abreviar_numero

# ========== 📋 IMPORTAR MISIONES DIARIAS ==========
try:
    from misiones_diarias import actualizar_progreso_por_accion
    MISIONES_DIARIAS_DISPONIBLE = True
except ImportError:
    MISIONES_DIARIAS_DISPONIBLE = False
    def actualizar_progreso_por_accion(*args, **kwargs):
        pass

# ========== 🌍 IMPORTAR RAZAS Y FACCIONES ==========
try:
    from razas_facciones import (
        obtener_factor_produccion,
        obtener_factor_ataque,
        obtener_factor_defensa,
        obtener_factor_investigacion,
        obtener_factor_velocidad,
        obtener_factor_escudo
    )
    RAZAS_FACCIONES_DISPONIBLE = True
except ImportError:
    RAZAS_FACCIONES_DISPONIBLE = False
    def obtener_factor_produccion(*args, **kwargs):
        return 1.0
    def obtener_factor_ataque(*args, **kwargs):
        return 1.0
    def obtener_factor_defensa(*args, **kwargs):
        return 1.0
    def obtener_factor_investigacion(*args, **kwargs):
        return 1.0
    def obtener_factor_velocidad(*args, **kwargs):
        return 1.0
    def obtener_factor_escudo(*args, **kwargs):
        return 1.0

# ================= CONSTANTES =================
DATA_DIR = "data"
OFICIALES_FILE = "oficiales.json"
RECURSOS_FILE = "recursos.json"

# Estados para ConversationHandler
SELECCIONAR_CANTIDAD = range(1)


# ================= 🔒 HELPER: safe_answer robusto =================

async def safe_answer(query, text=None, show_alert=False):
    """Responde el callback_query de forma segura (evita crash por 'Query is too old').
    🔒 FIX: envuelve query.answer() en try/except con manejo específico de BadRequest."""
    if not query:
        return False
    try:
        await query.answer(text, show_alert=show_alert)
        return True
    except BadRequest as e:
        s = str(e)
        if "Query is too old" in s or "query id is invalid" in s or "query is too old" in s.lower():
            logger.warning("⚠️ [oficiales] Query expirado, ignorando answer()")
            return False
        elif "already answered" in s.lower() or "query is already" in s.lower():
            logger.debug("ℹ️ [oficiales] Query ya respondido, ignorando answer()")
            return False
        else:
            logger.error(f"❌ [oficiales] Error BadRequest al responder query: {e}")
            return False
    except Exception as e:
        logger.error(f"❌ [oficiales] Error inesperado al responder query: {e}")
        return False


# ================= 🔒 HELPER: edición segura (foto O texto) =================

async def _safe_edit_oficiales(query, text=None, **kwargs):
    """
    Edita un mensaje sin fallar si tiene foto. Cae a edit_message_caption.
    🔒 FIX: implementación correcta. Antes usaba `type(query).edit_message_text(query, ...)`
    que es una forma frágil e incorrecta de llamar al método.
    Retorna True si se editó, False si falló.
    """
    if not query:
        return False

    # Intento 1: editar como texto
    try:
        await query.edit_message_text(text=text, **kwargs)
        return True
    except BadRequest as e:
        s = str(e).lower()

        # Caso 1: el mensaje tiene foto (no tiene texto) → editar caption
        if "no text in the message to edit" in s or "there is no text in the message" in s:
            cap_kwargs = {}
            for k in ("parse_mode", "reply_markup", "disable_notification"):
                if k in kwargs and kwargs[k] is not None:
                    cap_kwargs[k] = kwargs[k]
            try:
                await query.edit_message_caption(caption=text, **cap_kwargs)
                return True
            except Exception as e2:
                logger.error(f"❌ [oficiales] Error al editar caption: {e2}")
                return False

        # Caso 2: el mensaje no cambió
        elif "message is not modified" in s:
            logger.debug("ℹ️ [oficiales] Mensaje sin cambios, no se editó.")
            return True

        # Caso 3: query expirado
        elif "query is too old" in s or "query id is invalid" in s:
            logger.warning(f"⚠️ [oficiales] Query expirado al editar: {e}")
            return False

        # Otros BadRequest
        else:
            logger.error(f"❌ [oficiales] BadRequest al editar: {e}")
            return False
    except Exception as e:
        logger.error(f"❌ [oficiales] Error inesperado al editar: {e}")
        return False


# ================= CONFIGURACION DE OFICIALES =================

OFICIALES_CONFIG = {
    # ================= OFICIALES PRINCIPALES (EXISTENTES) =================
    "comandante": {
        "nombre": "👑 Comandante",
        "descripcion": "Expande la cola de construccion permitiendo mas edificios en cola.",
        "nivel_maximo": 54,  # +4
        "base": {"slots_edificios": 2},
        "progresion": {"cada": 8, "bonus": "+1 slot de edificios"},
        "costo_base": 1000,
        "costo_por_nivel": 500,
        "icono": "👑",
        "color": "#FFD700",
        "orden": 1,
        "requisitos": {"almirante": 5}  # +4
    },
    "tecnocrata": {
        "nombre": "🔬 Tecnocrata",
        "descripcion": "Aumenta espionaje y reduce tiempo de investigacion.",
        "nivel_maximo": 54,  # +4
        "base": {"espionaje": 2, "investigacion": -25},
        "progresion": {"cada": 1, "bonus": "-5% tiempo de investigacion"},
        "costo_base": 800,
        "costo_por_nivel": 400,
        "icono": "🔬",
        "color": "#00FFFF",
        "orden": 2,
        "requisitos": {}
    },
    "ingeniero": {
        "nombre": "⚙️ Ingeniero",
        "descripcion": "Reduce perdidas de defensa y aumenta energia.",
        "nivel_maximo": 54,  # +4
        "base": {"defensa": -50, "energia": 10},
        "progresion": {"cada": 1, "bonus": "-15% perdidas de defensa, +4% energia"},
        "costo_base": 1200,
        "costo_por_nivel": 600,
        "icono": "⚙️",
        "color": "#FFA500",
        "orden": 3,
        "requisitos": {"geologo": 14}  # +4
    },
    "geologo": {
        "nombre": "⛏️ Geologo",
        "descripcion": "Aumenta la produccion de todas las minas.",
        "nivel_maximo": 54,  # +4
        "base": {"produccion_minas": 10},
        "progresion": None,
        "costo_base": 1500,
        "costo_por_nivel": 750,
        "icono": "⛏️",
        "color": "#8B4513",
        "orden": 4,
        "requisitos": {}
    },
    "almirante": {
        "nombre": "⚓ Almirante",
        "descripcion": "Aumenta slots de flota y muestra informacion detallada.",
        "nivel_maximo": 54,  # +4
        "base": {"slots_flota": 2},
        "progresion": {"cada": 6, "bonus": "+1 slot de flota"},
        "costo_base": 2000,
        "costo_por_nivel": 1000,
        "icono": "⚓",
        "color": "#000080",
        "orden": 5,
        "requisitos": {"geologo": 14}  # +4
    },
    "protector": {
        "nombre": "🛡️ Protector",
        "descripcion": "Oficial unico que desbloquea la Cupula Planetaria.",
        "nivel_maximo": 5,  # +4 (antes 1)
        "requisitos": {
            "comandante": 24,  # +4
            "tecnocrata": 14,  # +4
            "ingeniero": 11,   # +4
            "almirante": 19    # +4
        },
        "bonificaciones": ["Acceso a la Cupula Planetaria"],
        "costo_base": 50000,
        "costo_por_nivel": 25000,
        "icono": "🛡️",
        "color": "#FF1493",
        "orden": 14
    },

    # ================= 🆕 NUEVOS OFICIALES =================
    "constructor": {
        "nombre": "🏗️ Constructor",
        "descripcion": "Reduce el tiempo de construccion de edificios en 2% por nivel.",
        "nivel_maximo": 14,  # +4
        "base": {"tiempo_edificios": 0},
        "progresion": {"cada": 1, "bonus": "-2% tiempo de construccion de edificios"},
        "costo_base": 500,
        "costo_por_nivel": 250,
        "icono": "🏗️",
        "color": "#FF6B35",
        "orden": 6,
        "requisitos": {"ingeniero": 5}  # +4
    },
    "cientifico": {
        "nombre": "🔬 Cientifico",
        "descripcion": "Aumenta la velocidad de investigacion en 5% por nivel.",
        "nivel_maximo": 24,  # +4 (antes 20)
        "base": {"velocidad_investigacion": 0},
        "progresion": {"cada": 1, "bonus": "+5% velocidad de investigacion"},
        "costo_base": 600,
        "costo_por_nivel": 300,
        "icono": "🔬",
        "color": "#00CED1",
        "orden": 7,
        "requisitos": {"constructor": 4}  # +4
    },
    "almacenista": {
        "nombre": "📦 Almacenista",
        "descripcion": "Aumenta la capacidad de almacenamiento de recursos en 10% por nivel.",
        "nivel_maximo": 14,  # +4
        "base": {"capacidad_almacen": 0},
        "progresion": {"cada": 1, "bonus": "+10% capacidad de almacenamiento"},
        "costo_base": 400,
        "costo_por_nivel": 200,
        "icono": "📦",
        "color": "#DAA520",
        "orden": 8,
        "requisitos": {"ingeniero": 6}  # +4
    },
    "defensor": {
        "nombre": "🛡️ Defensor",
        "descripcion": "Aumenta la efectividad de defensas planetarias en 5% por nivel.",
        "nivel_maximo": 24,  # +4
        "base": {"defensa_planetaria": 0},
        "progresion": {"cada": 1, "bonus": "+5% defensa planetaria"},
        "costo_base": 700,
        "costo_por_nivel": 350,
        "icono": "🛡️",
        "color": "#4169E1",
        "orden": 9,
        "requisitos": {"constructor": 6}  # +4
    },
    "espia": {
        "nombre": "🕵️ Espía",
        "descripcion": "Aumenta la efectividad de espionaje en 10% por nivel.",
        "nivel_maximo": 14,  # +4
        "base": {"espionaje_efectividad": 0},
        "progresion": {"cada": 1, "bonus": "+10% efectividad de espionaje"},
        "costo_base": 500,
        "costo_por_nivel": 250,
        "icono": "🕵️",
        "color": "#2F4F4F",
        "orden": 10,
        "requisitos": {"tecnocrata": 5}  # +4
    },
    "destructor": {
        "nombre": "💥 Destructor",
        "descripcion": "Aumenta el daño de todas las armas en 5% por nivel.",
        "nivel_maximo": 24,  # +4
        "base": {"dano_armas": 0},
        "progresion": {"cada": 1, "bonus": "+5% daño de armas"},
        "costo_base": 800,
        "costo_por_nivel": 400,
        "icono": "💥",
        "color": "#DC143C",
        "orden": 11,
        "requisitos": {"comandante": 6}  # +4
    },
    "general": {
        "nombre": "⚔️ General",
        "descripcion": "Aumenta el ataque de todas las naves en 5% por nivel.",
        "nivel_maximo": 24,  # +4
        "base": {"ataque_naves": 0},
        "progresion": {"cada": 1, "bonus": "+5% ataque de naves"},
        "costo_base": 900,
        "costo_por_nivel": 450,
        "icono": "⚔️",
        "color": "#8B0000",
        "orden": 12,
        "requisitos": {"destructor": 6}  # +4
    },
    "conquistador": {
        "nombre": "🏆 Conquistador",
        "descripcion": "Aumenta el botin de guerra en 10% por nivel.",
        "nivel_maximo": 14,  # +4
        "base": {"botin_guerra": 0},
        "progresion": {"cada": 1, "bonus": "+10% botin de guerra"},
        "costo_base": 1000,
        "costo_por_nivel": 500,
        "icono": "🏆",
        "color": "#FFD700",
        "orden": 13,
        "requisitos": {"general": 6}  # +4
    },
    "descubridor": {
        "nombre": "🚀 Descubridor",
        "descripcion": "Aumenta los recursos obtenidos en expediciones en 10% por nivel.",
        "nivel_maximo": 14,  # +4
        "base": {"recursos_expedicion": 0},
        "progresion": {"cada": 1, "bonus": "+10% recursos en expediciones"},
        "costo_base": 600,
        "costo_por_nivel": 300,
        "icono": "🚀",
        "color": "#00FF7F",
        "orden": 15,
        "requisitos": {"cientifico": 7}  # +4
    }
}

# ================= FUNCIONES DE DATOS (CON MULTI-UNIVERSO) =================

def inicializar_oficiales(user_id: int, universo_id: int = None) -> dict:
    """🆕 Inicializa los datos de oficiales para un usuario en un universo"""
    if universo_id is None:
        universo_id = get_current_universo()
    
    user_id_str = str(user_id)
    oficiales_data = load_json(OFICIALES_FILE, {}, universo_id=universo_id)
    
    if not isinstance(oficiales_data, dict):
        oficiales_data = {}
    
    if user_id_str not in oficiales_data:
        ahora = datetime.now().isoformat()
        oficiales_data[user_id_str] = {
            "comandante": {"nivel": 0, "activo": True},
            "tecnocrata": {"nivel": 0, "activo": True},
            "ingeniero": {"nivel": 0, "activo": True},
            "geologo": {"nivel": 0, "activo": True},
            "almirante": {"nivel": 0, "activo": True},
            "protector": {"nivel": 0, "activo": False, "desbloqueado": False},
            # 🆕 NUEVOS OFICIALES
            "constructor": {"nivel": 0, "activo": False, "desbloqueado": False},
            "cientifico": {"nivel": 0, "activo": False, "desbloqueado": False},
            "almacenista": {"nivel": 0, "activo": False, "desbloqueado": False},
            "defensor": {"nivel": 0, "activo": False, "desbloqueado": False},
            "espia": {"nivel": 0, "activo": False, "desbloqueado": False},
            "destructor": {"nivel": 0, "activo": False, "desbloqueado": False},
            "general": {"nivel": 0, "activo": False, "desbloqueado": False},
            "conquistador": {"nivel": 0, "activo": False, "desbloqueado": False},
            "descubridor": {"nivel": 0, "activo": False, "desbloqueado": False},
            "ultima_actualizacion": ahora
        }
        save_json(OFICIALES_FILE, oficiales_data, universo_id=universo_id)
        logger.info(f"✅ Oficiales inicializados para usuario {user_id} en universo {universo_id}")
    
    return oficiales_data[user_id_str]

def obtener_oficiales_usuario(user_id: int, universo_id: int = None) -> dict:
    """📋 Obtiene los datos de oficiales de un usuario en un universo"""
    if universo_id is None:
        universo_id = get_current_universo()
    
    user_id_str = str(user_id)
    oficiales_data = load_json(OFICIALES_FILE, {}, universo_id=universo_id)
    
    if not isinstance(oficiales_data, dict):
        oficiales_data = {}
    
    if user_id_str not in oficiales_data:
        return inicializar_oficiales(user_id, universo_id)
    
    data = oficiales_data[user_id_str]
    if not isinstance(data, dict):
        return inicializar_oficiales(user_id, universo_id)
    
    return data

def guardar_oficiales_usuario(user_id: int, datos: dict, universo_id: int = None) -> bool:
    """💾 Guarda los datos de oficiales de un usuario en un universo"""
    if universo_id is None:
        universo_id = get_current_universo()
    
    user_id_str = str(user_id)
    oficiales_data = load_json(OFICIALES_FILE, {}, universo_id=universo_id)
    if not isinstance(oficiales_data, dict):
        oficiales_data = {}
    datos["ultima_actualizacion"] = datetime.now().isoformat()
    oficiales_data[user_id_str] = datos
    return save_json(OFICIALES_FILE, oficiales_data, universo_id=universo_id)

def obtener_materia_oscura(user_id: int, universo_id: int = None) -> int:
    """🌑 Obtiene la materia oscura del usuario en un universo.
    🔒 FIX: valida que el valor sea dict antes de .get()."""
    if universo_id is None:
        universo_id = get_current_universo()
    
    recursos_data = load_json(RECURSOS_FILE, {}, universo_id=universo_id)
    if not isinstance(recursos_data, dict):
        return 0
    user_data = recursos_data.get(str(user_id), {})
    if not isinstance(user_data, dict):
        return 0
    try:
        return int(user_data.get("materia_oscura", 0))
    except (ValueError, TypeError):
        return 0

def descontar_materia_oscura(user_id: int, cantidad: int, universo_id: int = None) -> bool:
    """💸 Descuenta materia oscura del usuario en un universo.
    🔒 FIX: valida que el valor sea dict antes de .get()."""
    if universo_id is None:
        universo_id = get_current_universo()
    
    user_id_str = str(user_id)
    recursos_data = load_json(RECURSOS_FILE, {}, universo_id=universo_id)
    
    if not isinstance(recursos_data, dict):
        return False
    
    if user_id_str not in recursos_data:
        return False
    
    if not isinstance(recursos_data[user_id_str], dict):
        return False
    
    actual = recursos_data[user_id_str].get("materia_oscura", 0)
    try:
        actual = int(actual)
    except (ValueError, TypeError):
        actual = 0
    
    if actual < cantidad:
        return False
    
    recursos_data[user_id_str]["materia_oscura"] = actual - cantidad
    return save_json(RECURSOS_FILE, recursos_data, universo_id=universo_id)

# ================= FUNCIONES DE CALCULO =================

def calcular_bonificaciones(oficial: str, nivel: int) -> dict:
    """
    📊 Calcula las bonificaciones de un oficial segun su nivel
    """
    if oficial == "comandante":
        slots_base = OFICIALES_CONFIG["comandante"]["base"]["slots_edificios"]
        slots_extra = nivel // 8
        return {
            "slots_edificios": slots_base + slots_extra,
            "descripcion": f"+{slots_extra} slots (c/8 niveles)"
        }
    
    elif oficial == "tecnocrata":
        espionaje_base = OFICIALES_CONFIG["tecnocrata"]["base"]["espionaje"]
        investigacion_base = OFICIALES_CONFIG["tecnocrata"]["base"]["investigacion"]
        investigacion_extra = -5 * nivel
        
        return {
            "espionaje": espionaje_base,
            "investigacion": investigacion_base + investigacion_extra,
            "descripcion": f"-{abs(investigacion_extra)}% investigacion"
        }
    
    elif oficial == "ingeniero":
        defensa_base = OFICIALES_CONFIG["ingeniero"]["base"]["defensa"]
        energia_base = OFICIALES_CONFIG["ingeniero"]["base"]["energia"]
        
        defensa_extra = -15 * nivel
        energia_extra = 4 * nivel
        
        return {
            "defensa": defensa_base + defensa_extra,
            "energia": energia_base + energia_extra,
            "descripcion": f"-{abs(defensa_extra)}% defensa, +{energia_extra}% energia"
        }
    
    elif oficial == "geologo":
        return {
            "produccion_minas": OFICIALES_CONFIG["geologo"]["base"]["produccion_minas"],
            "descripcion": f"+10% produccion de minas (fijo)"
        }
    
    elif oficial == "almirante":
        slots_base = OFICIALES_CONFIG["almirante"]["base"]["slots_flota"]
        slots_extra = nivel // 6
        
        return {
            "slots_flota": slots_base + slots_extra,
            "descripcion": f"+{slots_extra} slots flota (c/6 niveles)"
        }
    
    elif oficial == "constructor":
        reduccion = nivel * 2
        return {
            "tiempo_edificios": reduccion,
            "descripcion": f"-{reduccion}% tiempo de edificios"
        }
    
    elif oficial == "cientifico":
        velocidad = nivel * 5
        return {
            "velocidad_investigacion": velocidad,
            "descripcion": f"+{velocidad}% velocidad de investigacion"
        }
    
    elif oficial == "almacenista":
        capacidad = nivel * 10
        return {
            "capacidad_almacen": capacidad,
            "descripcion": f"+{capacidad}% capacidad de almacenamiento"
        }
    
    elif oficial == "defensor":
        defensa = nivel * 5
        return {
            "defensa_planetaria": defensa,
            "descripcion": f"+{defensa}% defensa planetaria"
        }
    
    elif oficial == "espia":
        efectividad = nivel * 10
        return {
            "espionaje_efectividad": efectividad,
            "descripcion": f"+{efectividad}% efectividad de espionaje"
        }
    
    elif oficial == "destructor":
        dano = nivel * 5
        return {
            "dano_armas": dano,
            "descripcion": f"+{dano}% daño de armas"
        }
    
    elif oficial == "general":
        ataque = nivel * 5
        return {
            "ataque_naves": ataque,
            "descripcion": f"+{ataque}% ataque de naves"
        }
    
    elif oficial == "conquistador":
        botin = nivel * 10
        return {
            "botin_guerra": botin,
            "descripcion": f"+{botin}% botin de guerra"
        }
    
    elif oficial == "descubridor":
        recursos = nivel * 10
        return {
            "recursos_expedicion": recursos,
            "descripcion": f"+{recursos}% recursos en expediciones"
        }
    
    elif oficial == "protector":
        if nivel >= 1:
            return {
                "cupula_planetaria": True,
                "descripcion": "Cupula Planetaria desbloqueada"
            }
        else:
            return {
                "cupula_planetaria": False,
                "descripcion": "Oficial no activo"
            }
    
    return {}

def calcular_bonificaciones_totales(usuario_data: dict) -> dict:
    """
    🔥 Calcula TODAS las bonificaciones de un usuario
    """
    bonificaciones_totales = {
        "slots_edificios": 0,
        "slots_flota": 0,
        "investigacion": 0,
        "defensa": 0,
        "energia": 0,
        "produccion_minas": 0,
        "espionaje": 0,
        "cupula_planetaria": False,
        "tiempo_edificios": 0,
        "velocidad_investigacion": 0,
        "capacidad_almacen": 0,
        "defensa_planetaria": 0,
        "espionaje_efectividad": 0,
        "dano_armas": 0,
        "ataque_naves": 0,
        "botin_guerra": 0,
        "recursos_expedicion": 0
    }
    
    if not isinstance(usuario_data, dict):
        return bonificaciones_totales
    
    for oficial, data in usuario_data.items():
        if oficial in ["ultima_actualizacion"]:
            continue
        
        if isinstance(data, dict):
            nivel = data.get("nivel", 0)
            activo = data.get("activo", True)
        else:
            continue
        
        if not activo or nivel <= 0:
            continue
        
        bonos = calcular_bonificaciones(oficial, nivel)
        
        if oficial == "comandante":
            bonificaciones_totales["slots_edificios"] += bonos.get("slots_edificios", 0)
        
        elif oficial == "tecnocrata":
            bonificaciones_totales["espionaje"] += bonos.get("espionaje", 0)
            bonificaciones_totales["investigacion"] += bonos.get("investigacion", 0)
        
        elif oficial == "ingeniero":
            bonificaciones_totales["defensa"] += bonos.get("defensa", 0)
            bonificaciones_totales["energia"] += bonos.get("energia", 0)
        
        elif oficial == "geologo":
            bonificaciones_totales["produccion_minas"] += bonos.get("produccion_minas", 0)
        
        elif oficial == "almirante":
            bonificaciones_totales["slots_flota"] += bonos.get("slots_flota", 0)
        
        elif oficial == "protector" and nivel >= 1:
            bonificaciones_totales["cupula_planetaria"] = True
        
        elif oficial == "constructor":
            bonificaciones_totales["tiempo_edificios"] += bonos.get("tiempo_edificios", 0)
        
        elif oficial == "cientifico":
            bonificaciones_totales["velocidad_investigacion"] += bonos.get("velocidad_investigacion", 0)
        
        elif oficial == "almacenista":
            bonificaciones_totales["capacidad_almacen"] += bonos.get("capacidad_almacen", 0)
        
        elif oficial == "defensor":
            bonificaciones_totales["defensa_planetaria"] += bonos.get("defensa_planetaria", 0)
        
        elif oficial == "espia":
            bonificaciones_totales["espionaje_efectividad"] += bonos.get("espionaje_efectividad", 0)
        
        elif oficial == "destructor":
            bonificaciones_totales["dano_armas"] += bonos.get("dano_armas", 0)
        
        elif oficial == "general":
            bonificaciones_totales["ataque_naves"] += bonos.get("ataque_naves", 0)
        
        elif oficial == "conquistador":
            bonificaciones_totales["botin_guerra"] += bonos.get("botin_guerra", 0)
        
        elif oficial == "descubridor":
            bonificaciones_totales["recursos_expedicion"] += bonos.get("recursos_expedicion", 0)
    
    return bonificaciones_totales

def formatear_bonificaciones_oficiales(bonos: dict) -> str:
    """
    📝 Formatea las bonificaciones para mostrarlas en el menu principal
    """
    partes = []
    
    if bonos.get("slots_edificios", 0) > 2:
        partes.append(f"👑+{bonos['slots_edificios']-2} slots")
    
    if bonos.get("slots_flota", 0) > 2:
        partes.append(f"⚓+{bonos['slots_flota']-2} slots")
    
    if bonos.get("investigacion", 0) < 0:
        partes.append(f"🔬-{abs(bonos['investigacion'])}%")
    
    if bonos.get("defensa", 0) < 0:
        partes.append(f"⚙️-{abs(bonos['defensa'])}%")
    
    if bonos.get("energia", 0) > 0:
        partes.append(f"⚡+{bonos['energia']}%")
    
    if bonos.get("produccion_minas", 0) > 0:
        partes.append(f"⛏️+{bonos['produccion_minas']}%")
    
    if bonos.get("cupula_planetaria", False):
        partes.append(f"🛡️Cupula")
    
    if bonos.get("tiempo_edificios", 0) > 0:
        partes.append(f"🏗️-{bonos['tiempo_edificios']}%")
    
    if bonos.get("velocidad_investigacion", 0) > 0:
        partes.append(f"🔬+{bonos['velocidad_investigacion']}%")
    
    if bonos.get("capacidad_almacen", 0) > 0:
        partes.append(f"📦+{bonos['capacidad_almacen']}%")
    
    if bonos.get("defensa_planetaria", 0) > 0:
        partes.append(f"🛡️+{bonos['defensa_planetaria']}%")
    
    if bonos.get("espionaje_efectividad", 0) > 0:
        partes.append(f"🕵️+{bonos['espionaje_efectividad']}%")
    
    if bonos.get("dano_armas", 0) > 0:
        partes.append(f"💥+{bonos['dano_armas']}%")
    
    if bonos.get("ataque_naves", 0) > 0:
        partes.append(f"⚔️+{bonos['ataque_naves']}%")
    
    if bonos.get("botin_guerra", 0) > 0:
        partes.append(f"🏆+{bonos['botin_guerra']}%")
    
    if bonos.get("recursos_expedicion", 0) > 0:
        partes.append(f"🚀+{bonos['recursos_expedicion']}%")
    
    if not partes:
        return ""
    
    return " | ".join(partes)

def calcular_costo_oficial(oficial_id: str, nivel_actual: int) -> int:
    """💰 Calcula el costo en materia oscura para subir de nivel"""
    config = OFICIALES_CONFIG.get(oficial_id, {})
    if not config:
        return 0
    
    costo_base = config.get("costo_base", 1000)
    costo_por_nivel = config.get("costo_por_nivel", 500)
    
    return costo_base + (nivel_actual * costo_por_nivel)

def puede_desbloquear_oficial(usuario_data: dict, oficial_id: str) -> tuple:
    """
    🔒 Verifica si puede desbloquear un oficial
    Returns: (bool, dict) - Puede desbloquear y requisitos faltantes
    """
    config = OFICIALES_CONFIG.get(oficial_id, {})
    requisitos = config.get("requisitos", {})
    
    if not requisitos:
        return True, {}
    
    faltantes = {}
    
    for req_oficial, req_nivel in requisitos.items():
        data = usuario_data.get(req_oficial, {}) if isinstance(usuario_data, dict) else {}
        if isinstance(data, dict):
            nivel_actual = data.get("nivel", 0)
        else:
            nivel_actual = 0
        
        if nivel_actual < req_nivel:
            faltantes[req_oficial] = req_nivel - nivel_actual
    
    puede = len(faltantes) == 0
    return puede, faltantes

def esta_desbloqueado(usuario_data: dict, oficial_id: str) -> bool:
    """🔓 Verifica si un oficial ya fue desbloqueado"""
    data = usuario_data.get(oficial_id, {}) if isinstance(usuario_data, dict) else {}
    if isinstance(data, dict):
        return data.get("desbloqueado", False)
    return False

# ================= FUNCIONES DE MENU =================

def barra_progreso(actual: int, maximo: int, longitud: int = 10) -> str:
    """📊 Genera barra de progreso [██████░░░░]"""
    if maximo <= 0:
        return "[" + "░" * longitud + "]"
    llenos = int((actual / maximo) * longitud)
    return "[" + "█" * llenos + "░" * (longitud - llenos) + "]"

# ================= 🌍 FUNCIONES DE FACTORES DE RAZA =================

def obtener_factor_investigacion_raza(user_id: int, universo_id: int = None) -> float:
    """
    🌍 Obtiene el factor de investigacion de la raza/faccion (si existe)
    Retorna 1.0 si no hay bonus.
    """
    if not RAZAS_FACCIONES_DISPONIBLE:
        return 1.0
    if universo_id is None:
        universo_id = get_current_universo()
    try:
        factor = obtener_factor_investigacion(user_id, universo_id)
        return float(factor) if factor else 1.0
    except Exception:
        return 1.0

def obtener_texto_bonus_raza(user_id: int, universo_id: int = None) -> str:
    """
    🌍 Obtiene un texto con todos los bonus de raza/faccion para mostrar en la interfaz
    """
    if not RAZAS_FACCIONES_DISPONIBLE or not user_id:
        return ""
    if universo_id is None:
        universo_id = get_current_universo()
    
    try:
        bonus = {
            "produccion": obtener_factor_produccion(user_id, universo_id),
            "ataque": obtener_factor_ataque(user_id, universo_id),
            "defensa": obtener_factor_defensa(user_id, universo_id),
            "investigacion": obtener_factor_investigacion(user_id, universo_id),
            "velocidad_naves": obtener_factor_velocidad(user_id, universo_id),
            "escudo": obtener_factor_escudo(user_id, universo_id)
        }
        
        partes = []
        if bonus.get("produccion", 1.0) != 1.0:
            pct = int((bonus["produccion"] - 1) * 100)
            partes.append(f"🌍 Produccion: {'+' if pct > 0 else ''}{pct}%")
        if bonus.get("ataque", 1.0) != 1.0:
            pct = int((bonus["ataque"] - 1) * 100)
            partes.append(f"⚔️ Ataque: {'+' if pct > 0 else ''}{pct}%")
        if bonus.get("defensa", 1.0) != 1.0:
            pct = int((bonus["defensa"] - 1) * 100)
            partes.append(f"🛡️ Defensa: {'+' if pct > 0 else ''}{pct}%")
        if bonus.get("investigacion", 1.0) != 1.0:
            pct = int((bonus["investigacion"] - 1) * 100)
            partes.append(f"🔬 Investigacion: {'+' if pct > 0 else ''}{pct}%")
        if bonus.get("velocidad_naves", 1.0) != 1.0:
            pct = int((bonus["velocidad_naves"] - 1) * 100)
            partes.append(f"🚀 Velocidad: {'+' if pct > 0 else ''}{pct}%")
        if bonus.get("escudo", 1.0) != 1.0:
            pct = int((bonus["escudo"] - 1) * 100)
            partes.append(f"🛡️ Escudo: {'+' if pct > 0 else ''}{pct}%")
        
        if partes:
            return "\n" + "\n".join(partes) + "\n"
        return ""
    except Exception as e:
        logger.warning(f"Error obteniendo bonus de raza: {e}")
        return ""

# ================= MENU PRINCIPAL =================

@requiere_login
async def menu_oficiales_principal(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🏠 Menu principal de oficiales"""
    query = update.callback_query
    if not query:
        return
    
    await safe_answer(query)
    
    user_id = query.from_user.id
    
    universo_id = get_current_universo()
    if not universo_id:
        universo_id = context.user_data.get('universo_id')
    
    old_universo = get_current_universo()
    set_current_universo(universo_id)
    
    try:
        username_tag = obtener_username(user_id)
        
        oficiales_data = obtener_oficiales_usuario(user_id, universo_id)
        bonificaciones = calcular_bonificaciones_totales(oficiales_data)
        materia_oscura = obtener_materia_oscura(user_id, universo_id)
        texto_bonus_raza = obtener_texto_bonus_raza(user_id, universo_id)
        
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"👑 <b>OFICIALES</b> - {username_tag}\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 <b>Universo:</b> {universo_id}\n"
            f"🌑 <b>Materia Oscura:</b> {abreviar_numero(materia_oscura)}\n\n"
        )
        
        if texto_bonus_raza:
            mensaje += f"📊 <b>BONUS DE RAZA/FACCION</b>\n"
            mensaje += f"━━━━━━━━━━━━━━━━━━━━\n"
            mensaje += texto_bonus_raza
            mensaje += "\n"
        
        mensaje += f"📊 <b>TUS OFICIALES</b>\n"
        mensaje += f"━━━━━━━━━━━━━━━━━━━━\n\n"
        
        # Oficiales principales (siempre visibles)
        for oficial_id in ["comandante", "tecnocrata", "ingeniero", "geologo", "almirante"]:
            data = oficiales_data.get(oficial_id, {"nivel": 0})
            if isinstance(data, dict):
                nivel = data.get("nivel", 0)
            else:
                nivel = 0
            
            config = OFICIALES_CONFIG[oficial_id]
            barra = barra_progreso(nivel, config["nivel_maximo"], 8)
            mensaje += f"{config['icono']} {config['nombre']}: {barra} Nv.{nivel}/{config['nivel_maximo']}\n"
        
        mensaje += "\n🆕 <b>OFICIALES ESPECIALES</b>\n"
        mensaje += "━━━━━━━━━━━━━━━━━━━━\n"
        
        # Nuevos oficiales
        nuevos_oficiales = ["constructor", "cientifico", "almacenista", "defensor", "espia", "destructor", "general", "conquistador", "descubridor", "protector"]
        for oficial_id in nuevos_oficiales:
            data = oficiales_data.get(oficial_id, {"nivel": 0, "desbloqueado": False})
            if isinstance(data, dict):
                nivel = data.get("nivel", 0)
                desbloqueado = data.get("desbloqueado", False)
            else:
                nivel = 0
                desbloqueado = False
            
            config = OFICIALES_CONFIG[oficial_id]
            
            if desbloqueado or nivel > 0:
                barra = barra_progreso(nivel, config["nivel_maximo"], 8)
                mensaje += f"{config['icono']} {config['nombre']}: {barra} Nv.{nivel}/{config['nivel_maximo']} ✅\n"
            else:
                puede, faltantes = puede_desbloquear_oficial(oficiales_data, oficial_id)
                if puede:
                    mensaje += f"{config['icono']} {config['nombre']}: 🔓 LISTO PARA DESBLOQUEAR\n"
                else:
                    total_faltante = sum(faltantes.values())
                    mensaje += f"{config['icono']} {config['nombre']}: 🔒 BLOQUEADO (faltan {total_faltante} niveles)\n"
        
        mensaje += f"\n📈 <b>BONIFICACIONES ACTIVAS</b>\n"
        mensaje += f"━━━━━━━━━━━━━━━━━━━━\n"
        
        if bonificaciones["slots_edificios"] > 0:
            mensaje += f"👑 Slots edificios: +{bonificaciones['slots_edificios']}\n"
        if bonificaciones["slots_flota"] > 0:
            mensaje += f"⚓ Slots flota: +{bonificaciones['slots_flota']}\n"
        if bonificaciones["investigacion"] < 0:
            mensaje += f"🔬 Tiempo investigacion: {bonificaciones['investigacion']}%\n"
        if bonificaciones["defensa"] < 0:
            mensaje += f"⚙️ Perdidas defensa: {bonificaciones['defensa']}%\n"
        if bonificaciones["energia"] > 0:
            mensaje += f"⚡ Produccion energia: +{bonificaciones['energia']}%\n"
        if bonificaciones["produccion_minas"] > 0:
            mensaje += f"⛏️ Produccion minas: +{bonificaciones['produccion_minas']}%\n"
        if bonificaciones["tiempo_edificios"] > 0:
            mensaje += f"🏗️ Tiempo edificios: -{bonificaciones['tiempo_edificios']}%\n"
        if bonificaciones["velocidad_investigacion"] > 0:
            mensaje += f"🔬 Velocidad investigacion: +{bonificaciones['velocidad_investigacion']}%\n"
        if bonificaciones["capacidad_almacen"] > 0:
            mensaje += f"📦 Capacidad almacen: +{bonificaciones['capacidad_almacen']}%\n"
        if bonificaciones["defensa_planetaria"] > 0:
            mensaje += f"🛡️ Defensa planetaria: +{bonificaciones['defensa_planetaria']}%\n"
        if bonificaciones["espionaje_efectividad"] > 0:
            mensaje += f"🕵️ Espionaje: +{bonificaciones['espionaje_efectividad']}%\n"
        if bonificaciones["dano_armas"] > 0:
            mensaje += f"💥 Daño armas: +{bonificaciones['dano_armas']}%\n"
        if bonificaciones["ataque_naves"] > 0:
            mensaje += f"⚔️ Ataque naves: +{bonificaciones['ataque_naves']}%\n"
        if bonificaciones["botin_guerra"] > 0:
            mensaje += f"🏆 Botin guerra: +{bonificaciones['botin_guerra']}%\n"
        if bonificaciones["recursos_expedicion"] > 0:
            mensaje += f"🚀 Recursos expedicion: +{bonificaciones['recursos_expedicion']}%\n"
        
        if not any([bonificaciones["slots_edificios"] > 2,
                    bonificaciones["slots_flota"] > 2,
                    bonificaciones["investigacion"] < 0,
                    bonificaciones["defensa"] < 0,
                    bonificaciones["energia"] > 0,
                    bonificaciones["produccion_minas"] > 0,
                    bonificaciones["tiempo_edificios"] > 0,
                    bonificaciones["velocidad_investigacion"] > 0,
                    bonificaciones["capacidad_almacen"] > 0,
                    bonificaciones["defensa_planetaria"] > 0,
                    bonificaciones["espionaje_efectividad"] > 0,
                    bonificaciones["dano_armas"] > 0,
                    bonificaciones["ataque_naves"] > 0,
                    bonificaciones["botin_guerra"] > 0,
                    bonificaciones["recursos_expedicion"] > 0]):
            mensaje += "No tienes bonificaciones activas\n"
        
        mensaje += f"\n🌀 ──────────────── 🌀"
        
        keyboard = [
            [
                InlineKeyboardButton("👑 COMANDANTE", callback_data="oficial_comandante"),
                InlineKeyboardButton("🔬 TECNOCRATA", callback_data="oficial_tecnocrata")
            ],
            [
                InlineKeyboardButton("⚙️ INGENIERO", callback_data="oficial_ingeniero"),
                InlineKeyboardButton("⛏️ GEOLOGO", callback_data="oficial_geologo")
            ],
            [
                InlineKeyboardButton("⚓ ALMIRANTE", callback_data="oficial_almirante"),
                InlineKeyboardButton("🛡️ PROTECTOR", callback_data="oficial_protector")
            ],
            [InlineKeyboardButton("🆕 OFICIALES ESPECIALES", callback_data="noop")],
            [
                InlineKeyboardButton("🏗️ Constructor", callback_data="oficial_constructor"),
                InlineKeyboardButton("🔬 Cientifico", callback_data="oficial_cientifico")
            ],
            [
                InlineKeyboardButton("📦 Almacenista", callback_data="oficial_almacenista"),
                InlineKeyboardButton("🛡️ Defensor", callback_data="oficial_defensor")
            ],
            [
                InlineKeyboardButton("🕵️ Espía", callback_data="oficial_espia"),
                InlineKeyboardButton("💥 Destructor", callback_data="oficial_destructor")
            ],
            [
                InlineKeyboardButton("⚔️ General", callback_data="oficial_general"),
                InlineKeyboardButton("🏆 Conquistador", callback_data="oficial_conquistador")
            ],
            [
                InlineKeyboardButton("🚀 Descubridor", callback_data="oficial_descubridor")
            ],
            [InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal")]
        ]
        
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", "themas/oficiales.jpg")
    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()

@requiere_login
async def menu_oficial_detalle(update: Update, context: ContextTypes.DEFAULT_TYPE, oficial_id: str):
    """🔍 Muestra detalle de un oficial especifico"""
    query = update.callback_query
    await safe_answer(query)
    
    user_id = query.from_user.id
    
    universo_id = get_current_universo()
    if not universo_id:
        universo_id = context.user_data.get('universo_id')
    
    old_universo = get_current_universo()
    set_current_universo(universo_id)
    
    try:
        username_tag = obtener_username(user_id)
        
        oficiales_data = obtener_oficiales_usuario(user_id, universo_id)
        config = OFICIALES_CONFIG.get(oficial_id, {})
        
        if not config:
            await _safe_edit_oficiales(
                query,
                text="❌ Oficial no encontrado",
                parse_mode="HTML"
            )
            return
        
        data = oficiales_data.get(oficial_id, {"nivel": 0, "activo": True, "desbloqueado": False})
        if isinstance(data, dict):
            nivel = data.get("nivel", 0)
            activo = data.get("activo", True)
            desbloqueado = data.get("desbloqueado", False)
        else:
            nivel = 0
            activo = True
            desbloqueado = False
        
        bonificaciones = calcular_bonificaciones(oficial_id, nivel)
        
        factor_investigacion_raza = obtener_factor_investigacion_raza(user_id, universo_id)
        texto_investigacion_raza = ""
        if RAZAS_FACCIONES_DISPONIBLE and factor_investigacion_raza != 1.0:
            if factor_investigacion_raza < 1.0:
                pct = int((1 - factor_investigacion_raza) * 100)
                texto_investigacion_raza = f"🌍 Raza/Faccion: -{pct}% tiempo de investigacion (activo)"
            else:
                pct = int((factor_investigacion_raza - 1) * 100)
                texto_investigacion_raza = f"🌍 Raza/Faccion: +{pct}% tiempo de investigacion (malus)"
        
        costo_siguiente = 0
        bonificaciones_siguiente = {}
        puede_mejorar = False
        razon_no_mejorar = ""
        
        if nivel < config.get("nivel_maximo", 50):
            costo_siguiente = calcular_costo_oficial(oficial_id, nivel)
            materia_oscura = obtener_materia_oscura(user_id, universo_id)
            bonificaciones_siguiente = calcular_bonificaciones(oficial_id, nivel + 1)
            
            # Verificar si es un oficial que necesita desbloqueo
            if not desbloqueado and oficial_id not in ["comandante", "tecnocrata", "ingeniero", "geologo", "almirante"]:
                puede, faltantes = puede_desbloquear_oficial(oficiales_data, oficial_id)
                if puede:
                    if materia_oscura >= costo_siguiente:
                        puede_mejorar = True
                    else:
                        razon_no_mejorar = "MO INSUFICIENTE"
                else:
                    razon_no_mejorar = "REQUISITOS"
            else:
                if materia_oscura >= costo_siguiente:
                    puede_mejorar = True
                else:
                    razon_no_mejorar = "MO INSUFICIENTE"
        
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"{config['icono']} <b>{config['nombre']}</b> - {username_tag}\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"{config['descripcion']}\n\n"
            f"📊 <b>ESTADO</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"Nivel: {nivel}/{config.get('nivel_maximo', 50)}\n"
        )
        
        if oficial_id not in ["comandante", "tecnocrata", "ingeniero", "geologo", "almirante"]:
            if desbloqueado:
                mensaje += f"🟢 DESBLOQUEADO ✅\n"
            else:
                mensaje += f"🔒 BLOQUEADO\n"
        else:
            mensaje += f"🟢 SIEMPRE ACTIVO\n"
        
        if texto_investigacion_raza and (oficial_id == "tecnocrata" or oficial_id == "protector" or oficial_id == "cientifico"):
            mensaje += f"\n{texto_investigacion_raza}\n"
        
        mensaje += f"\n📈 <b>BONIFICACIONES ACTUALES</b>\n"
        mensaje += f"━━━━━━━━━━━━━━━━━━━━\n"
        
        if oficial_id == "comandante":
            mensaje += f"👑 Slots edificios: {bonificaciones.get('slots_edificios', 0)}\n"
        elif oficial_id == "tecnocrata":
            mensaje += f"🔬 Investigacion: {bonificaciones.get('investigacion', 0)}%\n"
        elif oficial_id == "ingeniero":
            mensaje += f"⚙️ Defensa: {bonificaciones.get('defensa', 0)}%\n"
            mensaje += f"⚡ Energia: +{bonificaciones.get('energia', 0)}%\n"
        elif oficial_id == "geologo":
            mensaje += f"⛏️ Produccion minas: +{bonificaciones.get('produccion_minas', 0)}%\n"
        elif oficial_id == "almirante":
            mensaje += f"⚓ Slots flota: {bonificaciones.get('slots_flota', 0)}\n"
        elif oficial_id == "protector" and nivel >= 1:
            mensaje += f"🛡️ Cupula Planetaria desbloqueada\n"
        elif oficial_id == "constructor":
            mensaje += f"🏗️ Tiempo edificios: -{bonificaciones.get('tiempo_edificios', 0)}%\n"
        elif oficial_id == "cientifico":
            mensaje += f"🔬 Velocidad investigacion: +{bonificaciones.get('velocidad_investigacion', 0)}%\n"
        elif oficial_id == "almacenista":
            mensaje += f"📦 Capacidad almacen: +{bonificaciones.get('capacidad_almacen', 0)}%\n"
        elif oficial_id == "defensor":
            mensaje += f"🛡️ Defensa planetaria: +{bonificaciones.get('defensa_planetaria', 0)}%\n"
        elif oficial_id == "espia":
            mensaje += f"🕵️ Espionaje: +{bonificaciones.get('espionaje_efectividad', 0)}%\n"
        elif oficial_id == "destructor":
            mensaje += f"💥 Daño armas: +{bonificaciones.get('dano_armas', 0)}%\n"
        elif oficial_id == "general":
            mensaje += f"⚔️ Ataque naves: +{bonificaciones.get('ataque_naves', 0)}%\n"
        elif oficial_id == "conquistador":
            mensaje += f"🏆 Botin guerra: +{bonificaciones.get('botin_guerra', 0)}%\n"
        elif oficial_id == "descubridor":
            mensaje += f"🚀 Recursos expedicion: +{bonificaciones.get('recursos_expedicion', 0)}%\n"
        
        mensaje += f"📊 {bonificaciones.get('descripcion', '')}\n\n"
        
        # Requisitos de desbloqueo para oficiales especiales
        if not desbloqueado and oficial_id not in ["comandante", "tecnocrata", "ingeniero", "geologo", "almirante"]:
            requisitos = config.get("requisitos", {})
            if requisitos:
                mensaje += f"🔓 <b>REQUISITOS DE DESBLOQUEO</b>\n"
                mensaje += f"━━━━━━━━━━━━━━━━━━━━\n"
                
                for req_oficial, req_nivel in requisitos.items():
                    data_req = oficiales_data.get(req_oficial, {"nivel": 0})
                    if isinstance(data_req, dict):
                        nivel_actual_req = data_req.get("nivel", 0)
                    else:
                        nivel_actual_req = 0
                    
                    nombre_req = OFICIALES_CONFIG.get(req_oficial, {}).get("nombre", req_oficial)
                    if nivel_actual_req >= req_nivel:
                        mensaje += f"✅ {nombre_req}: Nv.{req_nivel} (tienes Nv.{nivel_actual_req})\n"
                    else:
                        mensaje += f"❌ {nombre_req}: Nv.{req_nivel} (tienes Nv.{nivel_actual_req}) → FALTAN {req_nivel - nivel_actual_req}\n"
                
                mensaje += f"\n"
        
        # Costo siguiente nivel
        if nivel < config.get("nivel_maximo", 50):
            materia_oscura = obtener_materia_oscura(user_id, universo_id)
            mensaje += f"💰 <b>PROXIMO NIVEL</b>\n"
            mensaje += f"━━━━━━━━━━━━━━━━━━━━\n"
            mensaje += f"🌑 Materia Oscura: {abreviar_numero(costo_siguiente)}\n"
            
            if materia_oscura >= costo_siguiente:
                mensaje += f"(Disponible: {abreviar_numero(materia_oscura)} ✅ SUFICIENTE)\n"
            else:
                mensaje += f"(Disponible: {abreviar_numero(materia_oscura)} ❌ INSUFICIENTE)\n"
                mensaje += f"❌ TE FALTAN: {abreviar_numero(costo_siguiente - materia_oscura)} 🌑\n"
            
            if bonificaciones_siguiente:
                mensaje += f"\n📈 <b>MEJORAS AL NIVEL {nivel + 1}:</b>\n"
                if oficial_id == "comandante":
                    actual = bonificaciones.get('slots_edificios', 0)
                    siguiente = bonificaciones_siguiente.get('slots_edificios', 0)
                    mensaje += f"👑 Slots edificios: {actual} → {siguiente} (+{siguiente - actual})\n"
                elif oficial_id == "tecnocrata":
                    actual = bonificaciones.get('investigacion', 0)
                    siguiente = bonificaciones_siguiente.get('investigacion', 0)
                    mensaje += f"🔬 Investigacion: {actual}% → {siguiente}% ({siguiente - actual}%)\n"
                elif oficial_id == "ingeniero":
                    def_actual = bonificaciones.get('defensa', 0)
                    def_sig = bonificaciones_siguiente.get('defensa', 0)
                    eng_actual = bonificaciones.get('energia', 0)
                    eng_sig = bonificaciones_siguiente.get('energia', 0)
                    mensaje += f"⚙️ Defensa: {def_actual}% → {def_sig}% ({def_sig - def_actual}%)\n"
                    mensaje += f"⚡ Energia: +{eng_actual}% → +{eng_sig}% (+{eng_sig - eng_actual}%)\n"
                elif oficial_id == "geologo":
                    actual = bonificaciones.get('produccion_minas', 0)
                    siguiente = bonificaciones_siguiente.get('produccion_minas', 0)
                    mensaje += f"⛏️ Produccion minas: +{actual}% → +{siguiente}% (+{siguiente - actual}%)\n"
                elif oficial_id == "almirante":
                    actual = bonificaciones.get('slots_flota', 0)
                    siguiente = bonificaciones_siguiente.get('slots_flota', 0)
                    mensaje += f"⚓ Slots flota: {actual} → {siguiente} (+{siguiente - actual})\n"
                elif oficial_id == "constructor":
                    actual = bonificaciones.get('tiempo_edificios', 0)
                    siguiente = bonificaciones_siguiente.get('tiempo_edificios', 0)
                    mensaje += f"🏗️ Tiempo edificios: -{actual}% → -{siguiente}% (-{siguiente - actual}%)\n"
                elif oficial_id == "cientifico":
                    actual = bonificaciones.get('velocidad_investigacion', 0)
                    siguiente = bonificaciones_siguiente.get('velocidad_investigacion', 0)
                    mensaje += f"🔬 Velocidad inv.: +{actual}% → +{siguiente}% (+{siguiente - actual}%)\n"
                elif oficial_id == "almacenista":
                    actual = bonificaciones.get('capacidad_almacen', 0)
                    siguiente = bonificaciones_siguiente.get('capacidad_almacen', 0)
                    mensaje += f"📦 Capacidad: +{actual}% → +{siguiente}% (+{siguiente - actual}%)\n"
                elif oficial_id == "defensor":
                    actual = bonificaciones.get('defensa_planetaria', 0)
                    siguiente = bonificaciones_siguiente.get('defensa_planetaria', 0)
                    mensaje += f"🛡️ Defensa plan.: +{actual}% → +{siguiente}% (+{siguiente - actual}%)\n"
                elif oficial_id == "espia":
                    actual = bonificaciones.get('espionaje_efectividad', 0)
                    siguiente = bonificaciones_siguiente.get('espionaje_efectividad', 0)
                    mensaje += f"🕵️ Espionaje: +{actual}% → +{siguiente}% (+{siguiente - actual}%)\n"
                elif oficial_id == "destructor":
                    actual = bonificaciones.get('dano_armas', 0)
                    siguiente = bonificaciones_siguiente.get('dano_armas', 0)
                    mensaje += f"💥 Daño armas: +{actual}% → +{siguiente}% (+{siguiente - actual}%)\n"
                elif oficial_id == "general":
                    actual = bonificaciones.get('ataque_naves', 0)
                    siguiente = bonificaciones_siguiente.get('ataque_naves', 0)
                    mensaje += f"⚔️ Ataque naves: +{actual}% → +{siguiente}% (+{siguiente - actual}%)\n"
                elif oficial_id == "conquistador":
                    actual = bonificaciones.get('botin_guerra', 0)
                    siguiente = bonificaciones_siguiente.get('botin_guerra', 0)
                    mensaje += f"🏆 Botin guerra: +{actual}% → +{siguiente}% (+{siguiente - actual}%)\n"
                elif oficial_id == "descubridor":
                    actual = bonificaciones.get('recursos_expedicion', 0)
                    siguiente = bonificaciones_siguiente.get('recursos_expedicion', 0)
                    mensaje += f"🚀 Recursos exp.: +{actual}% → +{siguiente}% (+{siguiente - actual}%)\n"
                elif oficial_id == "protector" and nivel == 0:
                    mensaje += f"🛡️ Cupula Planetaria desbloqueada\n"
        
        elif nivel >= config.get("nivel_maximo", 50):
            mensaje += f"\n🏆 <b>¡NIVEL MAXIMO ALCANZADO!</b>\n"
        
        mensaje += f"\n🌀 ──────────────── 🌀"
        
        keyboard = []
        
        if nivel < config.get("nivel_maximo", 50):
            if puede_mejorar:
                if not desbloqueado and oficial_id not in ["comandante", "tecnocrata", "ingeniero", "geologo", "almirante"]:
                    texto_boton = f"🔓 DESBLOQUEAR ({abreviar_numero(costo_siguiente)} 🌑)"
                else:
                    texto_boton = f"⬆️ SUBIR A NIVEL {nivel + 1} ({abreviar_numero(costo_siguiente)} 🌑)"
                keyboard.append([InlineKeyboardButton(texto_boton, callback_data=f"oficial_subir_{oficial_id}")])
            else:
                if razon_no_mejorar == "REQUISITOS":
                    keyboard.append([InlineKeyboardButton("🔒 REQUISITOS NO CUMPLIDOS", callback_data="noop")])
                elif razon_no_mejorar == "MO INSUFICIENTE":
                    keyboard.append([InlineKeyboardButton("🔒 FALTA MATERIA OSCURA", callback_data="noop")])
                else:
                    keyboard.append([InlineKeyboardButton("🔒 BLOQUEADO", callback_data="noop")])
        
        keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="menu_oficiales")])
        
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", "themas/oficiales.jpg")
    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()

@requiere_login
async def oficial_subir_nivel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """⬆️ Procesa la subida de nivel de un oficial.
    🔒 FIX: los 4 query.answer() ahora están protegidos con safe_answer()."""
    query = update.callback_query
    await safe_answer(query)
    
    user_id = query.from_user.id
    oficial_id = query.data.replace("oficial_subir_", "")
    
    universo_id = get_current_universo()
    if not universo_id:
        universo_id = context.user_data.get('universo_id')
    
    old_universo = get_current_universo()
    set_current_universo(universo_id)
    
    try:
        oficiales_data = obtener_oficiales_usuario(user_id, universo_id)
        config = OFICIALES_CONFIG.get(oficial_id, {})
        
        if not config:
            await _safe_edit_oficiales(query, text="❌ Oficial no encontrado", parse_mode="HTML")
            return
        
        data = oficiales_data.get(oficial_id, {"nivel": 0, "desbloqueado": False})
        if isinstance(data, dict):
            nivel_actual = data.get("nivel", 0)
            desbloqueado = data.get("desbloqueado", False)
        else:
            nivel_actual = 0
            desbloqueado = False
        
        if nivel_actual >= config.get("nivel_maximo", 50):
            # 🔒 FIX: safe_answer en lugar de query.answer directo
            await safe_answer(query, "🏆 Nivel maximo alcanzado", show_alert=True)
            return
        
        # Verificar requisitos de desbloqueo para oficiales especiales
        if not desbloqueado and oficial_id not in ["comandante", "tecnocrata", "ingeniero", "geologo", "almirante"]:
            puede, faltantes = puede_desbloquear_oficial(oficiales_data, oficial_id)
            if not puede:
                # 🔒 FIX
                await safe_answer(query, "❌ Requisitos no cumplidos", show_alert=True)
                return
        
        costo = calcular_costo_oficial(oficial_id, nivel_actual)
        materia_oscura = obtener_materia_oscura(user_id, universo_id)
        
        if materia_oscura < costo:
            # 🔒 FIX
            await safe_answer(query, f"❌ Necesitas {abreviar_numero(costo)} MO", show_alert=True)
            return
        
        if not descontar_materia_oscura(user_id, costo, universo_id):
            # 🔒 FIX
            await safe_answer(query, "❌ Error al descontar MO", show_alert=True)
            return
        
        nuevo_nivel = nivel_actual + 1
        data["nivel"] = nuevo_nivel
        
        era_primera_vez = (not desbloqueado and oficial_id not in ["comandante", "tecnocrata", "ingeniero", "geologo", "almirante"])
        if era_primera_vez:
            data["desbloqueado"] = True
        
        oficiales_data[oficial_id] = data
        guardar_oficiales_usuario(user_id, oficiales_data, universo_id)
        
        if MISIONES_DIARIAS_DISPONIBLE:
            try:
                actualizar_progreso_por_accion(user_id, "oficiales_mejorados", 1, universo_id)
                logger.info(f"📋 Mision diaria: +1 oficial mejorado para usuario {user_id}")
            except Exception as e:
                logger.warning(f"⚠️ Error actualizando misión diaria: {e}")
        
        nuevas_bonos = calcular_bonificaciones(oficial_id, nuevo_nivel)
        
        if era_primera_vez:
            mensaje = (
                f"🌀 ──────────────── 🌀\n"
                f"✨ <b>¡{config['nombre']} DESBLOQUEADO!</b>\n"
                f"🌀 ──────────────── 🌀\n\n"
                f"{config['icono']} <b>{config['nombre']}</b> ahora esta disponible.\n\n"
                f"📈 <b>BONIFICACIONES:</b>\n"
            )
            
            if oficial_id == "constructor":
                mensaje += f"🏗️ Tiempo edificios: -{nuevas_bonos.get('tiempo_edificios', 0)}%\n"
            elif oficial_id == "cientifico":
                mensaje += f"🔬 Velocidad investigacion: +{nuevas_bonos.get('velocidad_investigacion', 0)}%\n"
            elif oficial_id == "almacenista":
                mensaje += f"📦 Capacidad almacen: +{nuevas_bonos.get('capacidad_almacen', 0)}%\n"
            elif oficial_id == "defensor":
                mensaje += f"🛡️ Defensa planetaria: +{nuevas_bonos.get('defensa_planetaria', 0)}%\n"
            elif oficial_id == "espia":
                mensaje += f"🕵️ Espionaje: +{nuevas_bonos.get('espionaje_efectividad', 0)}%\n"
            elif oficial_id == "destructor":
                mensaje += f"💥 Daño armas: +{nuevas_bonos.get('dano_armas', 0)}%\n"
            elif oficial_id == "general":
                mensaje += f"⚔️ Ataque naves: +{nuevas_bonos.get('ataque_naves', 0)}%\n"
            elif oficial_id == "conquistador":
                mensaje += f"🏆 Botin guerra: +{nuevas_bonos.get('botin_guerra', 0)}%\n"
            elif oficial_id == "descubridor":
                mensaje += f"🚀 Recursos expedicion: +{nuevas_bonos.get('recursos_expedicion', 0)}%\n"
            elif oficial_id == "protector":
                mensaje += f"🛡️ Cupula Planetaria desbloqueada\n"
            
            mensaje += f"\n🌑 Materia Oscura gastada: {abreviar_numero(costo)}\n\n"
            mensaje += f"🌀 ──────────────── 🌀"
        else:
            mensaje = (
                f"🌀 ──────────────── 🌀\n"
                f"✅ <b>¡OFICIAL MEJORADO!</b>\n"
                f"🌀 ──────────────── 🌀\n\n"
                f"{config['icono']} <b>{config['nombre']}</b>\n"
                f"Nivel: {nivel_actual} → {nuevo_nivel}\n\n"
                f"📈 <b>NUEVAS BONIFICACIONES:</b>\n"
            )
            
            if oficial_id == "comandante":
                mensaje += f"👑 Slots edificios: {nuevas_bonos.get('slots_edificios', 0)}\n"
            elif oficial_id == "tecnocrata":
                mensaje += f"🔬 Investigacion: {nuevas_bonos.get('investigacion', 0)}%\n"
            elif oficial_id == "ingeniero":
                mensaje += f"⚙️ Defensa: {nuevas_bonos.get('defensa', 0)}%\n"
                mensaje += f"⚡ Energia: +{nuevas_bonos.get('energia', 0)}%\n"
            elif oficial_id == "geologo":
                mensaje += f"⛏️ Produccion minas: +{nuevas_bonos.get('produccion_minas', 0)}%\n"
            elif oficial_id == "almirante":
                mensaje += f"⚓ Slots flota: {nuevas_bonos.get('slots_flota', 0)}\n"
            elif oficial_id == "constructor":
                mensaje += f"🏗️ Tiempo edificios: -{nuevas_bonos.get('tiempo_edificios', 0)}%\n"
            elif oficial_id == "cientifico":
                mensaje += f"🔬 Velocidad inv.: +{nuevas_bonos.get('velocidad_investigacion', 0)}%\n"
            elif oficial_id == "almacenista":
                mensaje += f"📦 Capacidad: +{nuevas_bonos.get('capacidad_almacen', 0)}%\n"
            elif oficial_id == "defensor":
                mensaje += f"🛡️ Defensa plan.: +{nuevas_bonos.get('defensa_planetaria', 0)}%\n"
            elif oficial_id == "espia":
                mensaje += f"🕵️ Espionaje: +{nuevas_bonos.get('espionaje_efectividad', 0)}%\n"
            elif oficial_id == "destructor":
                mensaje += f"💥 Daño armas: +{nuevas_bonos.get('dano_armas', 0)}%\n"
            elif oficial_id == "general":
                mensaje += f"⚔️ Ataque naves: +{nuevas_bonos.get('ataque_naves', 0)}%\n"
            elif oficial_id == "conquistador":
                mensaje += f"🏆 Botin guerra: +{nuevas_bonos.get('botin_guerra', 0)}%\n"
            elif oficial_id == "descubridor":
                mensaje += f"🚀 Recursos exp.: +{nuevas_bonos.get('recursos_expedicion', 0)}%\n"
            
            mensaje += f"\n🌑 Materia Oscura gastada: {abreviar_numero(costo)}\n\n"
            mensaje += f"🌀 ──────────────── 🌀"
        
        keyboard = [
            [InlineKeyboardButton(f"👑 VER {config['nombre']}", callback_data=f"oficial_{oficial_id}")],
            [InlineKeyboardButton("👑 VOLVER A OFICIALES", callback_data="menu_oficiales")],
            [InlineKeyboardButton("🏠 MENU PRINCIPAL", callback_data="menu_principal")]
        ]
        
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", "themas/oficiales.jpg")
    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()

# ================= CALLBACK HANDLER PRINCIPAL =================

@requiere_login
async def oficial_callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🎯 Manejador principal para callbacks de oficiales.
    🔒 FIX: valida callback_query y usa @requiere_login."""
    if not update.callback_query:
        return ConversationHandler.END
    query = update.callback_query
    data = query.data
    
    if data == "menu_oficiales":
        await menu_oficiales_principal(update, context)
    
    elif data == "noop":
        await safe_answer(query)
    
    elif data.startswith("oficial_"):
        partes = data.split("_")
        
        if len(partes) == 2 and partes[1] in OFICIALES_CONFIG:
            await menu_oficial_detalle(update, context, partes[1])
        
        elif len(partes) == 3 and partes[1] == "subir":
            await oficial_subir_nivel(update, context)
        else:
            await safe_answer(query, "⚠️ Opción no disponible", show_alert=True)
    else:
        await safe_answer(query, "⚠️ Opción no disponible", show_alert=True)
    
    return ConversationHandler.END

# ================= CONVERSATION HANDLERS =================

async def cancelar_conversacion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """❌ Cancela la conversacion actual"""
    if update.callback_query:
        await safe_answer(update.callback_query)
        texto = (
            f"🌀 ──────────────── 🌀\n"
            f"❌ <b>OPERACION CANCELADA</b>\n"
            f"🌀 ──────────────── 🌀"
        )
        keyboard = [[InlineKeyboardButton("👑 VOLVER A OFICIALES", callback_data="menu_oficiales")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", "themas/oficiales.jpg")
    else:
        await update.message.reply_text(
            f"🌀 ──────────────── 🌀\n"
            f"❌ <b>OPERACION CANCELADA</b>\n"
            f"🌀 ──────────────── 🌀",
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("👑 VOLVER A OFICIALES", callback_data="menu_oficiales")
            ]])
        )
    return ConversationHandler.END

def obtener_conversation_handlers_oficiales():
    """🔄 Retorna los ConversationHandlers para oficiales"""
    return []

# ================= EXPORTAR =================

__all__ = [
    'OFICIALES_CONFIG',
    'inicializar_oficiales',
    'obtener_oficiales_usuario',
    'guardar_oficiales_usuario',
    'calcular_bonificaciones',
    'calcular_bonificaciones_totales',
    'formatear_bonificaciones_oficiales',
    'calcular_costo_oficial',
    'puede_desbloquear_oficial',
    'menu_oficiales_principal',
    'oficial_callback_handler',
    'obtener_conversation_handlers_oficiales',
    'safe_answer',
]
