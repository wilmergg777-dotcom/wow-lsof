#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
🔧 SISTEMA DE MANTENIMIENTO POR UNIVERSO
- Activar/desactivar mantenimiento por universo especifico
- Bloquear acceso a usuarios de universos en mantenimiento
- Cierra sesion automaticamente al detectar mantenimiento
- Muestra estado en pantalla de login
- Incluye mantenimiento TEMPORAL (solo en memoria) para sincronizaciones con GitHub
- 📸 TODOS LOS MENÚS CON IMAGEN (loging.jpg)
- 🔧 SEPARADORES UNIFICADOS (20 caracteres)
🔒 FIX: safe_answer() envuelve query.answer() para evitar crash por "Query is too old"
🔒 FIX: todas las llamadas a enviar_menu_con_foto pasan imagen="themas/loging.jpg"
🔒 FIX: requiere_mantenimiento_off maneja correctamente callback_query y message
🔒 FIX: cancelar_mantenimiento usa safe_answer
🔒 FIX: saltar_mantenimiento_callback no duplica answer()
🔒 FIX: ConversationHandler con allow_reentry=True
🔒 FIX: parseo robusto de universo_id en callbacks (usa split("_")[-1] con try/except)
🔒 FIX: manejo de update.effective_user None
"""

import os
import json
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.error import BadRequest
from telegram.ext import ContextTypes, ConversationHandler, CommandHandler, MessageHandler, filters, CallbackQueryHandler

# Importar la función universal para menús con foto
from auth_system import enviar_menu_con_foto

# Archivo de configuracion de mantenimiento
MANTENIMIENTO_FILE = "data/mantenimiento_universos.json"

# Logger
import logging
logger = logging.getLogger(__name__)

# ================= CONSTANTES =================
IMAGEN_MANTENIMIENTO = "themas/loging.jpg"

# ================= ESTADOS PARA CONVERSATION =================
ESPERANDO_MENSAJE_MANTENIMIENTO = 50

# ================= VARIABLE GLOBAL PARA MANTENIMIENTO TEMPORAL =================
_mantenimiento_temporal_activo = False  # Solo en memoria, se pierde al reiniciar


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
            logger.warning("⚠️ [mantenimiento] Query expirado, ignorando answer()")
            return False
        elif "already answered" in s.lower() or "query is already" in s.lower():
            logger.debug("ℹ️ [mantenimiento] Query ya respondido, ignorando answer()")
            return False
        else:
            logger.error(f"❌ [mantenimiento] Error al responder query: {e}")
            return False
    except Exception as e:
        logger.error(f"❌ [mantenimiento] Error inesperado al responder query: {e}")
        return False


# ================= FUNCIONES PRINCIPALES =================

def cargar_mantenimiento_universos() -> dict:
    """Carga el estado de mantenimiento por universo"""
    try:
        os.makedirs("data", exist_ok=True)
        if os.path.exists(MANTENIMIENTO_FILE):
            with open(MANTENIMIENTO_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
    except Exception as e:
        logger.error(f"Error cargando mantenimiento: {e}")
    
    return {
        "universos": {},
        "global": False,
        "global_mensaje": "🔧 El servidor esta en mantenimiento general. Por favor, espera unos minutos."
    }


def guardar_mantenimiento_universos(datos: dict) -> bool:
    """Guarda el estado de mantenimiento por universo"""
    try:
        os.makedirs("data", exist_ok=True)
        datos["ultima_actualizacion"] = datetime.now().isoformat()
        with open(MANTENIMIENTO_FILE, 'w', encoding='utf-8') as f:
            json.dump(datos, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        logger.error(f"Error guardando mantenimiento: {e}")
        return False


def activar_mantenimiento_universo(universo_id: int, admin_id: int, mensaje_personalizado: str = None) -> bool:
    """Activa el modo mantenimiento para un universo especifico (PERMANENTE)"""
    datos = cargar_mantenimiento_universos()
    
    if "universos" not in datos:
        datos["universos"] = {}
    
    datos["universos"][str(universo_id)] = {
        "activo": True,
        "mensaje": mensaje_personalizado or f"🔧 El universo esta en mantenimiento. Por favor, espera unos minutos.",
        "activado_por": admin_id,
        "fecha_activacion": datetime.now().isoformat()
    }
    
    return guardar_mantenimiento_universos(datos)


def desactivar_mantenimiento_universo(universo_id: int) -> bool:
    """Desactiva el modo mantenimiento para un universo especifico"""
    datos = cargar_mantenimiento_universos()
    
    if str(universo_id) in datos.get("universos", {}):
        del datos["universos"][str(universo_id)]
        return guardar_mantenimiento_universos(datos)
    
    return True


def activar_mantenimiento_global(admin_id=None, mensaje=None, origen=None) -> bool:
    """
    Activa el modo mantenimiento GLOBAL.
    - Si origen == 'temporal': solo en memoria (se pierde al reiniciar).
    - Si origen es None o 'permanente': se guarda en el archivo JSON (persistente).
    """
    global _mantenimiento_temporal_activo

    if origen == 'temporal':
        _mantenimiento_temporal_activo = True
        logger.info("🔧 Mantenimiento TEMPORAL activado (solo en memoria)")
        return True
    else:
        # Mantenimiento permanente (global)
        datos = cargar_mantenimiento_universos()
        datos["global"] = True
        if mensaje:
            datos["global_mensaje"] = mensaje
        if admin_id:
            datos["global_activado_por"] = admin_id
        datos["global_fecha"] = datetime.now().isoformat()
        logger.info("🔴 Mantenimiento GLOBAL PERMANENTE activado")
        return guardar_mantenimiento_universos(datos)


def desactivar_mantenimiento_global(origen=None) -> bool:
    """
    Desactiva el modo mantenimiento GLOBAL.
    - Si origen == 'temporal': solo limpia la bandera en memoria.
    - Si origen es None o 'permanente': desactiva el permanente en el archivo JSON.
    """
    global _mantenimiento_temporal_activo

    if origen == 'temporal':
        _mantenimiento_temporal_activo = False
        logger.info("🟢 Mantenimiento TEMPORAL desactivado")
        return True
    else:
        datos = cargar_mantenimiento_universos()
        datos["global"] = False
        logger.info("🟢 Mantenimiento GLOBAL PERMANENTE desactivado")
        return guardar_mantenimiento_universos(datos)


# ================= FUNCIONES AUXILIARES PARA MANTENIMIENTO TEMPORAL =================

def activar_mantenimiento_temporal() -> bool:
    """Activa el mantenimiento temporal (solo para sincronización con GitHub)"""
    return activar_mantenimiento_global(origen='temporal')


def desactivar_mantenimiento_temporal() -> bool:
    """Desactiva el mantenimiento temporal (finalizada la sincronización)"""
    return desactivar_mantenimiento_global(origen='temporal')


def esta_mantenimiento_temporal_activo() -> bool:
    """Devuelve True si el mantenimiento temporal está activo"""
    return _mantenimiento_temporal_activo


# ================= FUNCIONES DE CONSULTA =================

def universo_en_mantenimiento(universo_id: int) -> tuple:
    """
    Verifica si un universo especifico esta en mantenimiento.
    Prioridad: temporal > global > especifico.
    Retorna: (bool, str) - (en_mantenimiento, mensaje)
    """
    # 1. Mantenimiento temporal (máxima prioridad)
    if _mantenimiento_temporal_activo:
        return True, "🔄 Sincronización con GitHub en curso. Por favor espera."

    datos = cargar_mantenimiento_universos()
    
    # 2. Mantenimiento global permanente
    if datos.get("global", False):
        return True, datos.get("global_mensaje", "🔧 Servidor en mantenimiento general")
    
    # 3. Mantenimiento específico del universo
    universo_data = datos.get("universos", {}).get(str(universo_id), {})
    if universo_data.get("activo", False):
        return True, universo_data.get("mensaje", "🔧 Universo en mantenimiento")
    
    return False, ""


def obtener_universos_en_mantenimiento() -> list:
    """Obtiene la lista de IDs de universos en mantenimiento (permanente)"""
    datos = cargar_mantenimiento_universos()
    universos = []
    
    for uid, data in datos.get("universos", {}).items():
        if data.get("activo", False):
            universos.append(int(uid))
    
    return universos


def obtener_mensaje_mantenimiento_universo(universo_id: int) -> str:
    """Obtiene el mensaje de mantenimiento para un universo"""
    # Si el temporal está activo, retorna su mensaje
    if _mantenimiento_temporal_activo:
        return "🔄 Sincronización con GitHub en curso. Por favor espera."
    
    datos = cargar_mantenimiento_universos()
    
    if datos.get("global", False):
        return datos.get("global_mensaje", "🔧 Servidor en mantenimiento general")
    
    universo_data = datos.get("universos", {}).get(str(universo_id), {})
    return universo_data.get("mensaje", "🔧 Universo en mantenimiento")


def obtener_estado_universos_para_login(universos: list) -> str:
    """
    Obtiene un texto con el estado de los universos para mostrar en el login
    """
    # Primero comprobar temporal
    if _mantenimiento_temporal_activo:
        return "⚠️ <b>MANTENIMIENTO TEMPORAL ACTIVO</b>\n   Sincronización con GitHub en curso.\n   Por favor espera unos minutos.\n"

    datos = cargar_mantenimiento_universos()
    mantenimiento_global = datos.get("global", False)
    universos_mantenimiento = obtener_universos_en_mantenimiento()
    
    if mantenimiento_global:
        return "⚠️ <b>SERVIDOR EN MANTENIMIENTO GLOBAL</b>\n   Todos los universos estan temporalmente cerrados.\n"
    
    if not universos_mantenimiento:
        return ""
    
    texto = "⚠️ <b>UNIVERSOS EN MANTENIMIENTO:</b>\n"
    for u in universos:
        if u.get("id") in universos_mantenimiento:
            texto += f"   🔴 {u.get('nombre')} - Cerrado temporalmente\n"
    
    return texto


# ================= DECORADOR PARA BLOQUEAR ACCESO =================

def requiere_mantenimiento_off(func):
    """
    Decorador que bloquea el acceso si el universo del usuario esta en mantenimiento.
    Los administradores pueden pasar igual.
    🔒 FIX: maneja correctamente callback_query y message; usa safe_answer; pasa imagen.
    """
    from functools import wraps
    
    @wraps(func)
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id if update.effective_user else None
        
        try:
            from auth_system import es_admin_global
            es_admin = es_admin_global(user_id) if user_id else False
        except Exception:
            es_admin = False
        
        if es_admin:
            return await func(update, context)
        
        universo_id = context.user_data.get('universo_id')
        if not universo_id:
            try:
                from database import get_current_universo
                universo_id = get_current_universo()
            except Exception:
                pass
        
        if universo_id:
            en_mantenimiento, mensaje = universo_en_mantenimiento(universo_id)
            
            if en_mantenimiento:
                try:
                    from auth_system import cerrar_sesion
                    cerrar_sesion(user_id)
                except Exception:
                    pass
                
                context.user_data.clear()
                
                nombre_universo = "Desconocido"
                try:
                    from auth_system import obtener_universo
                    u = obtener_universo(universo_id)
                    if u:
                        nombre_universo = u.get("nombre", f"Universo {universo_id}")
                except Exception:
                    pass
                
                texto_bloqueo = (
                    f"🌀 ──────────────── 🌀\n"
                    f"🔧 <b>UNIVERSO EN MANTENIMIENTO</b>\n"
                    f"🌀 ──────────────── 🌀\n\n"
                    f"{mensaje}\n\n"
                    f"━━━━━━━━━━━━━━━━━━━━\n"
                    f"🌌 <b>UNIVERSO AFECTADO:</b> {nombre_universo}\n"
                    f"━━━━━━━━━━━━━━━━━━━━\n\n"
                    f"<i>Has sido desconectado automaticamente.</i>\n"
                    f"<i>Espera hasta que el administrador reactive el universo.</i>\n\n"
                    f"🌀 ──────────────── 🌀"
                )
                
                keyboard = [[InlineKeyboardButton("🌍 VOLVER AL INICIO", callback_data="start")]]
                
                # 🔒 FIX: usar safe_answer en callback + enviar_menu_con_foto con imagen
                if update.callback_query:
                    await safe_answer(
                        update.callback_query,
                        "🔧 Universo en mantenimiento",
                        show_alert=True
                    )
                
                try:
                    await enviar_menu_con_foto(
                        update,
                        texto_bloqueo,
                        keyboard,
                        "HTML",
                        imagen=IMAGEN_MANTENIMIENTO
                    )
                except Exception as e:
                    logger.error(f"❌ [mantenimiento] Error enviando bloqueo: {e}")
                return
        
        return await func(update, context)
    
    return wrapper


# ================= HANDLERS DEL PANEL DE ADMIN =================

async def menu_mantenimiento_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🔧 Menu de administracion de mantenimiento por universo"""
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)
    
    user_id = query.from_user.id
    
    from auth_system import es_admin_global, obtener_universos
    if not es_admin_global(user_id):
        await enviar_menu_con_foto(
            update,
            "❌ No tienes permisos de administrador.",
            [],
            "HTML",
            imagen=IMAGEN_MANTENIMIENTO
        )
        return
    
    datos = cargar_mantenimiento_universos()
    universos = obtener_universos()
    universos_mantenimiento = obtener_universos_en_mantenimiento()
    
    estado_global = "🔴 ACTIVADO" if datos.get("global", False) else "🟢 DESACTIVADO"
    estado_temporal = "🟡 ACTIVO" if _mantenimiento_temporal_activo else "⚪ INACTIVO"
    
    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"🔧 <b>SISTEMA DE MANTENIMIENTO</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"🌍 <b>MANTENIMIENTO GLOBAL:</b> {estado_global}\n"
        f"⏳ <b>MANTENIMIENTO TEMPORAL:</b> {estado_temporal}\n\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"🌌 <b>UNIVERSOS EN MANTENIMIENTO (permanente):</b>\n"
    )
    
    if universos_mantenimiento:
        for uid in universos_mantenimiento:
            u = next((x for x in universos if x.get("id") == uid), None)
            nombre = u.get("nombre", f"Universo {uid}") if u else f"Universo {uid}"
            mensaje += f"   • 🔴 {nombre}\n"
    else:
        mensaje += f"   • 🟢 Ningun universo en mantenimiento\n"
    
    mensaje += f"\n🌀 ──────────────── 🌀"
    
    keyboard = []
    
    if datos.get("global", False):
        keyboard.append([InlineKeyboardButton("🟢 DESACTIVAR MANTENIMIENTO GLOBAL", callback_data="admin_mantenimiento_global_desactivar")])
        keyboard.append([InlineKeyboardButton("✏️ CAMBIAR MENSAJE GLOBAL", callback_data="admin_mantenimiento_global_mensaje")])
    else:
        keyboard.append([InlineKeyboardButton("🔴 ACTIVAR MANTENIMIENTO GLOBAL", callback_data="admin_mantenimiento_global_activar")])
    
    keyboard.append([InlineKeyboardButton("━━━━━ UNIVERSOS ━━━━━", callback_data="noop")])
    
    for universo in universos:
        universo_id = universo.get("id")
        nombre = universo.get("nombre", f"Universo {universo_id}")
        esta_en_mantenimiento = universo_id in universos_mantenimiento
        
        if esta_en_mantenimiento:
            keyboard.append([InlineKeyboardButton(
                f"🟢 REACTIVAR {nombre}",
                callback_data=f"admin_mantenimiento_universo_desactivar_{universo_id}"
            )])
        else:
            keyboard.append([InlineKeyboardButton(
                f"🔴 MANTENIMIENTO {nombre}",
                callback_data=f"admin_mantenimiento_universo_activar_{universo_id}"
            )])
    
    keyboard.append([InlineKeyboardButton("◀️ VOLVER AL PANEL", callback_data="panel_admin")])
    
    # Menú con foto
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=IMAGEN_MANTENIMIENTO)


