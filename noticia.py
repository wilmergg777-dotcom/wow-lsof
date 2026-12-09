#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
📢 SISTEMA DE NOTICIAS - MULTI-UNIVERSO
Los administradores pueden publicar noticias GLOBALES o por UNIVERSO
🔔 Al publicar una noticia, se envía notificación al grupo (tópico "noticias") y se fija el mensaje.
🔔 Al eliminar una noticia, se desancla el mensaje del grupo.
📸 TODOS LOS MENÚS CON IMAGEN (noticia.jpg)
🔧 SEPARADORES UNIFICADOS (20 caracteres)
🔒 FIX: safe_answer envuelve query.answer() para evitar crash por "Query is too old"
🔒 FIX: crear_noticia_inicio infiere alcance desde query.data (antes SIEMPRE era "global")
🔒 FIX: publicar_noticia_handler usa .get() para context.user_data (evita KeyError)
🔒 FIX: noticias_callback_handler valida callback_query + branch else
"""

import os
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, ConversationHandler, CommandHandler, MessageHandler, filters, CallbackQueryHandler
from telegram.error import TelegramError, BadRequest

from log_config import setup_module_logger
logger = setup_module_logger(__name__)

from database import load_json, save_json, get_current_universo

# ========== IMPORTAR FUNCIONES DE AUTENTICACIÓN ==========
from auth_system import (
    es_admin_global,
    obtener_username,
    requiere_admin,
    enviar_menu_con_foto
)

# ========== 📢 IMPORTAR NOTIFICACIONES ==========
from notificaciones_config import enviar_notificacion, obtener_grupo_id


# ================= 🔒 HELPER SEGURO PARA ANSWER =================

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
            logger.warning("⚠️ [noticia] Query expirado, ignorando answer()")
            return False
        elif "already answered" in s.lower() or "query is already" in s.lower():
            logger.debug("ℹ️ [noticia] Query ya respondido, ignorando answer()")
            return False
        else:
            logger.error(f"❌ [noticia] Error al responder query: {e}")
            return False
    except Exception as e:
        logger.error(f"❌ [noticia] Error inesperado al responder query: {e}")
        return False


# ================= CONSTANTES =================
DATA_DIR = "data"
NOTICIAS_GLOBAL_FILE = os.path.join(DATA_DIR, "noticias_global.json")
NOTICIAS_UNIVERSO_DIR = os.path.join(DATA_DIR, "universos")

# Estados para ConversationHandler
ESCRIBIENDO_TITULO, ESCRIBIENDO_MENSAJE, SELECCIONANDO_COLOR, CONFIRMAR_NOTICIA = range(4)

# ================= FUNCIONES DE DATOS =================

def get_noticias_path(universo_id: int = None) -> str:
    """📁 Obtiene la ruta del archivo de noticias según el alcance"""
    if universo_id is None:
        return NOTICIAS_GLOBAL_FILE
    else:
        universo_dir = os.path.join(NOTICIAS_UNIVERSO_DIR, f"universo_{universo_id}", "data")
        os.makedirs(universo_dir, exist_ok=True)
        return os.path.join(universo_dir, "noticias.json")

def inicializar_archivo_noticias(universo_id: int = None):
    """📁 Inicializa el archivo de noticias para un universo específico o global"""
    archivo = get_noticias_path(universo_id)
    directorio = os.path.dirname(archivo)
    if directorio:
        os.makedirs(directorio, exist_ok=True)
    
    if not os.path.exists(archivo):
        estructura_inicial = {
            "activa": False,
            "titulo": "",
            "mensaje": "",
            "color": "🔴",
            "fecha_publicacion": "",
            "publicado_por": 0,
            "username_admin": "",
            "alcance": "global" if universo_id is None else f"universo_{universo_id}",
            "historial": [],
            "mensaje_grupo_id": None,
            "chat_grupo_id": None
        }
        save_json(archivo, estructura_inicial)
        logger.info(f"✅ Archivo de noticias inicializado: {archivo}")

def obtener_noticia_activa(universo_id: int = None) -> dict:
    """📢 Obtiene la noticia activa (global o del universo)"""
    archivo = get_noticias_path(universo_id)
    
    if not os.path.exists(archivo):
        inicializar_archivo_noticias(universo_id)
        data = load_json(archivo) or {}
    else:
        data = load_json(archivo) or {}
    
    if not isinstance(data, dict):
        data = {}
    
    if not data or "activa" not in data:
        data = {
            "activa": False,
            "titulo": "",
            "mensaje": "",
            "color": "🔴",
            "fecha_publicacion": "",
            "publicado_por": 0,
            "username_admin": "",
            "alcance": "global" if universo_id is None else f"universo_{universo_id}",
            "historial": data.get("historial", []) if isinstance(data, dict) else [],
            "mensaje_grupo_id": data.get("mensaje_grupo_id", None) if isinstance(data, dict) else None,
            "chat_grupo_id": data.get("chat_grupo_id", None) if isinstance(data, dict) else None
        }
        save_json(archivo, data)
        logger.warning(f"⚠️ Archivo corrupto, reinicializado: {archivo}")
    
    return data

def guardar_noticia_activa(noticia: dict, universo_id: int = None) -> bool:
    """💾 Guarda la noticia activa"""
    archivo = get_noticias_path(universo_id)
    resultado = save_json(archivo, noticia)
    
    if resultado:
        logger.info(f"✅ Noticia guardada en {archivo}: activa={noticia.get('activa')}, titulo={noticia.get('titulo')}")
    else:
        logger.error(f"❌ Error guardando noticia en {archivo}")
    
    return resultado

def publicar_noticia(titulo: str, mensaje: str, color: str, admin_id: int, alcance: str = "global") -> bool:
    """📢 Publica una nueva noticia (guarda la anterior en historial)"""
    
    logger.info(f"📢 PUBLICAR NOTICIA - Título: {titulo}, Alcance: {alcance}, Admin: {admin_id}")
    
    universo_id = None
    if alcance != "global":
        try:
            universo_id = int(alcance.split("_")[1])
            logger.info(f"   Universo ID: {universo_id}")
        except (IndexError, ValueError):
            logger.error(f"   Error parseando alcance: {alcance}")
            universo_id = None
    
    data = obtener_noticia_activa(universo_id)
    
    if data.get("activa", False):
        logger.info(f"   Había noticia activa, guardando en historial")
        if "historial" not in data:
            data["historial"] = []
        
        data["historial"].insert(0, {
            "titulo": data.get("titulo", ""),
            "mensaje": data.get("mensaje", ""),
            "color": data.get("color", "🔴"),
            "fecha": data.get("fecha_publicacion", ""),
            "publicado_por": data.get("publicado_por", 0),
            "username": data.get("username_admin", "Admin"),
            "alcance": data.get("alcance", "global"),
            "mensaje_grupo_id": data.get("mensaje_grupo_id", None),
            "chat_grupo_id": data.get("chat_grupo_id", None)
        })
        
        if len(data["historial"]) > 20:
            data["historial"] = data["historial"][:20]
    
    data["activa"] = True
    data["titulo"] = titulo
    data["mensaje"] = mensaje
    data["color"] = color
    data["fecha_publicacion"] = datetime.now().strftime("%d/%m/%Y %H:%M")
    data["publicado_por"] = admin_id
    data["username_admin"] = obtener_username(admin_id)
    data["alcance"] = alcance
    data["mensaje_grupo_id"] = None
    data["chat_grupo_id"] = None
    
    logger.info(f"   Nueva noticia: activa=True, titulo={titulo}")
    
    return guardar_noticia_activa(data, universo_id)

def desactivar_noticia(universo_id: int = None):
    """❌ Desactiva la noticia actual y devuelve los IDs del mensaje fijado para desanclar"""
    data = obtener_noticia_activa(universo_id)
    if not data.get("activa", False):
        return False, None, None
    
    mensaje_id = data.get("mensaje_grupo_id")
    chat_id = data.get("chat_grupo_id")
    
    data["activa"] = False
    data["mensaje_grupo_id"] = None
    data["chat_grupo_id"] = None
    
    if guardar_noticia_activa(data, universo_id):
        return True, mensaje_id, chat_id
    return False, None, None

def obtener_historial_noticias(universo_id: int = None, limite: int = 20) -> list:
    """📋 Obtiene el historial de noticias del archivo correspondiente"""
    data = obtener_noticia_activa(universo_id)
    historial = data.get("historial", [])
    
    if "historial" not in data:
        data["historial"] = []
        guardar_noticia_activa(data, universo_id)
    
    logger.info(f"📋 Historial de noticias (universo {universo_id}): {len(historial)} entradas")
    return historial[:limite]

def formatear_noticia_para_menu(noticia: dict, universo_id: int = None) -> str:
    """🎨 Formatea la noticia para mostrarla en el menú principal"""
    if not noticia or not noticia.get("activa"):
        return ""
    
    color = noticia.get("color", "🔴")
    titulo = noticia.get("titulo", "AVISO")
    mensaje = noticia.get("mensaje", "")
    admin = noticia.get("username_admin", "Admin")
    alcance = noticia.get("alcance", "global")
    
    if color == "🔴":
        texto_recuadro = "AVISO"
    elif color == "🟡":
        texto_recuadro = "NOVEDAD"
    elif color == "🟢":
        texto_recuadro = "EVENTO"
    elif color == "🔵":
        texto_recuadro = "ACTUALIZACIÓN"
    else:
        texto_recuadro = "NOTICIA"
    
    indicador_alcance = ""
    if alcance != "global":
        try:
            indicador_alcance = f" [UNIVERSO {alcance.split('_')[1]}]"
        except (IndexError, AttributeError):
            pass
    
    lineas = mensaje.split('\n')
    mensaje_formateado = ""
    for linea in lineas:
        if linea.strip():
            mensaje_formateado += f"{linea}\n"
    
    noticia_formateada = (
        f"\n"
        f"{color} ──── {texto_recuadro}{indicador_alcance} ──── {color}\n"
        f"📌 <b>{titulo}</b>\n"
        f"{mensaje_formateado}"
        f"👑 Admin: @{admin}\n"
        f"{color} ─────────────────── {color}\n"
    )
    
    return noticia_formateada

def obtener_noticia_para_usuario(universo_usuario_id: int) -> dict:
    """
    🌍 Obtiene la noticia que debe ver un usuario
    PRIORIDAD: 
    1. Noticia activa del universo del usuario
    2. Si no hay, noticia global activa
    """
    if universo_usuario_id:
        noticia_universo = obtener_noticia_activa(universo_usuario_id)
        if noticia_universo.get("activa"):
            logger.info(f"📢 Noticia de universo {universo_usuario_id} encontrada: {noticia_universo.get('titulo')}")
            return noticia_universo
    
    noticia_global = obtener_noticia_activa(None)
    if noticia_global.get("activa"):
        logger.info(f"📢 Noticia GLOBAL encontrada: {noticia_global.get('titulo')}")
        return noticia_global
    
    logger.info(f"📢 No hay noticias para el usuario (universo: {universo_usuario_id})")
    return None

# ================= HANDLERS DEL PANEL ADMIN =================

@requiere_admin
async def menu_noticias_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📢 Menú PRINCIPAL de noticias"""
    query = update.callback_query
    await safe_answer(query)
    
    texto = (
        f"🌀 ──────────────── 🌀\n"
        f"📢 <b>GESTIÓN DE NOTICIAS</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"Selecciona qué tipo de noticia quieres gestionar:\n\n"
        f"🌀 ──────────────── 🌀"
    )
    
    keyboard = [
        [InlineKeyboardButton("🌍 NOTICIAS GLOBALES", callback_data="admin_noticias_global")],
        [InlineKeyboardButton("🌌 NOTICIAS DEL UNIVERSO ACTUAL", callback_data="admin_noticias_universo")],
        [InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")]
    ]
    
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/noticia.jpg")

@requiere_admin
async def menu_noticias_global(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🌍 Gestión de noticias globales"""
    query = update.callback_query
    await safe_answer(query)
    
    noticia_global = obtener_noticia_activa(None)
    
    texto = (
        f"🌀 ──────────────── 🌀\n"
        f"🌍 <b>NOTICIAS GLOBALES</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
    )
    
    if noticia_global["activa"]:
        texto += (
            f"✅ <b>NOTICIA ACTIVA:</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"🎨 Color: {noticia_global['color']}\n"
            f"📌 Título: {noticia_global['titulo']}\n"
            f"📅 Publicado: {noticia_global['fecha_publicacion']}\n"
            f"👑 Admin: @{noticia_global['username_admin']}\n\n"
        )
    else:
        texto += f"⏸️ No hay noticia global activa\n\n"
    
    texto += f"🌀 ──────────────── 🌀"
    
    keyboard = [
        [InlineKeyboardButton("📝 CREAR NOTICIA GLOBAL", callback_data="admin_noticia_crear_global")],
    ]
    
    if noticia_global["activa"]:
        keyboard.append([InlineKeyboardButton("❌ ELIMINAR NOTICIA GLOBAL", callback_data="admin_noticia_eliminar_global")])
        keyboard.append([InlineKeyboardButton("📋 VER HISTORIAL GLOBAL", callback_data="admin_noticia_historial_global")])
    else:
        keyboard.append([InlineKeyboardButton("📋 VER HISTORIAL GLOBAL", callback_data="admin_noticia_historial_global")])
    
    keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="admin_noticias")])
    
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/noticia.jpg")

@requiere_admin
async def menu_noticias_universo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🌌 Gestión de noticias del universo actual"""
    query = update.callback_query
    await safe_answer(query)
    
    universo_actual = get_current_universo()
    
    if not universo_actual:
        try:
            from auth_system import obtener_sesion
            sesion = obtener_sesion(update.effective_user.id)
            if sesion:
                universo_actual = sesion.get("universo_id")
                context.user_data['universo_id'] = universo_actual
        except Exception:
            pass
    
    if not universo_actual:
        texto = "❌ No hay universo seleccionado. Selecciona un universo primero.\n\nUsa /start y selecciona un universo."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_noticias")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/noticia.jpg")
        return
    
    noticia_universo = obtener_noticia_activa(universo_actual)
    
    texto = (
        f"🌀 ──────────────── 🌀\n"
        f"🌌 <b>NOTICIAS DEL UNIVERSO {universo_actual}</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
    )
    
    if noticia_universo and noticia_universo.get("activa"):
        texto += (
            f"✅ <b>NOTICIA ACTIVA:</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"🎨 Color: {noticia_universo['color']}\n"
            f"📌 Título: {noticia_universo['titulo']}\n"
            f"📅 Publicado: {noticia_universo['fecha_publicacion']}\n"
            f"👑 Admin: @{noticia_universo['username_admin']}\n\n"
        )
    else:
        texto += f"⏸️ No hay noticia activa en este universo\n\n"
    
    texto += f"🌀 ──────────────── 🌀"
    
    keyboard = [
        [InlineKeyboardButton(f"📝 CREAR NOTICIA PARA UNIVERSO {universo_actual}", callback_data="admin_noticia_crear_universo")],
    ]
    
    if noticia_universo and noticia_universo.get("activa"):
        keyboard.append([InlineKeyboardButton(f"❌ ELIMINAR NOTICIA DEL UNIVERSO {universo_actual}", callback_data="admin_noticia_eliminar_universo")])
        keyboard.append([InlineKeyboardButton(f"📋 VER HISTORIAL UNIVERSO {universo_actual}", callback_data="admin_noticia_historial_universo")])
    else:
        keyboard.append([InlineKeyboardButton(f"📋 VER HISTORIAL UNIVERSO {universo_actual}", callback_data="admin_noticia_historial_universo")])
    
    keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="admin_noticias")])
    
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/noticia.jpg")

