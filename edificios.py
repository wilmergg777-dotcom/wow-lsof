#!/usr/bin/env python3
# -*- coding: utf-8 -*-

# edificios.py - SISTEMA DE CONSTRUCCION CON COLAS EN TIEMPO REAL
# ✅ PRODUCCION BALANCEADA (metal 150/h, cristal 100/h, deuterio 80/h)
# ✅ MULTI-UNIVERSO
# ✅ PROCESAMIENTO DE COLAS EN SEGUNDO PLANO
# ✅ MISIONES DIARIAS: actualiza progreso de "edificios_construidos"
# ✅ RAZAS Y FACCIONES: aplica bonificacion de produccion
# ✅ EDIFICIOS NUEVOS: Silo de Misiles, Fábrica de Robot
# ✅ REQUISITOS ACTUALIZADOS según especificaciones
# 🔥 CORREGIDO: Recalcula energía al completar construcción
# 🔥 CORREGIDO: Muestra bonus de raza/faccion en la interfaz
# 🔥 CORREGIDO: Error de sintaxis en admin_ingresar_nivel_edificio
# 🔥 CORREGIDO: Aplicar bonificación del Constructor (oficial) en tiempo de edificios
# 🔥 CORREGIDO: Llamada a calcular_bonificaciones_totales (ahora con dict de oficiales)
# 🔥 NUEVO: Actualiza nivel específico de edificio para misiones "nivel_edificio"
# 🔥 NUEVO: Tiempos de construcción equilibrados (2-5 min para edificios básicos)
# 🔥 NUEVO: Fábrica de Robot con costos accesibles (500/300/50) y factor 1.6
# 🔥 NUEVO: Visualización del consumo de energía en submenús
# 🔥 NUEVO: Las minas consumen energía desde el nivel 1 (sin excepciones)
# 🔥 NUEVO: Submenú mejorado con Estilo Gamer + etiquetas explicativas
# 🔥 NUEVO: Alerta energética condicional (balance < 50)
# 🔥 NUEVO: Visualización de cola con barra de progreso y tiempo restante
# 🔥 CORRECCIÓN: Líneas decorativas más cortas para evitar distorsión en Telegram
# 📸 MODIFICADO: Todos los menús ahora muestran imágenes personalizadas
# 📐 MODIFICADO: Separadores unificados a 20 caracteres
# 🔥 CORREGIDO: edit_message_text sobre mensajes con foto → ahora usa _editar_mensaje_seguro()
# 🔒 FIX: safe_answer() para evitar crashes por query expirado
# 🔒 FIX: _editar_mensaje_seguro maneja "Message is not modified" y "query too old"
# 🔒 FIX: FakeQuery eliminado en admin_procesar_busqueda_edificio
# 🔒 FIX: lambda u,c: ConversationHandler.END → _cancelar_conv
# 🔒 FIX: estados admin renumerados a range(120, 125)
# 🔒 FIX: import login con fallback + _obtener_username_seguro()
# 🔒 FIX: admin_ingresar_nivel_edificio recalcula energía tras cambiar nivel
# 🔒 FIX: allow_reentry=True en ConversationHandler admin

import os
from datetime import datetime, timedelta
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.error import BadRequest
from telegram.ext import ContextTypes, ConversationHandler, CallbackQueryHandler, CommandHandler, MessageHandler, filters

from log_config import setup_module_logger
logger = setup_module_logger(__name__)


# ================= 🔒 HELPER: safe_answer =================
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
            logger.warning("⚠️ [edificios] Query expirado, ignorando answer()")
            return False
        elif "already answered" in s.lower() or "query is already" in s.lower():
            logger.debug("ℹ️ [edificios] Query ya respondido, ignorando answer()")
            return False
        logger.error(f"❌ [edificios] Error al responder query: {e}")
        return False
    except Exception as e:
        logger.error(f"❌ [edificios] Error inesperado al responder query: {e}")
        return False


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
    logger.warning("⚠️ [edificios] login.AuthSystem no disponible, usando fallback")

from database import load_json, save_json, set_current_universo, get_current_universo, clear_current_universo
from utils import abreviar_numero
from auth_system import es_admin_global, obtener_usuario_global, obtener_universos, obtener_universo, enviar_menu_con_foto

# Oficiales
from oficiales import (
    obtener_oficiales_usuario,
    calcular_bonificaciones_totales
)

# ========== 👑 IMPORTAR SISTEMA VIP (SLOTS EXTRA) ==========
from vip import obtener_slots_extra_construccion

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
    from razas_facciones import obtener_bonificaciones_completas, obtener_factor_produccion
    RAZAS_FACCIONES_DISPONIBLE = True
except ImportError:
    RAZAS_FACCIONES_DISPONIBLE = False
    def obtener_bonificaciones_completas(*args, **kwargs):
        return {}
    def obtener_factor_produccion(*args, **kwargs):
        return 1.0

# ========== 🔥 IMPORTAR FUNCIÓN DE RECÁLCULO DE ENERGÍA ==========
from recursos import recalcular_energia_usuario

# ========== 🔥 IMPORTAR FUNCIONES DE ENERGÍA PARA EL SUBMENÚ ==========
from recursos import obtener_produccion, obtener_consumo_energia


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


# ================= 🔒 HELPER: EDICIÓN SEGURA DE MENSAJES =================
async def _editar_mensaje_seguro(query, texto: str, reply_markup=None, parse_mode: str = "HTML"):
    """
    🔒 Edita el mensaje del callback de forma segura.

    Orden de intentos:
    1. edit_message_text   (si el mensaje original es solo texto)
    2. edit_message_caption (si tiene foto+caption)

    Ignora "Message is not modified" y "query too old".
    """
    if not query:
        return False

    # Intento 1: texto normal
    try:
        if reply_markup is not None:
            await query.edit_message_text(texto, reply_markup=reply_markup, parse_mode=parse_mode)
        else:
            await query.edit_message_text(texto, parse_mode=parse_mode)
        return True
    except BadRequest as e:
        s = str(e).lower()
        if "no text in the message to edit" in s:
            # El mensaje tiene foto → intentar caption
            pass
        elif "message is not modified" in s:
            logger.debug("ℹ️ [edificios] Mensaje sin cambios.")
            return True
        elif "query is too old" in s or "query id is invalid" in s:
            logger.warning("⚠️ [edificios] Query expirado al editar.")
            return False
        else:
            logger.warning(f"⚠️ [edificios] edit_message_text falló: {e}")

    # Intento 2: caption (mensajes con foto)
    try:
        if reply_markup is not None:
            await query.edit_message_caption(caption=texto, reply_markup=reply_markup, parse_mode=parse_mode)
        else:
            await query.edit_message_caption(caption=texto, parse_mode=parse_mode)
        return True
    except BadRequest as e:
        s = str(e).lower()
        if "message is not modified" in s:
            return True
        elif "query is too old" in s or "query id is invalid" in s:
            return False
        logger.warning(f"⚠️ [edificios] No se pudo editar (ni text ni caption): {e}")
        return False
    except Exception as e:
        logger.warning(f"⚠️ [edificios] Error inesperado al editar: {e}")
        return False