# ================= MANTENIMIENTO GLOBAL =================

async def admin_activar_mantenimiento_global(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🔴 Activa el modo mantenimiento global (permanente)"""
    query = update.callback_query
    if not query:
        return ConversationHandler.END
    await safe_answer(query)
    
    user_id = query.from_user.id
    
    from auth_system import es_admin_global
    if not es_admin_global(user_id):
        await enviar_menu_con_foto(
            update,
            "❌ No tienes permisos.",
            [],
            "HTML",
            imagen=IMAGEN_MANTENIMIENTO
        )
        return ConversationHandler.END
    
    context.user_data['mantenimiento_tipo'] = 'global'
    
    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"🔴 <b>ACTIVAR MANTENIMIENTO GLOBAL</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"⚠️ <b>ADVERTENCIA:</b>\n"
        f"Todos los usuarios de TODOS los universos seran desconectados.\n\n"
        f"Escribe el mensaje que veran los usuarios (o presiona el botón Saltar):\n\n"
        f"<i>Escribe /cancelar para volver</i>\n\n"
        f"🌀 ──────────────── 🌀"
    )
    
    keyboard = [
        [InlineKeyboardButton("⏩ SALTAR (mensaje predeterminado)", callback_data="saltar_mantenimiento")],
        [InlineKeyboardButton("◀️ CANCELAR", callback_data="admin_mantenimiento")]
    ]
    
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=IMAGEN_MANTENIMIENTO)
    
    return ESPERANDO_MENSAJE_MANTENIMIENTO


async def admin_desactivar_mantenimiento_global(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🟢 Desactiva el modo mantenimiento global (permanente)"""
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)
    
    user_id = query.from_user.id
    
    from auth_system import es_admin_global
    if not es_admin_global(user_id):
        await enviar_menu_con_foto(
            update,
            "❌ No tienes permisos.",
            [],
            "HTML",
            imagen=IMAGEN_MANTENIMIENTO
        )
        return
    
    if desactivar_mantenimiento_global():  # Sin origen -> permanente
        mensaje = (
            f"✅ <b>MANTENIMIENTO GLOBAL DESACTIVADO</b>\n\n"
            f"🟢 Todos los universos estan disponibles nuevamente.\n"
            f"🌍 Los usuarios pueden acceder normalmente."
        )
    else:
        mensaje = "❌ Error al desactivar el mantenimiento global."
    
    keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_mantenimiento")]]
    
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=IMAGEN_MANTENIMIENTO)


