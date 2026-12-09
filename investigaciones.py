#!/usr/bin/env python3
# -*- coding: utf-8 -*-

# ██████╗ ███████╗████████╗██████╗  █████╗ ██╗     ███████╗
# ██╔══██╗██╔════╝╚══██╔══╝██╔══██╗██╔══██╗██║     ██╔════╝
# ██████╔╝███████╗   ██║   ██████╔╝███████║██║     ███████╗
# ██╔══██╗╚════██║   ██║   ██╔══██╗██╔══██║██║     ╚════██║
# ██║  ██║███████║   ██║   ██║  ██║██║  ██║███████╗███████║
# ╚═╝  ╚═╝╚══════╝   ╚═╝   ╚═╝  ╚═╝╚═╝  ╚═╝╚══════╝╚══════╝

# 🚀 ASTRO.IO v2.5.11 🚀
# 🔬 investigaciones.py - SISTEMA DE INVESTIGACION I+D
# 🛠️ Incluye ADMINISTRACION: Mejorar niveles de investigacion
# ✅ MULTI-UNIVERSO: Cada universo tiene sus propias investigaciones
# ✅ SISTEMA DE COLAS: Similar al sistema de edificios
# ✅ MISIONES DIARIAS: actualiza progreso de "investigaciones_completadas"
# ✅ RAZAS Y FACCIONES: aplica bonificacion de investigacion
# ✅ 🔥 CORREGIDO: Aplicar bonificación del Científico (velocidad de investigación)
# ✅ 📈 MAXIMOS ACTUALIZADOS SEGÚN ESPECIFICACIONES DE DEFENSAS Y NAVES
# ✅ 🔥 NUEVO: Actualiza nivel específico de investigación para misiones "nivel_investigacion"
# 📸 MODIFICADO: Todos los menús ahora muestran imágenes personalizadas
# 📐 MODIFICADO: Separadores unificados a 20 caracteres
# 🔥 CORREGIDO: edit_message_text sobre mensaje con foto → helper _safe_edit_investigaciones
# 🔥 NUEVO: Pantalla de confirmación antes de iniciar (estilo edificios)
# 🔥 NUEVO: Botones con patrón 2-2-1 (2 filas de 2, luego 1)
# 🔒 FIX: safe_answer() + _safe_edit_investigaciones robusto (BadRequest)
# 🔒 FIX: guardas `if not query` en handlers de callback
# 🔒 FIX: Encoding reparado (UTF-8 correcto en todos los strings)
#===========================================================

# ========== 🔥 CONFIGURACION DE LOGGING CENTRALIZADA ==========
import os
from datetime import datetime, timedelta
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.error import BadRequest
from telegram.ext import ContextTypes, ConversationHandler, CallbackQueryHandler, CommandHandler, MessageHandler, filters

from log_config import setup_module_logger
logger = setup_module_logger(__name__)


# ═══════════════════════════════════════════════════════════════
# 🔒 HELPER: safe_answer (evita crash por query expirado)
# ═══════════════════════════════════════════════════════════════
async def safe_answer(query, text=None, show_alert=False):
    """Responde el callback_query de forma segura."""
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
            logger.warning("⚠️ [investigaciones] Query expirado, ignorando answer()")
            return False
        elif "already answered" in s.lower() or "query is already" in s.lower():
            logger.debug("ℹ️ [investigaciones] Query ya respondido, ignorando answer()")
            return False
        else:
            logger.error(f"❌ [investigaciones] Error al responder query: {e}")
            return False
    except Exception as e:
        logger.error(f"❌ [investigaciones] Error inesperado al responder query: {e}")
        return False


# ═══════════════════════════════════════════════════════════════
# 🔒 HELPER: edición segura (foto O texto)
# ═══════════════════════════════════════════════════════════════
async def _safe_edit_investigaciones(query, text=None, **kwargs):
    """
    🔒 FIX: edita mensaje sin fallar si tiene foto. Cae a edit_message_caption.
    Reemplaza el hack `type(query).edit_message_text(query, ...)`.
    """
    if not query:
        return None
    try:
        return await query.edit_message_text(text=text, **kwargs)
    except BadRequest as e:
        s = str(e).lower()
        if "no text in the message to edit" in s:
            cap_kwargs = {}
            for k in ("parse_mode", "reply_markup", "disable_notification"):
                if k in kwargs and kwargs[k] is not None:
                    cap_kwargs[k] = kwargs[k]
            try:
                return await query.edit_message_caption(caption=text, **cap_kwargs)
            except BadRequest as e2:
                s2 = str(e2).lower()
                if "message is not modified" in s2:
                    logger.debug("ℹ️ [investigaciones] Mensaje sin cambios (caption).")
                    return None
                elif "query is too old" in s2 or "query id is invalid" in s2:
                    logger.warning("⚠️ [investigaciones] Query expirado al editar caption.")
                    return None
                logger.error(f"❌ [investigaciones] Error editando caption: {e2}")
                return None
        elif "message is not modified" in s:
            logger.debug("ℹ️ [investigaciones] Mensaje sin cambios.")
            return None
        elif "query is too old" in s or "query id is invalid" in s:
            logger.warning("⚠️ [investigaciones] Query expirado al editar.")
            return None
        logger.error(f"❌ [investigaciones] Error editando mensaje: {e}")
        return None
    except Exception as e:
        logger.error(f"❌ [investigaciones] Error inesperado al editar: {e}")
        return None


from login import AuthSystem, requiere_login, requiere_admin
from database import load_json, save_json, set_current_universo, get_current_universo, clear_current_universo
from utils import abreviar_numero
from edificios import obtener_nivel, obtener_bonificacion_red_investigaciones
from auth_system import enviar_menu_con_foto

# ========== 👑 IMPORTAR OFICIALES ==========
from oficiales import (
    obtener_oficiales_usuario,
    calcular_bonificaciones_totales
)

# ========== 👑 IMPORTAR SISTEMA VIP (SLOTS EXTRA) ==========
from vip import obtener_slots_extra_inversion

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
    from razas_facciones import obtener_factor_investigacion
    RAZAS_FACCIONES_DISPONIBLE = True
except ImportError:
    RAZAS_FACCIONES_DISPONIBLE = False
    def obtener_factor_investigacion(*args, **kwargs):
        return 1.0

# ================= CONSTANTES =================
USUARIOS_POR_PAGINA = 10
INVESTIGACIONES_USUARIO_FILE = "investigaciones.json"
MAX_COLA_SIZE_BASE = 3

# 🔒 FIX: estados en rango 100+ para evitar colisiones con otros ConversationHandlers
(
    SELECCIONAR_UNIVERSO_ADMIN,
    SELECCIONAR_USUARIO_ADMIN,
    INGRESAR_INVESTIGACION_ADMIN,
    INGRESAR_NIVEL_ADMIN,
    ESPERANDO_BUSQUEDA_ADMIN,
) = range(100, 105)

# ================= 🎨 FUNCIONES VISUALES =================

def barra_progreso_3c(actual: int, total: int) -> str:
    """📊 Barra de progreso de SOLO 3 caracteres [██░]"""
    if total <= 0:
        return "[░░░]"
    porcentaje = min(1.0, actual / total)
    llenos = int(porcentaje * 3)
    return "[" + "█" * llenos + "░" * (3 - llenos) + "]"


def barra_progreso_larga(actual: int, total: int, longitud: int = 10) -> str:
    """📊 Barra de progreso larga [██████░░░░]"""
    if total <= 0:
        return "[" + "░" * longitud + "]"
    porcentaje = min(1.0, actual / total)
    llenos = int(porcentaje * longitud)
    return "[" + "█" * llenos + "░" * (longitud - llenos) + "]"


def formatear_tiempo_corto(segundos: int) -> str:
    """⏱️ Formatea tiempo en formato corto: 45s, 23m, 2h, 1h 30m"""
    if segundos < 60:
        return f"{segundos}s"
    elif segundos < 3600:
        minutos = segundos // 60
        return f"{minutos}m"
    else:
        horas = segundos // 3600
        minutos = (segundos % 3600) // 60
        if minutos == 0:
            return f"{horas}h"
        else:
            return f"{horas}h {minutos}m"


# ========== 👑 FUNCION PARA OBTENER BONIFICACION DEL TECNOCRATA ==========
def obtener_bonificacion_tecnocrata(user_id: int, universo_id: int = None) -> float:
    """
    🔬 Obtiene el multiplicador de tiempo de investigacion del Tecnocrata
    El Tecnocrata reduce el tiempo de investigacion (valores negativos)
    """
    if universo_id is None:
        universo_id = get_current_universo()
    
    oficiales_data = obtener_oficiales_usuario(user_id, universo_id)
    bonificaciones = calcular_bonificaciones_totales(oficiales_data)
    
    bonus = bonificaciones.get("investigacion", 0)
    
    if bonus < 0:
        return 1.0 + (bonus / 100)
    return 1.0


# ========== 🌍 FUNCION DE FACTOR DE INVESTIGACION ==========
def obtener_factor_investigacion_raza(user_id: int, universo_id: int = None) -> float:
    """🌍 Obtiene el factor de investigacion de la raza/faccion"""
    if not RAZAS_FACCIONES_DISPONIBLE:
        return 1.0
    if universo_id is None:
        universo_id = get_current_universo()
    return obtener_factor_investigacion(user_id, universo_id)


# ========== 👑 FUNCION PARA OBTENER TAMANO DE COLA ==========
def obtener_max_cola_investigacion(user_id: int, universo_id: int = None) -> int:
    """
    ⚡ Calcula el tamano maximo de cola considerando bonificaciones
    """
    if universo_id is None:
        universo_id = get_current_universo()
    
    oficiales_data = obtener_oficiales_usuario(user_id, universo_id)
    bonificaciones = calcular_bonificaciones_totales(oficiales_data)
    
    slots_totales = bonificaciones.get("slots_investigacion", 0)
    slots_vip = obtener_slots_extra_inversion(user_id)
    total_slots = max(MAX_COLA_SIZE_BASE, slots_totales) + slots_vip
    
    return max(1, total_slots)


