#!/usr/bin/env python3
# -*- coding: utf-8 -*-

# ██████╗ ███████╗████████╗██████╗  █████╗ ██╗     ███████╗
# ██╔══██╗██╔════╝╚══██╔══╝██╔══██╗██╔══██╗██║     ██╔════╝
# ██████╔╝███████╗   ██║   ██████╔╝███████║██║     ███████╗
# ██╔══██╗╚════██║   ██║   ██╔══██╗██╔══██║██║     ╚════██║
# ██║  ██║███████║   ██║   ██║  ██║██║  ██║███████╗███████║
# ╚═╝  ╚═╝╚══════╝   ╚═╝   ╚═╝  ╚═╝╚═╝  ╚═╝╚══════╝╚══════╝

# 🚀 ASTRO.IO v2.5.11 🚀
# 🚀 flota.py - SISTEMA DE CONSTRUCCIÓN DE NAVES CON COLAS EN TIEMPO REAL
# 🛠️ Incluye ADMINISTRACIÓN: Regalar naves (con selección de universo y usuario)
# ✅ MULTI-UNIVERSO: Cada universo tiene su propia flota y colas
# ✅ VIP: Reducción de tiempo de construcción según nivel VIP
# ✅ MISIONES DIARIAS: actualiza progreso de "naves_construidas"
# ✅ RAZAS Y FACCIONES: aplica bonificación de velocidad de naves (usando obtener_factor_velocidad)
# ✅ 🌙 SOPORTE PARA LUNAS: flota propia, construcción desde la luna, recursos de la luna
# ✅ 🛡️ NAVES ACTUALIZADAS CON ESTADÍSTICAS FINALES SEGÚN ESPECIFICACIONES
# ✅ 🔧 REQUISITOS ACTUALIZADOS SEGÚN ESPECIFICACIONES FINALES
# ✅ 🎯 TODAS LAS NAVES CON REQUISITOS PROGRESIVOS Y BALANCEADOS
# ✅ 🔥 NUEVO: funciones para cálculo de poder, consumo y utilidades para guerra
# 📸 MODIFICADO: Todos los menús ahora muestran imágenes personalizadas
# 📐 MODIFICADO: Separadores unificados a 20 caracteres
# 🔥 FIX: Lookahead negativo en patrón de cantidad personalizada (no roba callbacks de defensa)
# 🔒 FIX: safe_answer() + _safe_edit_flota() robusto (evita crashes por query expirado/foto)
# 🔒 FIX: import de login con fallback + _obtener_username_seguro()
# 🔒 FIX: FakeQuery eliminado de admin_procesar_busqueda_flota
# 🔒 FIX: lambda u,c: ConversationHandler.END → coroutine _cancelar_conv
# 🔒 FIX: estados admin renumerados a range(110, 115) (evita colisión)
# 🔒 FIX: Encoding reparado (UTF-8 correcto)
# 🔒 FIX: guards `if not query: return` en handlers

import os
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional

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
            logger.warning("⚠️ [flota] Query expirado, ignorando answer()")
            return False
        elif "already answered" in s.lower() or "query is already" in s.lower():
            logger.debug("ℹ️ [flota] Query ya respondido, ignorando answer()")
            return False
        logger.error(f"❌ [flota] Error al responder query: {e}")
        return False
    except Exception as e:
        logger.error(f"❌ [flota] Error inesperado al responder query: {e}")
        return False


# ═══════════════════════════════════════════════════════════════
# 🔒 HELPER: edición segura (foto O texto)
# ═══════════════════════════════════════════════════════════════
async def _safe_edit_flota(query, text=None, **kwargs):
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
                    return None
                elif "query is too old" in s2 or "query id is invalid" in s2:
                    return None
                logger.error(f"❌ [flota] Error editando caption: {e2}")
                return None
        elif "message is not modified" in s:
            return None
        elif "query is too old" in s or "query id is invalid" in s:
            return None
        logger.error(f"❌ [flota] Error editando mensaje: {e}")
        return None
    except Exception as e:
        logger.error(f"❌ [flota] Error inesperado al editar: {e}")
        return None


# ═══════════════════════════════════════════════════════════════
# 🔒 IMPORTS CON FALLBACK
# ═══════════════════════════════════════════════════════════════
try:
    from login import AuthSystem, requiere_login, requiere_admin
except ImportError:
    try:
        from auth_system import requiere_login, requiere_admin
    except ImportError:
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
                return f"@{user_id}"
    AuthSystem = _AuthSystemFallback
    logger.warning("⚠️ [flota] login.AuthSystem no disponible, usando fallback")

from database import load_json, save_json, set_current_universo, get_current_universo, clear_current_universo
from utils import abreviar_numero
from edificios import obtener_nivel, obtener_bonificacion_nano_bot
from auth_system import enviar_menu_con_foto

# ========== 👑 IMPORTAR OFICIALES Y VIP ==========
from oficiales import (
    obtener_oficiales_usuario,
    calcular_bonificaciones_totales
)
from vip import aplicar_reduccion_tiempo_vuelo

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
    from razas_facciones import obtener_bonificaciones_completas, obtener_factor_velocidad
    RAZAS_FACCIONES_DISPONIBLE = True
except ImportError:
    RAZAS_FACCIONES_DISPONIBLE = False
    def obtener_bonificaciones_completas(*args, **kwargs):
        return {}
    def obtener_factor_velocidad(*args, **kwargs):
        return 1.0

# ========== 🌙 IMPORTAR LUNAS ==========
try:
    from luna import (
        obtener_flota_luna,
        guardar_flota_luna,
        obtener_recursos_luna,
        guardar_recursos_luna,
        obtener_luna_por_id
    )
    LUNA_DISPONIBLE = True
except ImportError:
    LUNA_DISPONIBLE = False
    def obtener_flota_luna(*args, **kwargs):
        return {}
    def guardar_flota_luna(*args, **kwargs):
        return False
    def obtener_recursos_luna(*args, **kwargs):
        return {"metal": 0, "cristal": 0, "deuterio": 0}
    def guardar_recursos_luna(*args, **kwargs):
        return False
    def obtener_luna_por_id(*args, **kwargs):
        return None

# ================= CONSTANTES =================
MAX_COLA_SIZE_BASE = 3
USUARIOS_POR_PAGINA = 10

# 🔒 FIX: estados admin en rango 110+ para evitar colisión
(
    SELECCIONAR_UNIVERSO_ADMIN,
    SELECCIONAR_USUARIO_ADMIN,
    INGRESAR_NAVE_ADMIN,
    INGRESAR_CANTIDAD_ADMIN,
    ESPERANDO_BUSQUEDA_ADMIN,
) = range(110, 115)

# 🆕 Estado para cantidad personalizada de naves
ESPERANDO_CANTIDAD_PERSONALIZADA = 100


# ================= 🔒 HELPER: obtener username seguro =================
def _obtener_username_seguro(user_id: int) -> str:
    """🔒 FIX: obtiene username con fallbacks."""
    try:
        if hasattr(AuthSystem, 'obtener_username'):
            u = AuthSystem.obtener_username(user_id)
            if u:
                return u
    except Exception as e:
        logger.debug(f"AuthSystem.obtener_username falló: {e}")
    try:
        from auth_system import obtener_username as auth_username
        u = auth_username(user_id)
        if u:
            return u
    except Exception as e:
        logger.debug(f"auth_system.obtener_username falló: {e}")
    return f"@{user_id}"


# ================= 🎨 FUNCIONES VISUALES =================

def barra_progreso_3c(actual: int, total: int) -> str:
    """📊 Barra de progreso de SOLO 3 caracteres [███]"""
    if total <= 0:
        return "[░░░]"
    porcentaje = min(1.0, actual / total)
    llenos = int(porcentaje * 3)
    return "[" + "█" * llenos + "░" * (3 - llenos) + "]"

def barra_progreso_larga(actual: int, total: int, longitud: int = 10) -> str:
    """📊 Barra de progreso larga [████████░░░░]"""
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
        return f"{horas}h {minutos}m"


# ========== 👑 FUNCION PARA OBTENER TAMAÑO DE COLA CON BONIFICACIÓN ==========
def obtener_max_cola_size(user_id: int, universo_id: int = None) -> int:
    """
    ⚡ Calcula el tamaño máximo de cola considerando la bonificación del Almirante
    """
    if universo_id is None:
        universo_id = get_current_universo()

    oficiales_data = obtener_oficiales_usuario(user_id, universo_id)
    bonificaciones = calcular_bonificaciones_totales(oficiales_data)

    # El Almirante da slots_flota (base 2 + extras)
    slots_totales = bonificaciones.get("slots_flota", 0)

    # Asegurar mínimo de 3 slots
    return max(MAX_COLA_SIZE_BASE, slots_totales)