async def admin_cambiar_mensaje_global(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """✏️ Cambia el mensaje de mantenimiento global (permanente)"""
    query = update.callback_query
    if not query:
        return ConversationHandler.END
    await safe_answer(query)
    
    user_id = query.from_user.id
    
    from auth_system import es_admin_global
    if not es_admin_global(user_id):
        await enviar_menu_con_foto(
            update,
            "❌ No tienes permisos.",
            [],
            "HTML",
            imagen=IMAGEN_MANTENIMIENTO
        )
        return ConversationHandler.END
    
    context.user_data['mantenimiento_tipo'] = 'global_mensaje'
    
    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"✏️ <b>CAMBIAR MENSAJE DE MANTENIMIENTO GLOBAL</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"Escribe el nuevo mensaje que veran los usuarios:\n\n"
        f"<i>Ejemplo: Actualizacion del servidor en curso. Estaremos de vuelta en 10 minutos.</i>\n\n"
        f"<i>Escribe /cancelar para volver</i>\n\n"
        f"🌀 ──────────────── 🌀"
    )
    
    keyboard = [[InlineKeyboardButton("◀️ CANCELAR", callback_data="admin_mantenimiento")]]
    
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=IMAGEN_MANTENIMIENTO)
    
    return ESPERANDO_MENSAJE_MANTENIMIENTO