# ================= CONFIGURACION DE INVESTIGACIONES =================
INVESTIGACIONES = {
    # ================= INVESTIGACIONES BASICAS =================
    "motor_combustion": {
        "nombre": "Motor de Combustión",
        "icono": "🔥",
        "descripcion": "Tecnologia basica de propulsion quimica para naves espaciales.",
        "costo_base": {"metal": 1000, "cristal": 500},
        "tiempo_base": 60,
        "factor_costo": 1.4,
        "factor_tiempo": 1.3,
        "bonificacion": "+10% velocidad naves civiles",
        "max_nivel": 70,
        "grupo": "Propulsion",
        "orden": 1,
        "requisitos": {"laboratorio": 1, "tecnologia_energia": 1}
    },
    "tecnologia_energia": {
        "nombre": "Tecnologia de Energia",
        "icono": "⚡",
        "descripcion": "Optimizacion de sistemas de energia.",
        "costo_base": {"metal": 800, "cristal": 400},
        "tiempo_base": 90,
        "factor_costo": 1.4,
        "factor_tiempo": 1.3,
        "bonificacion": "+5% produccion de energia",
        "max_nivel": 70,
        "grupo": "Energia",
        "orden": 2,
        "requisitos": {"laboratorio": 1}
    },
    "tecnologia_computacion": {
        "nombre": "Tecnologia de Computacion",
        "icono": "💻",
        "descripcion": "Avances en sistemas informaticos y IA.",
        "costo_base": {"metal": 1500, "cristal": 1000},
        "tiempo_base": 150,
        "factor_costo": 1.4,
        "factor_tiempo": 1.3,
        "bonificacion": "+1 slot de investigacion cada 5 niveles",
        "max_nivel": 70,
        "grupo": "Investigacion",
        "orden": 3,
        "requisitos": {"laboratorio": 2}
    },
    "tecnologia_laser": {
        "nombre": "Tecnologia Laser",
        "icono": "🔫",
        "descripcion": "Investigacion de armas de energia dirigida.",
        "costo_base": {"metal": 2000, "cristal": 1000, "deuterio": 500},
        "tiempo_base": 120,
        "factor_costo": 1.4,
        "factor_tiempo": 1.3,
        "bonificacion": "+15% dano armas laser",
        "max_nivel": 70,
        "grupo": "Armamento",
        "orden": 4,
        "requisitos": {"laboratorio": 1, "tecnologia_energia": 2}
    },
    "tecnologia_blindaje": {
        "nombre": "Tecnologia de Blindaje",
        "icono": "🛡️",
        "descripcion": "Desarrollo de sistemas de blindaje y escudos protectores.",
        "costo_base": {"metal": 2500, "cristal": 2000, "deuterio": 1000},
        "tiempo_base": 180,
        "factor_costo": 1.4,
        "factor_tiempo": 1.3,
        "bonificacion": "+20% potencia de escudos",
        "max_nivel": 70,
        "grupo": "Defensa",
        "orden": 5,
        "requisitos": {"laboratorio": 2}
    },
    "motor_impulso": {
        "nombre": "Motor de Impulso",
        "icono": "🌠",
        "descripcion": "Motores de impulso para viajes interplanetarios.",
        "costo_base": {"metal": 3000, "cristal": 1500, "deuterio": 800},
        "tiempo_base": 240,
        "factor_costo": 1.4,
        "factor_tiempo": 1.3,
        "bonificacion": "+25% velocidad naves militares",
        "max_nivel": 70,
        "grupo": "Propulsion",
        "orden": 6,
        "requisitos": {"laboratorio": 2, "tecnologia_energia": 1}
    },
    "tecnologia_defensa": {
        "nombre": "Tecnologia de Defensa",
        "icono": "🛡️",
        "descripcion": "Desarrollo de sistemas defensivos para planetas y naves.",
        "costo_base": {"metal": 2500, "cristal": 2000, "deuterio": 1000},
        "tiempo_base": 180,
        "factor_costo": 1.4,
        "factor_tiempo": 1.3,
        "bonificacion": "+15% efectividad de defensas planetarias",
        "max_nivel": 79,
        "grupo": "Defensa",
        "orden": 9,
        "requisitos": {"laboratorio": 6, "tecnologia_energia": 3}
    },
    "tecnologia_espionaje": {
        "nombre": "Tecnologia de Espionaje",
        "icono": "🕵️",
        "descripcion": "Desarrolla sistemas avanzados de inteligencia y contraespionaje.",
        "costo_base": {"metal": 4000, "cristal": 3000, "deuterio": 1500},
        "tiempo_base": 300,
        "factor_costo": 1.4,
        "factor_tiempo": 1.3,
        "bonificacion": "+30% efectividad de espionaje, +20% defensa contra espionaje",
        "max_nivel": 70,
        "grupo": "Inteligencia",
        "orden": 11,
        "requisitos": {"laboratorio": 5, "tecnologia_computacion": 4}
    },
    "tecnologia_ionica": {
        "nombre": "Tecnologia Ionica",
        "icono": "⚡",
        "descripcion": "Sistemas de armamento de iones avanzados.",
        "costo_base": {"metal": 4000, "cristal": 2000, "deuterio": 1000},
        "tiempo_base": 300,
        "factor_costo": 1.4,
        "factor_tiempo": 1.3,
        "bonificacion": "+20% dano armas ionicas",
        "max_nivel": 70,
        "grupo": "Armamento",
        "orden": 7,
        "requisitos": {"laboratorio": 4, "tecnologia_laser": 5, "tecnologia_energia": 4}
    },
    "tecnologia_plasma": {
        "nombre": "Tecnologia de Plasma",
        "icono": "🔥",
        "descripcion": "Armas de plasma de alta temperatura para destruir blindajes.",
        "costo_base": {"metal": 8000, "cristal": 5000, "deuterio": 3000},
        "tiempo_base": 480,
        "factor_costo": 1.4,
        "factor_tiempo": 1.3,
        "bonificacion": "+25% dano armas de plasma, +10% dano contra escudos",
        "max_nivel": 70,
        "grupo": "Armamento",
        "orden": 12,
        "requisitos": {"laboratorio": 5, "tecnologia_laser": 10, "tecnologia_ionica": 5, "tecnologia_energia": 8}
    },
    "tecnologia_hiperespacio": {
        "nombre": "Tecnologia de Hiperespacio",
        "icono": "🌌",
        "descripcion": "Investigacion para viajes a traves del hiperespacio.",
        "costo_base": {"metal": 10000, "cristal": 8000, "deuterio": 5000},
        "tiempo_base": 600,
        "factor_costo": 1.4,
        "factor_tiempo": 1.3,
        "bonificacion": "Desbloquea motores hiperespaciales",
        "max_nivel": 70,
        "grupo": "Avanzado",
        "orden": 8,
        "requisitos": {"laboratorio": 7, "tecnologia_energia": 5, "tecnologia_defensa": 5}
    },
    "tecnologia_militar": {
        "nombre": "Tecnologia Militar",
        "icono": "⚔️",
        "descripcion": "Estrategias y tacticas avanzadas para el combate espacial.",
        "costo_base": {"metal": 5000, "cristal": 3000, "deuterio": 2000},
        "tiempo_base": 360,
        "factor_costo": 1.4,
        "factor_tiempo": 1.3,
        "bonificacion": "+10% ataque de todas las naves, +5% defensa",
        "max_nivel": 70,
        "grupo": "Militar",
        "orden": 10,
        "requisitos": {"laboratorio": 4, "tecnologia_laser": 5, "tecnologia_defensa": 3}
    },
    "propulsor_hiperespacial": {
        "nombre": "Propulsor Hiperespacial",
        "icono": "🚀",
        "descripcion": "Motores avanzados para viajes interestelares rapidos.",
        "costo_base": {"metal": 20000, "cristal": 15000, "deuterio": 10000},
        "tiempo_base": 900,
        "factor_costo": 1.4,
        "factor_tiempo": 1.3,
        "bonificacion": "-30% tiempo de viaje interestelar",
        "max_nivel": 70,
        "grupo": "Propulsion",
        "orden": 13,
        "requisitos": {"laboratorio": 7, "tecnologia_hiperespacio": 3}
    },
    "red_investigacion_intergalactica": {
        "nombre": "Red de Investigacion Intergalactica",
        "icono": "🌐",
        "descripcion": "Conecta laboratorios de toda la galaxia para acelerar investigaciones.",
        "costo_base": {"metal": 15000, "cristal": 12000, "deuterio": 8000},
        "tiempo_base": 720,
        "factor_costo": 1.4,
        "factor_tiempo": 1.3,
        "bonificacion": "-20% tiempo de todas las investigaciones, +1 slot de investigacion",
        "max_nivel": 70,
        "grupo": "Investigacion",
        "orden": 14,
        "requisitos": {"laboratorio": 10, "tecnologia_computacion": 8, "tecnologia_hiperespacio": 8}
    },
    "tecnologia_expedicion": {
        "nombre": "Tecnologia de Expedicion",
        "icono": "🛰️",
        "descripcion": "Mejora la efectividad de expediciones espaciales.",
        "costo_base": {"metal": 3000, "cristal": 2000, "deuterio": 1000},
        "tiempo_base": 240,
        "factor_costo": 1.4,
        "factor_tiempo": 1.3,
        "bonificacion": "+30% recursos en expediciones, -20% perdidas",
        "max_nivel": 70,
        "grupo": "Exploracion",
        "orden": 15,
        "requisitos": {"laboratorio": 3, "motor_impulso": 3, "tecnologia_espionaje": 3}
    },
    "max_produccion_metal": {
        "nombre": "Maxima Produccion de Metal",
        "icono": "🔩",
        "descripcion": "Optimiza la extraccion de metal en todas tus minas.",
        "costo_base": {"metal": 2000, "cristal": 1000},
        "tiempo_base": 180,
        "factor_costo": 1.4,
        "factor_tiempo": 1.3,
        "bonificacion": "+25% produccion de metal",
        "max_nivel": 40,
        "grupo": "Produccion",
        "orden": 16,
        "requisitos": {"laboratorio": 8, "tecnologia_energia": 5}
    },
    "max_produccion_cristal": {
        "nombre": "Maxima Produccion de Cristal",
        "icono": "💎",
        "descripcion": "Optimiza la extraccion de cristal en todas tus minas.",
        "costo_base": {"metal": 1500, "cristal": 1500},
        "tiempo_base": 180,
        "factor_costo": 1.4,
        "factor_tiempo": 1.3,
        "bonificacion": "+25% produccion de cristal",
        "max_nivel": 40,
        "grupo": "Produccion",
        "orden": 17,
        "requisitos": {"laboratorio": 8, "tecnologia_energia": 5}
    },
    "max_produccion_deuterio": {
        "nombre": "Maxima Produccion de Deuterio",
        "icono": "🧪",
        "descripcion": "Optimiza la extraccion de deuterio en tus sintetizadores.",
        "costo_base": {"metal": 2500, "cristal": 1500, "deuterio": 1000},
        "tiempo_base": 240,
        "factor_costo": 1.4,
        "factor_tiempo": 1.3,
        "bonificacion": "+25% produccion de deuterio",
        "max_nivel": 40,
        "grupo": "Produccion",
        "orden": 18,
        "requisitos": {"laboratorio": 8, "tecnologia_energia": 5}
    },
    "tecnologia_graviton": {
        "nombre": "Tecnologia de Graviton",
        "icono": "🌌",
        "descripcion": "Manipulacion de la gravedad para armas y propulsion definitivas.",
        "costo_base": {"metal": 50000, "cristal": 40000, "deuterio": 25000},
        "tiempo_base": 1800,
        "factor_costo": 1.4,
        "factor_tiempo": 1.3,
        "bonificacion": "+50% dano de todas las naves, +30% escudo, desbloquea Abantar",
        "max_nivel": 10,
        "grupo": "Avanzada",
        "orden": 19,
        "requisitos": {"laboratorio": 12, "tecnologia_hiperespacio": 7}
    }
}


# ================= FUNCIONES DE LECTURA (CON MULTI-UNIVERSO) =================

def inicializar_db_investigaciones(universo_id: int = None) -> dict:
    """📁 Inicializa el archivo de investigaciones para el universo especificado"""
    if universo_id is None:
        universo_id = get_current_universo()
    
    estructura = {
        "usuarios": {},
        "colas": {},
        "estadisticas": {
            "total_investigaciones_iniciadas": 0,
            "total_investigaciones_completadas": 0,
            "ultima_actualizacion": datetime.now().isoformat()
        }
    }
    
    data = load_json("investigaciones.json", {}, universo_id=universo_id)
    if not data:
        save_json("investigaciones.json", estructura, universo_id=universo_id)
        return estructura
    return data


def obtener_datos_investigacion(user_id: int, universo_id: int = None) -> dict:
    """🔬 Obtiene datos de investigacion del usuario en el universo especificado"""
    if universo_id is None:
        universo_id = get_current_universo()
    
    user_id_str = str(user_id)
    data = inicializar_db_investigaciones(universo_id)
    
    return {
        "investigaciones": data.get("usuarios", {}).get(user_id_str, {}),
        "cola": data.get("colas", {}).get(user_id_str, [])
    }


def obtener_nivel_investigacion(user_id: int, tipo: str, universo_id: int = None) -> int:
    """🔬 Obtiene el nivel de una investigacion especifica para un usuario"""
    if universo_id is None:
        universo_id = get_current_universo()
    
    datos = obtener_datos_investigacion(user_id, universo_id)
    return datos["investigaciones"].get(tipo, 0)


def guardar_investigacion(user_id: int, investigaciones: dict = None, cola: list = None, universo_id: int = None) -> bool:
    """💾 Guarda datos de investigacion del usuario en el universo especificado"""
    if universo_id is None:
        universo_id = get_current_universo()
    
    user_id_str = str(user_id)
    data = inicializar_db_investigaciones(universo_id)
    
    if "usuarios" not in data:
        data["usuarios"] = {}
    if "colas" not in data:
        data["colas"] = {}
    
    if investigaciones is not None:
        data["usuarios"][user_id_str] = investigaciones
    
    if cola is not None:
        data["colas"][user_id_str] = cola
    
    if "estadisticas" not in data:
        data["estadisticas"] = {}
    data["estadisticas"]["ultima_actualizacion"] = datetime.now().isoformat()
    
    return save_json("investigaciones.json", data, universo_id=universo_id)