# ================= 🔒 HELPER: cancelar conversación =================
async def _cancelar_conv(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🔒 FIX: cancelación válida como coroutine."""
    if update.callback_query:
        await safe_answer(update.callback_query)
    for key in ['admin_edificio_target', 'admin_edificio_tipo', 'admin_edificio_usuarios_procesar',
                'admin_edificio_busqueda', 'admin_edificio_pagina', 'admin_universo_edificio']:
        context.user_data.pop(key, None)
    if update.message:
        try:
            await update.message.reply_text("❌ Operación cancelada.")
        except Exception:
            pass
    return ConversationHandler.END


# ================= CONSTANTES =================
CAMPO_BASE_PLANETA = 163
MAX_COLA_SIZE_BASE = 3
USUARIOS_POR_PAGINA = 10

# 🔒 FIX: estados admin en rango 120+ para evitar colisión
(
    SELECCIONAR_UNIVERSO_ADMIN,
    SELECCIONAR_USUARIO_ADMIN,
    INGRESAR_EDIFICIO_ADMIN,
    INGRESAR_NIVEL_ADMIN,
    ESPERANDO_BUSQUEDA_ADMIN,
) = range(120, 125)


# ================= FUNCIONES AUXILIARES =================
def parsear_fecha(fecha_str: str) -> datetime:
    if not fecha_str:
        return datetime.now()
    try:
        return datetime.fromisoformat(fecha_str)
    except (ValueError, TypeError):
        pass
    try:
        return datetime.strptime(fecha_str, "%Y-%m-%d %H:%M:%S")
    except (ValueError, TypeError):
        pass
    return datetime.now()


def barra_progreso_3c(actual: int, total: int) -> str:
    if total <= 0:
        return "[░░░]"
    porcentaje = min(1.0, actual / total)
    llenos = int(porcentaje * 3)
    return "[" + "█" * llenos + "░" * (3 - llenos) + "]"


def barra_progreso_larga(actual: int, total: int, longitud: int = 10) -> str:
    if total <= 0:
        return "[" + "░" * longitud + "]"
    porcentaje = min(1.0, actual / total)
    llenos = int(porcentaje * longitud)
    return "[" + "█" * llenos + "░" * (longitud - llenos) + "]"


def formatear_tiempo_corto(segundos: int) -> str:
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


# ========== BONIFICACIONES ==========
def obtener_max_cola_size(user_id: int, universo_id: int = None) -> int:
    if universo_id is None:
        universo_id = get_current_universo()
    oficiales_data = obtener_oficiales_usuario(user_id, universo_id)
    bonificaciones = calcular_bonificaciones_totales(oficiales_data)
    slots_base = max(MAX_COLA_SIZE_BASE, bonificaciones.get("slots_edificios", 0))
    slots_vip = obtener_slots_extra_construccion(user_id)
    total_slots = slots_base + slots_vip
    return max(1, total_slots)


def obtener_bonificacion_geologo(user_id: int, universo_id: int = None) -> float:
    if universo_id is None:
        universo_id = get_current_universo()
    oficiales_data = obtener_oficiales_usuario(user_id, universo_id)
    bonificaciones = calcular_bonificaciones_totales(oficiales_data)
    return 1.0 + (bonificaciones.get("produccion_minas", 0) / 100)


def obtener_bonificacion_nano_bot(user_id: int, universo_id: int = None) -> float:
    if universo_id is None:
        universo_id = get_current_universo()
    nivel = obtener_nivel(user_id, "nano_bot", universo_id)
    if nivel <= 0:
        return 1.0
    return max(0.1, 1.0 - (nivel * 0.02))


def obtener_bonificacion_fabrica_robot(user_id: int, universo_id: int = None) -> float:
    """🤖 Obtiene la bonificacion de la Fábrica de Robot para edificios (2% por nivel)"""
    if universo_id is None:
        universo_id = get_current_universo()
    nivel = obtener_nivel(user_id, "fabrica_robot", universo_id)
    if nivel <= 0:
        return 1.0
    return max(0.1, 1.0 - (nivel * 0.02))


def obtener_bonificacion_red_investigaciones(user_id: int, universo_id: int = None) -> float:
    if universo_id is None:
        universo_id = get_current_universo()
    nivel = obtener_nivel(user_id, "red_investigaciones", universo_id)
    if nivel <= 0:
        return 1.0
    return max(0.1, 1.0 - (nivel * 0.02))


def calcular_capacidad_silo(nivel: int) -> dict:
    """
    🚀 Calcula la capacidad del Silo de Misiles según el nivel.
    - Misiles de Intercepción: 20 + (nivel-1) * 2
    - Misiles Interplanetarios: 10 + (nivel-1) * 1
    """
    if nivel <= 0:
        return {"intercepcion": 0, "interplanetarios": 0}
    intercepcion = 20 + (nivel - 1) * 2
    interplanetarios = 10 + (nivel - 1) * 1
    return {"intercepcion": intercepcion, "interplanetarios": interplanetarios}


def calcular_consumo(tipo: str, nivel: int) -> int:
    """
    Calcula el consumo de energía de una mina o planta según su nivel.
    Fórmula: consumo = consumo_base * nivel (escala lineal).
    Las minas consumen energía desde el nivel 1 (sin excepciones).
    """
    cfg = CONSTRUCCIONES.get(tipo)
    if not cfg or nivel <= 0:
        return 0
    return cfg["consumo_energia"] * nivel


# ================= CONFIGURACION DE CONSTRUCCIONES =================
CONSTRUCCIONES = {
    # ========== MINAS ==========
    "metal": {
        "nombre": "Mina de Metal",
        "tipo": "mina",
        "icono": "🔩",
        "descripcion": "Extrae metal de los asteroides.",
        "costo_base": {"metal": 60, "cristal": 15},
        "produccion_base": 150,
        "consumo_energia": 5,
        "campos": 1,
        "max_nivel": 100,
        "tiempo_base": 120,
        "factor_costo": 1.2,
        "factor_tiempo": 1.1,
        "factor_produccion": 1.25,
        "requisitos": {}
    },
    "cristal": {
        "nombre": "Mina de Cristal",
        "tipo": "mina",
        "icono": "💎",
        "descripcion": "Extrae cristales lunares.",
        "costo_base": {"metal": 48, "cristal": 24},
        "produccion_base": 100,
        "consumo_energia": 5,
        "campos": 1,
        "max_nivel": 100,
        "tiempo_base": 120,
        "factor_costo": 1.2,
        "factor_tiempo": 1.1,
        "factor_produccion": 1.25,
        "requisitos": {}
    },
    "deuterio": {
        "nombre": "Sintetizador de Deuterio",
        "tipo": "mina",
        "icono": "🧪",
        "descripcion": "Procesa deuterio. Niveles 1-5 sin costo de deuterio.",
        "costo_base": {"metal": 225, "cristal": 75, "deuterio": 30},
        "produccion_base": 80,
        "consumo_energia": 10,
        "campos": 1,
        "max_nivel": 100,
        "tiempo_base": 120,
        "factor_costo": 1.2,
        "factor_tiempo": 1.1,
        "factor_produccion": 1.25,
        "nivel_inicio_deuterio": 6,
        "requisitos": {}
    },

    # ========== PLANTAS DE ENERGIA ==========
    "energia": {
        "nombre": "Planta de Energia",
        "tipo": "edificio",
        "icono": "⚡",
        "descripcion": "Genera energia.",
        "costo_base": {"metal": 150, "cristal": 50},
        "produccion_base": 100,
        "consumo_energia": 0,
        "campos": 1,
        "max_nivel": 100,
        "tiempo_base": 120,
        "factor_costo": 1.2,
        "factor_tiempo": 1.1,
        "factor_produccion": 1.25,
        "requisitos": {}
    },
    "fusion": {
        "nombre": "Planta de Fusion",
        "tipo": "edificio",
        "icono": "⚛️",
        "descripcion": "Genera energia por fusion. 50% mas que la planta normal.",
        "costo_base": {"metal": 300, "cristal": 200, "deuterio": 100},
        "produccion_base": 150,
        "consumo_energia": 0,
        "campos": 1,
        "max_nivel": 40,
        "tiempo_base": 150,
        "factor_costo": 1.2,
        "factor_tiempo": 1.1,
        "factor_produccion": 1.25,
        "requisitos": {"energia": 6}
    },

    # ========== EDIFICIOS ESPECIALES ==========
    "laboratorio": {
        "nombre": "Laboratorio de Investigacion",
        "tipo": "edificio",
        "icono": "🔬",
        "descripcion": "Desarrolla nuevas tecnologias.",
        "costo_base": {"metal": 200, "cristal": 100, "deuterio": 30},
        "produccion_base": 0,
        "consumo_energia": 0,
        "campos": 1,
        "max_nivel": 50,
        "tiempo_base": 180,
        "factor_costo": 1.5,
        "factor_tiempo": 1.2,
        "factor_produccion": 1.0,
        "requisitos": {}
    },
    "hangar": {
        "nombre": "Hangar Espacial",
        "tipo": "edificio",
        "icono": "🚀",
        "descripcion": "Construye y almacena naves.",
        "costo_base": {"metal": 300, "cristal": 150, "deuterio": 50},
        "produccion_base": 0,
        "consumo_energia": 0,
        "campos": 1,
        "max_nivel": 50,
        "tiempo_base": 240,
        "factor_costo": 1.6,
        "factor_tiempo": 1.3,
        "factor_produccion": 1.0,
        "requisitos": {"fabrica_robot": 4}
    },
    "terraformer": {
        "nombre": "Terraformer",
        "tipo": "edificio",
        "icono": "🌍",
        "descripcion": "+5 campos por nivel.",
        "costo_base": {"metal": 750, "cristal": 500, "deuterio": 250},
        "produccion_base": 0,
        "consumo_energia": 0,
        "campos": 1,
        "max_nivel": 50,
        "tiempo_base": 300,
        "factor_costo": 2.0,
        "factor_tiempo": 1.5,
        "factor_produccion": 1.0,
        "requisitos": {}
    },
    "nano_bot": {
        "nombre": "Nano Bot",
        "tipo": "edificio",
        "icono": "🤖",
        "descripcion": "Reduce tiempo de construccion de naves en 2% por nivel.",
        "costo_base": {"metal": 2000000, "cristal": 1500000, "deuterio": 800000},
        "produccion_base": 0,
        "consumo_energia": 0,
        "campos": 1,
        "max_nivel": 50,
        "tiempo_base": 3600,
        "factor_costo": 1.45,
        "factor_tiempo": 1.3,
        "factor_produccion": 1.0,
        "requisitos": {"laboratorio": 12, "motor_combustion": 12}
    },
    "red_investigaciones": {
        "nombre": "Red de Investigaciones",
        "tipo": "edificio",
        "icono": "🔗",
        "descripcion": "Reduce tiempo de investigacion en 2% por nivel.",
        "costo_base": {"metal": 2500000, "cristal": 2500000, "deuterio": 1000000},
        "produccion_base": 0,
        "consumo_energia": 0,
        "campos": 1,
        "max_nivel": 50,
        "tiempo_base": 4200,
        "factor_costo": 1.45,
        "factor_tiempo": 1.3,
        "factor_produccion": 1.0,
        "requisitos": {"laboratorio": 22}
    },

    # ========== EDIFICIOS NUEVOS ==========
    "silo_misiles": {
        "nombre": "Silo de Misiles",
        "tipo": "edificio",
        "icono": "🚀",
        "descripcion": "Permite crear misiles. Capacidad progresiva por nivel.",
        "costo_base": {"metal": 1000, "cristal": 500, "deuterio": 200},
        "produccion_base": 0,
        "consumo_energia": 0,
        "campos": 1,
        "max_nivel": 50,
        "tiempo_base": 240,
        "factor_costo": 1.3,
        "factor_tiempo": 1.2,
        "factor_produccion": 1.0,
        "requisitos": {"hangar": 3}
    },
    "fabrica_robot": {
        "nombre": "Fábrica de Robot",
        "tipo": "edificio",
        "icono": "🤖",
        "descripcion": "Reduce tiempo de construccion de EDIFICIOS en 2% por nivel.",
        "costo_base": {"metal": 500, "cristal": 300, "deuterio": 50},
        "produccion_base": 0,
        "consumo_energia": 0,
        "campos": 1,
        "max_nivel": 50,
        "tiempo_base": 120,
        "factor_costo": 1.6,
        "factor_tiempo": 1.2,
        "factor_produccion": 1.0,
        "requisitos": {}
    }
}


# ================= FUNCIONES DE LECTURA =================
def obtener_nivel(user_id: int, tipo: str, universo_id: int = None) -> int:
    if universo_id is None:
        universo_id = get_current_universo()
    uid = str(user_id)
    if tipo in ["metal", "cristal", "deuterio"]:
        data = load_json("minas.json", {}, universo_id=universo_id)
        if not isinstance(data, dict):
            return 0
        usuario = data.get(uid, {})
        n = usuario.get(tipo, 0) if isinstance(usuario, dict) else 0
    else:
        data = load_json("edificios_usuario.json", {}, universo_id=universo_id)
        if not isinstance(data, dict):
            return 0
        usuario = data.get(uid, {})
        n = usuario.get(tipo, 0) if isinstance(usuario, dict) else 0
    if isinstance(n, dict):
        return n.get("nivel", 0)
    return int(n) if isinstance(n, (int, float)) else 0


def obtener_campos(user_id: int, universo_id: int = None) -> dict:
    if universo_id is None:
        universo_id = get_current_universo()
    uid = str(user_id)
    data = load_json("campos.json", {}, universo_id=universo_id)
    if not isinstance(data, dict):
        return {"total": CAMPO_BASE_PLANETA, "usados": 0, "adicionales": 0}
    campos = data.get(uid, {"total": CAMPO_BASE_PLANETA, "usados": 0, "adicionales": 0})
    return campos if isinstance(campos, dict) else {"total": CAMPO_BASE_PLANETA, "usados": 0, "adicionales": 0}


def calcular_campos_usados(user_id: int, universo_id: int = None) -> int:
    if universo_id is None:
        universo_id = get_current_universo()
    uid = str(user_id)
    minas_data = load_json("minas.json", {}, universo_id=universo_id)
    edificios_data = load_json("edificios_usuario.json", {}, universo_id=universo_id)
    minas = minas_data.get(uid, {}) if isinstance(minas_data, dict) else {}
    edificios = edificios_data.get(uid, {}) if isinstance(edificios_data, dict) else {}
    if not isinstance(minas, dict):
        minas = {}
    if not isinstance(edificios, dict):
        edificios = {}
    total = 0
    for m in ["metal", "cristal", "deuterio"]:
        n = minas.get(m, 0)
        total += int(n) if not isinstance(n, dict) else n.get("nivel", 0)
    for e, n in edificios.items():
        total += int(n) if not isinstance(n, dict) else n.get("nivel", 0)
    return total


def actualizar_campos(user_id: int, universo_id: int = None) -> dict:
    if universo_id is None:
        universo_id = get_current_universo()
    uid = str(user_id)
    campos = obtener_campos(user_id, universo_id)
    usados = calcular_campos_usados(user_id, universo_id)
    if campos.get("usados", 0) != usados:
        campos["usados"] = usados
        data = load_json("campos.json", {}, universo_id=universo_id)
        if not isinstance(data, dict):
            data = {}
        data[uid] = campos
        save_json("campos.json", data, universo_id=universo_id)
    return campos


# ================= CALCULOS =================
def calcular_costo(tipo: str, nivel_actual: int, universo_id: int = None) -> dict:
    if tipo not in CONSTRUCCIONES:
        return {}
    cfg = CONSTRUCCIONES[tipo]
    costo = {}
    for r, base in cfg["costo_base"].items():
        if tipo == "deuterio" and nivel_actual + 1 < cfg.get("nivel_inicio_deuterio", 6) and r == "deuterio":
            costo[r] = 0
        else:
            costo[r] = int(base * (cfg["factor_costo"] ** nivel_actual))
    return costo


def calcular_tiempo(tipo: str, nivel_actual: int, user_id: int = None, tipo_construccion: str = "edificio", universo_id: int = None) -> int:
    cfg = CONSTRUCCIONES[tipo]
    tiempo = int(cfg["tiempo_base"] * (cfg["factor_tiempo"] ** nivel_actual))
    if user_id:
        if universo_id is None:
            universo_id = get_current_universo()
        try:
            oficiales_data = obtener_oficiales_usuario(user_id, universo_id)
            bonos = calcular_bonificaciones_totales(oficiales_data)
            if tipo_construccion == "edificio":
                reduccion_constructor = bonos.get("tiempo_edificios", 0)
                if reduccion_constructor > 0:
                    factor = 1 - (reduccion_constructor / 100)
                    tiempo = int(tiempo * factor)
        except Exception as e:
            logger.debug(f"calcular_tiempo: bonos fallaron: {e}")

        if tipo_construccion == "nave":
            bonus = obtener_bonificacion_nano_bot(user_id, universo_id)
            tiempo = int(tiempo * bonus)
        elif tipo_construccion == "edificio":
            bonus = obtener_bonificacion_fabrica_robot(user_id, universo_id)
            tiempo = int(tiempo * bonus)
        elif tipo_construccion == "investigacion":
            bonus = obtener_bonificacion_red_investigaciones(user_id, universo_id)
            tiempo = int(tiempo * bonus)
    return max(30, tiempo)


def calcular_produccion(tipo: str, nivel: int, bonus_geologo: float = 1.0, user_id: int = None, universo_id: int = None) -> int:
    cfg = CONSTRUCCIONES.get(tipo)
    if not cfg or nivel <= 0:
        return 0
    prod_base = int(cfg["produccion_base"] * (cfg["factor_produccion"] ** (nivel - 1)))
    prod_final = int(prod_base * bonus_geologo)

    if RAZAS_FACCIONES_DISPONIBLE and user_id:
        if universo_id is None:
            universo_id = get_current_universo()
        try:
            factor_produccion = obtener_factor_produccion(user_id, universo_id)
            prod_final = int(prod_final * factor_produccion)
        except Exception as e:
            logger.debug(f"calcular_produccion: factor raza falló: {e}")

    return prod_final


def obtener_texto_bonus_raza(user_id: int, universo_id: int = None) -> str:
    if not RAZAS_FACCIONES_DISPONIBLE or not user_id:
        return ""
    if universo_id is None:
        universo_id = get_current_universo()
    try:
        bonus = obtener_bonificaciones_completas(user_id, universo_id)
        partes = []
        if bonus.get("produccion", 1.0) != 1.0:
            pct = int((bonus["produccion"] - 1) * 100)
            if pct > 0:
                partes.append(f"🌍 Raza: +{pct}% produccion")
            elif pct < 0:
                partes.append(f"🌍 Raza: {pct}% produccion (penalizacion)")
        if bonus.get("ataque", 1.0) != 1.0:
            pct = int((bonus["ataque"] - 1) * 100)
            if pct > 0:
                partes.append(f"⚔️ Raza: +{pct}% ataque")
            elif pct < 0:
                partes.append(f"⚔️ Raza: {pct}% ataque (penalizacion)")
        if bonus.get("defensa", 1.0) != 1.0:
            pct = int((bonus["defensa"] - 1) * 100)
            if pct > 0:
                partes.append(f"🛡️ Raza: +{pct}% defensa")
            elif pct < 0:
                partes.append(f"🛡️ Raza: {pct}% defensa (penalizacion)")
        if bonus.get("investigacion", 1.0) != 1.0:
            pct = int((bonus["investigacion"] - 1) * 100)
            if pct > 0:
                partes.append(f"🔬 Raza: +{pct}% investigacion")
            elif pct < 0:
                partes.append(f"🔬 Raza: {pct}% investigacion (penalizacion)")
        if bonus.get("velocidad_naves", 1.0) != 1.0:
            pct = int((bonus["velocidad_naves"] - 1) * 100)
            if pct > 0:
                partes.append(f"🚀 Raza: +{pct}% velocidad naves")
            elif pct < 0:
                partes.append(f"🚀 Raza: {pct}% velocidad naves (penalizacion)")
        if bonus.get("escudo", 1.0) != 1.0:
            pct = int((bonus["escudo"] - 1) * 100)
            if pct > 0:
                partes.append(f"🛡️ Raza: +{pct}% escudo")
            elif pct < 0:
                partes.append(f"🛡️ Raza: {pct}% escudo (penalizacion)")
        if partes:
            return "\n" + "\n".join(partes) + "\n"
        return ""
    except Exception as e:
        logger.warning(f"Error obteniendo bonus raza: {e}")
        return ""


# ================= VERIFICACIONES =================
def verificar_requisitos(user_id: int, tipo: str, universo_id: int = None) -> tuple:
    cfg = CONSTRUCCIONES.get(tipo)
    if not cfg:
        return False, "❌ Construccion no valida"
    req = cfg.get("requisitos", {})
    if not req:
        return True, "✅ Sin requisitos"
    ok = True
    msg = ""
    for r, n in req.items():
        actual = obtener_nivel(user_id, r, universo_id)
        if actual < n:
            ok = False
            msg += f"❌ {r.capitalize()} nivel {n} (tienes {actual})\n"
    return ok, msg


def verificar_recursos(user_id: int, tipo: str, nivel_actual: int, universo_id: int = None) -> tuple:
    uid = str(user_id)
    costo = calcular_costo(tipo, nivel_actual, universo_id)
    recursos_data = load_json("recursos.json", {}, universo_id=universo_id)
    recursos = recursos_data.get(uid, {}) if isinstance(recursos_data, dict) else {}
    falta = 0
    for r, c in costo.items():
        if recursos.get(r, 0) < c:
            falta += c - recursos.get(r, 0)
    return falta == 0, f"Faltan {abreviar_numero(falta)} recursos" if falta else "", falta


def verificar_campos(user_id: int, tipo: str, universo_id: int = None) -> tuple:
    cfg = CONSTRUCCIONES[tipo]
    campos = actualizar_campos(user_id, universo_id)
    libres = campos["total"] - campos["usados"]
    return libres >= cfg["campos"], f"Necesitas {cfg['campos']} campos (libres {libres})"


# ================= COLAS =================
def obtener_cola(user_id: int, universo_id: int = None) -> list:
    if universo_id is None:
        universo_id = get_current_universo()
    data = load_json("colas_edificios.json", {}, universo_id=universo_id)
    if not isinstance(data, dict):
        return []
    cola = data.get(str(user_id), [])
    return cola if isinstance(cola, list) else []


def guardar_cola(user_id: int, cola: list, universo_id: int = None) -> bool:
    if universo_id is None:
        universo_id = get_current_universo()
    data = load_json("colas_edificios.json", {}, universo_id=universo_id)
    if not isinstance(data, dict):
        data = {}
    data[str(user_id)] = cola
    return save_json("colas_edificios.json", data, universo_id=universo_id)


def agregar_a_cola(user_id: int, tipo: str, nivel_objetivo: int, costo: dict, tiempo: int, universo_id: int = None) -> tuple:
    cola = obtener_cola(user_id, universo_id)
    max_cola = obtener_max_cola_size(user_id, universo_id)
    if len(cola) >= max_cola:
        return False, f"❌ Limite de {max_cola} construcciones", 0
    ahora = datetime.now()
    fin = ahora + timedelta(seconds=tiempo)
    cola.append({
        "tipo": tipo,
        "nivel_actual": nivel_objetivo - 1,
        "nivel_objetivo": nivel_objetivo,
        "inicio": ahora.strftime("%Y-%m-%d %H:%M:%S"),
        "fin": fin.strftime("%Y-%m-%d %H:%M:%S"),
        "tiempo_total": tiempo,
        "tiempo_restante": tiempo,
        "costo": costo
    })
    guardar_cola(user_id, cola, universo_id)
    return True, f"✅ Anadido a la cola", tiempo


def procesar_cola(user_id: int, universo_id: int = None) -> list:
    cola = obtener_cola(user_id, universo_id)
    if not cola:
        return []
    ahora = datetime.now()
    completados = []
    nueva_cola = []
    for item in cola:
        try:
            fin = parsear_fecha(item["fin"])
            if ahora >= fin:
                tipo = item["tipo"]
                nuevo_nivel = item["nivel_objetivo"]
                uid = str(user_id)
                if tipo in ["metal", "cristal", "deuterio"]:
                    data = load_json("minas.json", {}, universo_id=universo_id)
                    if not isinstance(data, dict):
                        data = {}
                    usuario = data.get(uid, {})
                    if not isinstance(usuario, dict):
                        usuario = {}
                    usuario[tipo] = nuevo_nivel
                    data[uid] = usuario
                    save_json("minas.json", data, universo_id=universo_id)
                else:
                    data = load_json("edificios_usuario.json", {}, universo_id=universo_id)
                    if not isinstance(data, dict):
                        data = {}
                    usuario = data.get(uid, {})
                    if not isinstance(usuario, dict):
                        usuario = {}
                    usuario[tipo] = nuevo_nivel
                    data[uid] = usuario
                    save_json("edificios_usuario.json", data, universo_id=universo_id)
                if tipo == "terraformer":
                    campos = obtener_campos(user_id, universo_id)
                    adicionales = nuevo_nivel * 5
                    campos["adicionales"] = adicionales
                    campos["total"] = CAMPO_BASE_PLANETA + adicionales
                    campos["usados"] = calcular_campos_usados(user_id, universo_id)
                    data_campos = load_json("campos.json", {}, universo_id=universo_id)
                    if not isinstance(data_campos, dict):
                        data_campos = {}
                    data_campos[str(user_id)] = campos
                    save_json("campos.json", data_campos, universo_id=universo_id)
                else:
                    actualizar_campos(user_id, universo_id)

                if MISIONES_DIARIAS_DISPONIBLE:
                    actualizar_progreso_por_accion(user_id, "edificios_construidos", 1, universo_id)
                    logger.info(f"📋 Mision diaria: +1 edificio construido para usuario {user_id}")

                    actualizar_progreso_por_accion(
                        user_id,
                        "edificio_nivel",
                        1,
                        universo_id,
                        edificio=tipo,
                        nivel=nuevo_nivel
                    )
                    logger.info(f"📋 Nivel de edificio actualizado: {tipo} = {nuevo_nivel} para usuario {user_id}")

                recalcular_energia_usuario(user_id, universo_id)

                completados.append(item)
                logger.info(f"✅ Construccion completada: {tipo} nivel {nuevo_nivel} (user {user_id}, universo {universo_id})")
            else:
                item["tiempo_restante"] = max(0, (fin - ahora).total_seconds())
                nueva_cola.append(item)
        except Exception as e:
            logger.error(f"❌ Error procesando item de cola: {e}", exc_info=True)
            nueva_cola.append(item)
    guardar_cola(user_id, nueva_cola, universo_id)
    return completados


def cancelar_construccion(user_id: int, posicion: int, universo_id: int = None) -> tuple:
    cola = obtener_cola(user_id, universo_id)
    if posicion < 0 or posicion >= len(cola):
        return False, "❌ Posicion invalida", {}
    item = cola.pop(posicion)
    reembolso = {}
    for r, c in item.get("costo", {}).items():
        reembolso[r] = int(c * 0.5)
    if reembolso:
        data_r = load_json("recursos.json", {}, universo_id=universo_id)
        if not isinstance(data_r, dict):
            data_r = {}
        recursos = data_r.get(str(user_id), {})
        if not isinstance(recursos, dict):
            recursos = {}
        for r, c in reembolso.items():
            recursos[r] = recursos.get(r, 0) + c
        data_r[str(user_id)] = recursos
        save_json("recursos.json", data_r, universo_id=universo_id)
    guardar_cola(user_id, cola, universo_id)
    return True, f"✅ Cancelada. Reembolso 50%", reembolso


def iniciar_construccion(user_id: int, tipo: str, universo_id: int = None) -> tuple:
    cfg = CONSTRUCCIONES.get(tipo)
    if not cfg:
        return False, "❌ No existe"
    nivel_actual = obtener_nivel(user_id, tipo, universo_id)
    if nivel_actual >= cfg["max_nivel"]:
        return False, f"🏆 Nivel maximo ({cfg['max_nivel']})"
    ok_req, msg_req = verificar_requisitos(user_id, tipo, universo_id)
    if not ok_req:
        return False, msg_req
    ok_rec, msg_rec, _ = verificar_recursos(user_id, tipo, nivel_actual, universo_id)
    if not ok_rec:
        return False, msg_rec
    ok_cam, msg_cam = verificar_campos(user_id, tipo, universo_id)
    if not ok_cam:
        return False, msg_cam
    costo = calcular_costo(tipo, nivel_actual, universo_id)
    tiempo = calcular_tiempo(tipo, nivel_actual, user_id, "edificio", universo_id)
    uid = str(user_id)
    data_r = load_json("recursos.json", {}, universo_id=universo_id)
    if not isinstance(data_r, dict):
        data_r = {}
    recursos = data_r.get(uid, {})
    if not isinstance(recursos, dict):
        recursos = {}
    for r, c in costo.items():
        recursos[r] = recursos.get(r, 0) - c
    data_r[uid] = recursos
    save_json("recursos.json", data_r, universo_id=universo_id)
    ok, msg, _ = agregar_a_cola(user_id, tipo, nivel_actual + 1, costo, tiempo, universo_id)
    if not ok:
        for r, c in costo.items():
            recursos[r] = recursos.get(r, 0) + c
        data_r[uid] = recursos
        save_json("recursos.json", data_r, universo_id=universo_id)
        return False, msg

    recalcular_energia_usuario(user_id, universo_id)

    tiempo_str = formatear_tiempo_corto(tiempo)
    cola = obtener_cola(user_id, universo_id)
    max_cola = obtener_max_cola_size(user_id, universo_id)
    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"🏗️ <b>CONSTRUCCION INICIADA</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"{cfg['icono']} <b>{cfg['nombre']}</b>\n"
        f"├ Nivel actual: {nivel_actual}\n"
        f"├ Nivel objetivo: <b>{nivel_actual + 1}</b>\n"
        f"├ Tiempo: {tiempo_str}\n"
        f"└ Posicion en cola: {len(cola)}/{max_cola}\n\n"
        f"💰 Recursos descontados.\n"
        f"🌀 ──────────────── 🌀"
    )
    return True, mensaje


# ================= HANDLERS (JUGADORES) =================

@requiere_login
async def menu_edificios_principal(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)
    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id')
    if not universo_id:
        await enviar_menu_con_foto(update, "❌ No se pudo determinar el universo.", [], "HTML", "themas/edificio.jpg")
        return
    old = get_current_universo()
    set_current_universo(universo_id)
    try:
        procesar_cola(user_id, universo_id)
        recalcular_energia_usuario(user_id, universo_id)
        max_cola = obtener_max_cola_size(user_id, universo_id)
        bonus_geologo = obtener_bonificacion_geologo(user_id, universo_id)
        recursos_data = load_json("recursos.json", {}, universo_id=universo_id)
        recursos = recursos_data.get(str(user_id), {}) if isinstance(recursos_data, dict) else {}
        campos = actualizar_campos(user_id, universo_id)
        cola = obtener_cola(user_id, universo_id)
        username_tag = _obtener_username_seguro(user_id)
        niveles = {t: obtener_nivel(user_id, t, universo_id) for t in CONSTRUCCIONES}
        tiempo_total_cola = formatear_tiempo_corto(sum(item.get("tiempo_restante", 0) for item in cola))

        texto_bonus_raza = obtener_texto_bonus_raza(user_id, universo_id)

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"🏗️ <b>CENTRO DE CONSTRUCCION</b> - {username_tag}\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"💰 <b>RECURSOS:</b>\n"
            f"🔩 Metal: {abreviar_numero(recursos.get('metal', 0))}\n"
            f"💎 Cristal: {abreviar_numero(recursos.get('cristal', 0))}\n"
            f"🧪 Deuterio: {abreviar_numero(recursos.get('deuterio', 0))}\n"
            f"⚡ Energia: {abreviar_numero(recursos.get('energia', 0))}\n\n"
            f"📋 <b>COLA:</b> {len(cola)}/{max_cola}\n"
            f"⏱️ Tiempo total: {tiempo_total_cola}\n"
            f"🌍 <b>CAMPOS:</b> {campos['usados']}/{campos['total']}\n"
        )

        if texto_bonus_raza:
            mensaje += texto_bonus_raza

        if cola:
            mensaje += "\n⏳ <b>EN CONSTRUCCION:</b>\n"
            ahora = datetime.now()
            for idx, item in enumerate(cola[:3], 1):
                fin = parsear_fecha(item["fin"])
                seg = max(0, (fin - ahora).total_seconds())
                prog = item["tiempo_total"] - item["tiempo_restante"]
                barra = barra_progreso_3c(prog, item["tiempo_total"])
                config = CONSTRUCCIONES.get(item["tipo"], {})
                mensaje += f"   {idx}. {config.get('icono', '🏗️')} {config.get('nombre', item['tipo'])}\n"
                mensaje += f"      {barra} {formatear_tiempo_corto(int(seg))} → N.{item['nivel_objetivo']}\n"
            mensaje += "\n"
        mensaje += "📊 <b>TUS CONSTRUCCIONES:</b>\n\n⛏️ MINAS:\n"
        for t in ["metal", "cristal", "deuterio"]:
            n = niveles[t]
            prod = calcular_produccion(t, n, bonus_geologo, user_id, universo_id)
            mensaje += f"   {CONSTRUCCIONES[t]['icono']} {CONSTRUCCIONES[t]['nombre']}: N.{n} (+{abreviar_numero(prod)}/h)\n"
        mensaje += "\n⚡ PLANTAS DE ENERGIA:\n"
        n_energia = niveles["energia"]
        prod_energ = calcular_produccion("energia", n_energia, 1.0, user_id, universo_id)
        mensaje += f"   ⚡ Planta de Energia: N.{n_energia} (+{abreviar_numero(prod_energ)}/h)\n"
        if "fusion" in niveles:
            n_fusion = niveles["fusion"]
            prod_fus = calcular_produccion("fusion", n_fusion, 1.0, user_id, universo_id)
            mensaje += f"   ⚛️ Planta de Fusion: N.{n_fusion} (+{abreviar_numero(prod_fus)}/h)\n"
        mensaje += "\n🏢 EDIFICIOS:\n"
        for t in ["laboratorio", "hangar", "terraformer", "nano_bot", "red_investigaciones", "silo_misiles", "fabrica_robot"]:
            n = niveles.get(t, 0)
            mensaje += f"   {CONSTRUCCIONES[t]['icono']} {CONSTRUCCIONES[t]['nombre']}: N.{n}\n"

        nivel_silo = niveles.get("silo_misiles", 0)
        if nivel_silo > 0:
            capacidad = calcular_capacidad_silo(nivel_silo)
            mensaje += f"\n🚀 <b>CAPACIDAD SILO (N.{nivel_silo}):</b>\n"
            mensaje += f"   🎯 Misiles de Intercepción: {capacidad['intercepcion']}\n"
            mensaje += f"   🌍 Misiles Interplanetarios: {capacidad['interplanetarios']}\n"

        mensaje += f"\n🌀 ──────────────── 🌀\n"
        keyboard = [
            [InlineKeyboardButton("🔩 Metal", callback_data="edificio_metal"), InlineKeyboardButton("💎 Cristal", callback_data="edificio_cristal"), InlineKeyboardButton("🧪 Deuterio", callback_data="edificio_deuterio")],
            [InlineKeyboardButton("⚡ Energia", callback_data="edificio_energia"), InlineKeyboardButton("⚛️ Fusion", callback_data="edificio_fusion")],
            [InlineKeyboardButton("🔬 Laboratorio", callback_data="edificio_laboratorio"), InlineKeyboardButton("🚀 Hangar", callback_data="edificio_hangar")],
            [InlineKeyboardButton("🌍 Terraformer", callback_data="edificio_terraformer"), InlineKeyboardButton("🤖 Nano Bot", callback_data="edificio_nano_bot")],
            [InlineKeyboardButton("🔗 Red Investigaciones", callback_data="edificio_red_investigaciones")],
            [InlineKeyboardButton("🚀 Silo de Misiles", callback_data="edificio_silo_misiles"), InlineKeyboardButton("🤖 Fabrica Robot", callback_data="edificio_fabrica_robot")],
            [InlineKeyboardButton("📋 VER COLA", callback_data="edificios_cola")],
            [InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal")]
        ]
        if cola:
            cancel_row = []
            for i in range(min(len(cola), 3)):
                cancel_row.append(InlineKeyboardButton(f"❌ Cancelar {i+1}", callback_data=f"edificios_cancelar_{i}"))
            keyboard.insert(-1, cancel_row)

        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", "themas/edificio.jpg")

    finally:
        if old is not None:
            set_current_universo(old)
        else:
            clear_current_universo()


@requiere_login
async def submenu_edificio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)
    user_id = query.from_user.id
    tipo = query.data.replace("edificio_", "")
    universo_id = get_current_universo() or context.user_data.get('universo_id')
    if not universo_id:
        await enviar_menu_con_foto(update, "❌ Sin universo", [], "HTML", f"themas/{tipo}.jpg")
        return
    old = get_current_universo()
    set_current_universo(universo_id)
    try:
        cfg = CONSTRUCCIONES.get(tipo)
        if not cfg:
            await enviar_menu_con_foto(update, "❌ No existe", [], "HTML", f"themas/{tipo}.jpg")
            return

        nivel_actual = obtener_nivel(user_id, tipo, universo_id)
        max_cola = obtener_max_cola_size(user_id, universo_id)
        bonus_geologo = obtener_bonificacion_geologo(user_id, universo_id)
        recursos_data = load_json("recursos.json", {}, universo_id=universo_id)
        recursos = recursos_data.get(str(user_id), {}) if isinstance(recursos_data, dict) else {}
        cola = obtener_cola(user_id, universo_id)
        username_tag = _obtener_username_seguro(user_id)

        produccion_actual = calcular_produccion(tipo, nivel_actual, bonus_geologo, user_id, universo_id)
        produccion_proximo = calcular_produccion(tipo, nivel_actual + 1, bonus_geologo, user_id, universo_id) if nivel_actual < cfg["max_nivel"] else 0
        consumo_actual = calcular_consumo(tipo, nivel_actual)
        consumo_prox = calcular_consumo(tipo, nivel_actual + 1) if nivel_actual < cfg["max_nivel"] else 0

        prod_energia_total = obtener_produccion(user_id, universo_id)
        energia_producida = prod_energia_total["por_hora"]["energia"]
        consumo_total = obtener_consumo_energia(user_id, universo_id)
        balance_energetico = energia_producida - consumo_total

        incremento_prod = produccion_proximo - produccion_actual
        incremento_consumo = consumo_prox - consumo_actual
        beneficio_neto = incremento_prod - incremento_consumo

        campos = actualizar_campos(user_id, universo_id)
        libres = campos["total"] - campos["usados"]

        costo_proximo = calcular_costo(tipo, nivel_actual, universo_id) if nivel_actual < cfg["max_nivel"] else {}
        falta_rec = 0
        for r, c in costo_proximo.items():
            if recursos.get(r, 0) < c:
                falta_rec += c - recursos.get(r, 0)

        cumple_requisitos, msg_req = verificar_requisitos(user_id, tipo, universo_id)

        cumple_rec, msg_rec, _ = verificar_recursos(user_id, tipo, nivel_actual, universo_id) if nivel_actual < cfg["max_nivel"] else (False, "", 0)
        cumple_campos, msg_cam = verificar_campos(user_id, tipo, universo_id) if nivel_actual < cfg["max_nivel"] else (False, "")
        tiene_slot = len(cola) < max_cola if nivel_actual < cfg["max_nivel"] else False
        puede = nivel_actual < cfg["max_nivel"] and cumple_requisitos and cumple_rec and cumple_campos and tiene_slot

        tiempo_proximo = calcular_tiempo(tipo, nivel_actual, user_id, "edificio", universo_id) if nivel_actual < cfg["max_nivel"] else 0
        tiempo_str = formatear_tiempo_corto(tiempo_proximo)

        barra_nivel = barra_progreso_larga(nivel_actual, cfg["max_nivel"])
        porcentaje = int((nivel_actual / cfg["max_nivel"]) * 100) if cfg["max_nivel"] > 0 else 0

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"  {cfg['icono']}  {cfg['nombre'].upper()}  ◆  {username_tag}\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"  📊  Nivel {nivel_actual}/{cfg['max_nivel']}  {barra_nivel}  {porcentaje}%\n"
        )

        if cfg["tipo"] == "mina" or tipo in ["energia", "fusion"]:
            if balance_energetico >= 0:
                balance_icono = "🟢"
            else:
                balance_icono = "🔴"
            mensaje += f"  ⚡  +{abreviar_numero(produccion_actual)}/h  ⚡ {abreviar_numero(consumo_actual)}/h  {balance_icono} {abreviar_numero(balance_energetico)}/h  🪐 {cfg['campos']}\n"

        mensaje += f"\n━━━━━━━━━━━━━━━━━━━━\n"

        if nivel_actual < cfg["max_nivel"]:
            mensaje += (
                f"\n  ⬆  SUBIR A NIVEL {nivel_actual+1}\n\n"
                f"  📈  Producción: +{abreviar_numero(produccion_proximo)}/h  (aumenta {abreviar_numero(incremento_prod)}/h respecto al nivel actual)\n"
                f"  ⚡  Consumo:    {abreviar_numero(consumo_prox)}/h    (aumenta {abreviar_numero(incremento_consumo)}/h respecto al nivel actual)\n"
                f"  🏆  Beneficio neto: {abreviar_numero(beneficio_neto)}/h  ✨  (producción extra - consumo extra)\n\n"
                f"  ⏱️  Tiempo de construcción: {tiempo_str}\n\n"
                f"  💰  Costo de la mejora:\n"
            )
            for r, c in costo_proximo.items():
                icono = "🔩" if r=="metal" else "💎" if r=="cristal" else "🧪"
                tiene = recursos.get(r, 0)
                if tiene >= c:
                    check = "✅"
                    falta_txt = ""
                else:
                    check = "❌"
                    falta_txt = f"  (te faltan {abreviar_numero(c - tiene)})"
                mensaje += f"     {icono}  {r.capitalize():8} {abreviar_numero(c)}  {check}  (tienes {abreviar_numero(tiene)}){falta_txt}\n"
            mensaje += f"\n  📦  Campos necesarios: {cfg['campos']}  (libres: {libres})\n"
        else:
            mensaje += f"\n  🏆  <b>NIVEL MÁXIMO ALCANZADO</b>\n"

        if balance_energetico < 50 and nivel_actual < cfg["max_nivel"]:
            mensaje += f"\n━━━━━━━━━━━━━━━━━━━━\n"
            mensaje += (
                f"\n⚠️  ⚡  ¡ALERTA ENERGÉTICA!\n"
                f"     Tu producción energética total:  {abreviar_numero(energia_producida)}/h\n"
                f"     Consumo actual (todas las minas):  {abreviar_numero(consumo_total)}/h\n"
                f"     Consumo al subir esta mina:  {abreviar_numero(consumo_prox)}/h  ( +{abreviar_numero(incremento_consumo)}/h )\n\n"
                f"     🔥  Te faltan {abreviar_numero(abs(balance_energetico - incremento_consumo)) if balance_energetico < 0 else abreviar_numero(abs(balance_energetico))}/h para cubrir el nuevo consumo.\n"
                f"     🏗️  Construye una planta de energía antes de subir\n"
                f"         para evitar que tus minas dejen de producir.\n"
            )

        if cola:
            mensaje += f"\n━━━━━━━━━━━━━━━━━━━━\n"
            mensaje += f"\n  ⏳  COLA DE CONSTRUCCIÓN  ({len(cola)}/{max_cola})\n\n"
            ahora = datetime.now()
            for idx, item in enumerate(cola[:3], 1):
                fin = parsear_fecha(item["fin"])
                seg = max(0, (fin - ahora).total_seconds())
                prog = item["tiempo_total"] - item["tiempo_restante"]
                barra = barra_progreso_3c(prog, item["tiempo_total"])
                config = CONSTRUCCIONES.get(item["tipo"], {})
                icono = config.get("icono", "🏗️")
                nombre = config.get("nombre", item["tipo"])
                estado = "" if idx == 1 else "  (en espera)"
                mensaje += (
                    f"  {idx}.  {icono}  {nombre}  →  Nivel {item['nivel_actual']} → {item['nivel_objetivo']}\n"
                    f"      {barra}  {int((prog/item['tiempo_total'])*100)}%  ·  {formatear_tiempo_corto(int(seg))} restantes{estado}\n\n"
                )

        mensaje += f"\n━━━━━━━━━━━━━━━━━━━━\n"
        mensaje += f"\n  📋  Cola: {len(cola)}/{max_cola}  "
        if cfg.get("requisitos"):
            mensaje += f"🔑  Requisitos: ⚠️  (revisa abajo)\n"
        else:
            mensaje += f"🔑  Sin requisitos\n"

        if cfg.get("requisitos"):
            mensaje += f"\n  🔑  REQUISITOS:\n"
            for r, n in cfg["requisitos"].items():
                actual = obtener_nivel(user_id, r, universo_id)
                nombre_r = CONSTRUCCIONES.get(r, {}).get("nombre", r)
                mensaje += f"     {nombre_r}: nivel {n}  (tienes {actual})  {'✅' if actual>=n else '❌'}\n"

        mensaje += f"\n  📖  {cfg['descripcion']}"
        if cfg["tipo"] == "mina" or tipo in ["energia", "fusion"]:
            mensaje += f"  Cada nivel: +25% producción  ·  +100% consumo."

        mensaje += f"\n\n🌀 ──────────────── 🌀"

        keyboard = []
        if nivel_actual < cfg["max_nivel"]:
            if puede:
                keyboard.append([InlineKeyboardButton(f"🏗️ CONSTRUIR NIVEL {nivel_actual+1}", callback_data=f"confirmar_construir_{tipo}")])
            else:
                razones = []
                if not cumple_requisitos: razones.append("REQUISITOS")
                if not cumple_rec: razones.append("RECURSOS")
                if not cumple_campos: razones.append("CAMPOS")
                if not tiene_slot: razones.append("COLA LLENA")
                keyboard.append([InlineKeyboardButton(f"🔒 {', '.join(razones)}", callback_data="noop")])
        keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="menu_edificios"), InlineKeyboardButton("🏠 MENU", callback_data="menu_principal")])

        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", f"themas/{tipo}.jpg")

    finally:
        if old is not None:
            set_current_universo(old)
        else:
            clear_current_universo()


@requiere_login
async def confirmar_construccion_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)
    user_id = query.from_user.id
    tipo = query.data.replace("confirmar_construir_", "")
    universo_id = get_current_universo() or context.user_data.get('universo_id')
    if not universo_id:
        await enviar_menu_con_foto(update, "❌ Sin universo", [], "HTML", f"themas/{tipo}.jpg")
        return
    old = get_current_universo()
    set_current_universo(universo_id)
    try:
        cfg = CONSTRUCCIONES.get(tipo)
        if not cfg:
            await enviar_menu_con_foto(update, "❌ No existe", [], "HTML", f"themas/{tipo}.jpg")
            return
        nivel_actual = obtener_nivel(user_id, tipo, universo_id)
        if nivel_actual >= cfg["max_nivel"]:
            await safe_answer(query, "🏆 Nivel maximo", show_alert=True)
            return
        cola = obtener_cola(user_id, universo_id)
        max_cola = obtener_max_cola_size(user_id, universo_id)
        if len(cola) >= max_cola:
            await safe_answer(query, f"❌ Cola llena ({len(cola)}/{max_cola})", show_alert=True)
            return
        costo = calcular_costo(tipo, nivel_actual, universo_id)
        tiempo = calcular_tiempo(tipo, nivel_actual, user_id, "edificio", universo_id)
        tiempo_str = formatear_tiempo_corto(tiempo)
        recursos_data = load_json("recursos.json", {}, universo_id=universo_id)
        recursos = recursos_data.get(str(user_id), {}) if isinstance(recursos_data, dict) else {}
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"✅ <b>CONFIRMAR CONSTRUCCION</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"{cfg['icono']} <b>{cfg['nombre']}</b>\n"
            f"├ Nivel actual: {nivel_actual}\n"
            f"├ Nivel objetivo: <b>{nivel_actual + 1}</b>\n"
            f"├ Tiempo: {tiempo_str}\n"
            f"├ Posicion en cola: {len(cola)+1}/{max_cola}\n"
        )
        if cfg["tipo"] == "mina" or tipo in ["energia", "fusion"]:
            consumo_prox = calcular_consumo(tipo, nivel_actual + 1)
            mensaje += f"├ ⚡ Consumo al subir: {abreviar_numero(consumo_prox)}/h\n"
        mensaje += f"└ Costo:\n"
        for r, c in costo.items():
            icono = "🔩" if r=="metal" else "💎" if r=="cristal" else "🧪"
            disponible = recursos.get(r, 0)
            mensaje += f"   {icono} {r.capitalize()}: {abreviar_numero(c)} (tienes {abreviar_numero(disponible)})\n"
        mensaje += f"\n¿Confirmas?\n🌀 ──────────────── 🌀"
        keyboard = [[InlineKeyboardButton("✅ CONFIRMAR", callback_data=f"construir_{tipo}"), InlineKeyboardButton("❌ CANCELAR", callback_data=f"edificio_{tipo}")]]

        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", f"themas/{tipo}.jpg")

    finally:
        if old is not None:
            set_current_universo(old)
        else:
            clear_current_universo()


@requiere_login
async def construir_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)
    user_id = query.from_user.id
    tipo = query.data.replace("construir_", "")
    universo_id = get_current_universo() or context.user_data.get('universo_id')
    if not universo_id:
        await enviar_menu_con_foto(update, "❌ Sin universo", [], "HTML", f"themas/{tipo}.jpg")
        return
    old = get_current_universo()
    set_current_universo(universo_id)
    try:
        ok, msg = iniciar_construccion(user_id, tipo, universo_id)
        if ok:
            keyboard = [[InlineKeyboardButton("📋 VER COLA", callback_data="menu_edificios")],
                        [InlineKeyboardButton("🔄 VER ESTADO", callback_data=f"edificio_{tipo}")],
                        [InlineKeyboardButton("🏠 MENU", callback_data="menu_principal")]]
            await _editar_mensaje_seguro(query, msg, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")
        else:
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data=f"edificio_{tipo}")]]
            await enviar_menu_con_foto(update, f"❌ {msg}", keyboard, "HTML", f"themas/{tipo}.jpg")
    finally:
        if old is not None:
            set_current_universo(old)
        else:
            clear_current_universo()


@requiere_login
async def ver_cola_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)
    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id')
    if not universo_id:
        await enviar_menu_con_foto(update, "❌ Sin universo", [], "HTML", "themas/edificio_cola.jpg")
        return
    old = get_current_universo()
    set_current_universo(universo_id)
    try:
        procesar_cola(user_id, universo_id)
        cola = obtener_cola(user_id, universo_id)
        max_cola = obtener_max_cola_size(user_id, universo_id)
        username_tag = _obtener_username_seguro(user_id)
        if not cola:
            mensaje = (
                f"🌀 ──────────────── 🌀\n"
                f"📋 <b>COLA DE CONSTRUCCION</b> - {username_tag}\n"
                f"🌀 ──────────────── 🌀\n\n"
                f"📭 No hay construcciones.\n"
                f"🌀 ──────────────── 🌀"
            )
            keyboard = [[InlineKeyboardButton("🏗️ CONSTRUIR", callback_data="menu_edificios")], [InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", "themas/edificio_cola.jpg")
        else:
            ahora = datetime.now()
            tiempo_total = sum(item.get("tiempo_restante", 0) for item in cola)
            mensaje = (
                f"🌀 ──────────────── 🌀\n"
                f"📋 <b>COLA DE CONSTRUCCION</b> - {username_tag}\n"
                f"🌀 ──────────────── 🌀\n"
                f"📊 {len(cola)}/{max_cola} | ⏱️ Total: {formatear_tiempo_corto(int(tiempo_total))}\n\n"
            )
            for idx, item in enumerate(cola, 1):
                fin = parsear_fecha(item["fin"])
                seg = max(0, (fin - ahora).total_seconds())
                barra = barra_progreso_3c(item["tiempo_total"] - item["tiempo_restante"], item["tiempo_total"])
                config = CONSTRUCCIONES.get(item["tipo"], {})
                nombre = config.get("nombre", item["tipo"])
                icono = config.get("icono", "🏗️")
                mensaje += f"{idx}. {icono} <b>{nombre}</b>\n   Nivel {item['nivel_actual']} → {item['nivel_objetivo']}\n   {barra} {formatear_tiempo_corto(int(seg))}\n\n"
            mensaje += f"🌀 ──────────────── 🌀"
            keyboard = [[InlineKeyboardButton("🔄 ACTUALIZAR", callback_data="edificios_cola")],
                        [InlineKeyboardButton("🏗️ CONSTRUIR", callback_data="menu_edificios")],
                        [InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal")]]
            cancel_row = []
            for i in range(min(len(cola), 3)):
                cancel_row.append(InlineKeyboardButton(f"❌ Cancelar {i+1}", callback_data=f"edificios_cancelar_{i}"))
            keyboard.insert(0, cancel_row)
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", "themas/edificio_cola.jpg")
    finally:
        if old is not None:
            set_current_universo(old)
        else:
            clear_current_universo()


@requiere_login
async def cancelar_construccion_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)
    user_id = query.from_user.id
    try:
        pos = int(query.data.split("_")[-1])
    except (IndexError, ValueError):
        return
    universo_id = get_current_universo() or context.user_data.get('universo_id')
    if not universo_id:
        await enviar_menu_con_foto(update, "❌ Sin universo", [], "HTML", "themas/edificio_cola.jpg")
        return
    old = get_current_universo()
    set_current_universo(universo_id)
    try:
        ok, msg, reemb = cancelar_construccion(user_id, pos, universo_id)
        if ok:
            texto = (
                f"🌀 ──────────────── 🌀\n"
                f"✅ <b>CONSTRUCCION CANCELADA</b>\n"
                f"🌀 ──────────────── 🌀\n\n"
                f"{msg}"
            )
            if reemb:
                texto += "\n💰 Reembolso 50%:\n"
                for r, c in reemb.items():
                    icono = "🔩" if r=="metal" else "💎" if r=="cristal" else "🧪"
                    texto += f"{icono} {r.capitalize()}: {abreviar_numero(c)}\n"
            texto += f"\n🌀 ──────────────── 🌀"
            keyboard = [[InlineKeyboardButton("📋 VER COLA", callback_data="edificios_cola")], [InlineKeyboardButton("🏗️ CONSTRUIR", callback_data="menu_edificios")]]
            await _editar_mensaje_seguro(query, texto, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")
        else:
            await enviar_menu_con_foto(update, f"❌ {msg}", [], "HTML", "themas/edificio_cola.jpg")
    finally:
        if old is not None:
            set_current_universo(old)
        else:
            clear_current_universo()


# ================= ADMIN: MODIFICAR NIVELES =================
@requiere_admin
async def modificar_nivel_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query:
        return ConversationHandler.END
    await safe_answer(query)
    user_id = query.from_user.id
    if not es_admin_global(user_id):
        await enviar_menu_con_foto(update, "❌ No eres admin", [], "HTML", "themas/admin_edificios.jpg")
        return ConversationHandler.END
    universos = obtener_universos_activos()
    if not universos:
        await enviar_menu_con_foto(update, "❌ No hay universos activos", [], "HTML", "themas/admin_edificios.jpg")
        return ConversationHandler.END
    texto = "🌌 <b>SELECCIONA EL UNIVERSO</b>\n\n"
    keyboard = []
    for u in universos:
        kid = u["id"]
        nombre = u["nombre"]
        keyboard.append([InlineKeyboardButton(f"🌌 {nombre}", callback_data=f"admin_edificio_universo_{kid}")])
    keyboard.append([InlineKeyboardButton("◀️ CANCELAR", callback_data="panel_admin")])
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", "themas/admin_edificios.jpg")
    return SELECCIONAR_UNIVERSO_ADMIN


async def admin_seleccionar_universo_edificio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query:
        return ConversationHandler.END
    await safe_answer(query)
    user_id = query.from_user.id
    if not es_admin_global(user_id):
        await enviar_menu_con_foto(update, "❌ No eres admin", [], "HTML", "themas/admin_edificios.jpg")
        return ConversationHandler.END
    try:
        universo_id = int(query.data.split("_")[-1])
    except (IndexError, ValueError):
        return ConversationHandler.END
    context.user_data["admin_universo_edificio"] = universo_id
    context.user_data["admin_edificio_pagina"] = 0
    context.user_data["admin_edificio_busqueda"] = ""
    await mostrar_lista_usuarios_edificio(update, context)
    return SELECCIONAR_USUARIO_ADMIN


async def mostrar_lista_usuarios_edificio(update: Update, context: ContextTypes.DEFAULT_TYPE, pagina: int = 0):
    query = update.callback_query
    universo_id = context.user_data.get("admin_universo_edificio")
    if not universo_id:
        await enviar_menu_con_foto(update, "❌ Error: no hay universo seleccionado", [], "HTML", "themas/admin_edificios.jpg")
        return ConversationHandler.END
    termino = context.user_data.get("admin_edificio_busqueda", "")
    users = obtener_lista_usuarios_por_universo(universo_id)
    if termino:
        users = buscar_usuarios_por_nombre(users, termino)
    total_paginas = max(1, (len(users) + USUARIOS_POR_PAGINA - 1) // USUARIOS_POR_PAGINA)
    pagina = min(pagina, total_paginas - 1)
    pagina = max(0, pagina)
    inicio = pagina * USUARIOS_POR_PAGINA
    fin = min(inicio + USUARIOS_POR_PAGINA, len(users))
    usuarios_pagina = users[inicio:fin]
    texto = (
        f"🌀 ──────────────── 🌀\n"
        f"🌌 <b>SELECCIONA USUARIO</b>\n"
        f"🌀 ──────────────── 🌀\n"
        f"Universo: {universo_id}\n"
    )
    if termino:
        texto += f"🔍 Busqueda: '{termino}' ({len(users)} resultados)\n"
    texto += f"📄 Pagina {pagina+1}/{total_paginas}\n\n"
    keyboard = []
    for uid, nombre in usuarios_pagina:
        keyboard.append([InlineKeyboardButton(f"👤 {nombre}", callback_data=f"admin_edificio_user_{uid}")])
    if len(users) > USUARIOS_POR_PAGINA:
        nav = []
        if pagina > 0:
            nav.append(InlineKeyboardButton("◀️", callback_data=f"admin_edificio_page:{pagina-1}"))
        nav.append(InlineKeyboardButton(f"{pagina+1}/{total_paginas}", callback_data="noop"))
        if pagina < total_paginas - 1:
            nav.append(InlineKeyboardButton("▶️", callback_data=f"admin_edificio_page:{pagina+1}"))
        keyboard.append(nav)
    keyboard.append([InlineKeyboardButton("🔍 BUSCAR", callback_data="admin_edificio_buscar")])
    if termino:
        keyboard.append([InlineKeyboardButton("🧹 LIMPIAR BUSQUEDA", callback_data="admin_edificio_limpiar_busqueda")])
    keyboard.append([InlineKeyboardButton("🏠 TODOS LOS USUARIOS", callback_data="admin_edificio_todos")])
    keyboard.append([InlineKeyboardButton("◀️ CANCELAR", callback_data="panel_admin")])
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", "themas/admin_edificios.jpg")


async def admin_cambiar_pagina_edificio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query:
        return SELECCIONAR_USUARIO_ADMIN
    await safe_answer(query)
    try:
        pagina = int(query.data.split(":")[1])
    except (IndexError, ValueError):
        pagina = 0
    context.user_data["admin_edificio_pagina"] = pagina
    await mostrar_lista_usuarios_edificio(update, context)
    return SELECCIONAR_USUARIO_ADMIN


async def admin_iniciar_busqueda_edificio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query:
        return ConversationHandler.END
    await safe_answer(query)
    await _editar_mensaje_seguro(
        query,
        "🔍 Escribe el nombre o ID del usuario a buscar:\n\n<i>Escribe /cancelar para volver.</i>",
        parse_mode="HTML"
    )
    return ESPERANDO_BUSQUEDA_ADMIN


async def admin_procesar_busqueda_edificio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.text:
        return ESPERANDO_BUSQUEDA_ADMIN
    termino = update.message.text.strip()
    if not termino:
        await update.message.reply_text("❌ Termino de busqueda vacio.")
        return SELECCIONAR_USUARIO_ADMIN
    context.user_data["admin_edificio_busqueda"] = termino
    context.user_data["admin_edificio_pagina"] = 0

    # 🔒 FIX: mostrar resultados como mensaje NUEVO (sin FakeQuery)
    universo_id = context.user_data.get("admin_universo_edificio")
    users = obtener_lista_usuarios_por_universo(universo_id)
    filtrados = buscar_usuarios_por_nombre(users, termino)

    texto = (
        f"🌀 ──────────────── 🌀\n"
        f"🔍 <b>RESULTADOS DE BUSQUEDA</b>: '{termino}'\n"
        f"🌀 ──────────────── 🌀\n"
        f"Universo: {universo_id}\n"
        f"Encontrados: {len(filtrados)}\n\n"
    )
    keyboard = []
    for uid, nombre in filtrados[:USUARIOS_POR_PAGINA]:
        keyboard.append([InlineKeyboardButton(f"👤 {nombre}", callback_data=f"admin_edificio_user_{uid}")])
    if not filtrados:
        texto += "❌ No se encontraron usuarios."
    keyboard.append([InlineKeyboardButton("🧹 LIMPIAR BUSQUEDA", callback_data="admin_edificio_limpiar_busqueda")])
    keyboard.append([InlineKeyboardButton("◀️ CANCELAR", callback_data="panel_admin")])
    await update.message.reply_text(texto, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")
    return SELECCIONAR_USUARIO_ADMIN


async def admin_limpiar_busqueda_edificio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query:
        return SELECCIONAR_USUARIO_ADMIN
    await safe_answer(query)
    context.user_data["admin_edificio_busqueda"] = ""
    context.user_data["admin_edificio_pagina"] = 0
    await mostrar_lista_usuarios_edificio(update, context)
    return SELECCIONAR_USUARIO_ADMIN


async def admin_seleccionar_usuario_edificio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query:
        return ConversationHandler.END
    await safe_answer(query)
    user_id = query.from_user.id
    if not es_admin_global(user_id):
        await enviar_menu_con_foto(update, "❌ No eres admin", [], "HTML", "themas/admin_edificios.jpg")
        return ConversationHandler.END
    data = query.data
    if data == "admin_edificio_todos":
        universo_id = context.user_data.get("admin_universo_edificio")
        if not universo_id:
            await enviar_menu_con_foto(update, "❌ Error: no hay universo seleccionado", [], "HTML", "themas/admin_edificios.jpg")
            return ConversationHandler.END
        usuarios = obtener_todos_usuarios_por_universo(universo_id)
        if not usuarios:
            await enviar_menu_con_foto(update, "❌ No hay usuarios en este universo", [], "HTML", "themas/admin_edificios.jpg")
            return ConversationHandler.END
        context.user_data["admin_edificio_usuarios_procesar"] = usuarios
        await _editar_mensaje_seguro(query, f"✅ Procesando {len(usuarios)} usuarios...")
        resultados = []
        for uid in usuarios:
            try:
                uinfo = obtener_usuario_global(uid)
                username = uinfo.get("username", str(uid))
                resultados.append(f"👤 {username} (ID: {uid})")
            except Exception:
                resultados.append(f"👤 Usuario {uid}")
        texto = "📊 <b>RESULTADOS</b>\n\n" + "\n".join(resultados[:50])
        if len(resultados) > 50:
            texto += f"\n... y {len(resultados)-50} mas"
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")]]
        await _editar_mensaje_seguro(query, texto, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")
        return ConversationHandler.END
    else:
        try:
            target_user = int(data.split("_")[-1])
        except (IndexError, ValueError):
            return ConversationHandler.END
        context.user_data["admin_edificio_target"] = target_user
        texto = (
            f"🌀 ──────────────── 🌀\n"
            f"👤 <b>MODIFICAR EDIFICIOS</b>\n"
            f"🌀 ──────────────── 🌀\n"
            f"Usuario ID: {target_user}\n\n"
            f"Selecciona el edificio a modificar:"
        )
        keyboard = []
        for key, cfg in CONSTRUCCIONES.items():
            keyboard.append([InlineKeyboardButton(f"{cfg['icono']} {cfg['nombre']}", callback_data=f"admin_edificio_tipo_{key}")])
        keyboard.append([InlineKeyboardButton("◀️ CANCELAR", callback_data="panel_admin")])
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", "themas/admin_edificios.jpg")
        return INGRESAR_EDIFICIO_ADMIN


async def admin_seleccionar_tipo_edificio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query:
        return ConversationHandler.END
    await safe_answer(query)
    tipo = query.data.replace("admin_edificio_tipo_", "")
    context.user_data["admin_edificio_tipo"] = tipo
    target = context.user_data.get("admin_edificio_target")
    cfg = CONSTRUCCIONES.get(tipo)
    if not cfg:
        await _editar_mensaje_seguro(query, "❌ Edificio no valido.")
        return ConversationHandler.END
    nivel_actual = obtener_nivel(target, tipo, context.user_data.get("admin_universo_edificio"))
    await _editar_mensaje_seguro(
        query,
        f"📝 <b>MODIFICAR {cfg['nombre']}</b>\n"
        f"Usuario ID: {target}\n"
        f"Nivel actual: {nivel_actual}\n"
        f"Nivel maximo: {cfg['max_nivel']}\n\n"
        f"Escribe el <b>NUEVO NIVEL</b> (0 para eliminar):",
        parse_mode="HTML"
    )
    return INGRESAR_NIVEL_ADMIN


async def admin_ingresar_nivel_edificio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.text:
        return INGRESAR_NIVEL_ADMIN
    user_id = update.effective_user.id
    if not es_admin_global(user_id):
        await update.message.reply_text("❌ No eres admin")
        return ConversationHandler.END
    try:
        nuevo_nivel = int(update.message.text.strip())
        if nuevo_nivel < 0:
            await update.message.reply_text("❌ El nivel no puede ser negativo")
            return INGRESAR_NIVEL_ADMIN
    except ValueError:
        await update.message.reply_text("❌ Ingresa un numero valido")
        return INGRESAR_NIVEL_ADMIN
    target = context.user_data.get("admin_edificio_target")
    tipo = context.user_data.get("admin_edificio_tipo")
    universo_id = context.user_data.get("admin_universo_edificio")
    cfg = CONSTRUCCIONES.get(tipo)
    if not cfg:
        await update.message.reply_text("❌ Edificio no valido")
        return ConversationHandler.END
    if nuevo_nivel > cfg["max_nivel"]:
        await update.message.reply_text(f"❌ Maximo nivel: {cfg['max_nivel']}")
        return INGRESAR_NIVEL_ADMIN
    if tipo in ["metal", "cristal", "deuterio"]:
        data = load_json("minas.json", {}, universo_id=universo_id)
        if not isinstance(data, dict):
            data = {}
        usuario = data.get(str(target), {})
        if not isinstance(usuario, dict):
            usuario = {}
        usuario[tipo] = nuevo_nivel
        data[str(target)] = usuario
        save_json("minas.json", data, universo_id=universo_id)
    else:
        data = load_json("edificios_usuario.json", {}, universo_id=universo_id)
        if not isinstance(data, dict):
            data = {}
        usuario = data.get(str(target), {})
        if not isinstance(usuario, dict):
            usuario = {}
        usuario[tipo] = nuevo_nivel
        data[str(target)] = usuario
        save_json("edificios_usuario.json", data, universo_id=universo_id)

    # 🔒 FIX: recalcular energía tras cambiar el nivel
    try:
        recalcular_energia_usuario(target, universo_id)
    except Exception as e:
        logger.error(f"❌ Error recalculando energía para {target}: {e}")

    await update.message.reply_text(
        f"✅ <b>EDIFICIO MODIFICADO</b>\n\n"
        f"{cfg['icono']} {cfg['nombre']}\n"
        f"Usuario: {target}\n"
        f"Nuevo nivel: {nuevo_nivel}\n"
        f"Universo: {universo_id}",
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_modificar_nivel")]])
    )
    return ConversationHandler.END


# ================= TAREA PROGRAMADA =================
async def procesar_colas_background(context: ContextTypes.DEFAULT_TYPE):
    logger.info("🔄 Procesando colas de construccion...")
    try:
        from auth_system import obtener_universos
        universos = obtener_universos()
    except Exception as e:
        logger.error(f"❌ procesar_colas_background: {e}")
        return
    if not isinstance(universos, list):
        return
    for u in universos:
        try:
            uid = u.get("id") if isinstance(u, dict) else None
            if uid and (u.get("activo", True) if isinstance(u, dict) else True):
                colas = load_json("colas_edificios.json", {}, universo_id=uid)
                if not isinstance(colas, dict):
                    continue
                for user_id_str in list(colas.keys()):
                    try:
                        procesar_cola(int(user_id_str), uid)
                    except Exception as e:
                        logger.error(f"Error procesando cola de {user_id_str} en universo {uid}: {e}")
        except Exception as e:
            logger.error(f"Error procesando universo {u}: {e}")
    logger.info("✅ Colas procesadas")


# ================= FUNCIONES AUXILIARES PARA ADMIN =================
def obtener_universos_activos() -> list:
    try:
        from auth_system import obtener_universos
        u = obtener_universos()
        if not isinstance(u, list):
            return []
        return [x for x in u if isinstance(x, dict) and x.get("activo", True)]
    except Exception as e:
        logger.error(f"❌ obtener_universos_activos: {e}")
        return []


def obtener_lista_usuarios_por_universo(universo_id: int) -> list:
    from database import UNIVERSOS_DIR
    f = os.path.join(UNIVERSOS_DIR, f"universo_{universo_id}", "data", "usuarios.json")
    data = load_json(f, {})
    if not isinstance(data, dict):
        return []
    resultado = []
    for uid, info in data.items():
        try:
            uid_int = int(uid)
        except (ValueError, TypeError):
            continue
        if isinstance(info, dict):
            nombre = info.get("username", f"Usuario_{uid}")
        else:
            nombre = f"Usuario_{uid}"
        resultado.append((uid_int, nombre))
    return resultado


def obtener_todos_usuarios_por_universo(universo_id: int) -> list:
    from database import UNIVERSOS_DIR
    f = os.path.join(UNIVERSOS_DIR, f"universo_{universo_id}", "data", "usuarios.json")
    data = load_json(f, {})
    if not isinstance(data, dict):
        return []
    resultado = []
    for uid in data.keys():
        try:
            resultado.append(int(uid))
        except (ValueError, TypeError):
            continue
    return resultado


def buscar_usuarios_por_nombre(users, term):
    if not term:
        return users
    term = term.lower()
    return [(uid, nom) for uid, nom in users if term in nom.lower() or term in str(uid)]


def obtener_username_display(uid):
    try:
        u = obtener_usuario_global(uid)
        if isinstance(u, dict):
            return f"@{u.get('username', str(uid))}"
    except Exception:
        pass
    return f"@{uid}"


# ================= CONVERSATION HANDLER ADMIN =================
def obtener_conversation_handler_admin_edificios():
    admin_conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(modificar_nivel_menu, pattern="^admin_modificar_nivel$")],
        states={
            SELECCIONAR_UNIVERSO_ADMIN: [
                CallbackQueryHandler(admin_seleccionar_universo_edificio, pattern="^admin_edificio_universo_"),
                CallbackQueryHandler(_cancelar_conv, pattern="^panel_admin$"),
            ],
            SELECCIONAR_USUARIO_ADMIN: [
                CallbackQueryHandler(admin_cambiar_pagina_edificio, pattern="^admin_edificio_page:"),
                CallbackQueryHandler(admin_iniciar_busqueda_edificio, pattern="^admin_edificio_buscar$"),
                CallbackQueryHandler(admin_limpiar_busqueda_edificio, pattern="^admin_edificio_limpiar_busqueda$"),
                CallbackQueryHandler(admin_seleccionar_usuario_edificio, pattern="^admin_edificio_user_"),
                CallbackQueryHandler(admin_seleccionar_usuario_edificio, pattern="^admin_edificio_todos$"),
                CallbackQueryHandler(_cancelar_conv, pattern="^panel_admin$"),
            ],
            ESPERANDO_BUSQUEDA_ADMIN: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, admin_procesar_busqueda_edificio),
                CommandHandler("cancelar", _cancelar_conv),
            ],
            INGRESAR_EDIFICIO_ADMIN: [
                CallbackQueryHandler(admin_seleccionar_tipo_edificio, pattern="^admin_edificio_tipo_"),
                CallbackQueryHandler(_cancelar_conv, pattern="^panel_admin$"),
            ],
            INGRESAR_NIVEL_ADMIN: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, admin_ingresar_nivel_edificio),
                CommandHandler("cancelar", _cancelar_conv),
            ],
        },
        fallbacks=[
            CommandHandler("cancelar", _cancelar_conv),
            CallbackQueryHandler(_cancelar_conv, pattern="^panel_admin$"),
        ],
        name="admin_edificios",
        persistent=False,
        allow_reentry=True,   # 🔒 FIX
    )
    return admin_conv


# ================= EXPORTAR =================
__all__ = [
    'menu_edificios_principal',
    'submenu_edificio',
    'confirmar_construccion_handler',
    'construir_handler',
    'ver_cola_handler',
    'cancelar_construccion_handler',
    'procesar_colas_background',
    'modificar_nivel_menu',
    'obtener_conversation_handler_admin_edificios',
    'CONSTRUCCIONES',
    'obtener_nivel',
    'calcular_produccion',
    'actualizar_campos',
    'obtener_bonificacion_nano_bot',
    'obtener_bonificacion_fabrica_robot',
    'obtener_bonificacion_red_investigaciones',
    'calcular_tiempo',
    'calcular_capacidad_silo',
    'calcular_consumo',
    'parsear_fecha',
    # Helpers
    'safe_answer',
    '_editar_mensaje_seguro',
]