# ================= MANTENIMIENTO POR UNIVERSO =================

async def admin_activar_mantenimiento_universo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🔴 Activa el modo mantenimiento para un universo especifico (permanente)"""
    query = update.callback_query
    if not query:
        return ConversationHandler.END
    await safe_answer(query)
    
    user_id = query.from_user.id
    
    # 🔒 FIX: parseo robusto con split("_")[-1] + validación
    try:
        universo_id = int(query.data.split("_")[-1])
    except (IndexError, ValueError) as e:
        logger.error(f"❌ Error parseando universo_id: {e} - data: {query.data}")
        await enviar_menu_con_foto(
            update,
            "❌ Error al identificar el universo.",
            [],
            "HTML",
            imagen=IMAGEN_MANTENIMIENTO
        )
        return ConversationHandler.END
    
    from auth_system import es_admin_global, obtener_universo
    if not es_admin_global(user_id):
        await enviar_menu_con_foto(
            update,
            "❌ No tienes permisos.",
            [],
            "HTML",
            imagen=IMAGEN_MANTENIMIENTO
        )
        return ConversationHandler.END
    
    universo = obtener_universo(universo_id)
    nombre_universo = universo.get("nombre", f"Universo {universo_id}") if universo else f"Universo {universo_id}"
    
    context.user_data['mantenimiento_universo_id'] = universo_id
    context.user_data['mantenimiento_universo_nombre'] = nombre_universo
    context.user_data['mantenimiento_tipo'] = 'universo'
    
    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"🔴 <b>ACTIVAR MANTENIMIENTO</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"🌌 <b>Universo:</b> {nombre_universo}\n\n"
        f"⚠️ <b>ADVERTENCIA:</b>\n"
        f"Todos los usuarios de este universo seran desconectados.\n\n"
        f"Escribe el mensaje que veran los usuarios (o presiona el botón Saltar):\n\n"
        f"<i>Escribe /cancelar para volver</i>\n\n"
        f"🌀 ──────────────── 🌀"
    )
    
    keyboard = [
        [InlineKeyboardButton("⏩ SALTAR (mensaje predeterminado)", callback_data="saltar_mantenimiento")],
        [InlineKeyboardButton("◀️ CANCELAR", callback_data="admin_mantenimiento")]
    ]
    
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=IMAGEN_MANTENIMIENTO)
    
    return ESPERANDO_MENSAJE_MANTENIMIENTO


async def admin_desactivar_mantenimiento_universo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🟢 Desactiva el modo mantenimiento para un universo especifico"""
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)
    
    user_id = query.from_user.id
    
    # 🔒 FIX: parseo robusto
    try:
        universo_id = int(query.data.split("_")[-1])
    except (IndexError, ValueError) as e:
        logger.error(f"❌ Error parseando universo_id: {e} - data: {query.data}")
        await enviar_menu_con_foto(
            update,
            "❌ Error al identificar el universo.",
            [],
            "HTML",
            imagen=IMAGEN_MANTENIMIENTO
        )
        return
    
    from auth_system import es_admin_global, obtener_universo
    if not es_admin_global(user_id):
        await enviar_menu_con_foto(
            update,
            "❌ No tienes permisos.",
            [],
            "HTML",
            imagen=IMAGEN_MANTENIMIENTO
        )
        return
    
    universo = obtener_universo(universo_id)
    nombre_universo = universo.get("nombre", f"Universo {universo_id}") if universo else f"Universo {universo_id}"
    
    if desactivar_mantenimiento_universo(universo_id):
        mensaje = (
            f"✅ <b>MANTENIMIENTO DESACTIVADO</b>\n\n"
            f"🌌 <b>Universo:</b> {nombre_universo}\n\n"
            f"🟢 El universo ya esta disponible para todos los usuarios.\n"
            f"🌍 Los usuarios pueden acceder normalmente."
        )
    else:
        mensaje = f"❌ Error al desactivar el mantenimiento del universo {nombre_universo}."
    
    keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_mantenimiento")]]
    
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=IMAGEN_MANTENIMIENTO)