# ========== FUNCIONES DE CREACIÓN DE NOTICIA ==========

@requiere_admin
async def crear_noticia_inicio(update: Update, context: ContextTypes.DEFAULT_TYPE, alcance: str = None):
    """📝 Inicia el proceso de creación de noticia.
    🔒 FIX CRÍTICO: si `alcance` es None, se infiere del query.data.
    Antes SIEMPRE usaba "global" porque PTB no pasa este argumento al llamar
    desde el CallbackQueryHandler, por lo que las noticias de universo se
    creaban como globales."""
    query = update.callback_query
    await safe_answer(query)
    
    # 🔒 FIX: inferir alcance desde callback_data si no viene explícito
    if alcance is None:
        data_str = query.data if query else ""
        if data_str == "admin_noticia_crear_universo":
            alcance = "universo"
        else:
            alcance = "global"
    
    logger.info(f"📝 crear_noticia_inicio - alcance: {alcance} (callback: {query.data if query else '?'})")
    
    context.user_data['noticia_alcance'] = alcance
    
    if alcance == "global":
        texto_alcance = "🌍 GLOBAL (todos los universos)"
        universo_id = None
    else:
        universo_id = get_current_universo()
        if not universo_id:
            try:
                from auth_system import obtener_sesion
                sesion = obtener_sesion(query.from_user.id)
                if sesion:
                    universo_id = sesion.get("universo_id")
                    context.user_data['universo_id'] = universo_id
            except Exception:
                pass
        texto_alcance = f"🌌 UNIVERSO {universo_id}"
        context.user_data['noticia_universo_id'] = universo_id
    
    noticia_existente = obtener_noticia_activa(universo_id)
    advertencia = ""
    if noticia_existente.get("activa"):
        advertencia = (
            f"\n⚠️ <b>Hay una noticia activa actualmente.</b>\n"
            f"   Al publicar esta nueva noticia, la anterior se guardará en el historial.\n\n"
        )
    
    texto = (
        f"🌀 ──────────────── 🌀\n"
        f"📝 <b>CREAR NUEVA NOTICIA (1/3)</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"📡 <b>Alcance:</b> {texto_alcance}\n"
        f"{advertencia}"
        f"✏️ <b>Escribe el TÍTULO de la noticia:</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n\n"
        f"📏 Máximo: 50 caracteres\n\n"
        f"🌀 ──────────────── 🌀"
    )
    
    keyboard = [[InlineKeyboardButton("❌ CANCELAR", callback_data="admin_noticias")]]
    
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/noticia.jpg")
    
    return ESCRIBIENDO_TITULO