def obtener_recursos(user_id: int, universo_id: int = None) -> dict:
    """💰 Obtiene recursos del usuario en el universo especificado"""
    if universo_id is None:
        universo_id = get_current_universo()
    
    user_id_str = str(user_id)
    recursos_data = load_json("recursos.json", {}, universo_id=universo_id)
    return recursos_data.get(user_id_str, {})


def guardar_recursos(user_id: int, recursos: dict, universo_id: int = None) -> bool:
    """💾 Guarda recursos del usuario en el universo especificado"""
    if universo_id is None:
        universo_id = get_current_universo()
    
    user_id_str = str(user_id)
    recursos_data = load_json("recursos.json", {}, universo_id=universo_id)
    recursos_data[user_id_str] = recursos
    return save_json("recursos.json", recursos_data, universo_id=universo_id)


def calcular_tiempo_total_cola(cola: list) -> int:
    """⏱️ Calcula el tiempo total restante de la cola"""
    if not cola:
        return 0
    return int(sum(item.get("tiempo_restante", item.get("tiempo_total", 0)) for item in cola))


def calcular_costo_total_cola(cola: list) -> dict:
    """💰 Calcula el costo total comprometido en la cola"""
    costo_total = {"metal": 0, "cristal": 0, "deuterio": 0}
    for item in cola:
        for recurso, cantidad in item.get("costo", {}).items():
            if recurso in costo_total:
                costo_total[recurso] += cantidad
    return costo_total


# ================= FUNCIONES DE CALCULO CON BONIFICACIONES =================

def calcular_costo(tipo: str, nivel_actual: int, universo_id: int = None) -> dict:
    """💰 Calcula costo para el siguiente nivel (factor 1.4)"""
    config = INVESTIGACIONES[tipo]
    costo = {}
    factor = 1.4
    
    for recurso, base in config["costo_base"].items():
        costo[recurso] = int(base * (factor ** nivel_actual))
    
    return costo


def calcular_tiempo(tipo: str, nivel_actual: int, nivel_lab: int,
                    bonus_tecnocrata: float = 1.0,
                    bonus_red: float = 1.0,
                    bonus_investigacion_raza: float = 1.0,
                    user_id: int = None,
                    universo_id: int = None) -> int:
    """
    ⏱️ Calcula tiempo en segundos con bonificaciones:
    - Laboratorio reduce tiempo (5% por nivel)
    - Tecnocrata reduce tiempo adicional
    - Red de Investigaciones reduce tiempo (2% por nivel)
    - Científico: velocidad de investigación (reduce tiempo)
    - Raza/Faccion: factor de investigacion
    """
    config = INVESTIGACIONES[tipo]
    tiempo_base = config["tiempo_base"]
    factor = 1.3
    
    tiempo = int(tiempo_base * (factor ** nivel_actual))
    
    # Reduccion por laboratorio (5% por nivel)
    if nivel_lab > 0:
        reduccion_lab = 0.05 * nivel_lab
        tiempo = int(tiempo * (1 - reduccion_lab))
    
    # Reduccion por Tecnocrata
    if bonus_tecnocrata < 1.0:
        tiempo = int(tiempo * bonus_tecnocrata)
    
    # Reduccion por Red de Investigaciones (2% por nivel)
    if bonus_red < 1.0:
        tiempo = int(tiempo * bonus_red)
    
    # ========== 🔬 BONIFICACION DEL CIENTIFICO (velocidad de investigación) ==========
    if user_id is not None and universo_id is not None:
        oficiales_data = obtener_oficiales_usuario(user_id, universo_id)
        bonos = calcular_bonificaciones_totales(oficiales_data)
        velocidad = bonos.get("velocidad_investigacion", 0)  # en porcentaje (ej: 5% por nivel)
        if velocidad > 0:
            # Convertir a factor reductor (ej: 5% -> 0.95)
            factor_cientifico = 1 - (velocidad / 100)
            tiempo = int(tiempo * factor_cientifico)
    
    # Aplicar bonus de investigacion de RAZA Y FACCION
    if bonus_investigacion_raza != 1.0:
        tiempo = int(tiempo * bonus_investigacion_raza)
    
    return max(10, tiempo)


def calcular_tiempo_base(tipo: str, nivel_actual: int, universo_id: int = None) -> int:
    """⏱️ Calcula el tiempo base sin bonificaciones (para mostrar ahorro)"""
    config = INVESTIGACIONES[tipo]
    tiempo_base = config["tiempo_base"]
    factor = 1.3
    return int(tiempo_base * (factor ** nivel_actual))