# ================= RECIBIR MENSAJE (ConversationHandler) =================

async def recibir_mensaje_mantenimiento(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Recibe el mensaje de mantenimiento y ejecuta la activacion"""
    # 🔒 FIX: no llamamos query.answer() aquí si venimos de un CallbackQueryHandler
    # (el wrapper saltar_mantenimiento_callback ya lo hace).
    if update.callback_query:
        mensaje_texto = "/saltar"
    else:
        mensaje_texto = update.message.text.strip()
    
    # 🔒 FIX: proteger si effective_user es None
    user_id = update.effective_user.id if update.effective_user else None
    if user_id is None:
        logger.warning("⚠️ [mantenimiento] update sin effective_user")
        return ConversationHandler.END
    
    tipo = context.user_data.get('mantenimiento_tipo', '')
    
    from auth_system import es_admin_global
    if not es_admin_global(user_id):
        if update.callback_query:
            await enviar_menu_con_foto(
                update,
                "❌ No tienes permisos.",
                [],
                "HTML",
                imagen=IMAGEN_MANTENIMIENTO
            )
        else:
            await update.message.reply_text("❌ No tienes permisos.")
        return ConversationHandler.END
    
    if tipo == 'global':
        if mensaje_texto.lower() == '/saltar':
            mensaje = None
        else:
            mensaje = mensaje_texto
        
        if activar_mantenimiento_global(user_id, mensaje):  # permanente por defecto
            resultado = (
                f"✅ <b>MANTENIMIENTO GLOBAL ACTIVADO</b>\n\n"
                f"🔧 El servidor esta en modo mantenimiento global.\n"
                f"👑 Solo los administradores pueden acceder.\n\n"
                f"📝 Mensaje: {obtener_mensaje_mantenimiento_universo(1)}"
            )
        else:
            resultado = "❌ Error al activar el mantenimiento global."
    
    elif tipo == 'universo':
        universo_id = context.user_data.get('mantenimiento_universo_id')
        nombre_universo = context.user_data.get('mantenimiento_universo_nombre', f"Universo {universo_id}")
        
        if mensaje_texto.lower() == '/saltar':
            mensaje = None
        else:
            mensaje = mensaje_texto
        
        if activar_mantenimiento_universo(universo_id, user_id, mensaje):
            resultado = (
                f"✅ <b>MANTENIMIENTO ACTIVADO</b>\n\n"
                f"🌌 <b>Universo:</b> {nombre_universo}\n\n"
                f"🔧 El universo esta en modo mantenimiento.\n"
                f"👑 Solo los administradores pueden acceder.\n\n"
                f"📝 Mensaje: {obtener_mensaje_mantenimiento_universo(universo_id)}"
            )
        else:
            resultado = f"❌ Error al activar el mantenimiento del universo {nombre_universo}."
    
    elif tipo == 'global_mensaje':
        datos = cargar_mantenimiento_universos()
        datos["global_mensaje"] = mensaje_texto
        guardar_mantenimiento_universos(datos)
        
        resultado = (
            f"✅ <b>MENSAJE GLOBAL ACTUALIZADO</b>\n\n"
            f"📝 Nuevo mensaje:\n"
            f"<i>{mensaje_texto}</i>\n\n"
            f"🔧 El mensaje se mostrara cuando el mantenimiento global este activo."
        )
    
    else:
        resultado = "❌ Tipo de mantenimiento no reconocido."
    
    # Limpiar datos
    for key in ['mantenimiento_tipo', 'mantenimiento_universo_id', 'mantenimiento_universo_nombre']:
        if key in context.user_data:
            del context.user_data[key]
    
    keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_mantenimiento")]]
    
    if update.callback_query:
        await enviar_menu_con_foto(update, resultado, keyboard, "HTML", imagen=IMAGEN_MANTENIMIENTO)
    else:
        # Cuando es un mensaje directo, usamos reply_text porque no hay callback para editar
        await update.message.reply_text(
            text=resultado,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="HTML"
        )
    
    return ConversationHandler.END


async def saltar_mantenimiento_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Callback para el botón Saltar - simula el comando /saltar.
    🔒 FIX: responde el query aquí (una sola vez) y delega al handler principal
    sin que este vuelva a responder.
    """
    query = update.callback_query
    if query:
        await safe_answer(query)
    return await recibir_mensaje_mantenimiento(update, context)


async def cancelar_mantenimiento(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Cancela la operacion de mantenimiento"""
    for key in ['mantenimiento_tipo', 'mantenimiento_universo_id', 'mantenimiento_universo_nombre']:
        if key in context.user_data:
            del context.user_data[key]
    
    mensaje = "❌ Operacion cancelada."
    
    keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_mantenimiento")]]
    
    if update.callback_query:
        # 🔒 FIX: safe_answer antes de editar
        await safe_answer(update.callback_query)
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=IMAGEN_MANTENIMIENTO)
    elif update.message:
        await update.message.reply_text(
            text=mensaje,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="HTML"
        )
    
    return ConversationHandler.END


# ================= CONVERSATION HANDLER =================

def obtener_conversation_handlers_mantenimiento():
    """Retorna el ConversationHandler para recibir mensajes de mantenimiento"""
    
    mantenimiento_conv = ConversationHandler(
        entry_points=[
            CallbackQueryHandler(admin_activar_mantenimiento_global, pattern="^admin_mantenimiento_global_activar$"),
            CallbackQueryHandler(admin_cambiar_mensaje_global, pattern="^admin_mantenimiento_global_mensaje$"),
            CallbackQueryHandler(admin_activar_mantenimiento_universo, pattern="^admin_mantenimiento_universo_activar_"),
            # 🔧 AÑADIDO: Handler para desactivar mantenimiento de universo (REACTIVAR)
            CallbackQueryHandler(admin_desactivar_mantenimiento_universo, pattern="^admin_mantenimiento_universo_desactivar_")
        ],
        states={
            ESPERANDO_MENSAJE_MANTENIMIENTO: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_mensaje_mantenimiento),
                CommandHandler("saltar", recibir_mensaje_mantenimiento),
                CommandHandler("cancelar", cancelar_mantenimiento),
                CallbackQueryHandler(saltar_mantenimiento_callback, pattern="^saltar_mantenimiento$")
            ],
        },
        fallbacks=[
            CommandHandler("cancelar", cancelar_mantenimiento),
            CallbackQueryHandler(cancelar_mantenimiento, pattern="^admin_mantenimiento$")
        ],
        name="mantenimiento_activar",
        persistent=False,
        allow_reentry=True,  # 🔒 FIX: permite reintentar sin crashear
    )
    
    return [mantenimiento_conv]


# ================= EXPORTAR =================

__all__ = [
    'universo_en_mantenimiento',
    'obtener_mensaje_mantenimiento_universo',
    'obtener_universos_en_mantenimiento',
    'obtener_estado_universos_para_login',
    'requiere_mantenimiento_off',
    'menu_mantenimiento_admin',
    'admin_activar_mantenimiento_global',
    'admin_desactivar_mantenimiento_global',
    'admin_cambiar_mensaje_global',
    'admin_activar_mantenimiento_universo',
    'admin_desactivar_mantenimiento_universo',
    'obtener_conversation_handlers_mantenimiento',
    # Nuevas funciones para mantenimiento temporal
    'activar_mantenimiento_temporal',
    'desactivar_mantenimiento_temporal',
    'esta_mantenimiento_temporal_activo',
    'activar_mantenimiento_global',   # exportada para uso externo con origen
    'desactivar_mantenimiento_global', # exportada para uso externo con origen
    'safe_answer',
]