# ================= CONFIGURACIÓN DE NAVES =================
CONFIG_NAVES = {
    # ================= NAVES DE CARGA =================
    "nave_carga_pequena": {
        "nombre": "Nave de Carga Pequeña",
        "tipo": "civil",
        "icono": "📦",
        "descripcion": "Transporte ligero para recursos. Económica y rápida.",
        "costo": {"metal": 2000, "cristal": 2000},
        "ataque": 5,
        "escudo": 10,
        "estructura": 4000,
        "capacidad": 5000,
        "velocidad": 5000,
        "consumo": 10,
        "tiempo_base": 120,
        "requisitos": {"hangar": 2, "motor_combustion": 2}
    },
    "nave_carga_grande": {
        "nombre": "Nave de Carga Grande",
        "tipo": "civil",
        "icono": "🚛",
        "descripcion": "Transporte pesado para grandes volúmenes. Mayor capacidad.",
        "costo": {"metal": 6000, "cristal": 6000, "deuterio": 1600},
        "ataque": 5,
        "escudo": 25,
        "estructura": 12000,
        "capacidad": 25000,
        "velocidad": 7500,
        "consumo": 50,
        "tiempo_base": 360,
        "requisitos": {"hangar": 4, "motor_combustion": 6}
    },
    "reciclador": {
        "nombre": "Reciclador",
        "tipo": "civil",
        "icono": "♻️",
        "descripcion": "Recupera escombros de batallas. Esencial para economías de guerra.",
        "costo": {"metal": 10000, "cristal": 6000, "deuterio": 1600},
        "ataque": 1,
        "escudo": 10,
        "estructura": 16000,
        "capacidad": 20000,
        "velocidad": 2000,
        "consumo": 300,
        "tiempo_base": 600,
        "requisitos": {"hangar": 4, "motor_combustion": 6, "tecnologia_defensa": 2}
    },
    "mega_reciclador": {
        "nombre": "Mega Reciclador",
        "tipo": "civil",
        "icono": "♻️",
        "descripcion": "Reciclador de gran capacidad con motores hiperespaciales.",
        "costo": {"metal": 50000, "cristal": 30000, "deuterio": 8000},
        "ataque": 1,
        "escudo": 1000,
        "estructura": 1600000,
        "capacidad": 200000000,
        "velocidad": 7500,
        "consumo": 300,
        "tiempo_base": 1200,
        "requisitos": {"hangar": 8, "propulsor_hiperespacial": 5, "tecnologia_militar": 5}
    },
    "transporte_espacial": {
        "nombre": "Transporte Espacial",
        "tipo": "civil",
        "icono": "🚀",
        "descripcion": "Nave de transporte interplanetario con gran capacidad y velocidad.",
        "costo": {"metal": 30000, "cristal": 20000, "deuterio": 8000},
        "ataque": 50,
        "escudo": 120,
        "estructura": 55000,
        "capacidad": 400000000,
        "velocidad": 6000,
        "consumo": 90,
        "tiempo_base": 1800,
        "requisitos": {"hangar": 12, "propulsor_hiperespacial": 8, "tecnologia_hiperespacio": 10}
    },

    # ================= NAVES DE COMBATE (BÁSICAS) =================
    "cazador_ligero": {
        "nombre": "Cazador Ligero",
        "tipo": "combate",
        "icono": "🚀",
        "descripcion": "Nave rápida y económica. Ideal para incursiones iniciales y exploración.",
        "costo": {"metal": 3000, "cristal": 1000},
        "ataque": 50,
        "escudo": 10,
        "estructura": 4000,
        "capacidad": 50,
        "velocidad": 12500,
        "consumo": 20,
        "tiempo_base": 180,
        "requisitos": {"hangar": 3, "motor_combustion": 3}
    },
    "cazador_pesado": {
        "nombre": "Cazador Pesado",
        "tipo": "combate",
        "icono": "⚔️",
        "descripcion": "Versión mejorada del cazador ligero con blindaje y armamento reforzados.",
        "costo": {"metal": 6000, "cristal": 4000},
        "ataque": 150,
        "escudo": 25,
        "estructura": 10000,
        "capacidad": 100,
        "velocidad": 10000,
        "consumo": 75,
        "tiempo_base": 360,
        "requisitos": {"hangar": 4, "motor_impulso": 4, "tecnologia_blindaje": 4}
    },
    "crucero": {
        "nombre": "Crucero",
        "tipo": "combate",
        "icono": "⚡",
        "descripcion": "Equilibrio perfecto entre velocidad, potencia y resistencia. Columna vertebral de flotas.",
        "costo": {"metal": 20000, "cristal": 7000, "deuterio": 1600},
        "ataque": 400,
        "escudo": 50,
        "estructura": 27000,
        "capacidad": 800,
        "velocidad": 15000,
        "consumo": 300,
        "tiempo_base": 540,
        "requisitos": {"hangar": 5, "motor_impulso": 6, "tecnologia_ionica": 4}
    },
    "nave_batalla": {
        "nombre": "Nave de Batalla",
        "tipo": "combate",
        "icono": "🔥",
        "descripcion": "El núcleo de cualquier flota de combate seria. Pesada, potente y resistente.",
        "costo": {"metal": 45000, "cristal": 15000},
        "ataque": 1000,
        "escudo": 200,
        "estructura": 60000,
        "capacidad": 1500,
        "velocidad": 10000,
        "consumo": 250,
        "tiempo_base": 900,
        "requisitos": {"hangar": 7, "propulsor_hiperespacial": 6}
    },
    "bombardero": {
        "nombre": "Bombardero",
        "tipo": "combate",
        "icono": "💣",
        "descripcion": "Especialista en destruir defensas planetarias. Ideal para asedios.",
        "costo": {"metal": 50000, "cristal": 25000, "deuterio": 10000},
        "ataque": 1000,
        "escudo": 500,
        "estructura": 75000,
        "capacidad": 500,
        "velocidad": 4000,
        "consumo": 1000,
        "tiempo_base": 1200,
        "requisitos": {"hangar": 6, "motor_impulso": 6, "tecnologia_plasma": 5}
    },
    "acorazado": {
        "nombre": "Acorazado",
        "tipo": "combate",
        "icono": "🛡️",
        "descripcion": "Buque de guerra pesado con blindaje reforzado y gran poder de fuego.",
        "costo": {"metal": 60000, "cristal": 20000, "deuterio": 12000},
        "ataque": 700,
        "escudo": 400,
        "estructura": 70000,
        "capacidad": 750,
        "velocidad": 10000,
        "consumo": 250,
        "tiempo_base": 1500,
        "requisitos": {"hangar": 8, "propulsor_hiperespacial": 7, "tecnologia_laser": 12}
    },
    "destructor": {
        "nombre": "Destructor",
        "tipo": "combate",
        "icono": "💀",
        "descripcion": "La pesadilla de cualquier defensa. Diseñado para eliminar naves enemigas con eficacia.",
        "costo": {"metal": 100000, "cristal": 50000, "deuterio": 24000},
        "ataque": 2000,
        "escudo": 500,
        "estructura": 110000,
        "capacidad": 2000,
        "velocidad": 5000,
        "consumo": 1000,
        "tiempo_base": 2400,
        "requisitos": {"hangar": 9, "propulsor_hiperespacial": 8, "tecnologia_hiperespacio": 7}
    },

    # ================= NAVES DE COMBATE (AVANZADAS) =================
    "ifrit": {
        "nombre": "Ifrit",
        "tipo": "combate",
        "icono": "🔥",
        "descripcion": "Nave de asalto térmico. Sus ataques incendian los escudos enemigos.",
        "costo": {"metal": 35000, "cristal": 20000, "deuterio": 8000},
        "ataque": 6000,
        "escudo": 1500,
        "estructura": 260000,
        "capacidad": 50000,
        "velocidad": 4500,
        "consumo": 1200,
        "tiempo_base": 1200,
        "requisitos": {"hangar": 10, "propulsor_hiperespacial": 7, "tecnologia_laser": 14, "tecnologia_plasma": 6}
    },
    "segador": {
        "nombre": "Segador",
        "tipo": "combate",
        "icono": "☠️",
        "descripcion": "Nave de asalto sigiloso. Aparece de la nada y ataca sin ser detectado.",
        "costo": {"metal": 50000, "cristal": 30000, "deuterio": 12000},
        "ataque": 90000,
        "escudo": 20000,
        "estructura": 3500000,
        "capacidad": 800000,
        "velocidad": 3750,
        "consumo": 1700,
        "tiempo_base": 1800,
        "requisitos": {"hangar": 16, "propulsor_hiperespacial": 12, "tecnologia_hiperespacio": 10, "tecnologia_militar": 15}
    },
    "xwing": {
        "nombre": "X-Wing",
        "tipo": "combate",
        "icono": "🎯",
        "descripcion": "Cazador de precisión con tecnología de punta. Mortal contra naves enemigas.",
        "costo": {"metal": 20000, "cristal": 15000, "deuterio": 5000},
        "ataque": 10000000,
        "escudo": 900000,
        "estructura": 180000000,
        "capacidad": 40000000,
        "velocidad": 2650,
        "consumo": 13000,
        "tiempo_base": 2400,
        "requisitos": {"hangar": 16, "propulsor_hiperespacial": 17, "tecnologia_hiperespacio": 13, "tecnologia_laser": 22, "tecnologia_graviton": 6}
    },
    "estrella_muerte": {
        "nombre": "Estrella de la Muerte",
        "tipo": "combate",
        "icono": "💫",
        "descripcion": "Estación de combate móvil capaz de destruir planetas. La máxima creación Imperial.",
        "costo": {"metal": 12000000, "cristal": 10000000, "deuterio": 4000000},
        "ataque": 15000000,
        "escudo": 1000000,
        "estructura": 250000000,
        "capacidad": 1000000,
        "velocidad": 200,
        "consumo": 1,
        "tiempo_base": 43200,
        "requisitos": {"hangar": 20, "propulsor_hiperespacial": 20, "tecnologia_hiperespacio": 15, "tecnologia_militar": 20, "tecnologia_graviton": 10}
    },
    "avatar": {
        "nombre": "Avatar (Abantar)",
        "tipo": "combate",
        "icono": "👑",
        "descripcion": "LA NAVE SUPREMA. Tecnología de los Dioses Ancestrales. Supera cualquier creación conocida.",
        "costo": {"metal": 25000000, "cristal": 20000000, "deuterio": 8000000},
        "ataque": 35000000,
        "escudo": 2000000,
        "estructura": 405000000,
        "capacidad": 50000000,
        "velocidad": 10,
        "consumo": 10000,
        "tiempo_base": 86400,
        "requisitos": {"hangar": 25, "propulsor_hiperespacial": 22, "tecnologia_hiperespacio": 18, "tecnologia_militar": 25, "tecnologia_graviton": 15}
    },

    # ================= NAVES DE EXPLORACIÓN Y ESPECIALES =================
    "sonda_espionaje": {
        "nombre": "Sonda de Espionaje",
        "tipo": "civil",
        "icono": "🛸",
        "descripcion": "Sonda no tripulada para reconocimiento rápido y sigiloso.",
        "costo": {"metal": 0, "cristal": 1000},
        "ataque": 0,
        "escudo": 5,
        "estructura": 1000,
        "capacidad": 0,
        "velocidad": 20000,
        "consumo": 5,
        "tiempo_base": 30,
        "requisitos": {"hangar": 3, "motor_combustion": 3, "tecnologia_espionaje": 2}
    },
    "sonda_espionaje_avanzada": {
        "nombre": "Sonda de Espionaje Avanzada",
        "tipo": "civil",
        "icono": "🛸",
        "descripcion": "Sonda con sistemas de camuflaje y mayor alcance.",
        "costo": {"metal": 2000, "cristal": 3000, "deuterio": 1000},
        "ataque": 0,
        "escudo": 10,
        "estructura": 2000,
        "capacidad": 0,
        "velocidad": 25000,
        "consumo": 10,
        "tiempo_base": 45,
        "requisitos": {"hangar": 5, "tecnologia_computacion": 5, "tecnologia_espionaje": 4}
    },
    "satelite_solar": {
        "nombre": "Satélite Solar",
        "tipo": "civil",
        "icono": "☀️",
        "descripcion": "Genera energía en órbita. Aumenta la producción energética del planeta.",
        "costo": {"metal": 0, "cristal": 2000},
        "ataque": 0,
        "escudo": 0,
        "estructura": 2000,
        "capacidad": 0,
        "velocidad": 0,
        "consumo": 0,
        "produccion_energia": 50,
        "tiempo_base": 60,
        "requisitos": {"hangar": 3}
    },
    "extractor_mo": {
        "nombre": "Extractor de Materia Oscura",
        "tipo": "civil",
        "icono": "🌑",
        "descripcion": "Nave especializada en extraer Materia Oscura de lunas.",
        "costo": {"metal": 80000, "cristal": 60000, "deuterio": 30000},
        "ataque": 5,
        "escudo": 50000,
        "estructura": 13000000,
        "capacidad": 6000000,
        "velocidad": 100,
        "consumo": 100000,
        "tiempo_base": 3600,
        "requisitos": {"hangar": 10, "propulsor_hiperespacial": 6, "tecnologia_hiperespacio": 5}
    }
}


# ================= FUNCIONES DE LECTURA (MULTI-UNIVERSO Y LUNAS) =================