# ================= 🔥 FUNCION CALCULAR SLOTS MODIFICADA CON VIP =================
def calcular_slots(nivel_lab: int, user_id: int = None) -> int:
    """
    📊 Calcula slots de investigacion disponibles.
    - Base: 1 + (nivel_lab // 5)
    - VIP: se suman slots extra segun el nivel VIP del usuario.
    """
    slots_base = 1 + (nivel_lab // 5)
    if user_id:
        slots_vip = obtener_slots_extra_inversion(user_id)
        return slots_base + slots_vip
    return slots_base


# ================= 🔍 FUNCION MEJORADA - VERIFICAR REQUISITOS CON MENSAJE DETALLADO =================

def verificar_requisitos(user_id: int, tipo: str, universo_id: int = None) -> tuple:
    """
    🔍 Verifica requisitos de investigaciones y devuelve mensaje detallado
    Retorna: (bool, str) - Si cumple y mensaje con lo que falta
    """
    if universo_id is None:
        universo_id = get_current_universo()
    
    if tipo not in INVESTIGACIONES:
        return False, "❌ Investigacion no valida"
    
    config = INVESTIGACIONES[tipo]
    datos_inv = obtener_datos_investigacion(user_id, universo_id)
    nivel_lab = obtener_nivel(user_id, "laboratorio", universo_id)
    
    cumplidos = []
    faltantes = []
    
    for req_tipo, req_nivel in config["requisitos"].items():
        if req_tipo == "laboratorio":
            nivel_actual = nivel_lab
            req_nombre = "Laboratorio"
        else:
            nivel_actual = datos_inv["investigaciones"].get(req_tipo, 0)
            req_nombre = INVESTIGACIONES.get(req_tipo, {}).get("nombre", req_tipo)
        
        if nivel_actual >= req_nivel:
            cumplidos.append(f"✅ {req_nombre}: nivel {req_nivel} (tienes: {nivel_actual})")
        else:
            faltantes.append(f"❌ {req_nombre}: nivel {req_nivel} (tienes: {nivel_actual})")
    
    if faltantes:
        mensaje = "🔒 **REQUISITOS NO CUMPLIDOS**\n\n"
        if cumplidos:
            mensaje += "**✅ LO QUE TIENES:**\n" + "\n".join(cumplidos) + "\n\n"
        mensaje += "**🚫 TE FALTA:**\n" + "\n".join(faltantes)
        return False, mensaje
    
    mensaje = "✅ **REQUISITOS CUMPLIDOS**\n\n" + "\n".join(cumplidos)
    return True, mensaje


def verificar_recursos_suficientes(user_id: int, tipo: str, nivel_actual: int, universo_id: int = None) -> tuple:
    """💰 Verifica recursos suficientes y devuelve total faltante"""
    if universo_id is None:
        universo_id = get_current_universo()
    
    recursos = obtener_recursos(user_id, universo_id)
    costo = calcular_costo(tipo, nivel_actual, universo_id)
    
    faltantes = []
    total_faltante = 0
    
    for recurso, cantidad in costo.items():
        disponible = recursos.get(recurso, 0)
        if disponible < cantidad:
            icono = "🔩" if recurso == "metal" else "💎" if recurso == "cristal" else "🧪"
            faltantes.append(f"{icono} {recurso.capitalize()}: {abreviar_numero(disponible)}/{abreviar_numero(cantidad)}")
            total_faltante += cantidad - disponible
    
    if faltantes:
        return False, "❌ Recursos insuficientes:\n" + "\n".join(faltantes), total_faltante
    
    return True, "✅ Recursos suficientes", 0


def obtener_investigaciones_desbloqueadas(user_id: int, universo_id: int = None) -> dict:
    """📓 Obtiene investigaciones que el usuario puede ver"""
    if universo_id is None:
        universo_id = get_current_universo()
    
    datos_inv = obtener_datos_investigacion(user_id, universo_id)
    nivel_lab = obtener_nivel(user_id, "laboratorio", universo_id)
    
    desbloqueadas = {}
    
    for tipo, config in INVESTIGACIONES.items():
        cumple = True
        
        # Verificar laboratorio
        req_lab = config["requisitos"].get("laboratorio", 0)
        if nivel_lab < req_lab:
            cumple = False
        
        # Verificar otros requisitos
        if cumple:
            for req_tipo, req_nivel in config["requisitos"].items():
                if req_tipo != "laboratorio":
                    nivel_actual = datos_inv["investigaciones"].get(req_tipo, 0)
                    if nivel_actual < req_nivel:
                        cumple = False
                        break
        
        if cumple:
            desbloqueadas[tipo] = config
    
    return desbloqueadas


# ================= SISTEMA DE COLAS (COMO EDIFICIOS) =================

def obtener_cola(user_id: int, universo_id: int = None) -> list:
    """📋 Obtiene la cola de investigacion del usuario en el universo especificado"""
    if universo_id is None:
        universo_id = get_current_universo()
    
    user_id_str = str(user_id)
    data = load_json("investigaciones.json", {}, universo_id=universo_id)
    return data.get("colas", {}).get(user_id_str, [])


def guardar_cola(user_id: int, cola: list, universo_id: int = None) -> bool:
    """💾 Guarda la cola de investigacion del usuario en el universo especificado"""
    if universo_id is None:
        universo_id = get_current_universo()
    
    user_id_str = str(user_id)
    data = load_json("investigaciones.json", {}, universo_id=universo_id)
    if "colas" not in data:
        data["colas"] = {}
    data["colas"][user_id_str] = cola
    return save_json("investigaciones.json", data, universo_id=universo_id)


def agregar_a_cola(user_id: int, tipo: str, nivel_objetivo: int, costo: dict, tiempo: int, universo_id: int = None) -> tuple:
    """➕ Agrega una investigacion a la cola"""
    if universo_id is None:
        universo_id = get_current_universo()
    
    cola = obtener_cola(user_id, universo_id)
    max_cola = obtener_max_cola_investigacion(user_id, universo_id)
    
    if len(cola) >= max_cola:
        return False, f"❌ Limite de {max_cola} investigaciones alcanzado", 0
    
    ahora = datetime.now()
    fin = ahora + timedelta(seconds=tiempo)
    
    nueva = {
        "tipo": tipo,
        "nivel_actual": nivel_objetivo - 1,
        "nivel_objetivo": nivel_objetivo,
        "inicio": ahora.strftime("%Y-%m-%d %H:%M:%S"),
        "fin": fin.strftime("%Y-%m-%d %H:%M:%S"),
        "tiempo_total": tiempo,
        "tiempo_restante": tiempo,
        "progreso": 0,
        "costo": costo
    }
    
    cola.append(nueva)
    guardar_cola(user_id, cola, universo_id)
    return True, f"✅ Investigacion anadida a la cola", tiempo


def procesar_cola(user_id: int, universo_id: int = None) -> list:
    """⚙️ Procesa la cola de investigacion y completa las investigaciones terminadas"""
    if universo_id is None:
        universo_id = get_current_universo()
    
    cola = obtener_cola(user_id, universo_id)
    if not cola:
        return []
    
    ahora = datetime.now()
    completadas = []
    cola_restante = []
    
    for item in cola:
        try:
            fin = datetime.strptime(item["fin"], "%Y-%m-%d %H:%M:%S")
            
            if ahora >= fin:
                tipo = item["tipo"]
                nuevo_nivel = item["nivel_objetivo"]
                
                # Guardar el nuevo nivel
                data = inicializar_db_investigaciones(universo_id)
                user_id_str = str(user_id)
                
                if user_id_str not in data["usuarios"]:
                    data["usuarios"][user_id_str] = {}
                
                data["usuarios"][user_id_str][tipo] = nuevo_nivel
                if "estadisticas" not in data:
                    data["estadisticas"] = {"total_investigaciones_completadas": 0}
                data["estadisticas"]["total_investigaciones_completadas"] = \
                    data["estadisticas"].get("total_investigaciones_completadas", 0) + 1
                save_json("investigaciones.json", data, universo_id=universo_id)
                
                # ========== ACTUALIZAR PROGRESO DE MISIONES DIARIAS ==========
                if MISIONES_DIARIAS_DISPONIBLE:
                    actualizar_progreso_por_accion(user_id, "investigaciones_completadas", 1, universo_id)
                    logger.info(f"📋 Mision diaria: +1 investigacion completada para usuario {user_id}")
                    
                    actualizar_progreso_por_accion(
                        user_id,
                        "investigacion_nivel",
                        1,
                        universo_id,
                        investigacion=tipo,
                        nivel=nuevo_nivel
                    )
                    logger.info(f"📋 Nivel de investigación actualizado: {tipo} = {nuevo_nivel} para usuario {user_id}")
                
                completadas.append(item)
                logger.info(f"✅ Investigacion completada: {tipo} nivel {nuevo_nivel} para usuario {user_id} en universo {universo_id}")
            else:
                item["tiempo_restante"] = max(0, (fin - ahora).total_seconds())
                item["progreso"] = item["tiempo_total"] - item["tiempo_restante"]
                cola_restante.append(item)
        except Exception as e:
            logger.error(f"❌ Error procesando item: {e}")
            cola_restante.append(item)
    
    guardar_cola(user_id, cola_restante, universo_id)
    return completadas


def cancelar_investigacion(user_id: int, posicion: int, universo_id: int = None) -> tuple:
    """❌ Cancela una investigacion en la cola (50% reembolso)"""
    if universo_id is None:
        universo_id = get_current_universo()
    
    cola = obtener_cola(user_id, universo_id)
    
    if posicion < 0 or posicion >= len(cola):
        return False, "❌ Posicion invalida", {}
    
    item = cola.pop(posicion)
    reembolso = {}
    
    if "costo" in item:
        for recurso, cantidad in item["costo"].items():
            reembolso[recurso] = int(cantidad * 0.5)
    
    if reembolso:
        recursos = obtener_recursos(user_id, universo_id)
        for recurso, cantidad in reembolso.items():
            recursos[recurso] = recursos.get(recurso, 0) + cantidad
        guardar_recursos(user_id, recursos, universo_id)
    
    guardar_cola(user_id, cola, universo_id)
    return True, f"✅ Investigacion cancelada. 50% reembolsado.", reembolso


def iniciar_investigacion_db(user_id: int, tipo: str, universo_id: int = None) -> tuple:
    """
    🔬 INICIAR INVESTIGACION - CON COLAS Y BONIFICACIONES (COMO EDIFICIOS)
    """
    if universo_id is None:
        universo_id = get_current_universo()
    
    if tipo not in INVESTIGACIONES:
        return False, "❌ Investigacion no valida"
    
    config = INVESTIGACIONES[tipo]
    datos_inv = obtener_datos_investigacion(user_id, universo_id)
    nivel_actual = datos_inv["investigaciones"].get(tipo, 0)
    nivel_lab = obtener_nivel(user_id, "laboratorio", universo_id)
    
    # Verificar nivel maximo
    if nivel_actual >= config["max_nivel"]:
        return False, f"🏆 Nivel maximo ({config['max_nivel']}) alcanzado"
    
    # Verificar requisitos
    cumple_req, msg_req = verificar_requisitos(user_id, tipo, universo_id)
    if not cumple_req:
        return False, msg_req
    
    # Verificar recursos
    cumple_rec, msg_rec, total_faltante = verificar_recursos_suficientes(user_id, tipo, nivel_actual, universo_id)
    if not cumple_rec:
        return False, msg_rec
    
    # Verificar cola
    cola = obtener_cola(user_id, universo_id)
    max_cola = obtener_max_cola_investigacion(user_id, universo_id)
    if len(cola) >= max_cola:
        return False, f"❌ Limite de {max_cola} investigaciones alcanzado"
    
    # Obtener bonificaciones
    bonus_tecnocrata = obtener_bonificacion_tecnocrata(user_id, universo_id)
    bonus_red = obtener_bonificacion_red_investigaciones(user_id, universo_id)
    factor_investigacion_raza = obtener_factor_investigacion_raza(user_id, universo_id)
    
    # Calcular costo y tiempo
    costo = calcular_costo(tipo, nivel_actual, universo_id)
    tiempo = calcular_tiempo(tipo, nivel_actual, nivel_lab, bonus_tecnocrata, bonus_red, factor_investigacion_raza, user_id, universo_id)
    tiempo_base = calcular_tiempo_base(tipo, nivel_actual, universo_id)
    tiempo_sin_red = calcular_tiempo(tipo, nivel_actual, nivel_lab, bonus_tecnocrata, 1.0, 1.0, user_id, universo_id)
    tiempo_sin_raza = calcular_tiempo(tipo, nivel_actual, nivel_lab, bonus_tecnocrata, bonus_red, 1.0, user_id, universo_id)
    
    # ========== CALCULAR AHORRO DEL CIENTIFICO ==========
    oficiales_data = obtener_oficiales_usuario(user_id, universo_id)
    bonos = calcular_bonificaciones_totales(oficiales_data)
    velocidad_cientifico = bonos.get("velocidad_investigacion", 0)
    tiempo_sin_cientifico = tiempo
    ahorro_cientifico_str = ""
    if velocidad_cientifico > 0:
        factor_sin_cientifico = 1 / (1 - (velocidad_cientifico / 100))
        tiempo_sin_cientifico = int(tiempo * factor_sin_cientifico)
        ahorro_cientifico = tiempo_sin_cientifico - tiempo
        if ahorro_cientifico > 0:
            ahorro_cientifico_str = formatear_tiempo_corto(ahorro_cientifico)
    
    # Descontar recursos
    recursos = obtener_recursos(user_id, universo_id)
    for recurso, cantidad in costo.items():
        recursos[recurso] = recursos.get(recurso, 0) - cantidad
    guardar_recursos(user_id, recursos, universo_id)
    
    # Agregar a cola
    exito, msg_cola, _ = agregar_a_cola(user_id, tipo, nivel_actual + 1, costo, tiempo, universo_id)
    if not exito:
        # Reembolsar si falla
        for recurso, cantidad in costo.items():
            recursos[recurso] = recursos.get(recurso, 0) + cantidad
        guardar_recursos(user_id, recursos, universo_id)
        return False, msg_cola
    
    # ========== MENSAJE DE CONFIRMACION ==========
    tiempo_str = formatear_tiempo_corto(tiempo)
    cola = obtener_cola(user_id, universo_id)
    max_cola = obtener_max_cola_investigacion(user_id, universo_id)
    
    mensaje = (
        f"🌌 ──────────────── 🌌\n"
        f"🔬 <b>INVESTIGACION INICIADA</b>\n"
        f"🌌 ──────────────── 🌌\n\n"
        f"{config['icono']} {config['nombre']}\n"
        f"├ Nivel actual: {nivel_actual}\n"
        f"├ Nivel objetivo: <b>{nivel_actual + 1}</b>\n"
        f"├ Tiempo: {tiempo_str}\n"
    )
    
    if tiempo_base > tiempo:
        ahorro = tiempo_base - tiempo
        ahorro_str = formatear_tiempo_corto(ahorro)
        mensaje += f"├ Ahorro total: -{ahorro_str}\n"
        if bonus_tecnocrata < 1.0:
            porcentaje = int((1 - bonus_tecnocrata) * 100)
            mensaje += f"│  🔬 Tecnocrata: -{porcentaje}%\n"
        if bonus_red < 1.0 and tiempo_sin_red > tiempo:
            ahorro_red = tiempo_sin_red - tiempo
            ahorro_red_str = formatear_tiempo_corto(ahorro_red)
            porcentaje_red = int((1 - bonus_red) * 100)
            mensaje += f"│  🔗 Red Inv. (nivel {obtener_nivel(user_id, 'red_investigaciones', universo_id)}): -{porcentaje_red}% (-{ahorro_red_str})\n"
        if factor_investigacion_raza < 1.0 and tiempo_sin_raza > tiempo:
            ahorro_raza = tiempo_sin_raza - tiempo
            ahorro_raza_str = formatear_tiempo_corto(ahorro_raza)
            porcentaje_raza = int((1 - factor_investigacion_raza) * 100)
            mensaje += f"│  🌍 Raza/Faccion: -{porcentaje_raza}% (-{ahorro_raza_str})\n"
        elif factor_investigacion_raza > 1.0:
            porcentaje_raza = int((factor_investigacion_raza - 1) * 100)
            mensaje += f"│  🌍 Raza/Faccion: +{porcentaje_raza}% tiempo (malus)\n"
        if velocidad_cientifico > 0 and ahorro_cientifico_str:
            mensaje += f"│  🔬 Científico (nivel {velocidad_cientifico // 5}): -{velocidad_cientifico}% (-{ahorro_cientifico_str})\n"
    
    mensaje += f"└ Posicion en cola: {len(cola)}/{max_cola}\n\n"
    mensaje += f"💰 Recursos descontados correctamente.\n\n"
    mensaje += f"🌌 ──────────────── 🌌"
    
    logger.info(f"✅ {AuthSystem.obtener_username(user_id)} inicio investigacion: {config['nombre']} nivel {nivel_actual + 1} en universo {universo_id}")
    
    return True, mensaje


# ================= MENU PRINCIPAL DE INVESTIGACIONES (JUGADORES) =================

@requiere_login
async def menu_investigaciones_principal(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🔬 Menu principal de investigaciones"""
    query = update.callback_query
    if not query:
        logger.error("❌ menu_investigaciones_principal sin callback_query")
        return
    
    await safe_answer(query)
    user_id = query.from_user.id
    
    universo_id = get_current_universo()
    if not universo_id:
        universo_id = context.user_data.get('universo_id')
    
    old_universo = get_current_universo()
    set_current_universo(universo_id)
    
    try:
        procesar_cola(user_id, universo_id)
        
        bonus_tecnocrata = obtener_bonificacion_tecnocrata(user_id, universo_id)
        bonus_red = obtener_bonificacion_red_investigaciones(user_id, universo_id)
        factor_investigacion_raza = obtener_factor_investigacion_raza(user_id, universo_id)
        
        recursos = obtener_recursos(user_id, universo_id)
        datos_inv = obtener_datos_investigacion(user_id, universo_id)
        nivel_lab = obtener_nivel(user_id, "laboratorio", universo_id)
        nivel_red = obtener_nivel(user_id, "red_investigaciones", universo_id)
        slots_max = obtener_max_cola_investigacion(user_id, universo_id)
        cola = obtener_cola(user_id, universo_id)
        username_tag = AuthSystem.obtener_username(user_id)
        
        tiempo_total_cola = formatear_tiempo_corto(calcular_tiempo_total_cola(cola))
        costo_total_cola = calcular_costo_total_cola(cola)
        
        desbloqueadas = obtener_investigaciones_desbloqueadas(user_id, universo_id)
        
        mensaje = (
            f"🌌 ──────────────── 🌌\n"
            f"🔬 <b>LABORATORIO DE INVESTIGACION</b> - {username_tag}\n"
            f"🌌 ──────────────── 🌌\n\n"
            f"💰 <b>RECURSOS:</b>\n"
            f"🔩 Metal: {abreviar_numero(recursos.get('metal', 0))}\n"
            f"💎 Cristal: {abreviar_numero(recursos.get('cristal', 0))}\n"
            f"🧪 Deuterio: {abreviar_numero(recursos.get('deuterio', 0))}\n\n"
            f"🏛️ <b>LABORATORIO:</b> Nivel {nivel_lab}\n"
            f"📊 <b>SLOTS:</b> {len(cola)}/{slots_max}\n"
            f"⏱️ <b>Tiempo cola:</b> {tiempo_total_cola}\n"
        )
        
        if any(costo_total_cola.values()):
            mensaje += f"💰 <b>Recursos en cola:</b>\n"
            if costo_total_cola.get("metal", 0) > 0:
                mensaje += f"   🔩 Metal: {abreviar_numero(costo_total_cola['metal'])}\n"
            if costo_total_cola.get("cristal", 0) > 0:
                mensaje += f"   💎 Cristal: {abreviar_numero(costo_total_cola['cristal'])}\n"
            if costo_total_cola.get("deuterio", 0) > 0:
                mensaje += f"   🧪 Deuterio: {abreviar_numero(costo_total_cola['deuterio'])}\n"
            mensaje += "\n"
        
        if bonus_tecnocrata < 1.0:
            porcentaje = int((1 - bonus_tecnocrata) * 100)
            mensaje += f"🔬 <b>Tecnocrata:</b> -{porcentaje}% tiempo\n"
        
        if bonus_red < 1.0:
            porcentaje_red = int((1 - bonus_red) * 100)
            mensaje += f"🔗 <b>Red Investigaciones (nivel {nivel_red}):</b> -{porcentaje_red}% tiempo\n"
        
        if RAZAS_FACCIONES_DISPONIBLE and factor_investigacion_raza != 1.0:
            if factor_investigacion_raza < 1.0:
                pct = int((1 - factor_investigacion_raza) * 100)
                mensaje += f"🌍 <b>Raza/Faccion:</b> -{pct}% tiempo\n"
            else:
                pct = int((factor_investigacion_raza - 1) * 100)
                mensaje += f"🌍 <b>Raza/Faccion:</b> +{pct}% tiempo (malus)\n"
        
        oficiales_data = obtener_oficiales_usuario(user_id, universo_id)
        bonos = calcular_bonificaciones_totales(oficiales_data)
        velocidad = bonos.get("velocidad_investigacion", 0)
        if velocidad > 0:
            mensaje += f"🔬 <b>Científico:</b> -{velocidad}% tiempo\n"
        
        mensaje += f"\n"
        
        if cola:
            mensaje += f"⏳ <b>INVESTIGACIONES EN CURSO:</b>\n"
            ahora = datetime.now()
            for idx, item in enumerate(cola[:3], 1):
                tipo = item["tipo"]
                config = INVESTIGACIONES.get(tipo, {})
                nombre = config.get("nombre", tipo)
                
                fin = datetime.strptime(item["fin"], "%Y-%m-%d %H:%M:%S")
                segundos = max(0, (fin - ahora).total_seconds())
                tiempo = formatear_tiempo_corto(int(segundos))
                progreso = item["tiempo_total"] - item["tiempo_restante"]
                barra = barra_progreso_3c(progreso, item["tiempo_total"])
                
                mensaje += f"   {idx}. {config.get('icono', '🔬')} {nombre}\n"
                mensaje += f"      {barra} {tiempo} → N.{item['nivel_objetivo']}\n"
            
            if len(cola) > 3:
                mensaje += f"      ... y {len(cola) - 3} mas\n"
            mensaje += "\n"
        
        mensaje += f"🔍 <b>TECNOLOGIAS DISPONIBLES:</b>\n"
        
        if not desbloqueadas:
            mensaje += f"\n   🔒 Mejora tu Laboratorio para desbloquear tecnologias.\n\n"
        else:
            grupos = {}
            for tipo, config in desbloqueadas.items():
                grupo = config.get("grupo", "Otros")
                if grupo not in grupos:
                    grupos[grupo] = []
                
                nivel_actual = datos_inv["investigaciones"].get(tipo, 0)
                grupos[grupo].append((tipo, config, nivel_actual))
            
            for grupo, items in grupos.items():
                mensaje += f"\n<b>{grupo}:</b>\n"
                for tipo, config, nivel in items[:4]:
                    icono = config.get('icono', '🔬')
                    if nivel >= config["max_nivel"]:
                        estado = "🏆"
                    else:
                        cumple_rec, _, _ = verificar_recursos_suficientes(user_id, tipo, nivel, universo_id)
                        estado = "🟢" if cumple_rec else "🟡"
                    mensaje += f"   {estado} {icono} {config['nombre']}: N.{nivel}/{config['max_nivel']}\n"
                if len(items) > 4:
                    mensaje += f"      ... y {len(items) - 4} mas\n"
        
        mensaje += f"\n🟢 Disponible | 🟡 Requiere recursos | 🏆 Maximo | 🔒 Bloqueado"
        mensaje += f"\n\n🌌 ──────────────── 🌌\n"
        mensaje += f"<i>Selecciona una tecnologia:</i>"
        
        # ═══════════════════════════════════════════════════════════════
        # 🎛️ BOTONES CON PATRÓN 2-2-1 (2 filas de 2, luego 1)
        # ═══════════════════════════════════════════════════════════════
        keyboard = []
        
        investigaciones_ordenadas = sorted(
            desbloqueadas.items(),
            key=lambda x: x[1].get("orden", 99)
        )
        
        # Patrón de filas: 2, 2, 1, 2, 2, 1, ...
        PATRON_FILAS = [2, 2, 1]
        LIMITE_TECHS = 18
        
        # Calcular todas las filas respetando el patrón
        filas = []
        restantes = list(investigaciones_ordenadas[:LIMITE_TECHS])
        idx_patron = 0
        
        while restantes:
            tam = PATRON_FILAS[idx_patron % len(PATRON_FILAS)]
            filas.append(restantes[:tam])
            restantes = restantes[tam:]
            idx_patron += 1
        
        # Generar botones fila por fila
        for fila_items in filas:
            fila = []
            for tipo, config in fila_items:
                nivel_actual = datos_inv["investigaciones"].get(tipo, 0)
                icono = config["icono"]
                nombre_corto = config["nombre"].split()[0]
                
                if nivel_actual >= config["max_nivel"]:
                    texto = f"🏆 {icono} {nombre_corto}"
                else:
                    cumple_rec, _, _ = verificar_recursos_suficientes(
                        user_id, tipo, nivel_actual, universo_id
                    )
                    estado = "🟢" if cumple_rec else "🟡"
                    texto = f"{estado} {icono} {nombre_corto}"
                
                fila.append(InlineKeyboardButton(texto, callback_data=f"investigacion_{tipo}"))
            
            keyboard.append(fila)
        
        if not desbloqueadas:
            keyboard.append([
                InlineKeyboardButton("🔒 MEJORAR LABORATORIO", callback_data="edificio_laboratorio")
            ])
        
        keyboard.append([
            InlineKeyboardButton("📋 VER COLA", callback_data="investigaciones_cola"),
            InlineKeyboardButton("🔄 ACTUALIZAR", callback_data="menu_investigaciones")
        ])
        
        if cola:
            cancel_row = []
            for i in range(min(len(cola), 3)):
                cancel_row.append(InlineKeyboardButton(f"❌ Cancelar {i+1}", callback_data=f"investigacion_cancelar_{i}"))
            keyboard.append(cancel_row)
        
        keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal")])
        
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", "themas/investigaciones.jpg")
        
    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()


# ================= SUBMENU DE INVESTIGACION ESPECIFICA (JUGADORES) =================

@requiere_login
async def submenu_investigacion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🔬 Muestra detalles de una investigacion especifica"""
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)
    
    user_id = query.from_user.id
    tipo = query.data.replace("investigacion_", "")
    
    if tipo not in INVESTIGACIONES:
        await enviar_menu_con_foto(update, "❌ Investigacion no encontrada", [], "HTML", f"themas/investigacion_{tipo}.jpg")
        return
    
    universo_id = get_current_universo()
    if not universo_id:
        universo_id = context.user_data.get('universo_id')
    
    old_universo = get_current_universo()
    set_current_universo(universo_id)
    
    try:
        config = INVESTIGACIONES[tipo]
        
        procesar_cola(user_id, universo_id)
        
        bonus_tecnocrata = obtener_bonificacion_tecnocrata(user_id, universo_id)
        bonus_red = obtener_bonificacion_red_investigaciones(user_id, universo_id)
        factor_investigacion_raza = obtener_factor_investigacion_raza(user_id, universo_id)
        
        recursos = obtener_recursos(user_id, universo_id)
        datos_inv = obtener_datos_investigacion(user_id, universo_id)
        nivel_actual = datos_inv["investigaciones"].get(tipo, 0)
        nivel_lab = obtener_nivel(user_id, "laboratorio", universo_id)
        nivel_red = obtener_nivel(user_id, "red_investigaciones", universo_id)
        slots_max = obtener_max_cola_investigacion(user_id, universo_id)
        cola = obtener_cola(user_id, universo_id)
        username_tag = AuthSystem.obtener_username(user_id)
        
        desbloqueadas = obtener_investigaciones_desbloqueadas(user_id, universo_id)
        esta_desbloqueada = tipo in desbloqueadas
        
        costo_proximo = calcular_costo(tipo, nivel_actual, universo_id) if nivel_actual < config["max_nivel"] else {}
        tiempo_proximo = calcular_tiempo(tipo, nivel_actual, nivel_lab, bonus_tecnocrata, bonus_red, factor_investigacion_raza, user_id, universo_id) if nivel_actual < config["max_nivel"] else 0
        tiempo_base = calcular_tiempo_base(tipo, nivel_actual, universo_id) if nivel_actual < config["max_nivel"] else 0
        
        cumple_req, msg_req = verificar_requisitos(user_id, tipo, universo_id)
        cumple_rec, msg_rec, total_faltante = verificar_recursos_suficientes(user_id, tipo, nivel_actual, universo_id) if nivel_actual < config["max_nivel"] else (False, "", 0)
        
        barra_nivel = barra_progreso_larga(nivel_actual, config["max_nivel"])
        
        mensaje = (
            f"🌌 ──────────────── 🌌\n"
            f"{config['icono']} <b>{config['nombre']}</b> - {username_tag}\n"
            f"🌌 ──────────────── 🌌\n\n"
            f"💰 <b>TUS RECURSOS:</b>\n"
            f"🔩 Metal: {abreviar_numero(recursos.get('metal', 0))}\n"
            f"💎 Cristal: {abreviar_numero(recursos.get('cristal', 0))}\n"
            f"🧪 Deuterio: {abreviar_numero(recursos.get('deuterio', 0))}\n\n"
            f"📊 <b>NIVEL ACTUAL:</b> {nivel_actual}/{config['max_nivel']}\n"
            f"   {barra_nivel}\n"
            f"🎯 <b>BONIFICACION:</b> {config['bonificacion']}\n\n"
        )
        
        if not esta_desbloqueada:
            mensaje += f"🔒 <b>TECNOLOGIA BLOQUEADA</b>\n\n"
            mensaje += f"🔑 <b>REQUISITOS NECESARIOS:</b>\n"
            for req_tipo, req_nivel in config["requisitos"].items():
                if req_tipo == "laboratorio":
                    nivel_actual_req = nivel_lab
                    req_nombre = "Laboratorio"
                else:
                    nivel_actual_req = datos_inv["investigaciones"].get(req_tipo, 0)
                    req_nombre = INVESTIGACIONES.get(req_tipo, {}).get("nombre", req_tipo)
                
                if nivel_actual_req >= req_nivel:
                    mensaje += f"   ✅ {req_nombre}: nivel {req_nivel} (tienes: {nivel_actual_req})\n"
                else:
                    mensaje += f"   ❌ {req_nombre}: nivel {req_nivel} (tienes: {nivel_actual_req})\n"
            mensaje += "\n"
        
        elif nivel_actual >= config["max_nivel"]:
            mensaje += f"🏆 <b>¡NIVEL MAXIMO ALCANZADO!</b>\n\n"
        else:
            tiempo_str = formatear_tiempo_corto(tiempo_proximo)
            
            mensaje += f"📈 <b>PROXIMO NIVEL ({nivel_actual + 1}):</b>\n\n"
            
            mensaje += f"💰 <b>COSTO:</b>\n"
            for recurso, cantidad in costo_proximo.items():
                icono = "🔩" if recurso == "metal" else "💎" if recurso == "cristal" else "🧪"
                disponible = recursos.get(recurso, 0)
                check = "✅" if disponible >= cantidad else "❌"
                mensaje += f"   {icono} {recurso.capitalize()}: {abreviar_numero(cantidad)} {check}\n"
            
            if not cumple_rec and total_faltante > 0:
                mensaje += f"\n💰 <b>TE FALTAN:</b> {abreviar_numero(total_faltante)} recursos\n"
            
            mensaje += f"\n⏱️ <b>TIEMPO:</b> {tiempo_str}\n"
            
            if tiempo_base > tiempo_proximo:
                ahorro = tiempo_base - tiempo_proximo
                ahorro_str = formatear_tiempo_corto(ahorro)
                mensaje += f"   ⚡ Ahorro total: -{ahorro_str}\n"
                if bonus_tecnocrata < 1.0:
                    porcentaje = int((1 - bonus_tecnocrata) * 100)
                    mensaje += f"   🔬 Tecnocrata: -{porcentaje}%\n"
                if bonus_red < 1.0:
                    porcentaje_red = int((1 - bonus_red) * 100)
                    mensaje += f"   🔗 Red Inv. (nivel {nivel_red}): -{porcentaje_red}%\n"
                if RAZAS_FACCIONES_DISPONIBLE and factor_investigacion_raza < 1.0:
                    pct = int((1 - factor_investigacion_raza) * 100)
                    mensaje += f"   🌍 Raza/Faccion: -{pct}%\n"
                oficiales_data = obtener_oficiales_usuario(user_id, universo_id)
                bonos = calcular_bonificaciones_totales(oficiales_data)
                velocidad = bonos.get("velocidad_investigacion", 0)
                if velocidad > 0:
                    mensaje += f"   🔬 Científico: -{velocidad}%\n"
            
            mensaje += f"📊 <b>SLOTS:</b> {len(cola)}/{slots_max}\n\n"
            
            mensaje += f"🔑 <b>REQUISITOS:</b>\n"
            for req_tipo, req_nivel in config["requisitos"].items():
                if req_tipo == "laboratorio":
                    nivel_actual_req = nivel_lab
                    req_nombre = "Laboratorio"
                else:
                    nivel_actual_req = datos_inv["investigaciones"].get(req_tipo, 0)
                    req_nombre = INVESTIGACIONES.get(req_tipo, {}).get("nombre", req_tipo)
                
                if nivel_actual_req >= req_nivel:
                    mensaje += f"   ✅ {req_nombre}: nivel {req_nivel} (tienes: {nivel_actual_req})\n"
                else:
                    mensaje += f"   ❌ {req_nombre}: nivel {req_nivel} (tienes: {nivel_actual_req})\n"
            mensaje += "\n"
        
        mensaje += f"📖 <b>DESCRIPCION:</b>\n{config['descripcion']}\n"
        mensaje += f"\n🌌 ──────────────── 🌌"
        
        if not cumple_req and esta_desbloqueada and nivel_actual < config["max_nivel"]:
            mensaje += f"\n\n❌ {msg_req}\n"
        
        keyboard = []
        
        puede_investigar = (
            esta_desbloqueada and
            nivel_actual < config["max_nivel"] and
            cumple_req and
            cumple_rec and
            len(cola) < slots_max
        )
        
        if puede_investigar:
            keyboard.append([
                InlineKeyboardButton(
                    f"🔬 INVESTIGAR NIVEL {nivel_actual + 1}",
                    callback_data=f"confirmar_investigar_{tipo}"
                )
            ])
        elif nivel_actual >= config["max_nivel"]:
            keyboard.append([
                InlineKeyboardButton("🏆 NIVEL MAXIMO", callback_data="noop")
            ])
        elif not esta_desbloqueada:
            keyboard.append([
                InlineKeyboardButton("🔒 BLOQUEADA", callback_data="noop")
            ])
        else:
            razon = []
            if not cumple_req:
                razon.append("REQUISITOS")
            if not cumple_rec:
                razon.append("RECURSOS")
            if len(cola) >= slots_max:
                razon.append("SLOTS")
            
            keyboard.append([
                InlineKeyboardButton(f"🔒 {', '.join(razon)}", callback_data="noop")
            ])
        
        keyboard.append([
            InlineKeyboardButton("◀️ VOLVER", callback_data="menu_investigaciones"),
            InlineKeyboardButton("🏠 MENU", callback_data="menu_principal")
        ])
        
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", f"themas/investigacion_{tipo}.jpg")
        
    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()


# ================= CONFIRMAR INVESTIGACION (estilo edificios) =================

@requiere_login
async def confirmar_investigacion_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """✅ Pantalla de confirmación antes de iniciar la investigación"""
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)

    user_id = query.from_user.id
    tipo = query.data.replace("confirmar_investigar_", "")

    if tipo not in INVESTIGACIONES:
        await enviar_menu_con_foto(update, "❌ Investigacion no valida", [], "HTML",
                                   f"themas/investigacion_{tipo}.jpg")
        return

    universo_id = get_current_universo() or context.user_data.get('universo_id')
    if not universo_id:
        await enviar_menu_con_foto(update, "❌ Sin universo", [], "HTML",
                                   f"themas/investigacion_{tipo}.jpg")
        return

    old_universo = get_current_universo()
    set_current_universo(universo_id)

    try:
        config = INVESTIGACIONES[tipo]

        procesar_cola(user_id, universo_id)

        # ─── Validar que sigue siendo posible ───
        datos_inv = obtener_datos_investigacion(user_id, universo_id)
        nivel_actual = datos_inv["investigaciones"].get(tipo, 0)
        nivel_lab = obtener_nivel(user_id, "laboratorio", universo_id)
        cola = obtener_cola(user_id, universo_id)
        slots_max = obtener_max_cola_investigacion(user_id, universo_id)

        if nivel_actual >= config["max_nivel"]:
            await safe_answer(query, "🏆 Nivel maximo", show_alert=True)
            return

        if len(cola) >= slots_max:
            await safe_answer(query, f"❌ Slots llenos ({len(cola)}/{slots_max})", show_alert=True)
            return

        # ─── Calcular datos para mostrar ───
        bonus_tecnocrata = obtener_bonificacion_tecnocrata(user_id, universo_id)
        bonus_red = obtener_bonificacion_red_investigaciones(user_id, universo_id)
        factor_raza = obtener_factor_investigacion_raza(user_id, universo_id)

        costo = calcular_costo(tipo, nivel_actual, universo_id)
        tiempo = calcular_tiempo(tipo, nivel_actual, nivel_lab,
                                 bonus_tecnocrata, bonus_red, factor_raza,
                                 user_id, universo_id)
        tiempo_str = formatear_tiempo_corto(tiempo)
        recursos = obtener_recursos(user_id, universo_id)

        # ─── Construir mensaje estilo edificios ───
        mensaje = (
            f"🌌 ──────────────── 🌌\n"
            f"✅ <b>CONFIRMAR INVESTIGACION</b>\n"
            f"🌌 ──────────────── 🌌\n\n"
            f"{config['icono']} <b>{config['nombre']}</b>\n"
            f"├ Nivel actual: {nivel_actual}\n"
            f"├ Nivel objetivo: <b>{nivel_actual + 1}</b>\n"
            f"├ Tiempo: {tiempo_str}\n"
            f"├ Posicion en cola: {len(cola) + 1}/{slots_max}\n"
            f"└ Costo:\n"
        )
        for r, c in costo.items():
            icono = "🔩" if r == "metal" else "💎" if r == "cristal" else "🧪"
            disponible = recursos.get(r, 0)
            mensaje += f"   {icono} {r.capitalize()}: {abreviar_numero(c)} (tienes {abreviar_numero(disponible)})\n"

        mensaje += f"\n¿Confirmas?\n🌌 ──────────────── 🌌"

        keyboard = [[
            InlineKeyboardButton("✅ CONFIRMAR", callback_data=f"construir_investigacion_{tipo}"),
            InlineKeyboardButton("❌ CANCELAR", callback_data=f"investigacion_{tipo}")
        ]]

        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML",
                                   f"themas/investigacion_{tipo}.jpg")

    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()