async def recibir_titulo_noticia(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📝 Recibe el título de la noticia"""
    titulo = update.message.text.strip()
    
    if len(titulo) < 3 or len(titulo) > 50:
        await update.message.reply_text("❌ El título debe tener entre 3 y 50 caracteres.")
        return ESCRIBIENDO_TITULO
    
    context.user_data['noticia_titulo'] = titulo
    logger.info(f"📝 Título recibido: {titulo}")
    
    texto = (
        f"🌀 ──────────────── 🌀\n"
        f"📝 <b>CREAR NUEVA NOTICIA (2/3)</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"📌 <b>Título:</b> {titulo}\n\n"
        f"✏️ <b>Escribe el MENSAJE de la noticia:</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n\n"
        f"💡 Usa 'Enter' para saltos de línea\n"
        f"📏 Máximo: 400 caracteres\n\n"
        f"🌀 ──────────────── 🌀"
    )
    
    await update.message.reply_text(text=texto, parse_mode="HTML")
    return ESCRIBIENDO_MENSAJE

async def recibir_mensaje_noticia(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📝 Recibe el mensaje de la noticia"""
    mensaje = update.message.text.strip()
    
    if len(mensaje) < 3 or len(mensaje) > 400:
        await update.message.reply_text("❌ El mensaje debe tener entre 3 y 400 caracteres.")
        return ESCRIBIENDO_MENSAJE
    
    context.user_data['noticia_mensaje'] = mensaje
    logger.info(f"📝 Mensaje recibido: {mensaje[:50]}...")
    
    texto = (
        f"🌀 ──────────────── 🌀\n"
        f"📝 <b>CREAR NUEVA NOTICIA (3/3)</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"📌 <b>Título:</b> {context.user_data['noticia_titulo']}\n"
        f"📝 <b>Mensaje:</b>\n<code>{mensaje}</code>\n\n"
        f"🎨 <b>SELECCIONA EL COLOR:</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n\n"
        f"🔴 <b>ROJO</b>     - Mantenimiento, alertas\n"
        f"🟡 <b>AMARILLO</b> - Novedades, anuncios\n"
        f"🟢 <b>VERDE</b>    - Eventos, bonificaciones\n"
        f"🔵 <b>AZUL</b>     - Actualizaciones técnicas\n\n"
        f"🌀 ──────────────── 🌀"
    )
    
    keyboard = [
        [InlineKeyboardButton("🔴 ROJO", callback_data="noticia_color_🔴"), InlineKeyboardButton("🟡 AMARILLO", callback_data="noticia_color_🟡")],
        [InlineKeyboardButton("🟢 VERDE", callback_data="noticia_color_🟢"), InlineKeyboardButton("🔵 AZUL", callback_data="noticia_color_🔵")],
        [InlineKeyboardButton("❌ CANCELAR", callback_data="admin_noticias")]
    ]
    
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/noticia.jpg")
    
    return SELECCIONANDO_COLOR

async def seleccionar_color_noticia(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🎨 Recibe el color y muestra confirmación"""
    query = update.callback_query
    await safe_answer(query)
    
    color = query.data.replace("noticia_color_", "")
    context.user_data['noticia_color'] = color
    logger.info(f"🎨 Color seleccionado: {color}")
    
    titulo = context.user_data.get('noticia_titulo', '')
    mensaje = context.user_data.get('noticia_mensaje', '')
    alcance = context.user_data.get('noticia_alcance', 'global')
    
    if alcance == "global":
        texto_alcance = "🌍 GLOBAL (todos los universos)"
        universo_id = None
    else:
        universo_id = context.user_data.get('noticia_universo_id', get_current_universo())
        if not universo_id:
            try:
                from auth_system import obtener_sesion
                sesion = obtener_sesion(query.from_user.id)
                if sesion:
                    universo_id = sesion.get("universo_id")
            except Exception:
                pass
        texto_alcance = f"🌌 UNIVERSO {universo_id}"
    
    admin_username = obtener_username(query.from_user.id)
    
    preview = (
        f"{color} ────────── {'AVISO' if color=='🔴' else 'NOVEDAD' if color=='🟡' else 'EVENTO' if color=='🟢' else 'ACTUALIZACIÓN'} ────────── {color}\n"
        f"📌 <b>{titulo}</b>\n"
        f"{mensaje}\n"
        f"👑 Admin: @{admin_username}\n"
        f"{color} ───────────────────────────────── {color}\n"
    )
    
    texto = (
        f"🌀 ──────────────── 🌀\n"
        f"✅ <b>CONFIRMAR NOTICIA</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"📡 <b>Alcance:</b> {texto_alcance}\n"
        f"📌 <b>Título:</b> {titulo}\n"
        f"🎨 <b>Color:</b> {color}\n\n"
        f"👁️ <b>VISTA PREVIA PARA USUARIOS:</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"{preview}\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"¿Publicar esta noticia?"
    )
    
    keyboard = [[InlineKeyboardButton("✅ PUBLICAR", callback_data="noticia_publicar"), InlineKeyboardButton("❌ CANCELAR", callback_data="admin_noticias")]]
    
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/noticia.jpg")
    return CONFIRMAR_NOTICIA

async def publicar_noticia_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📢 Publica la noticia definitivamente y envía notificación al grupo fijada.
    🔒 FIX: usa .get() para context.user_data (evita KeyError si el estado se perdió)."""
    query = update.callback_query
    await safe_answer(query)
    
    user_id = query.from_user.id
    
    # 🔒 FIX: validar que los datos existan
    titulo = context.user_data.get('noticia_titulo')
    mensaje = context.user_data.get('noticia_mensaje')
    color = context.user_data.get('noticia_color')
    alcance_input = context.user_data.get('noticia_alcance', 'global')
    
    if not titulo or not mensaje or not color:
        logger.error(f"❌ publicar_noticia_handler: faltan datos (titulo={titulo}, mensaje={bool(mensaje)}, color={color})")
        await enviar_menu_con_foto(
            update,
            "❌ Error: faltan datos de la noticia. Vuelve a empezar desde el panel de noticias.",
            [[InlineKeyboardButton("📢 GESTIONAR NOTICIAS", callback_data="admin_noticias")]],
            "HTML",
            imagen="themas/noticia.jpg"
        )
        for key in ['noticia_titulo', 'noticia_mensaje', 'noticia_color', 'noticia_alcance', 'noticia_universo_id']:
            context.user_data.pop(key, None)
        return ConversationHandler.END
    
    logger.info(f"📢 PUBLICAR NOTICIA HANDLER - Título: {titulo}, Alcance input: {alcance_input}")
    
    if alcance_input == "global":
        alcance = "global"
    else:
        universo_id = context.user_data.get('noticia_universo_id', get_current_universo())
        if not universo_id:
            try:
                from auth_system import obtener_sesion
                sesion = obtener_sesion(user_id)
                if sesion:
                    universo_id = sesion.get("universo_id")
            except Exception:
                pass
        alcance = f"universo_{universo_id}"
    
    logger.info(f"   Alcance final: {alcance}")
    
    exito = publicar_noticia(titulo, mensaje, color, user_id, alcance)
    
    if exito:
        if alcance == "global":
            texto_alcance = "🌍 GLOBAL"
        else:
            universo_id = alcance.split("_")[1]
            texto_alcance = f"🌌 UNIVERSO {universo_id}"
        
        admin_username = obtener_username(user_id)
        
        mensaje_grupo = (
            f"{color} <b>NUEVA NOTICIA OFICIAL</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"📌 <b>{titulo}</b>\n"
            f"{mensaje}\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"📡 Alcance: {texto_alcance}\n"
            f"👑 Admin: @{admin_username}\n"
            f"📅 {datetime.now().strftime('%d/%m/%Y %H:%M')}"
        )
        
        grupo_id = obtener_grupo_id()
        msg_fijado = None
        if grupo_id:
            try:
                msg_fijado = await enviar_notificacion(
                    tipo="noticias",
                    mensaje=mensaje_grupo,
                    bot=context.bot,
                    parse_mode="HTML"
                )
                
                if msg_fijado:
                    u_id_noticia = None if alcance == "global" else int(alcance.split("_")[1])
                    data = obtener_noticia_activa(u_id_noticia)
                    data["mensaje_grupo_id"] = msg_fijado.message_id
                    data["chat_grupo_id"] = grupo_id
                    guardar_noticia_activa(data, u_id_noticia)
                    
                    try:
                        await context.bot.pin_chat_message(
                            chat_id=grupo_id,
                            message_id=msg_fijado.message_id,
                            disable_notification=True
                        )
                        logger.info(f"📌 Mensaje de noticia fijado en el grupo (msg_id={msg_fijado.message_id})")
                    except TelegramError as e:
                        logger.error(f"❌ Error al fijar el mensaje en el grupo: {e}")
                else:
                    logger.warning("⚠️ No se pudo enviar la notificación al grupo, no se fijó nada.")
            except Exception as e:
                logger.error(f"❌ Error al enviar notificación de noticia: {e}")
        else:
            logger.warning("⚠️ GRUPO_NOTIFICACIONES_ID no configurado, no se envió notificación al grupo.")
        
        texto = (
            f"🌀 ──────────────── 🌀\n"
            f"✅ <b>¡NOTICIA PUBLICADA!</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"📡 <b>Alcance:</b> {texto_alcance}\n"
            f"📌 <b>Título:</b> {titulo}\n"
            f"🎨 <b>Color:</b> {color}\n"
            f"👑 <b>Publicado por:</b> @{admin_username}\n"
            f"📅 <b>Fecha:</b> {datetime.now().strftime('%d/%m/%Y %H:%M')}\n"
        )
        
        if msg_fijado:
            texto += f"\n📌 Notificación fijada en el grupo (ID: {msg_fijado.message_id})"
        else:
            texto += "\n⚠️ No se pudo fijar la notificación en el grupo."
        
        texto += f"\n\n🌀 ──────────────── 🌀"
        
        if alcance == "global":
            verificacion = obtener_noticia_activa(None)
            logger.info(f"   Verificación post-publicación - activa: {verificacion.get('activa')}, titulo: {verificacion.get('titulo')}")
    else:
        texto = "❌ Error al publicar la noticia"
        logger.error("   Error en publicar_noticia()")
    
    keyboard = [
        [InlineKeyboardButton("📢 GESTIONAR NOTICIAS", callback_data="admin_noticias")],
        [InlineKeyboardButton("◀️ VOLVER AL PANEL", callback_data="panel_admin")]
    ]
    
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/noticia.jpg")
    
    for key in ['noticia_titulo', 'noticia_mensaje', 'noticia_color', 'noticia_alcance', 'noticia_universo_id']:
        context.user_data.pop(key, None)
    
    return ConversationHandler.END

@requiere_admin
async def eliminar_noticia_handler(update: Update, context: ContextTypes.DEFAULT_TYPE, alcance: str = "global"):
    """❌ Elimina la noticia activa y desancla el mensaje del grupo"""
    query = update.callback_query
    await safe_answer(query)
    
    universo_id = None if alcance == "global" else get_current_universo()
    if alcance != "global" and not universo_id:
        try:
            from auth_system import obtener_sesion
            sesion = obtener_sesion(query.from_user.id)
            if sesion:
                universo_id = sesion.get("universo_id")
        except Exception:
            pass
    
    noticia = obtener_noticia_activa(universo_id)
    
    if not noticia["activa"]:
        texto = "❌ No hay noticia activa para eliminar."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_noticias")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/noticia.jpg")
        return
    
    texto = (
        f"🌀 ──────────────── 🌀\n"
        f"❌ <b>ELIMINAR NOTICIA</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"📡 <b>Alcance:</b> {'🌍 GLOBAL' if alcance == 'global' else f'🌌 UNIVERSO {universo_id}'}\n"
        f"📌 <b>Título:</b> {noticia['titulo']}\n"
        f"📅 <b>Publicado:</b> {noticia['fecha_publicacion']}\n"
        f"👑 <b>Por:</b> @{noticia['username_admin']}\n\n"
        f"⚠️ ¿Estás seguro de eliminar esta noticia?\n\n"
        f"🌀 ──────────────── 🌀"
    )
    
    keyboard = [[InlineKeyboardButton("✅ SÍ, ELIMINAR", callback_data=f"noticia_eliminar_confirmar_{alcance}"), InlineKeyboardButton("❌ NO, CANCELAR", callback_data="admin_noticias")]]
    
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/noticia.jpg")

async def confirmar_eliminar_noticia(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """✅ Confirma y elimina la noticia, además desancla el mensaje del grupo"""
    query = update.callback_query
    await safe_answer(query)
    
    data = query.data
    alcance = data.replace("noticia_eliminar_confirmar_", "")
    
    universo_id = None if alcance == "global" else get_current_universo()
    if alcance != "global" and not universo_id:
        try:
            from auth_system import obtener_sesion
            sesion = obtener_sesion(query.from_user.id)
            if sesion:
                universo_id = sesion.get("universo_id")
        except Exception:
            pass
    
    exito, mensaje_id, chat_id = desactivar_noticia(universo_id)
    
    if not exito:
        texto = "❌ Error al desactivar la noticia."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_noticias")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/noticia.jpg")
        return
    
    if mensaje_id and chat_id:
        try:
            await context.bot.unpin_chat_message(
                chat_id=chat_id,
                message_id=mensaje_id
            )
            logger.info(f"📌 Mensaje de noticia desanclado del grupo (msg_id={mensaje_id})")
        except TelegramError as e:
            logger.error(f"❌ Error al desanclar el mensaje: {e}")
    
    texto = (
        f"🌀 ──────────────── 🌀\n"
        f"✅ <b>NOTICIA ELIMINADA</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"📡 <b>Alcance:</b> {'🌍 GLOBAL' if alcance == 'global' else f'🌌 UNIVERSO {universo_id}'}\n"
        f"La noticia ya no es visible para los usuarios.\n"
    )
    
    if mensaje_id:
        texto += f"📌 Notificación desanclada del grupo.\n"
    
    texto += f"\n🌀 ──────────────── 🌀"
    
    keyboard = [[InlineKeyboardButton("📢 GESTIONAR NOTICIAS", callback_data="admin_noticias")]]
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/noticia.jpg")

@requiere_admin
async def ver_historial_noticias(update: Update, context: ContextTypes.DEFAULT_TYPE, alcance: str = "global"):
    """📋 Muestra el historial de noticias"""
    query = update.callback_query
    await safe_answer(query)
    
    if alcance is None:
        alcance = "global"
    
    universo_id = None if alcance == "global" else get_current_universo()
    if alcance != "global" and not universo_id:
        try:
            from auth_system import obtener_sesion
            sesion = obtener_sesion(query.from_user.id)
            if sesion:
                universo_id = sesion.get("universo_id")
        except Exception:
            pass
    
    historial = obtener_historial_noticias(universo_id, 15)
    
    texto = (
        f"🌀 ──────────────── 🌀\n"
        f"📋 <b>HISTORIAL DE NOTICIAS</b> {'🌍 GLOBAL' if alcance == 'global' else f'🌌 UNIVERSO {universo_id}'}\n"
        f"🌀 ──────────────── 🌀\n\n"
    )
    
    if not historial:
        texto += "📭 No hay noticias en el historial.\n\n"
    else:
        for i, h in enumerate(historial, 1):
            texto += f"{i}. {h['color']} <b>{h['titulo']}</b>\n   📅 {h['fecha']} | 👑 @{h['username']}\n   📝 {h['mensaje'][:50]}...\n\n"
            if i >= 10:
                break
    
    texto += f"🌀 ──────────────── 🌀"
    
    keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_noticias")]]
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/noticia.jpg")

# ================= FUNCION DE CANCELACIÓN ASÍNCRONA =================

async def cancelar_creacion_noticia(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """❌ Cancela la creación de noticia (fallback asíncrono)"""
    query = update.callback_query
    if query:
        await safe_answer(query)
        texto = "❌ Creación de noticia cancelada."
        keyboard = [[InlineKeyboardButton("📢 GESTIONAR NOTICIAS", callback_data="admin_noticias")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/noticia.jpg")
    else:
        await update.message.reply_text("❌ Creación de noticia cancelada.")
    return ConversationHandler.END

# ================= CALLBACK HANDLER =================

async def noticias_callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🎯 Manejador de callbacks para noticias.
    🔒 FIX: valida callback_query + branch else para callbacks desconocidos."""
    # 🔒 FIX: validar callback_query
    if not update.callback_query:
        return ConversationHandler.END
    
    query = update.callback_query
    data = query.data
    
    logger.info(f"📢 noticias_callback_handler: data={data}")
    
    if data == "admin_noticias":
        await menu_noticias_admin(update, context)
    elif data == "admin_noticias_global":
        await menu_noticias_global(update, context)
    elif data == "admin_noticias_universo":
        await menu_noticias_universo(update, context)
    elif data == "admin_noticia_crear_global":
        return await crear_noticia_inicio(update, context, "global")
    elif data == "admin_noticia_crear_universo":
        return await crear_noticia_inicio(update, context, "universo")
    elif data == "admin_noticia_eliminar_global":
        await eliminar_noticia_handler(update, context, "global")
    elif data == "admin_noticia_eliminar_universo":
        await eliminar_noticia_handler(update, context, "universo")
    elif data == "admin_noticia_historial_global":
        await ver_historial_noticias(update, context, "global")
    elif data == "admin_noticia_historial_universo":
        await ver_historial_noticias(update, context, "universo")
    elif data.startswith("noticia_eliminar_confirmar_"):
        await confirmar_eliminar_noticia(update, context)
    elif data == "noticia_publicar":
        await publicar_noticia_handler(update, context)
    elif data.startswith("noticia_color_"):
        return await seleccionar_color_noticia(update, context)
    else:
        # 🔒 FIX: responder a callbacks desconocidos para no dejar el query colgado
        await safe_answer(query, "⚠️ Opción no disponible", show_alert=True)
    
    return ConversationHandler.END

# ================= CONVERSATION HANDLER =================

def obtener_conversation_handlers_noticias():
    """🔄 Retorna el ConversationHandler para crear noticias.
    🔒 FIX: se mantiene el entry_point con dos CallbackQueryHandlers, pero
    `crear_noticia_inicio` ahora infiere `alcance` desde query.data."""
    
    crear_noticia_conv = ConversationHandler(
        entry_points=[
            CallbackQueryHandler(crear_noticia_inicio, pattern="^admin_noticia_crear_global$"),
            CallbackQueryHandler(crear_noticia_inicio, pattern="^admin_noticia_crear_universo$")
        ],
        states={
            ESCRIBIENDO_TITULO: [MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_titulo_noticia)],
            ESCRIBIENDO_MENSAJE: [MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_mensaje_noticia)],
            SELECCIONANDO_COLOR: [CallbackQueryHandler(seleccionar_color_noticia, pattern="^noticia_color_")],
            CONFIRMAR_NOTICIA: [CallbackQueryHandler(publicar_noticia_handler, pattern="^noticia_publicar$")],
        },
        fallbacks=[
            CommandHandler("cancelar", cancelar_creacion_noticia),
            CallbackQueryHandler(cancelar_creacion_noticia, pattern="^admin_noticias$")
        ],
        name="noticias_crear",
        persistent=False
    )
    
    return [crear_noticia_conv]

# ================= EXPORTAR =================

__all__ = [
    'noticias_callback_handler',
    'obtener_conversation_handlers_noticias',
    'obtener_noticia_activa',
    'obtener_noticia_para_usuario',
    'formatear_noticia_para_menu',
    'inicializar_archivo_noticias',
    'menu_noticias_admin',
    'publicar_noticia',
    'safe_answer',
]

# Inicializar archivos
def inicializar_todas_noticias():
    """🚀 Inicializa archivos de noticias para todos los universos"""
    inicializar_archivo_noticias(None)
    try:
        from auth_system import obtener_universos
        for universo in obtener_universos():
            universo_id = universo.get("id")
            if universo_id:
                inicializar_archivo_noticias(universo_id)
                logger.info(f"   Inicializado archivo para universo {universo_id}")
    except Exception as e:
        logger.warning(f"   No se pudieron inicializar todos los universos: {e}")
        inicializar_archivo_noticias(1)
    logger.info("✅ Archivos de noticias inicializados")

inicializar_todas_noticias()