def obtener_flota(user_id: int, universo_id: int = None, luna_id: str = None) -> dict:
    """
    🚀 Obtiene la flota del usuario en el universo especificado.
    Si se proporciona luna_id, obtiene la flota de esa luna.
    """
    if universo_id is None:
        universo_id = get_current_universo()

    if luna_id and LUNA_DISPONIBLE:
        return obtener_flota_luna(luna_id, universo_id)
    else:
        user_id_str = str(user_id)
        data = load_json("flota_usuario.json", {}, universo_id=universo_id)
        if not isinstance(data, dict):
            return {}
        flota = data.get(user_id_str, {})
        return flota if isinstance(flota, dict) else {}


def guardar_flota(user_id: int, flota: dict, universo_id: int = None, luna_id: str = None) -> bool:
    """💾 Guarda la flota del usuario en el universo especificado."""
    if universo_id is None:
        universo_id = get_current_universo()

    if luna_id and LUNA_DISPONIBLE:
        return guardar_flota_luna(luna_id, flota, universo_id)
    else:
        user_id_str = str(user_id)
        data = load_json("flota_usuario.json", {}, universo_id=universo_id)
        if not isinstance(data, dict):
            data = {}
        data[user_id_str] = flota
        return save_json("flota_usuario.json", data, universo_id=universo_id)


def obtener_recursos_ubicacion(user_id: int, universo_id: int = None, luna_id: str = None) -> dict:
    """💰 Obtiene los recursos de la ubicación (planeta o luna)."""
    if universo_id is None:
        universo_id = get_current_universo()

    if luna_id and LUNA_DISPONIBLE:
        return obtener_recursos_luna(luna_id, universo_id)
    else:
        user_id_str = str(user_id)
        data = load_json("recursos.json", {}, universo_id=universo_id)
        if not isinstance(data, dict):
            return {}
        return data.get(user_id_str, {})


def guardar_recursos_ubicacion(user_id: int, recursos: dict, universo_id: int = None, luna_id: str = None) -> bool:
    """💾 Guarda los recursos de la ubicación (planeta o luna)."""
    if universo_id is None:
        universo_id = get_current_universo()

    if luna_id and LUNA_DISPONIBLE:
        return guardar_recursos_luna(luna_id, recursos, universo_id)
    else:
        user_id_str = str(user_id)
        data = load_json("recursos.json", {}, universo_id=universo_id)
        if not isinstance(data, dict):
            data = {}
        data[user_id_str] = recursos
        return save_json("recursos.json", data, universo_id=universo_id)


# ================= 🔍 VERIFICACIÓN DE REQUISITOS =================

def verificar_requisitos_nave(user_id: int, tipo_nave: str, universo_id: int = None) -> tuple:
    """🔍 Verifica requisitos de nave con mensaje detallado"""
    if universo_id is None:
        universo_id = get_current_universo()

    if tipo_nave not in CONFIG_NAVES:
        return False, "❌ Nave no valida"

    config = CONFIG_NAVES[tipo_nave]
    requisitos = config.get("requisitos", {})

    if not requisitos:
        return True, "✅ Sin requisitos previos"

    cumplidos = []
    faltantes = []

    for req_tipo, req_valor in requisitos.items():
        if req_tipo == "hangar":
            nivel_actual = obtener_nivel(user_id, "hangar", universo_id)
            req_nombre = "🏗️ Hangar Espacial"

            if nivel_actual >= req_valor:
                cumplidos.append(f"✅ {req_nombre}: nivel {req_valor} (tienes: {nivel_actual})")
            else:
                faltantes.append(f"❌ {req_nombre}: nivel {req_valor} (tienes: {nivel_actual})")
        else:
            from investigaciones import obtener_nivel_investigacion
            nivel_actual = obtener_nivel_investigacion(user_id, req_tipo, universo_id)
            req_nombre = req_tipo.replace("_", " ").title()

            if nivel_actual >= req_valor:
                cumplidos.append(f"✅ {req_nombre}: nivel {req_valor} (tienes: {nivel_actual})")
            else:
                faltantes.append(f"❌ {req_nombre}: nivel {req_valor} (tienes: {nivel_actual})")

    if faltantes:
        mensaje = "🔒 **REQUISITOS NO CUMPLIDOS**\n\n"
        if cumplidos:
            mensaje += "**✅ LO QUE TIENES:**\n" + "\n".join(cumplidos) + "\n\n"
        mensaje += "**🚫 TE FALTA:**\n" + "\n".join(faltantes)
        return False, mensaje

    mensaje = "✅ **REQUISITOS CUMPLIDOS**\n\n" + "\n".join(cumplidos)
    return True, mensaje


def verificar_recursos_suficientes(user_id: int, tipo_nave: str, cantidad: int, universo_id: int = None, luna_id: str = None) -> tuple:
    """💰 Verifica recursos suficientes y devuelve total faltante."""
    if universo_id is None:
        universo_id = get_current_universo()

    recursos = obtener_recursos_ubicacion(user_id, universo_id, luna_id)
    config = CONFIG_NAVES[tipo_nave]

    faltantes = []
    total_faltante = 0

    for recurso, costo_unitario in config["costo"].items():
        if costo_unitario > 0:
            necesario = costo_unitario * cantidad
            disponible = recursos.get(recurso, 0)
            if disponible < necesario:
                icono = "🔩" if recurso == "metal" else "💎" if recurso == "cristal" else "🧪"
                faltantes.append(f"{icono} {recurso.capitalize()}: {abreviar_numero(disponible)}/{abreviar_numero(necesario)}")
                total_faltante += necesario - disponible

    if faltantes:
        return False, "❌ Recursos insuficientes:\n" + "\n".join(faltantes), total_faltante

    return True, "✅ Recursos suficientes", 0


# ================= ⏱️ CALCULAR TIEMPO CON VIP Y RAZAS =================

def calcular_tiempo_construccion(user_id: int, tipo_nave: str, cantidad: int = 1, universo_id: int = None) -> int:
    """⏱️ Calcula tiempo de construcción con bonificaciones"""
    if universo_id is None:
        universo_id = get_current_universo()

    config = CONFIG_NAVES[tipo_nave]
    tiempo_base = config["tiempo_base"]
    nivel_hangar = obtener_nivel(user_id, "hangar", universo_id)

    factor_hangar = 1 + (nivel_hangar * 0.05)
    tiempo_unitario = int(tiempo_base / factor_hangar)

    bonus_nano_bot = obtener_bonificacion_nano_bot(user_id, universo_id)
    tiempo_unitario = int(tiempo_unitario * bonus_nano_bot)

    if RAZAS_FACCIONES_DISPONIBLE:
        factor_velocidad = obtener_factor_velocidad(user_id, universo_id)
        tiempo_unitario = int(tiempo_unitario * factor_velocidad)

    tiempo_unitario = aplicar_reduccion_tiempo_vuelo(user_id, tiempo_unitario)

    return max(5, tiempo_unitario) * cantidad


def calcular_tiempo_base(tipo_nave: str, nivel_hangar: int) -> int:
    """⏱️ Calcula tiempo base sin bonificaciones de hangar"""
    config = CONFIG_NAVES[tipo_nave]
    tiempo_base = config["tiempo_base"]
    return max(10, int(tiempo_base / (1 + (nivel_hangar * 0.05))))


def calcular_tiempo_construccion_original(user_id: int, tipo_nave: str, cantidad: int = 1, universo_id: int = None) -> int:
    """Calcula el tiempo SIN la bonificación de raza/faccion"""
    if universo_id is None:
        universo_id = get_current_universo()

    config = CONFIG_NAVES[tipo_nave]
    tiempo_base = config["tiempo_base"]
    nivel_hangar = obtener_nivel(user_id, "hangar", universo_id)

    factor_hangar = 1 + (nivel_hangar * 0.05)
    tiempo_unitario = int(tiempo_base / factor_hangar)

    bonus_nano_bot = obtener_bonificacion_nano_bot(user_id, universo_id)
    tiempo_unitario = int(tiempo_unitario * bonus_nano_bot)

    tiempo_unitario = aplicar_reduccion_tiempo_vuelo(user_id, tiempo_unitario)

    return max(5, tiempo_unitario) * cantidad


# ================= 📋 FUNCIONES DE COLA =================

def obtener_cola(user_id: int, universo_id: int = None) -> list:
    """📋 Obtiene la cola de construcción del usuario"""
    if universo_id is None:
        universo_id = get_current_universo()

    user_id_str = str(user_id)
    data = load_json("colas_flota.json", {}, universo_id=universo_id)
    if not isinstance(data, dict):
        return []
    cola = data.get(user_id_str, [])
    return cola if isinstance(cola, list) else []


def guardar_cola(user_id: int, cola: list, universo_id: int = None) -> bool:
    """💾 Guarda la cola de construcción del usuario"""
    if universo_id is None:
        universo_id = get_current_universo()

    user_id_str = str(user_id)
    data = load_json("colas_flota.json", {}, universo_id=universo_id)
    if not isinstance(data, dict):
        data = {}
    data[user_id_str] = cola
    return save_json("colas_flota.json", data, universo_id=universo_id)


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


def agregar_a_cola(user_id: int, tipo_nave: str, cantidad: int, costo: dict, tiempo: int, universo_id: int = None) -> tuple:
    """➕ Agrega una construcción a la cola"""
    if universo_id is None:
        universo_id = get_current_universo()

    cola = obtener_cola(user_id, universo_id)
    max_cola = obtener_max_cola_size(user_id, universo_id)

    if len(cola) >= max_cola:
        return False, f"❌ Limite de {max_cola} construcciones alcanzado"

    ahora = datetime.now()
    fin = ahora + timedelta(seconds=tiempo)

    nueva = {
        "tipo": "flota",
        "nave": tipo_nave,
        "cantidad": cantidad,
        "inicio": ahora.strftime("%Y-%m-%d %H:%M:%S"),
        "fin": fin.strftime("%Y-%m-%d %H:%M:%S"),
        "tiempo_total": tiempo,
        "tiempo_restante": tiempo,
        "progreso": 0,
        "costo": costo
    }

    cola.append(nueva)
    guardar_cola(user_id, cola, universo_id)
    return True, f"✅ Construcción añadida a la cola"


def procesar_cola(user_id: int, universo_id: int = None) -> list:
    """⚙️ Procesa la cola de construcción y completa las naves terminadas"""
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
            if item.get("tipo") != "flota":
                cola_restante.append(item)
                continue

            fin = datetime.strptime(item["fin"], "%Y-%m-%d %H:%M:%S")

            if ahora >= fin:
                tipo_nave = item["nave"]
                cantidad = item["cantidad"]

                flota = obtener_flota(user_id, universo_id)
                flota[tipo_nave] = flota.get(tipo_nave, 0) + cantidad
                guardar_flota(user_id, flota, universo_id)

                if MISIONES_DIARIAS_DISPONIBLE:
                    actualizar_progreso_por_accion(user_id, "naves_construidas", cantidad, universo_id)
                    logger.info(f"📋 Mision diaria: +{cantidad} naves construidas para usuario {user_id}")

                completadas.append(item)
                logger.info(f"✅ Construccion completada: {cantidad}x {tipo_nave} para usuario {user_id} en universo {universo_id}")
            else:
                tiempo_transcurrido = item["tiempo_total"] - (fin - ahora).total_seconds()
                item["tiempo_restante"] = max(0, (fin - ahora).total_seconds())
                item["progreso"] = max(0, tiempo_transcurrido)
                cola_restante.append(item)
        except Exception as e:
            logger.error(f"❌ Error procesando cola item: {e}")
            cola_restante.append(item)

    guardar_cola(user_id, cola_restante, universo_id)
    return completadas