# ================= INICIAR INVESTIGACION HANDLER (JUGADORES) =================

@requiere_login
async def iniciar_investigacion_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🔬 Ejecuta el inicio de investigacion (recibe callback construir_investigacion_)"""
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)
    
    user_id = query.from_user.id
    tipo = query.data.replace("construir_investigacion_", "")
    
    universo_id = get_current_universo()
    if not universo_id:
        universo_id = context.user_data.get('universo_id')
    
    old_universo = get_current_universo()
    set_current_universo(universo_id)
    
    try:
        exito, mensaje = iniciar_investigacion_db(user_id, tipo, universo_id)
        
        if exito:
            keyboard = [
                [InlineKeyboardButton("📋 VER COLA", callback_data="investigaciones_cola")],
                [InlineKeyboardButton("🔄 VER ESTADO", callback_data=f"investigacion_{tipo}")],
                [InlineKeyboardButton("🏠 MENU", callback_data="menu_principal")]
            ]
            # 🔥 FIX: usar helper seguro (el mensaje anterior tiene foto)
            await _safe_edit_investigaciones(
                query,
                text=mensaje,
                reply_markup=InlineKeyboardMarkup(keyboard),
                parse_mode="HTML"
            )
        else:
            keyboard = [
                [InlineKeyboardButton("🔄 REINTENTAR", callback_data=f"investigacion_{tipo}")],
                [InlineKeyboardButton("◀️ VOLVER", callback_data="menu_investigaciones")]
            ]
            await enviar_menu_con_foto(
                update,
                f"❌ <b>ERROR</b>\n\n{mensaje}",
                keyboard,
                "HTML",
                f"themas/investigacion_{tipo}.jpg"
            )
    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()


# ================= VER COLA INVESTIGACION =================

@requiere_login
async def ver_cola_investigacion_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📋 Muestra la cola de investigacion"""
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
        procesar_cola(user_id, universo_id)
        cola = obtener_cola(user_id, universo_id)
        max_cola = obtener_max_cola_investigacion(user_id, universo_id)
        username_tag = AuthSystem.obtener_username(user_id)
        tiempo_total = calcular_tiempo_total_cola(cola)
        costo_total = calcular_costo_total_cola(cola)
        
        if not cola:
            mensaje = (
                f"🌌 ──────────────── 🌌\n"
                f"📋 <b>COLA DE INVESTIGACION</b> - {username_tag}\n"
                f"🌌 ──────────────── 🌌\n\n"
                f"📭 No hay investigaciones en curso.\n\n"
                f"🌌 ──────────────── 🌌"
            )
            keyboard = [
                [InlineKeyboardButton("🔬 INVESTIGAR", callback_data="menu_investigaciones")],
                [InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal")]
            ]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", "themas/investigaciones_cola.jpg")
        else:
            ahora = datetime.now()
            mensaje = (
                f"🌌 ──────────────── 🌌\n"
                f"📋 <b>COLA DE INVESTIGACION</b> - {username_tag}\n"
                f"🌌 ──────────────── 🌌\n"
                f"📊 {len(cola)}/{max_cola} | ⏱️ Total: {formatear_tiempo_corto(tiempo_total)}\n\n"
            )
            
            for idx, item in enumerate(cola, 1):
                fin = datetime.strptime(item["fin"], "%Y-%m-%d %H:%M:%S")
                seg = max(0, (fin - ahora).total_seconds())
                barra = barra_progreso_3c(item["tiempo_total"] - item["tiempo_restante"], item["tiempo_total"])
                config = INVESTIGACIONES.get(item["tipo"], {})
                icono = config.get("icono", "🔬")
                nombre = config.get("nombre", item["tipo"])
                mensaje += f"{idx}. {icono} <b>{nombre}</b>\n"
                mensaje += f"   Nivel {item['nivel_actual']} → {item['nivel_objetivo']}\n"
                mensaje += f"   {barra} {formatear_tiempo_corto(int(seg))}\n\n"
            
            if any(costo_total.values()):
                mensaje += f"💰 Recursos comprometidos:\n"
                if costo_total.get("metal", 0) > 0:
                    mensaje += f"   🔩 Metal: {abreviar_numero(costo_total['metal'])}\n"
                if costo_total.get("cristal", 0) > 0:
                    mensaje += f"   💎 Cristal: {abreviar_numero(costo_total['cristal'])}\n"
                if costo_total.get("deuterio", 0) > 0:
                    mensaje += f"   🧪 Deuterio: {abreviar_numero(costo_total['deuterio'])}\n"
                mensaje += "\n"
            
            mensaje += f"🌌 ──────────────── 🌌"
            
            keyboard = [
                [InlineKeyboardButton("🔄 ACTUALIZAR", callback_data="investigaciones_cola")],
                [InlineKeyboardButton("🔬 INVESTIGAR", callback_data="menu_investigaciones")],
                [InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal")]
            ]
            cancel_row = []
            for i in range(min(len(cola), 3)):
                cancel_row.append(InlineKeyboardButton(f"❌ Cancelar {i+1}", callback_data=f"investigacion_cancelar_{i}"))
            keyboard.insert(0, cancel_row)
            
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", "themas/investigaciones_cola.jpg")
        
    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()


# ================= CANCELAR INVESTIGACION =================

@requiere_login
async def cancelar_investigacion_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """❌ Cancela una investigacion en la cola"""
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)
    
    user_id = query.from_user.id
    try:
        posicion = int(query.data.split("_")[2])
    except (IndexError, ValueError):
        return
    universo_id = get_current_universo()
    if not universo_id:
        universo_id = context.user_data.get('universo_id')
    
    old_universo = get_current_universo()
    set_current_universo(universo_id)
    
    try:
        exito, mensaje, reembolso = cancelar_investigacion(user_id, posicion, universo_id)
        
        if exito:
            texto = (
                f"🌌 ──────────────── 🌌\n"
                f"✅ <b>INVESTIGACION CANCELADA</b>\n"
                f"🌌 ──────────────── 🌌\n\n"
                f"{mensaje}"
            )
            if reembolso:
                texto += f"\n\n💰 <b>REEMBOLSO (50%):</b>\n"
                for recurso, cantidad in reembolso.items():
                    icono = "🔩" if recurso == "metal" else "💎" if recurso == "cristal" else "🧪"
                    texto += f"{icono} {recurso.capitalize()}: {abreviar_numero(cantidad)}\n"
            texto += f"\n🌌 ──────────────── 🌌"
            
            keyboard = [
                [InlineKeyboardButton("📋 VER COLA", callback_data="investigaciones_cola")],
                [InlineKeyboardButton("🔬 INVESTIGAR", callback_data="menu_investigaciones")],
                [InlineKeyboardButton("🏠 MENU", callback_data="menu_principal")]
            ]
            # 🔥 FIX: usar helper seguro
            await _safe_edit_investigaciones(
                query,
                text=texto,
                reply_markup=InlineKeyboardMarkup(keyboard),
                parse_mode="HTML"
            )
        else:
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="investigaciones_cola")]]
            await enviar_menu_con_foto(update, f"❌ <b>ERROR</b>\n\n{mensaje}", keyboard, "HTML", "themas/investigaciones_cola.jpg")
    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()


# ================= 🛠️ HANDLERS DE ADMINISTRACION (MEJORAR INVESTIGACIONES) =================

def obtener_universos_activos() -> list:
    try:
        from auth_system import obtener_universos
        universos = obtener_universos()
        return [u for u in universos if u.get("activo", True)]
    except Exception as e:
        logger.error(f"❌ Error obteniendo universos activos: {e}")
        return []


def obtener_lista_usuarios_por_universo(universo_id: int) -> list:
    from database import UNIVERSOS_DIR
    usuarios_file = os.path.join(UNIVERSOS_DIR, f"universo_{universo_id}", "data", "usuarios.json")
    usuarios_data = load_json(usuarios_file, {})
    resultado = []
    for uid_str, data in usuarios_data.items():
        try:
            uid = int(uid_str)
        except (ValueError, TypeError):
            continue
        username = data.get("username", f"Usuario {uid}")
        resultado.append((uid, username))
    return resultado


def obtener_todos_usuarios_por_universo(universo_id: int) -> list:
    from database import UNIVERSOS_DIR
    usuarios_file = os.path.join(UNIVERSOS_DIR, f"universo_{universo_id}", "data", "usuarios.json")
    usuarios_data = load_json(usuarios_file, {})
    resultado = []
    for uid in usuarios_data.keys():
        try:
            resultado.append(int(uid))
        except (ValueError, TypeError):
            continue
    return resultado