def cancelar_construccion(user_id: int, posicion: int, universo_id: int = None) -> tuple:
    """❌ Cancela una construcción en la cola"""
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
        recursos = obtener_recursos_ubicacion(user_id, universo_id)
        for recurso, cantidad in reembolso.items():
            recursos[recurso] = recursos.get(recurso, 0) + cantidad
        guardar_recursos_ubicacion(user_id, recursos, universo_id)

    guardar_cola(user_id, cola, universo_id)
    return True, f"✅ Construcción cancelada. 50% reembolsado.", reembolso


# ================= 🚀 INICIAR CONSTRUCCIÓN =================

def construir_naves(user_id: int, tipo_nave: str, cantidad: int = 1, universo_id: int = None, luna_id: str = None) -> tuple:
    """🏗️ Inicia la construcción de naves."""
    if universo_id is None:
        universo_id = get_current_universo()

    if tipo_nave not in CONFIG_NAVES:
        return False, "❌ Nave no valida"

    if cantidad <= 0 or cantidad > 10000:
        return False, "❌ Cantidad debe ser entre 1 y 10.000"

    config = CONFIG_NAVES[tipo_nave]

    cumple_req, msg_req = verificar_requisitos_nave(user_id, tipo_nave, universo_id)
    if not cumple_req:
        return False, msg_req

    cumple_rec, msg_rec, total_faltante = verificar_recursos_suficientes(user_id, tipo_nave, cantidad, universo_id, luna_id)
    if not cumple_rec:
        return False, msg_rec

    cola = obtener_cola(user_id, universo_id)
    max_cola = obtener_max_cola_size(user_id, universo_id)
    if len(cola) >= max_cola:
        return False, f"❌ Limite de {max_cola} construcciones alcanzado"

    costo_total = {}
    for recurso, valor in config["costo"].items():
        if valor > 0:
            costo_total[recurso] = valor * cantidad

    tiempo = calcular_tiempo_construccion(user_id, tipo_nave, cantidad, universo_id)

    recursos = obtener_recursos_ubicacion(user_id, universo_id, luna_id)
    for recurso, cantidad_req in costo_total.items():
        recursos[recurso] = recursos.get(recurso, 0) - cantidad_req
    guardar_recursos_ubicacion(user_id, recursos, universo_id, luna_id)

    exito, msg_cola = agregar_a_cola(user_id, tipo_nave, cantidad, costo_total, tiempo, universo_id)
    if not exito:
        for recurso, cantidad_req in costo_total.items():
            recursos[recurso] = recursos.get(recurso, 0) + cantidad_req
        guardar_recursos_ubicacion(user_id, recursos, universo_id, luna_id)
        return False, msg_cola

    tiempo_str = formatear_tiempo_corto(tiempo)
    mensaje = f"✅ {cantidad}x {config['nombre']} → {tiempo_str}"
    return True, mensaje


# ================= 🚀 HANDLERS PARA JUGADORES =================

@requiere_login
async def menu_flota_principal(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🚀 Menu principal de flota (planeta o luna)."""
    query = update.callback_query
    if query:
        await safe_answer(query)
        user_id = query.from_user.id
    elif update.message:
        user_id = update.message.from_user.id
    else:
        logger.error("❌ menu_flota_principal sin update válido")
        return

    universo_id = get_current_universo()
    if not universo_id:
        universo_id = context.user_data.get('universo_id')

    luna_id = context.user_data.get('luna_actual')

    old_universo = get_current_universo()
    set_current_universo(universo_id)

    try:
        procesar_cola(user_id, universo_id)

        max_cola = obtener_max_cola_size(user_id, universo_id)
        flota = obtener_flota(user_id, universo_id, luna_id)
        recursos = obtener_recursos_ubicacion(user_id, universo_id, luna_id)
        cola = obtener_cola(user_id, universo_id)

        username_tag = _obtener_username_seguro(user_id)
        total_naves = sum(flota.values())

        tiempo_total_cola = formatear_tiempo_corto(calcular_tiempo_total_cola(cola))
        costo_total_cola = calcular_costo_total_cola(cola)

        texto_almirante = ""
        if max_cola > MAX_COLA_SIZE_BASE:
            texto_almirante = f" (+{max_cola - MAX_COLA_SIZE_BASE} por Almirante)"

        titulo = "🌙 FLOTA DE LA LUNA" if luna_id else "🚀 COMANDO DE FLOTA"

        mensaje = (
            f"🌌 ──────────────── 🌌\n"
            f"{titulo} - {username_tag}\n"
            f"🌌 ──────────────── 🌌\n\n"
            f"💰 <b>RECURSOS {'DE LA LUNA' if luna_id else ''}:</b>\n"
            f"🔩 Metal: {abreviar_numero(recursos.get('metal', 0))}\n"
            f"💎 Cristal: {abreviar_numero(recursos.get('cristal', 0))}\n"
            f"🧪 Deuterio: {abreviar_numero(recursos.get('deuterio', 0))}\n\n"
            f"📋 <b>COLA:</b> {len(cola)}/{max_cola}{texto_almirante}\n"
            f"⏱️ <b>Tiempo cola:</b> {tiempo_total_cola}\n"
            f"📊 <b>FLOTA EN BASE:</b> {abreviar_numero(total_naves)} naves\n\n"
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

        if cola:
            mensaje += f"⏳ <b>COLA DE CONSTRUCCIÓN:</b>\n\n"
            ahora = datetime.now()
            for idx, item in enumerate(cola[:3], 1):
                fin = datetime.strptime(item["fin"], "%Y-%m-%d %H:%M:%S")
                segundos = max(0, (fin - ahora).total_seconds())
                tiempo = formatear_tiempo_corto(int(segundos))
                prog_seg = item["tiempo_total"] - item["tiempo_restante"]
                pct = int((prog_seg / item["tiempo_total"]) * 100) if item["tiempo_total"] > 0 else 0
                barra = barra_progreso_larga(prog_seg, item["tiempo_total"], 10)
                config = CONFIG_NAVES.get(item["nave"], {})
                icono = config.get("icono", "🚀")
                nombre = config.get("nombre", item["nave"])
                cantidad = item["cantidad"]
                estado = "  ✅ completada" if segundos <= 0 else ("  ⏳ en curso" if idx == 1 else "  ⏸️ en espera")
                mensaje += f"   {idx}. {icono} <b>{nombre}</b>  →  <b>{cantidad}</b> naves{estado}\n"
                mensaje += f"      {barra}  <b>{pct}%</b>  ·  {tiempo} restantes\n"
            if len(cola) > 3:
                mensaje += f"   ... y {len(cola) - 3} más en cola\n"
            mensaje += "\n"

        naves_activas = {k: v for k, v in flota.items() if v > 0}
        if naves_activas:
            mensaje += f"<b>TUS NAVES:</b>\n"
            for nave_id, cantidad in list(naves_activas.items())[:8]:
                config = CONFIG_NAVES.get(nave_id, {})
                icono = config.get("icono", "🚀")
                nombre = config.get("nombre", nave_id)
                mensaje += f"   {icono} {nombre}: {abreviar_numero(cantidad)}\n"
            if len(naves_activas) > 8:
                mensaje += f"   ... y {len(naves_activas) - 8} tipos mas\n"
            mensaje += "\n"

        mensaje += f"🌌 ──────────────── 🌌\n"
        mensaje += f"<i>Selecciona una nave:</i>"

        keyboard = [
            [InlineKeyboardButton("⚔️ NAVES DE COMBATE", callback_data="noop")],
            [
                InlineKeyboardButton("🚀 Cazador Ligero", callback_data="nave_cazador_ligero"),
                InlineKeyboardButton("⚔️ Cazador Pesado", callback_data="nave_cazador_pesado")
            ],
            [
                InlineKeyboardButton("⚡ Crucero", callback_data="nave_crucero"),
                InlineKeyboardButton("🔥 Nave Batalla", callback_data="nave_nave_batalla")
            ],
            [
                InlineKeyboardButton("💣 Bombardero", callback_data="nave_bombardero"),
                InlineKeyboardButton("🛡️ Acorazado", callback_data="nave_acorazado")
            ],
            [
                InlineKeyboardButton("💀 Destructor", callback_data="nave_destructor"),
                InlineKeyboardButton("🔥 Ifrit", callback_data="nave_ifrit")
            ],
            [
                InlineKeyboardButton("☠️ Segador", callback_data="nave_segador"),
                InlineKeyboardButton("🎯 X-Wing", callback_data="nave_xwing")
            ],
            [
                InlineKeyboardButton("💫 Estrella Muerte", callback_data="nave_estrella_muerte"),
                InlineKeyboardButton("👑 AVATAR", callback_data="nave_avatar")
            ],

            [InlineKeyboardButton("📦 NAVES CIVILES", callback_data="noop")],
            [
                InlineKeyboardButton("📦 Carga Pequeña", callback_data="nave_nave_carga_pequena"),
                InlineKeyboardButton("🚛 Carga Grande", callback_data="nave_nave_carga_grande")
            ],
            [
                InlineKeyboardButton("♻️ Reciclador", callback_data="nave_reciclador"),
                InlineKeyboardButton("♻️ Mega Reciclador", callback_data="nave_mega_reciclador")
            ],
            [
                InlineKeyboardButton("🚀 Transporte Espacial", callback_data="nave_transporte_espacial"),
                InlineKeyboardButton("🛸 Sonda", callback_data="nave_sonda_espionaje")
            ],
            [
                InlineKeyboardButton("🛸 Sonda Avanzada", callback_data="nave_sonda_espionaje_avanzada"),
                InlineKeyboardButton("☀️ Satélite Solar", callback_data="nave_satelite_solar")
            ],
            [
                InlineKeyboardButton("🌑 Extractor MO", callback_data="nave_extractor_mo")
            ],

            [InlineKeyboardButton("📋 VER COLA", callback_data="flota_cola")],
            [InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal" if not luna_id else f"luna_volver_{luna_id}")]
        ]

        if cola:
            cancel_fila = []
            for i in range(1, min(len(cola) + 1, 4)):
                cancel_fila.append(InlineKeyboardButton(f"❌ Cancelar {i}", callback_data=f"flota_cancelar_{i-1}"))
            keyboard.insert(-2, cancel_fila)

        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", "themas/flota.jpg")

    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()


@requiere_login
async def submenu_nave(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🔍 Submenu de nave con REQUISITOS DETALLADOS y bonificaciones"""
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)

    user_id = query.from_user.id
    tipo_nave = query.data.replace("nave_", "")

    universo_id = get_current_universo()
    if not universo_id:
        universo_id = context.user_data.get('universo_id')

    luna_id = context.user_data.get('luna_actual')

    old_universo = get_current_universo()
    set_current_universo(universo_id)

    try:
        if tipo_nave not in CONFIG_NAVES:
            await enviar_menu_con_foto(update, "❌ Nave no encontrada", [], "HTML", f"themas/{tipo_nave}.jpg")
            return

        config = CONFIG_NAVES[tipo_nave]

        recursos = obtener_recursos_ubicacion(user_id, universo_id, luna_id)
        flota = obtener_flota(user_id, universo_id, luna_id)
        cola = obtener_cola(user_id, universo_id)
        max_cola = obtener_max_cola_size(user_id, universo_id)
        cantidad_actual = flota.get(tipo_nave, 0)
        nivel_hangar = obtener_nivel(user_id, "hangar", universo_id)
        nivel_nano_bot = obtener_nivel(user_id, "nano_bot", universo_id)
        username_tag = _obtener_username_seguro(user_id)

        tiempo_unitario = calcular_tiempo_construccion(user_id, tipo_nave, 1, universo_id)
        tiempo_10 = tiempo_unitario * 10
        tiempo_base_unitario = calcular_tiempo_base(tipo_nave, nivel_hangar)

        factor_hangar = 1 + (nivel_hangar * 0.05)
        tiempo_sin_nano = int(tiempo_base_unitario / factor_hangar)

        texto_velocidad_raza = ""
        if RAZAS_FACCIONES_DISPONIBLE:
            factor_velocidad = obtener_factor_velocidad(user_id, universo_id)
            if factor_velocidad < 1.0:
                reduccion_pct = int((1 - factor_velocidad) * 100)
                tiempo_sin_raza = calcular_tiempo_construccion_original(user_id, tipo_nave, 1, universo_id)
                ahorro_raza = tiempo_sin_raza - tiempo_unitario
                if ahorro_raza > 0:
                    ahorro_raza_str = formatear_tiempo_corto(ahorro_raza)
                    texto_velocidad_raza = f"   🌍 Raza/Faccion: -{reduccion_pct}% (-{ahorro_raza_str})"
                else:
                    texto_velocidad_raza = f"   🌍 Raza/Faccion: -{reduccion_pct}%"

        cumple_requisitos, msg_req = verificar_requisitos_nave(user_id, tipo_nave, universo_id)
        puede_1, _, total_faltante_1 = verificar_recursos_suficientes(user_id, tipo_nave, 1, universo_id, luna_id) if cumple_requisitos else (False, "", 0)
        tiene_slot = len(cola) < max_cola

        tiempo_str = formatear_tiempo_corto(tiempo_unitario)
        tiempo_10_str = formatear_tiempo_corto(tiempo_10)

        mensaje = (
            f"🌌 ──────────────── 🌌\n"
            f"{config['icono']} <b>{config['nombre']}</b> - {username_tag}\n"
            f"🌌 ──────────────── 🌌\n\n"
            f"💰 <b>TUS RECURSOS {'DE LA LUNA' if luna_id else ''}:</b>\n"
            f"🔩 Metal: {abreviar_numero(recursos.get('metal', 0))}\n"
            f"💎 Cristal: {abreviar_numero(recursos.get('cristal', 0))}\n"
            f"🧪 Deuterio: {abreviar_numero(recursos.get('deuterio', 0))}\n\n"
            f"📊 <b>CANTIDAD ACTUAL:</b> {abreviar_numero(cantidad_actual)}\n"
            f"📋 <b>COLA:</b> {len(cola)}/{max_cola}\n\n"
            f"⚔️ <b>ESPECIFICACIONES:</b>\n"
            f"├ ⚔️ Ataque: {config['ataque']}\n"
            f"├ 🛡️ Escudo: {config['escudo']}\n"
            f"├ 🛡️ Estructura: {abreviar_numero(config['estructura'])}\n"
            f"├ 📦 Capacidad: {abreviar_numero(config['capacidad'])}\n"
            f"├ ⚡ Velocidad: {config['velocidad']}\n"
            f"└ 🧪 Consumo: {config['consumo']}\n\n"
            f"💰 <b>COSTO POR UNIDAD:</b>\n"
        )

        for recurso, costo in config["costo"].items():
            if costo > 0:
                icono = "🔩" if recurso == "metal" else "💎" if recurso == "cristal" else "🧪"
                mensaje += f"   {icono} {recurso.capitalize()}: {abreviar_numero(costo)}\n"

        mensaje += f"\n⏱️ <b>TIEMPO:</b>\n"
        mensaje += f"   ├ 1 unidad: {tiempo_str}\n"

        if tiempo_base_unitario > tiempo_sin_nano:
            ahorro_hangar = tiempo_base_unitario - tiempo_sin_nano
            ahorro_hangar_str = formatear_tiempo_corto(ahorro_hangar)
            mensaje += f"   │  ⚡ Ahorro por hangar: -{ahorro_hangar_str}\n"

        if nivel_nano_bot > 0 and tiempo_sin_nano > tiempo_unitario:
            ahorro_nano = tiempo_sin_nano - tiempo_unitario
            ahorro_nano_str = formatear_tiempo_corto(ahorro_nano)
            reduccion_pct = nivel_nano_bot * 2
            mensaje += f"   │  🧠 Nano Bot (nivel {nivel_nano_bot}): -{reduccion_pct}% (-{ahorro_nano_str})\n"

        if texto_velocidad_raza:
            mensaje += f"   │{texto_velocidad_raza}\n"

        mensaje += f"   └ 10 unidades: {tiempo_10_str}\n\n"

        requisitos = config.get("requisitos", {})
        faltantes_req = []

        for req_tipo, req_valor in requisitos.items():
            if req_tipo == "hangar":
                nivel_actual = obtener_nivel(user_id, "hangar", universo_id)
                req_nombre = "🏗️ Hangar Espacial"
            else:
                from investigaciones import obtener_nivel_investigacion
                nivel_actual = obtener_nivel_investigacion(user_id, req_tipo, universo_id)
                req_nombre = req_tipo.replace("_", " ").title()

            if nivel_actual < req_valor:
                faltantes_req.append(f"   ❌ {req_nombre}: nivel {req_valor} (tienes: {nivel_actual})\n")

        if faltantes_req:
            mensaje += f"🔒 <b>REQUISITOS FALTANTES:</b>\n"
            mensaje += "".join(faltantes_req)
            mensaje += "\n"

        mensaje += f"📖 <b>DESCRIPCION:</b>\n{config['descripcion']}\n"
        mensaje += f"\n🌌 ──────────────── 🌌"

        if not cumple_requisitos:
            mensaje += f"\n\n❌ {msg_req}"
        elif not tiene_slot:
            mensaje += f"\n\n❌ Cola llena ({len(cola)}/{max_cola})"

        keyboard = []

        if cumple_requisitos and tiene_slot:
            fila_botones = []

            if puede_1:
                fila_botones.append(InlineKeyboardButton("1️⃣ 1", callback_data=f"confirmar_{tipo_nave}_1"))
            else:
                fila_botones.append(InlineKeyboardButton("1️⃣ 🔒", callback_data="noop"))

            fila_botones.append(InlineKeyboardButton("5️⃣ 5", callback_data=f"confirmar_{tipo_nave}_5"))
            fila_botones.append(InlineKeyboardButton("🔟 10", callback_data=f"confirmar_{tipo_nave}_10"))
            keyboard.append(fila_botones)

            keyboard.append([
                InlineKeyboardButton("✏️ CANTIDAD PERSONALIZADA", callback_data=f"personalizar_{tipo_nave}")
            ])
        else:
            razones = []
            if not cumple_requisitos:
                razones.append("REQUISITOS")
            if not tiene_slot:
                razones.append("COLA LLENA")
            keyboard.append([
                InlineKeyboardButton(f"🔒 {', '.join(razones)}", callback_data="noop")
            ])

        if luna_id:
            keyboard.append([
                InlineKeyboardButton("◀️ VOLVER", callback_data=f"luna_flota_{luna_id}"),
                InlineKeyboardButton("🏠 MENU", callback_data="menu_principal")
            ])
        else:
            keyboard.append([
                InlineKeyboardButton("◀️ VOLVER", callback_data="menu_flota"),
                InlineKeyboardButton("🏠 MENU", callback_data="menu_principal")
            ])

        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", f"themas/{tipo_nave}.jpg")

    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()


# ================= 🛠️ HANDLERS DE ADMINISTRACIÓN =================

def obtener_universos_activos() -> list:
    try:
        from auth_system import obtener_universos
        universos = obtener_universos()
        return [u for u in universos if u.get("activo", True)]
    except Exception as e:
        logger.error(f"❌ obtener_universos_activos: {e}")
        return []


def obtener_lista_usuarios_por_universo(universo_id: int) -> list:
    from database import UNIVERSOS_DIR
    usuarios_file = os.path.join(UNIVERSOS_DIR, f"universo_{universo_id}", "data", "usuarios.json")
    usuarios_data = load_json(usuarios_file, {})
    if not isinstance(usuarios_data, dict):
        return []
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
    if not isinstance(usuarios_data, dict):
        return []
    resultado = []
    for uid_str in usuarios_data.keys():
        try:
            resultado.append(int(uid_str))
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
    try:
        usuario = obtener_usuario_global(user_id)
        username = usuario.get("username", f"Usuario {user_id}")
    except Exception:
        username = f"Usuario {user_id}"
    if not username.startswith('@'):
        return f"@{username}"
    return username


@requiere_admin
async def admin_regalar_flota_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🚀 Menu principal para regalar naves (ADMIN)"""
    query = update.callback_query
    if not query:
        return ConversationHandler.END
    await safe_answer(query)

    universos = obtener_universos_activos()

    if not universos:
        await enviar_menu_con_foto(
            update,
            "❌ <b>No hay universos activos</b>\n\nPrimero crea un universo en el panel de administración global.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")]],
            "HTML",
            "themas/admin_flota.jpg"
        )
        return ConversationHandler.END

    mensaje = (
        f"🌌 ──────────────── 🌌\n"
        f"🚀 <b>REGALAR NAVES</b>\n"
        f"🌌 ──────────────── 🌌\n\n"
        f"🌍 <b>SELECCIONA EL UNIVERSO</b>\n\n"
        f"Selecciona a que universo quieres regalar las naves:\n"
    )

    keyboard = []
    for universo in universos:
        universo_id = universo.get("id")
        nombre = universo.get("nombre", f"Universo {universo_id}")
        keyboard.append([InlineKeyboardButton(
            f"🌍 {nombre}",
            callback_data=f"admin_flota_universo_{universo_id}"
        )])

    keyboard.append([InlineKeyboardButton("◀️ CANCELAR", callback_data="panel_admin")])

    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", "themas/admin_flota.jpg")

    return SELECCIONAR_UNIVERSO_ADMIN


@requiere_admin
async def admin_seleccionar_universo_flota(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🌍 Selecciona el universo y muestra lista de usuarios"""
    query = update.callback_query
    if not query:
        return ConversationHandler.END
    await safe_answer(query)

    try:
        universo_id = int(query.data.split("_")[-1])
    except (IndexError, ValueError):
        logger.error(f"❌ admin_seleccionar_universo_flota: data={query.data}")
        return ConversationHandler.END
    context.user_data['admin_flota_universo'] = universo_id

    usuarios = obtener_lista_usuarios_por_universo(universo_id)
    if not usuarios:
        await enviar_menu_con_foto(
            update,
            f"❌ No hay usuarios registrados en el universo {universo_id}.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_regalar_flota")]],
            "HTML",
            "themas/admin_flota.jpg"
        )
        return ConversationHandler.END

    context.user_data['admin_flota_usuarios'] = usuarios
    context.user_data['admin_flota_pagina'] = 0

    await admin_mostrar_seleccion_usuario_flota(update, context, 0)
    return SELECCIONAR_USUARIO_ADMIN