def buscar_usuarios_por_nombre(usuarios: list, termino: str) -> list:
    termino = termino.lower().strip()
    resultados = []
    for uid, nombre in usuarios:
        if termino in nombre.lower() or termino in str(uid):
            resultados.append((uid, nombre))
    return resultados


def obtener_username_display(user_id: int) -> str:
    from auth_system import obtener_usuario_global
    usuario = obtener_usuario_global(user_id)
    username = usuario.get("username", f"Usuario {user_id}")
    if not username.startswith('@'):
        return f"@{username}"
    return username


# ================= 🛠️ HANDLERS DE ADMIN - MEJORAR INVESTIGACIONES =================

@requiere_admin
async def admin_mejorar_investigacion_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🔬 Menu principal para mejorar investigaciones (ADMIN) - PRIMERO SELECCIONAR UNIVERSO"""
    query = update.callback_query
    if not query:
        return ConversationHandler.END
    await safe_answer(query)
    
    universos = obtener_universos_activos()
    
    if not universos:
        await enviar_menu_con_foto(
            update,
            "❌ <b>No hay universos activos</b>\n\nPrimero crea un universo en el panel de administracion global.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")]],
            "HTML",
            "themas/admin_investigaciones.jpg"
        )
        return ConversationHandler.END
    
    mensaje = (
        f"🌌 ──────────────── 🌌\n"
        f"🔬 <b>MEJORAR INVESTIGACION</b>\n"
        f"🌌 ──────────────── 🌌\n\n"
        f"🌌 <b>SELECCIONA EL UNIVERSO</b>\n\n"
        f"Selecciona a que universo quieres mejorar las investigaciones:\n"
    )
    
    keyboard = []
    for universo in universos:
        universo_id = universo.get("id")
        nombre = universo.get("nombre", f"Universo {universo_id}")
        keyboard.append([InlineKeyboardButton(
            f"🌌 {nombre}",
            callback_data=f"admin_investigacion_universo_{universo_id}"
        )])
    
    keyboard.append([InlineKeyboardButton("◀️ CANCELAR", callback_data="panel_admin")])
    
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", "themas/admin_investigaciones.jpg")
    
    return SELECCIONAR_UNIVERSO_ADMIN


@requiere_admin
async def admin_seleccionar_universo_investigacion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🌌 Selecciona el universo y muestra lista de usuarios"""
    query = update.callback_query
    if not query:
        return ConversationHandler.END
    await safe_answer(query)
    
    try:
        universo_id = int(query.data.split("_")[-1])
    except (IndexError, ValueError):
        return ConversationHandler.END
    context.user_data['admin_investigacion_universo'] = universo_id
    
    usuarios = obtener_lista_usuarios_por_universo(universo_id)
    if not usuarios:
        await enviar_menu_con_foto(
            update,
            f"❌ No hay usuarios registrados en el universo {universo_id}.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_mejorar_investigacion")]],
            "HTML",
            "themas/admin_investigaciones.jpg"
        )
        return ConversationHandler.END
    
    context.user_data['admin_investigacion_usuarios'] = usuarios
    context.user_data['admin_investigacion_pagina'] = 0
    
    await admin_mostrar_seleccion_usuario_investigacion(update, context, 0)
    return SELECCIONAR_USUARIO_ADMIN