async def admin_mostrar_seleccion_usuario_flota(update: Update, context: ContextTypes.DEFAULT_TYPE, pagina: int):
    """👥 Muestra lista paginada de usuarios"""
    usuarios = context.user_data.get('admin_flota_usuarios', [])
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
            callback_data=f"admin_flota_user_{uid}"
        )])

    nav = []
    if pagina > 0:
        nav.append(InlineKeyboardButton("⬅️ ANTERIOR", callback_data=f"admin_flota_page:{pagina-1}"))
    if pagina < total_paginas - 1:
        nav.append(InlineKeyboardButton("➡️ SIGUIENTE", callback_data=f"admin_flota_page:{pagina+1}"))
    if nav:
        keyboard.append(nav)

    keyboard.append([InlineKeyboardButton("📋 TODOS", callback_data="admin_flota_todos")])
    keyboard.append([InlineKeyboardButton("🔍 BUSCAR", callback_data="admin_flota_buscar")])
    keyboard.append([InlineKeyboardButton("◀️ CANCELAR", callback_data="panel_admin")])

    await enviar_menu_con_foto(update, texto, keyboard, "HTML", "themas/admin_flota.jpg")


async def admin_cambiar_pagina_flota(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📄 Cambia de página"""
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)
    try:
        pagina = int(query.data.split(":")[1])
    except (IndexError, ValueError):
        pagina = 0
    await admin_mostrar_seleccion_usuario_flota(update, context, pagina)
    return SELECCIONAR_USUARIO_ADMIN


async def admin_iniciar_busqueda_flota(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🔍 Inicia búsqueda de usuario"""
    query = update.callback_query
    if not query:
        return ConversationHandler.END
    await safe_answer(query)
    keyboard = [[InlineKeyboardButton("❌ CANCELAR", callback_data="panel_admin")]]
    await _safe_edit_flota(
        query,
        text=(
            "🔍 Escribe el nombre o ID del usuario a buscar:\n\n"
            "<i>Escribe /cancelar para volver</i>"
        ),
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="HTML"
    )
    return ESPERANDO_BUSQUEDA_ADMIN


async def admin_procesar_busqueda_flota(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📝 Procesa búsqueda de usuario (SIN FakeQuery)"""
    if not update.message or not update.message.text:
        return ESPERANDO_BUSQUEDA_ADMIN

    termino = update.message.text.strip()
    usuarios = context.user_data.get('admin_flota_usuarios', [])
    filtrados = buscar_usuarios_por_nombre(usuarios, termino)

    if not filtrados:
        await update.message.reply_text(
            f"❌ No se encontraron usuarios con '{termino}'.",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("🔍 INTENTAR DE NUEVO", callback_data="admin_flota_buscar"),
                InlineKeyboardButton("◀️ CANCELAR", callback_data="panel_admin")
            ]])
        )
        return ESPERANDO_BUSQUEDA_ADMIN

    context.user_data['admin_flota_usuarios'] = filtrados
    context.user_data['admin_flota_pagina'] = 0

    # 🔒 FIX: mostrar resultados como mensaje NUEVO (sin FakeQuery)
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
            callback_data=f"admin_flota_user_{uid}"
        )])
    keyboard.append([InlineKeyboardButton("📋 TODOS", callback_data="admin_flota_todos")])
    keyboard.append([InlineKeyboardButton("◀️ CANCELAR", callback_data="panel_admin")])

    await update.message.reply_text(
        texto,
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="HTML"
    )
    return SELECCIONAR_USUARIO_ADMIN


async def admin_limpiar_busqueda_flota(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🧹 Limpia búsqueda"""
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)
    universo_id = context.user_data.get('admin_flota_universo')
    usuarios = obtener_lista_usuarios_por_universo(universo_id)
    context.user_data['admin_flota_usuarios'] = usuarios
    context.user_data['admin_flota_pagina'] = 0
    await admin_mostrar_seleccion_usuario_flota(update, context, 0)
    return SELECCIONAR_USUARIO_ADMIN


async def admin_seleccionar_usuario_flota(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """👤 Selecciona usuario"""
    query = update.callback_query
    if not query:
        return ConversationHandler.END
    await safe_answer(query)

    if query.data == "admin_flota_todos":
        context.user_data['admin_flota_todos'] = True
        texto_usuario = "A TODOS los usuarios del universo"
    else:
        try:
            user_id = int(query.data.split("_")[-1])
        except (IndexError, ValueError):
            return ConversationHandler.END
        context.user_data['admin_flota_user'] = user_id
        context.user_data['admin_flota_todos'] = False
        texto_usuario = f"@{obtener_username_display(user_id)}"

    mensaje = (
        f"🌌 ──────────────── 🌌\n"
        f"🚀 <b>REGALAR NAVES</b>\n"
        f"🌌 ──────────────── 🌌\n\n"
        f"👤 Usuario: {texto_usuario}\n\n"
        f"Selecciona el tipo de nave:\n\n"
    )

    keyboard = []
    for nave_id, config in CONFIG_NAVES.items():
        keyboard.append([InlineKeyboardButton(
            f"{config['icono']} {config['nombre']}",
            callback_data=f"admin_flota_nave_{nave_id}"
        )])

    keyboard.append([InlineKeyboardButton("◀️ CANCELAR", callback_data="panel_admin")])

    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", "themas/admin_flota.jpg")

    return INGRESAR_NAVE_ADMIN


async def admin_seleccionar_nave_flota(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🚀 Selecciona la nave a regalar"""
    query = update.callback_query
    if not query:
        return ConversationHandler.END
    await safe_answer(query)

    nave_id = query.data.replace("admin_flota_nave_", "")
    context.user_data['admin_flota_nave'] = nave_id

    config = CONFIG_NAVES[nave_id]
    await _safe_edit_flota(
        query,
        text=(
            f"🌌 ──────────────── 🌌\n"
            f"🚀 <b>REGALAR {config['nombre']}</b>\n"
            f"🌌 ──────────────── 🌌\n\n"
            f"Escribe la <b>CANTIDAD</b> de naves a regalar:\n\n"
            f"<i>Ejemplo: 100</i>\n\n"
            f"🌌 ──────────────── 🌌"
        ),
        parse_mode="HTML"
    )
    return INGRESAR_CANTIDAD_ADMIN


async def admin_ingresar_cantidad_flota(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📥 Recibe cantidad y ejecuta el regalo"""
    if not update.message or not update.message.text:
        return INGRESAR_CANTIDAD_ADMIN

    try:
        cantidad = int(update.message.text.strip())
    except ValueError:
        await update.message.reply_text("❌ Por favor, ingresa un número válido.")
        return INGRESAR_CANTIDAD_ADMIN

    if cantidad <= 0 or cantidad > 1000000:
        await update.message.reply_text("❌ La cantidad debe ser entre 1 y 1,000,000.")
        return INGRESAR_CANTIDAD_ADMIN

    user_id = update.effective_user.id
    admin_username = _obtener_username_seguro(user_id)
    universo_id = context.user_data.get('admin_flota_universo')
    nave_id = context.user_data.get('admin_flota_nave')
    target_user = context.user_data.get('admin_flota_user')
    es_todos = context.user_data.get('admin_flota_todos', False)

    if es_todos:
        usuarios = obtener_todos_usuarios_por_universo(universo_id)
        procesados = 0
        for uid in usuarios:
            try:
                flota = obtener_flota(uid, universo_id)
                flota[nave_id] = flota.get(nave_id, 0) + cantidad
                guardar_flota(uid, flota, universo_id)
                procesados += 1
                try:
                    await context.bot.send_message(
                        chat_id=uid,
                        text=(
                            f"🎁 <b>¡HAS RECIBIDO NAVES!</b>\n\n"
                            f"🚀 {CONFIG_NAVES[nave_id]['icono']} {CONFIG_NAVES[nave_id]['nombre']} x{cantidad}\n"
                            f"👑 Admin: {admin_username}\n\n"
                            f"🌍 Universo: {universo_id}"
                        ),
                        parse_mode="HTML"
                    )
                except Exception as e:
                    logger.error(f"Error notificando a {uid}: {e}")
            except Exception as e:
                logger.error(f"Error regalando nave a {uid}: {e}")

        mensaje = (
            f"✅ <b>NAVES REGALADAS A TODOS</b>\n\n"
            f"🚀 {CONFIG_NAVES[nave_id]['icono']} {CONFIG_NAVES[nave_id]['nombre']} x{cantidad}\n"
            f"👥 Usuarios afectados: {procesados}\n"
            f"👑 Admin: {admin_username}\n"
            f"🌍 Universo: {universo_id}"
        )
    else:
        flota = obtener_flota(target_user, universo_id)
        flota[nave_id] = flota.get(nave_id, 0) + cantidad
        guardar_flota(target_user, flota, universo_id)

        try:
            await context.bot.send_message(
                chat_id=target_user,
                text=(
                    f"🎁 <b>¡HAS RECIBIDO NAVES!</b>\n\n"
                    f"🚀 {CONFIG_NAVES[nave_id]['icono']} {CONFIG_NAVES[nave_id]['nombre']} x{cantidad}\n"
                    f"👑 Admin: {admin_username}\n\n"
                    f"🌍 Universo: {universo_id}"
                ),
                parse_mode="HTML"
            )
        except Exception as e:
            logger.error(f"Error notificando a {target_user}: {e}")

        mensaje = (
            f"✅ <b>NAVES REGALADAS</b>\n\n"
            f"🚀 {CONFIG_NAVES[nave_id]['icono']} {CONFIG_NAVES[nave_id]['nombre']} x{cantidad}\n"
            f"👤 Usuario: @{obtener_username_display(target_user)}\n"
            f"👑 Admin: {admin_username}\n"
            f"🌍 Universo: {universo_id}"
        )

    keyboard = [
        [InlineKeyboardButton("🚀 SEGUIR REGALANDO", callback_data="admin_regalar_flota")],
        [InlineKeyboardButton("◀️ VOLVER AL PANEL", callback_data="panel_admin")]
    ]
    await update.message.reply_text(mensaje, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")

    for key in ['admin_flota_user', 'admin_flota_todos', 'admin_flota_nave', 'admin_flota_usuarios', 'admin_flota_pagina']:
        context.user_data.pop(key, None)

    return ConversationHandler.END


# ================= 🔒 HELPER: cancelar conversación (reemplaza lambda no-async) =================
async def _cancelar_conv(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🔒 FIX: cancelación válida como coroutine (reemplaza lambda u,c: ConversationHandler.END)."""
    if update.callback_query:
        await safe_answer(update.callback_query)
    for key in ['admin_flota_user', 'admin_flota_todos', 'admin_flota_nave',
                'admin_flota_usuarios', 'admin_flota_pagina', 'esperando_cantidad_flota']:
        context.user_data.pop(key, None)
    if update.message:
        try:
            await update.message.reply_text("❌ Operación cancelada.")
        except Exception:
            pass
    return ConversationHandler.END


def obtener_conversation_handler_admin_flota():
    """🛠️ ConversationHandler para regalar naves"""
    admin_conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(admin_regalar_flota_menu, pattern="^admin_regalar_flota$")],
        states={
            SELECCIONAR_UNIVERSO_ADMIN: [
                CallbackQueryHandler(admin_seleccionar_universo_flota, pattern="^admin_flota_universo_"),
                CallbackQueryHandler(_cancelar_conv, pattern="^panel_admin$"),
            ],
            SELECCIONAR_USUARIO_ADMIN: [
                CallbackQueryHandler(admin_cambiar_pagina_flota, pattern="^admin_flota_page:"),
                CallbackQueryHandler(admin_iniciar_busqueda_flota, pattern="^admin_flota_buscar$"),
                CallbackQueryHandler(admin_limpiar_busqueda_flota, pattern="^admin_flota_limpiar_busqueda$"),
                CallbackQueryHandler(admin_seleccionar_usuario_flota, pattern="^admin_flota_user_"),
                CallbackQueryHandler(admin_seleccionar_usuario_flota, pattern="^admin_flota_todos$"),
                CallbackQueryHandler(_cancelar_conv, pattern="^panel_admin$"),
            ],
            ESPERANDO_BUSQUEDA_ADMIN: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, admin_procesar_busqueda_flota),
                CommandHandler("cancelar", _cancelar_conv),
            ],
            INGRESAR_NAVE_ADMIN: [
                CallbackQueryHandler(admin_seleccionar_nave_flota, pattern="^admin_flota_nave_"),
                CallbackQueryHandler(_cancelar_conv, pattern="^panel_admin$"),
            ],
            INGRESAR_CANTIDAD_ADMIN: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, admin_ingresar_cantidad_flota),
                CommandHandler("cancelar", _cancelar_conv),
            ],
        },
        fallbacks=[
            CommandHandler("cancelar", _cancelar_conv),
            CallbackQueryHandler(_cancelar_conv, pattern="^panel_admin$"),
        ],
        name="admin_flota",
        persistent=False,
        allow_reentry=True,
    )
    return admin_conv


# ================= 🔥 FUNCIONES PARA GUERRA Y UTILIDADES =================

def calcular_consumo_deuterio(naves: dict) -> int:
    """🔥 Calcula el consumo total de deuterio de una flota."""
    consumo = 0
    for nave_id, cant in naves.items():
        if cant > 0 and nave_id in CONFIG_NAVES:
            consumo += CONFIG_NAVES[nave_id].get("consumo", 0) * cant
    return consumo


def calcular_poder_naves(naves: dict) -> int:
    """⚔️ Calcula el poder de ataque total de una flota."""
    poder = 0
    for nave_id, cant in naves.items():
        if cant > 0 and nave_id in CONFIG_NAVES:
            poder += CONFIG_NAVES[nave_id].get("ataque", 0) * cant
    return poder


def calcular_poder_total_naves(naves: dict) -> int:
    """⚔️ Alias de calcular_poder_naves()."""
    return calcular_poder_naves(naves)


def obtener_total_naves(flota: dict) -> int:
    """📊 Cuenta el número total de naves en una flota."""
    return sum(flota.values())


def filtrar_naves_combate(flota: dict) -> dict:
    """⚔️ Filtra solo las naves con ataque > 0."""
    return {nave_id: cant for nave_id, cant in flota.items()
            if cant > 0 and nave_id in CONFIG_NAVES and CONFIG_NAVES[nave_id].get("ataque", 0) > 0}


def es_nave_combate(nave_id: str) -> bool:
    """⚔️ Verifica si una nave tiene ataque > 0."""
    return nave_id in CONFIG_NAVES and CONFIG_NAVES[nave_id].get("ataque", 0) > 0


def obtener_icono_nave(nave_id: str) -> str:
    """🎨 Obtiene el icono de una nave."""
    return CONFIG_NAVES.get(nave_id, {}).get("icono", "🚀")


def obtener_nombre_nave(nave_id: str) -> str:
    """📝 Obtiene el nombre de una nave."""
    return CONFIG_NAVES.get(nave_id, {}).get("nombre", nave_id)


# ================= 🔄 PROCESAR COLAS EN BACKGROUND =================

async def procesar_colas_background(context: ContextTypes.DEFAULT_TYPE):
    """🔄 Procesa colas de flota de todos los usuarios en todos los universos"""
    logger.info("🔄 Procesando colas de flota...")

    try:
        from auth_system import obtener_universos
        universos = obtener_universos()
    except Exception as e:
        logger.warning(f"⚠️ No se pudo listar universos: {e}")
        return

    for universo in universos:
        universo_id = universo.get("id")
        if universo_id and universo.get("activo", True):
            logger.info(f"🌍 Procesando flotas en universo {universo_id}...")
            colas_data = load_json("colas_flota.json", {}, universo_id=universo_id)
            if not isinstance(colas_data, dict):
                continue
            for user_id_str in colas_data.keys():
                try:
                    user_id = int(user_id_str)
                    procesar_cola(user_id, universo_id)
                except Exception as e:
                    logger.error(f"❌ Error procesando cola de {user_id_str} en universo {universo_id}: {e}")

    logger.info("✅ Colas de flota procesadas")


# ================= CONFIRMAR CONSTRUCCIÓN =================

@requiere_login
async def confirmar_construccion_nave_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """✅ Muestra confirmación antes de construir naves"""
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)

    user_id = query.from_user.id
    partes = query.data.split("_")
    try:
        tipo_nave = "_".join(partes[1:-1])
        cantidad = int(partes[-1])
    except (IndexError, ValueError):
        logger.error(f"❌ confirmar_construccion_nave_handler: data={query.data}")
        return

    universo_id = get_current_universo() or context.user_data.get('universo_id')
    luna_id = context.user_data.get('luna_actual')

    old_universo = get_current_universo()
    set_current_universo(universo_id)

    try:
        if tipo_nave not in CONFIG_NAVES:
            await enviar_menu_con_foto(update, "❌ Nave no encontrada", [], "HTML", f"themas/{tipo_nave}.jpg")
            return

        config = CONFIG_NAVES[tipo_nave]
        cola = obtener_cola(user_id, universo_id)
        max_cola = obtener_max_cola_size(user_id, universo_id)

        cumple_req, msg_req = verificar_requisitos_nave(user_id, tipo_nave, universo_id)
        if not cumple_req:
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data=f"nave_{tipo_nave}")]]
            await enviar_menu_con_foto(update, f"❌ {msg_req}", keyboard, "HTML", f"themas/{tipo_nave}.jpg")
            return

        if len(cola) >= max_cola:
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data=f"nave_{tipo_nave}")]]
            await enviar_menu_con_foto(update, f"❌ Cola llena ({len(cola)}/{max_cola})", keyboard, "HTML", f"themas/{tipo_nave}.jpg")
            return

        cumple_rec, msg_rec, total_faltante = verificar_recursos_suficientes(user_id, tipo_nave, cantidad, universo_id, luna_id)
        tiempo = calcular_tiempo_construccion(user_id, tipo_nave, cantidad, universo_id)
        tiempo_base = calcular_tiempo_base(tipo_nave, obtener_nivel(user_id, "hangar", universo_id)) * cantidad

        costo_total = {}
        for recurso, valor in config["costo"].items():
            if valor > 0:
                costo_total[recurso] = valor * cantidad

        tiempo_str = formatear_tiempo_corto(tiempo)
        recursos = obtener_recursos_ubicacion(user_id, universo_id, luna_id)

        mensaje = (
            f"🌌 ──────────────── 🌌\n"
            f"🔨 <b>CONFIRMAR CONSTRUCCIÓN</b>\n"
            f"🌌 ──────────────── 🌌\n\n"
            f"{config['icono']} {config['nombre']}\n"
            f"Cantidad: <b>{cantidad}</b>\n\n"
            f"💰 <b>COSTO TOTAL:</b>\n"
        )

        for recurso, total in costo_total.items():
            icono = "🔩" if recurso == "metal" else "💎" if recurso == "cristal" else "🧪"
            disponible = recursos.get(recurso, 0)
            mensaje += f"   {icono} {recurso.capitalize()}: {abreviar_numero(total)} (tienes {abreviar_numero(disponible)})\n"

        if not cumple_rec and total_faltante > 0:
            mensaje += f"\n💰 <b>TE FALTAN:</b> {abreviar_numero(total_faltante)} recursos\n"

        mensaje += f"\n⏱️ <b>TIEMPO TOTAL:</b> {tiempo_str}\n"

        if tiempo_base > tiempo:
            ahorro = tiempo_base - tiempo
            mensaje += f"⚡ Ahorro por hangar: -{formatear_tiempo_corto(ahorro)}\n"

        mensaje += f"📋 <b>COLA:</b> {len(cola)}/{max_cola}\n\n"
        mensaje += f"🌌 ──────────────── 🌌"

        keyboard = []
        if cumple_rec:
            keyboard.append([InlineKeyboardButton(f"✅ CONFIRMAR {cantidad}", callback_data=f"comprar_{tipo_nave}_{cantidad}")])
        keyboard.append([InlineKeyboardButton("◀️ CAMBIAR CANTIDAD", callback_data=f"nave_{tipo_nave}")])

        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", f"themas/{tipo_nave}.jpg")

    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()


# ================= 🚀 COMPRAR NAVE (VA DIRECTO A COLA) =================

@requiere_login
async def comprar_nave_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🚀 Ejecuta la construcción y va DIRECTO a la cola actualizada"""
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)

    user_id = query.from_user.id
    partes = query.data.split("_")
    try:
        tipo_nave = "_".join(partes[1:-1])
        cantidad = int(partes[-1])
    except (IndexError, ValueError):
        logger.error(f"❌ comprar_nave_handler: data={query.data}")
        return

    universo_id = get_current_universo() or context.user_data.get('universo_id')
    luna_id = context.user_data.get('luna_actual')

    old_universo = get_current_universo()
    set_current_universo(universo_id)

    try:
        exito, mensaje = construir_naves(user_id, tipo_nave, cantidad, universo_id, luna_id)

        if exito:
            config = CONFIG_NAVES.get(tipo_nave, {})
            try:
                await query.message.reply_text(
                    f"✅ <b>{cantidad}x {config.get('icono', '🚀')} {config.get('nombre', tipo_nave)}</b> añadido a la cola.",
                    parse_mode="HTML"
                )
            except Exception:
                pass
            # 🔒 FIX: llamar a menu_flota_principal sin callback_query
            # El update aún tiene callback_query, así que menu_flota_principal lo usará para editar
            await menu_flota_principal(update, context)
            return
        else:
            keyboard = [
                [InlineKeyboardButton("🔄 REINTENTAR", callback_data=f"nave_{tipo_nave}")],
                [InlineKeyboardButton("🚀 VOLVER A FLOTA", callback_data="menu_flota")]
            ]
            await enviar_menu_con_foto(update, f"❌ <b>ERROR</b>\n\n{mensaje}", keyboard, "HTML", f"themas/{tipo_nave}.jpg")
    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()


# ================= 📋 VER COLA =================

@requiere_login
async def ver_cola_flota_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📋 Muestra la cola de construcción de flota"""
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)

    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id')
    luna_id = context.user_data.get('luna_actual')

    old_universo = get_current_universo()
    set_current_universo(universo_id)

    try:
        username_tag = _obtener_username_seguro(user_id)

        procesar_cola(user_id, universo_id)
        cola = obtener_cola(user_id, universo_id)
        tiempo_total = calcular_tiempo_total_cola(cola)
        costo_total = calcular_costo_total_cola(cola)
        max_cola = obtener_max_cola_size(user_id, universo_id)

        titulo = "🌙 COLA DE FLOTA (LUNA)" if luna_id else "📋 COLA DE FLOTA"

        if not cola:
            mensaje = (
                f"🌌 ──────────────── 🌌\n"
                f"{titulo} - {username_tag}\n"
                f"🌌 ──────────────── 🌌\n\n"
                f"📭 No hay construcciones en cola.\n\n"
                f"🌌 ──────────────── 🌌"
            )
            keyboard = [
                [InlineKeyboardButton("🚀 CONSTRUIR", callback_data="menu_flota")],
                [InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal" if not luna_id else f"luna_flota_{luna_id}")]
            ]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", "themas/flota_cola.jpg")
        else:
            ahora = datetime.now()
            mensaje = (
                f"🌌 ──────────────── 🌌\n"
                f"{titulo} - {username_tag}\n"
                f"🌌 ──────────────── 🌌\n"
                f"📊 {len(cola)}/{max_cola} construcciones\n"
                f"⏱️ Tiempo total: {formatear_tiempo_corto(tiempo_total)}\n\n"
            )

            for idx, item in enumerate(cola, 1):
                fin = datetime.strptime(item["fin"], "%Y-%m-%d %H:%M:%S")
                segundos = max(0, (fin - ahora).total_seconds())
                tiempo = formatear_tiempo_corto(int(segundos))
                prog_seg = item["tiempo_total"] - item["tiempo_restante"]
                pct = int((prog_seg / item["tiempo_total"]) * 100) if item["tiempo_total"] > 0 else 0
                barra = barra_progreso_larga(prog_seg, item["tiempo_total"], 10)
                config = CONFIG_NAVES.get(item["nave"], {})
                icono = config.get("icono", "🚀")
                nombre = config.get("nombre", item["nave"])
                cantidad = item["cantidad"]
                estado = "  ✅ completada" if segundos <= 0 else ("  ⏳ en curso" if idx == 1 else "  ⏸️ en espera")
                mensaje += f"{idx}. {icono} <b>{nombre}</b>\n"
                mensaje += f"   └ 📦 <b>{cantidad}</b> naves{estado}\n"
                mensaje += f"      {barra}  <b>{pct}%</b>  ·  {tiempo} restantes\n\n"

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
                [InlineKeyboardButton("🔄 ACTUALIZAR", callback_data="flota_cola")],
                [InlineKeyboardButton("🚀 CONSTRUIR", callback_data="menu_flota")],
                [InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal" if not luna_id else f"luna_flota_{luna_id}")]
            ]
            cancel_fila = []
            for i in range(1, min(len(cola) + 1, 4)):
                cancel_fila.append(InlineKeyboardButton(f"❌ Cancelar {i}", callback_data=f"flota_cancelar_{i-1}"))
            if cancel_fila:
                keyboard.insert(0, cancel_fila)

            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", "themas/flota_cola.jpg")

    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()


@requiere_login
async def cancelar_construccion_flota_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """❌ Cancela una construcción de flota"""
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)

    user_id = query.from_user.id
    try:
        posicion = int(query.data.split("_")[-1])
    except (IndexError, ValueError):
        return
    universo_id = get_current_universo() or context.user_data.get('universo_id')

    old_universo = get_current_universo()
    set_current_universo(universo_id)

    try:
        exito, mensaje, reembolso = cancelar_construccion(user_id, posicion, universo_id)

        if exito:
            texto = (
                f"🌌 ──────────────── 🌌\n"
                f"✅ <b>CONSTRUCCIÓN CANCELADA</b>\n"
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
                [InlineKeyboardButton("📋 VER COLA", callback_data="flota_cola")],
                [InlineKeyboardButton("🚀 CONSTRUIR", callback_data="menu_flota")],
                [InlineKeyboardButton("🏠 MENU", callback_data="menu_principal")]
            ]
            await _safe_edit_flota(query, text=texto, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")
        else:
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="flota_cola")]]
            await enviar_menu_con_foto(update, f"❌ <b>ERROR</b>\n\n{mensaje}", keyboard, "HTML", "themas/flota_cola.jpg")
    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()


# ================= ✏️ CANTIDAD PERSONALIZADA =================

@requiere_login
async def personalizar_cantidad_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """✏️ Solicita cantidad personalizada de naves. Retorna estado para capturar el mensaje."""
    query = update.callback_query
    if not query:
        return ConversationHandler.END
    await safe_answer(query)

    user_id = query.from_user.id
    tipo_nave = query.data.replace("personalizar_", "")
    context.user_data['esperando_cantidad_flota'] = tipo_nave

    config = CONFIG_NAVES[tipo_nave]

    mensaje = (
        f"🌌 ──────────────── 🌌\n"
        f"✏️ <b>CANTIDAD PERSONALIZADA</b>\n"
        f"🌌 ──────────────── 🌌\n\n"
        f"{config['icono']} {config['nombre']}\n\n"
        f"💰 Costo por unidad:\n"
    )

    for recurso, costo in config["costo"].items():
        if costo > 0:
            icono = "🔩" if recurso == "metal" else "💎" if recurso == "cristal" else "🧪"
            mensaje += f"   {icono} {recurso.capitalize()}: {abreviar_numero(costo)}\n"

    mensaje += f"\n<b>Escribe la cantidad (1-10.000):</b>\n\n"
    mensaje += f"🌌 ──────────────── 🌌"

    keyboard = [[InlineKeyboardButton("◀️ CANCELAR", callback_data=f"nave_{tipo_nave}")]]
    await _safe_edit_flota(query, text=mensaje, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")

    return ESPERANDO_CANTIDAD_PERSONALIZADA


@requiere_login
async def recibir_cantidad_personalizada(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📥 Recibe cantidad personalizada, construye y va DIRECTO a la cola"""
    user_id = update.effective_user.id

    if 'esperando_cantidad_flota' not in context.user_data:
        return ConversationHandler.END

    tipo_nave = context.user_data['esperando_cantidad_flota']
    texto = update.message.text.strip()
    del context.user_data['esperando_cantidad_flota']

    try:
        cantidad = int(texto)
    except ValueError:
        await update.message.reply_text("❌ Por favor, ingresa un número válido.")
        return ConversationHandler.END

    if cantidad <= 0 or cantidad > 10000:
        await update.message.reply_text("❌ La cantidad debe ser entre 1 y 10.000.")
        return ConversationHandler.END

    universo_id = get_current_universo() or context.user_data.get('universo_id')
    luna_id = context.user_data.get('luna_actual')

    old_universo = get_current_universo()
    set_current_universo(universo_id)

    try:
        cumple_req, msg_req = verificar_requisitos_nave(user_id, tipo_nave, universo_id)
        if not cumple_req:
            await update.message.reply_text(f"❌ {msg_req}")
            return ConversationHandler.END

        cola = obtener_cola(user_id, universo_id)
        max_cola = obtener_max_cola_size(user_id, universo_id)
        if len(cola) >= max_cola:
            await update.message.reply_text(f"❌ Cola llena ({len(cola)}/{max_cola})")
            return ConversationHandler.END

        cumple_rec, msg_rec, _ = verificar_recursos_suficientes(user_id, tipo_nave, cantidad, universo_id, luna_id)
        if not cumple_rec:
            await update.message.reply_text(f"❌ {msg_rec}")
            return ConversationHandler.END

        exito, mensaje = construir_naves(user_id, tipo_nave, cantidad, universo_id, luna_id)
        if exito:
            config = CONFIG_NAVES.get(tipo_nave, {})
            await update.message.reply_text(
                f"✅ <b>{cantidad}x {config.get('icono', '🚀')} {config.get('nombre', tipo_nave)}</b> añadido a la cola.",
                parse_mode="HTML"
            )
            # 🔒 FIX: llamar a menu_flota_principal (tolera update sin callback_query)
            await menu_flota_principal(update, context)
        else:
            await update.message.reply_text(f"❌ {mensaje}")
    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()

    return ConversationHandler.END


# ================= 🔢 CONVERSATION HANDLER PARA CANTIDAD PERSONALIZADA =================

def obtener_conversation_handler_personalizar_flota():
    """
    🔢 ConversationHandler que captura la cantidad personalizada de naves.
    ⚠️ FIX: Lookahead negativo (?!defensa_) evita robar callbacks de defensa.
    """
    return ConversationHandler(
        entry_points=[
            # 🔥 FIX: no capturar personalizar_defensa_* (los maneja defensa.py)
            CallbackQueryHandler(
                personalizar_cantidad_handler,
                pattern=r"^personalizar_(?!defensa_)"
            )
        ],
        states={
            ESPERANDO_CANTIDAD_PERSONALIZADA: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_cantidad_personalizada),
                CommandHandler("cancelar", _cancelar_conv),
            ],
        },
        fallbacks=[
            CommandHandler("cancelar", _cancelar_conv),
        ],
        name="flota_personalizar",
        persistent=False,
        allow_reentry=True,
    )


# ================= EXPORTAR =================

__all__ = [
    # Jugadores
    'menu_flota_principal',
    'submenu_nave',
    'confirmar_construccion_nave_handler',
    'comprar_nave_handler',
    'ver_cola_flota_handler',
    'cancelar_construccion_flota_handler',
    'personalizar_cantidad_handler',
    'recibir_cantidad_personalizada',
    'procesar_colas_background',
    # Administración
    'admin_regalar_flota_menu',
    'obtener_conversation_handler_admin_flota',
    'obtener_conversation_handler_personalizar_flota',
    # Datos
    'CONFIG_NAVES',
    'obtener_flota',
    'guardar_flota',
    'obtener_max_cola_size',
    'obtener_recursos_ubicacion',
    'guardar_recursos_ubicacion',
    # 🔥 NUEVAS FUNCIONES PARA GUERRA
    'calcular_consumo_deuterio',
    'calcular_poder_naves',
    'calcular_poder_total_naves',
    'obtener_total_naves',
    'filtrar_naves_combate',
    'es_nave_combate',
    'obtener_icono_nave',
    'obtener_nombre_nave',
    # Helpers
    'safe_answer',
    '_safe_edit_flota',
]