async def admin_mostrar_seleccion_usuario_investigacion(update: Update, context: ContextTypes.DEFAULT_TYPE, pagina: int):
    """👥 Muestra lista paginada de usuarios"""
    query = update.callback_query
    usuarios = context.user_data.get('admin_investigacion_usuarios', [])
    total = len(usuarios)
    por_pagina = USUARIOS_POR_PAGINA
    total_paginas = max(1, (total + por_pagina - 1) // por_pagina)
    pagina = max(0, min(pagina, total_paginas - 1))
    inicio = pagina * por_pagina
    fin = min(inicio + por_pagina, total)
    
    texto = (
        f"🌌 ──────────────── 🌌\n"
        f"👥 <b>SELECCIONAR USUARIO</b> (pag {pagina+1}/{total_paginas})\n"
        f"🌌 ──────────────── 🌌\n\n"
    )
    
    keyboard = []
    for uid, nombre in usuarios[inicio:fin]:
        texto += f"👤 {nombre}\n"
        keyboard.append([InlineKeyboardButton(
            f"👤 {nombre[:20]}",
            callback_data=f"admin_investigacion_user_{uid}"
        )])
    
    nav = []
    if pagina > 0:
        nav.append(InlineKeyboardButton("⬅️ ANTERIOR", callback_data=f"admin_investigacion_page:{pagina-1}"))
    if pagina < total_paginas - 1:
        nav.append(InlineKeyboardButton("➡️ SIGUIENTE", callback_data=f"admin_investigacion_page:{pagina+1}"))
    if nav:
        keyboard.append(nav)
    
    keyboard.append([InlineKeyboardButton("📋 TODOS", callback_data="admin_investigacion_todos")])
    keyboard.append([InlineKeyboardButton("🔍 BUSCAR", callback_data="admin_investigacion_buscar")])
    keyboard.append([InlineKeyboardButton("◀️ CANCELAR", callback_data="panel_admin")])
    
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", "themas/admin_investigaciones.jpg")


async def admin_cambiar_pagina_investigacion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📄 Cambia de pagina en la lista de usuarios"""
    query = update.callback_query
    if not query:
        return SELECCIONAR_USUARIO_ADMIN
    await safe_answer(query)
    try:
        pagina = int(query.data.split(":")[1])
    except (IndexError, ValueError):
        pagina = 0
    await admin_mostrar_seleccion_usuario_investigacion(update, context, pagina)
    return SELECCIONAR_USUARIO_ADMIN


async def admin_iniciar_busqueda_investigacion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🔍 Inicia busqueda de usuario"""
    query = update.callback_query
    if not query:
        return ConversationHandler.END
    await safe_answer(query)
    # 🔥 FIX: usar helper seguro
    await _safe_edit_investigaciones(
        query,
        "🔍 Escribe el nombre o ID del usuario a buscar:\n\n"
        "<i>Escribe /cancelar para volver</i>",
        parse_mode="HTML"
    )
    return ESPERANDO_BUSQUEDA_ADMIN


async def admin_procesar_busqueda_investigacion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📝 Procesa busqueda de usuario"""
    if not update.message or not update.message.text:
        return ESPERANDO_BUSQUEDA_ADMIN
    
    termino = update.message.text.strip()
    usuarios = context.user_data.get('admin_investigacion_usuarios', [])
    filtrados = buscar_usuarios_por_nombre(usuarios, termino)
    
    if not filtrados:
        await update.message.reply_text(
            f"❌ No se encontraron usuarios con '{termino}'.",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("🔍 INTENTAR DE NUEVO", callback_data="admin_investigacion_buscar"),
                InlineKeyboardButton("◀️ CANCELAR", callback_data="panel_admin")
            ]])
        )
        return ESPERANDO_BUSQUEDA_ADMIN
    
    context.user_data['admin_investigacion_usuarios'] = filtrados
    context.user_data['admin_investigacion_pagina'] = 0
    
    # 🔒 FIX: construir un update "falso" que apunte al mensaje, sin FakeQuery roto
    # Mostramos la lista como un mensaje NUEVO (no podemos editar el mensaje original del admin)
    texto = (
        f"🌌 ──────────────── 🌌\n"
        f"👥 <b>RESULTADOS DE BUSQUEDA</b>: '{termino}'\n"
        f"🌌 ──────────────── 🌌\n\n"
    )
    keyboard = []
    for uid, nombre in filtrados[:USUARIOS_POR_PAGINA]:
        texto += f"👤 {nombre}\n"
        keyboard.append([InlineKeyboardButton(
            f"👤 {nombre[:20]}",
            callback_data=f"admin_investigacion_user_{uid}"
        )])
    keyboard.append([InlineKeyboardButton("📋 TODOS", callback_data="admin_investigacion_todos")])
    keyboard.append([InlineKeyboardButton("◀️ CANCELAR", callback_data="panel_admin")])
    
    await update.message.reply_text(
        texto,
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="HTML"
    )
    return SELECCIONAR_USUARIO_ADMIN


async def admin_limpiar_busqueda_investigacion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🧹 Limpia busqueda y muestra todos"""
    query = update.callback_query
    if not query:
        return SELECCIONAR_USUARIO_ADMIN
    await safe_answer(query)
    universo_id = context.user_data.get('admin_investigacion_universo')
    usuarios = obtener_lista_usuarios_por_universo(universo_id)
    context.user_data['admin_investigacion_usuarios'] = usuarios
    context.user_data['admin_investigacion_pagina'] = 0
    await admin_mostrar_seleccion_usuario_investigacion(update, context, 0)
    return SELECCIONAR_USUARIO_ADMIN


async def admin_seleccionar_usuario_investigacion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """👤 Selecciona usuario para mejorar investigaciones"""
    query = update.callback_query
    if not query:
        return ConversationHandler.END
    await safe_answer(query)
    
    if query.data == "admin_investigacion_todos":
        context.user_data['admin_investigacion_todos'] = True
        texto_usuario = "A TODOS los usuarios del universo"
    else:
        try:
            user_id = int(query.data.split("_")[3])
        except (IndexError, ValueError):
            return ConversationHandler.END
        context.user_data['admin_investigacion_user'] = user_id
        context.user_data['admin_investigacion_todos'] = False
        texto_usuario = f"@{obtener_username_display(user_id)}"
    
    mensaje = (
        f"🌌 ──────────────── 🌌\n"
        f"🔬 <b>MEJORAR INVESTIGACION</b>\n"
        f"🌌 ──────────────── 🌌\n\n"
        f"👤 Usuario: {texto_usuario}\n\n"
        f"Selecciona la investigacion a mejorar:\n\n"
    )
    
    keyboard = []
    for inv_id, config in INVESTIGACIONES.items():
        keyboard.append([InlineKeyboardButton(
            f"{config['icono']} {config['nombre']}",
            callback_data=f"admin_investigacion_tipo_{inv_id}"
        )])
    
    keyboard.append([InlineKeyboardButton("◀️ CANCELAR", callback_data="panel_admin")])
    
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", "themas/admin_investigaciones.jpg")
    
    return INGRESAR_INVESTIGACION_ADMIN


async def admin_seleccionar_tipo_investigacion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🔬 Selecciona el tipo de investigacion a mejorar"""
    query = update.callback_query
    if not query:
        return ConversationHandler.END
    await safe_answer(query)
    
    inv_id = query.data.replace("admin_investigacion_tipo_", "")
    context.user_data['admin_investigacion_tipo'] = inv_id
    
    config = INVESTIGACIONES[inv_id]
    # 🔥 FIX: usar helper seguro
    await _safe_edit_investigaciones(
        query,
        f"🌌 ──────────────── 🌌\n"
        f"🔬 <b>MEJORAR {config['nombre']}</b>\n"
        f"🌌 ──────────────── 🌌\n\n"
        f"Escribe el <b>NUEVO NIVEL</b> (0-{config['max_nivel']}):\n\n"
        f"<i>Ejemplo: 5</i>\n\n"
        f"🌌 ──────────────── 🌌",
        parse_mode="HTML"
    )
    return INGRESAR_NIVEL_ADMIN


async def admin_ingresar_nivel_investigacion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📝 Recibe nivel y ejecuta la mejora"""
    if not update.message or not update.message.text:
        return INGRESAR_NIVEL_ADMIN
    
    try:
        nuevo_nivel = int(update.message.text.strip())
    except ValueError:
        await update.message.reply_text("❌ Por favor, ingresa un numero valido.")
        return INGRESAR_NIVEL_ADMIN
    
    if nuevo_nivel < 0:
        await update.message.reply_text("❌ El nivel no puede ser negativo.")
        return INGRESAR_NIVEL_ADMIN
    
    user_id = update.effective_user.id
    admin_username = AuthSystem.obtener_username(user_id)
    universo_id = context.user_data.get('admin_investigacion_universo')
    inv_id = context.user_data.get('admin_investigacion_tipo')
    target_user = context.user_data.get('admin_investigacion_user')
    es_todos = context.user_data.get('admin_investigacion_todos', False)
    
    config = INVESTIGACIONES.get(inv_id)
    if not config:
        await update.message.reply_text("❌ Investigacion no valida.")
        return ConversationHandler.END
    
    if nuevo_nivel > config["max_nivel"]:
        await update.message.reply_text(f"❌ El nivel maximo es {config['max_nivel']}.")
        return INGRESAR_NIVEL_ADMIN
    
    if es_todos:
        usuarios = obtener_todos_usuarios_por_universo(universo_id)
        procesados = 0
        for uid in usuarios:
            try:
                datos_inv = obtener_datos_investigacion(uid, universo_id)
                datos_inv["investigaciones"][inv_id] = nuevo_nivel
                guardar_investigacion(uid, datos_inv["investigaciones"], None, universo_id)
                procesados += 1
                try:
                    await context.bot.send_message(
                        chat_id=uid,
                        text=(
                            f"🔬 <b>¡INVESTIGACION MEJORADA!</b>\n\n"
                            f"{config['icono']} {config['nombre']}\n"
                            f"📊 Nuevo nivel: {nuevo_nivel}\n"
                            f"👑 Admin: {admin_username}\n\n"
                            f"🌌 Universo: {universo_id}"
                        ),
                        parse_mode="HTML"
                    )
                except Exception as e:
                    logger.error(f"Error notificando a {uid}: {e}")
            except Exception as e:
                logger.error(f"Error mejorando investigacion a {uid}: {e}")
        
        mensaje = (
            f"✅ <b>INVESTIGACION MEJORADA A TODOS</b>\n\n"
            f"{config['icono']} {config['nombre']}\n"
            f"📊 Nuevo nivel: {nuevo_nivel}\n"
            f"👥 Usuarios afectados: {procesados}\n"
            f"👑 Admin: {admin_username}\n"
            f"🌌 Universo: {universo_id}"
        )
    else:
        datos_inv = obtener_datos_investigacion(target_user, universo_id)
        datos_inv["investigaciones"][inv_id] = nuevo_nivel
        guardar_investigacion(target_user, datos_inv["investigaciones"], None, universo_id)
        
        try:
            await context.bot.send_message(
                chat_id=target_user,
                text=(
                    f"🔬 <b>¡INVESTIGACION MEJORADA!</b>\n\n"
                    f"{config['icono']} {config['nombre']}\n"
                    f"📊 Nuevo nivel: {nuevo_nivel}\n"
                    f"👑 Admin: {admin_username}\n\n"
                    f"🌌 Universo: {universo_id}"
                ),
                parse_mode="HTML"
            )
        except Exception as e:
            logger.error(f"Error notificando a {target_user}: {e}")
        
        mensaje = (
            f"✅ <b>INVESTIGACION MEJORADA</b>\n\n"
            f"{config['icono']} {config['nombre']}\n"
            f"📊 Nuevo nivel: {nuevo_nivel}\n"
            f"👤 Usuario: @{obtener_username_display(target_user)}\n"
            f"👑 Admin: {admin_username}\n"
            f"🌌 Universo: {universo_id}"
        )
    
    keyboard = [
        [InlineKeyboardButton("🔬 SEGUIR MEJORANDO", callback_data="admin_mejorar_investigacion")],
        [InlineKeyboardButton("◀️ VOLVER AL PANEL", callback_data="panel_admin")]
    ]
    await update.message.reply_text(mensaje, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")
    
    for key in ['admin_investigacion_user', 'admin_investigacion_todos', 'admin_investigacion_tipo',
                'admin_investigacion_usuarios', 'admin_investigacion_pagina']:
        context.user_data.pop(key, None)
    
    return ConversationHandler.END


# ================= 🕐 TAREA PROGRAMADA =================

async def procesar_colas_background(context: ContextTypes.DEFAULT_TYPE):
    """🔄 Procesa todas las colas de investigacion en todos los universos"""
    logger.info("🔄 Procesando colas de investigacion...")
    
    try:
        from auth_system import obtener_universos
        universos = obtener_universos()
    except Exception as e:
        logger.warning(f"⚠️ No se pudo listar universos: {e}")
        return
    
    for universo in universos:
        universo_id = universo.get("id")
        if universo_id and universo.get("activo", True):
            logger.info(f"🌌 Procesando investigaciones en universo {universo_id}...")
            colas_data = load_json("investigaciones.json", {}, universo_id=universo_id)
            for user_id_str in colas_data.get("colas", {}).keys():
                try:
                    user_id = int(user_id_str)
                    procesar_cola(user_id, universo_id)
                except Exception as e:
                    logger.error(f"❌ Error procesando investigacion de {user_id_str} en universo {universo_id}: {e}")
    
    logger.info("✅ Colas de investigacion procesadas")


# ================= CONVERSATION HANDLER DE ADMIN =================

async def _cancelar_admin_conv(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🔒 FIX: cancelación válida (coroutine) en vez de lambda."""
    if update.callback_query:
        await safe_answer(update.callback_query)
    for key in ['admin_investigacion_user', 'admin_investigacion_todos', 'admin_investigacion_tipo',
                'admin_investigacion_usuarios', 'admin_investigacion_pagina']:
        context.user_data.pop(key, None)
    if update.message:
        await update.message.reply_text("❌ Operación cancelada.")
    return ConversationHandler.END


def obtener_conversation_handler_admin_investigaciones():
    """🔄 Retorna el ConversationHandler para mejorar investigaciones"""
    
    admin_conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(admin_mejorar_investigacion_menu, pattern="^admin_mejorar_investigacion$")],
        states={
            SELECCIONAR_UNIVERSO_ADMIN: [
                CallbackQueryHandler(admin_seleccionar_universo_investigacion, pattern="^admin_investigacion_universo_"),
                CallbackQueryHandler(_cancelar_admin_conv, pattern="^panel_admin$"),
            ],
            SELECCIONAR_USUARIO_ADMIN: [
                CallbackQueryHandler(admin_cambiar_pagina_investigacion, pattern="^admin_investigacion_page:"),
                CallbackQueryHandler(admin_iniciar_busqueda_investigacion, pattern="^admin_investigacion_buscar$"),
                CallbackQueryHandler(admin_limpiar_busqueda_investigacion, pattern="^admin_investigacion_limpiar_busqueda$"),
                CallbackQueryHandler(admin_seleccionar_usuario_investigacion, pattern="^admin_investigacion_user_"),
                CallbackQueryHandler(admin_seleccionar_usuario_investigacion, pattern="^admin_investigacion_todos$"),
                CallbackQueryHandler(_cancelar_admin_conv, pattern="^panel_admin$"),
            ],
            ESPERANDO_BUSQUEDA_ADMIN: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, admin_procesar_busqueda_investigacion),
                CommandHandler("cancelar", _cancelar_admin_conv),
            ],
            INGRESAR_INVESTIGACION_ADMIN: [
                CallbackQueryHandler(admin_seleccionar_tipo_investigacion, pattern="^admin_investigacion_tipo_"),
                CallbackQueryHandler(_cancelar_admin_conv, pattern="^panel_admin$"),
            ],
            INGRESAR_NIVEL_ADMIN: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, admin_ingresar_nivel_investigacion),
                CommandHandler("cancelar", _cancelar_admin_conv),
            ],
        },
        fallbacks=[
            CommandHandler("cancelar", _cancelar_admin_conv),
            CallbackQueryHandler(_cancelar_admin_conv, pattern="^panel_admin$"),
        ],
        name="admin_investigaciones",
        persistent=False,
        allow_reentry=True,   # 🔒 FIX
    )
    
    return admin_conv


# ================= EXPORTAR =================

__all__ = [
    'menu_investigaciones_principal',
    'submenu_investigacion',
    'confirmar_investigacion_handler',
    'iniciar_investigacion_handler',
    'ver_cola_investigacion_handler',
    'cancelar_investigacion_handler',
    'procesar_colas_background',
    'admin_mejorar_investigacion_menu',
    'obtener_conversation_handler_admin_investigaciones',
    'INVESTIGACIONES',
    'obtener_datos_investigacion',
    'obtener_nivel_investigacion',
    'obtener_factor_investigacion_raza',
    # Helpers
    'safe_answer',
    '_safe_edit_investigaciones',
    # Estados admin (por si se registran en otro sitio)
    'SELECCIONAR_UNIVERSO_ADMIN',
    'SELECCIONAR_USUARIO_ADMIN',
    'INGRESAR_INVESTIGACION_ADMIN',
    'INGRESAR_NIVEL_ADMIN',
    'ESPERANDO_BUSQUEDA_ADMIN',
]
