#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
⛏️ REGALAR RECURSOS - admin_recursos.py (MULTI-UNIVERSO)
Funciones para regalar recursos (Metal, Cristal, Deuterio) a usuarios en universos especificos
✅ SELECCION DE UNIVERSO antes de regalar (usando auth_system.obtener_universos)
✅ SELECCION DE TIPO DE RECURSO (Metal, Cristal, Deuterio)
✅ LISTA PAGINADA DE USUARIOS (10 por pagina)
✅ BUSQUEDA POR NOMBRE para encontrar usuarios rapido
✅ REGALAR A UN USUARIO O A TODOS
✅ REGISTRO DE TRANSACCIONES en un archivo separado
📸 MODIFICADO: Todos los menús muestran imagen loging.jpg
🔧 CORREGIDO: Separadores ajustados a 20 caracteres
🔧 CORREGIDO: edit_message_text sobre mensaje con foto → ahora detecta y usa edit_message_caption
🔧 CORREGIDO: safe_answer en TODAS las query.answer() (evita crash "Query is too old")
🔧 CORREGIDO: eliminado FakeQuery → procesar_busqueda usa update real
🔧 CORREGIDO: cancelar_operacion_recursos maneja callback_query Y message
🔧 CORREGIDO: registrar_transaccion_recursos(es_todos=True) se llama UNA sola vez
🔧 CORREGIDO: state SELECCIONANDO_TIPO ahora maneja admin_regalar_recursos (cambiar universo)
🔧 CORREGIDO: menu_regalar_recursos retorna ConversationHandler.END cuando no hay universos
"""

import os
from pathlib import Path
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.error import BadRequest
from telegram.ext import ContextTypes, ConversationHandler, MessageHandler, filters, CallbackQueryHandler, CommandHandler

from log_config import setup_module_logger
logger = setup_module_logger(__name__)

from login import AuthSystem, requiere_admin
from database import load_json, save_json, set_current_universo, get_current_universo, clear_current_universo
from utils import abreviar_numero
from auth_system import obtener_universos, enviar_menu_con_foto

# ========== RUTA DE LA IMAGEN ==========
BASE_DIR = Path(__file__).resolve().parent
IMAGEN_LOGING = os.path.join(BASE_DIR, "themas", "loging.jpg")

# ================= CONSTANTES =================
DATA_DIR = "data"
UNIVERSOS_DIR = os.path.join(DATA_DIR, "universos")
RECURSOS_FILE = "recursos.json"
TRANSACCIONES_RECURSOS_FILE = "transacciones_recursos.json"

# Paginacion
USUARIOS_POR_PAGINA = 10

# Estados para ConversationHandler
SELECCIONAR_UNIVERSO, SELECCIONANDO_TIPO, SELECCIONANDO_USUARIO, INGRESANDO_CANTIDAD, CONFIRMAR_OPERACION, ESPERANDO_BUSQUEDA = range(10, 16)

# Tipos de recursos
TIPOS_RECURSO = {
    "metal": {
        "nombre": "Metal",
        "icono": "🔩",
        "campo": "metal",
        "descripcion": "Recurso basico para construccion"
    },
    "cristal": {
        "nombre": "Cristal",
        "icono": "💎",
        "campo": "cristal",
        "descripcion": "Recurso usado en tecnologia"
    },
    "deuterio": {
        "nombre": "Deuterio",
        "icono": "🧪",
        "campo": "deuterio",
        "descripcion": "Combustible para naves"
    }
}

# ================= HELPER: safe_answer =================

async def safe_answer(query, text=None, show_alert=False):
    """🛡️ Responde el callback_query de forma segura (evita crash 'Query is too old')."""
    if not query:
        return False
    try:
        await query.answer(text, show_alert=show_alert)
        return True
    except BadRequest as e:
        s = str(e)
        if "Query is too old" in s or "query id is invalid" in s or "query is too old" in s.lower():
            logger.warning("⚠️ Query expirado, ignorando answer()")
            return False
        elif "already answered" in s.lower() or "query is already" in s.lower():
            logger.debug("ℹ️ Query ya respondido, ignorando answer()")
            return False
        else:
            logger.error(f"❌ Error al responder query: {e}")
            return False
    except Exception as e:
        logger.error(f"❌ Error inesperado al responder query: {e}")
        return False

# ================= FUNCIONES AUXILIARES =================

def obtener_universos_activos() -> list:
    """🌌 Obtiene lista de universos activos usando auth_system"""
    universos = obtener_universos()
    return [u for u in universos if u.get("activo", True)]

def obtener_lista_usuarios_por_universo(universo_id: int) -> list:
    """👥 Obtiene lista de usuarios registrados en un universo especifico"""
    usuarios_data = load_json("usuarios.json", {}, universo_id=universo_id)
    resultado = []
    
    for uid_str, data in usuarios_data.items():
        uid = int(uid_str)
        username = data.get("username", f"Usuario {uid}")
        resultado.append((uid, username))
    
    return resultado

def obtener_todos_usuarios_por_universo(universo_id: int) -> list:
    """👥 Obtiene lista de IDs de usuarios registrados en un universo especifico"""
    usuarios_data = load_json("usuarios.json", {}, universo_id=universo_id)
    return [int(uid) for uid in usuarios_data.keys()]

def obtener_username_display(user_id: int) -> str:
    """Obtiene username formateado para mostrar"""
    username = AuthSystem.obtener_username(user_id)
    if not username or username == f"@{user_id}":
        return f"Usuario {user_id}"
    return username

def registrar_transaccion_recursos(tipo: str, admin_id: int, user_id, cantidad: int, universo_id: int, es_todos: bool = False):
    """📝 Registra una transaccion de regalo de recursos en el universo.
    user_id puede ser None cuando es_todos=True (una sola transaccion agregada)."""
    try:
        transacciones = load_json(TRANSACCIONES_RECURSOS_FILE, {"transacciones": []}, universo_id=universo_id)
        
        transaccion = {
            "id": f"regalo_rec_{int(datetime.now().timestamp() * 1000)}",  # ms para evitar colisiones
            "tipo": "regalo_admin",
            "recurso": tipo,
            "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "admin": admin_id,
            "admin_username": AuthSystem.obtener_username(admin_id),
            "usuario": user_id if not es_todos else None,
            "username": obtener_username_display(user_id) if (not es_todos and user_id) else "TODOS",
            "cantidad": cantidad,
            "universo_id": universo_id,
            "es_todos": es_todos
        }
        
        transacciones["transacciones"].insert(0, transaccion)
        
        if len(transacciones["transacciones"]) > 1000:
            transacciones["transacciones"] = transacciones["transacciones"][:1000]
        
        save_json(TRANSACCIONES_RECURSOS_FILE, transacciones, universo_id=universo_id)
    except Exception as e:
        logger.error(f"❌ Error registrando transaccion de recursos: {e}")

def buscar_usuarios_por_nombre(usuarios: list, termino: str) -> list:
    """🔍 Busca usuarios por nombre (insensible a mayusculas)"""
    termino = termino.lower().strip()
    resultados = []
    for uid, nombre in usuarios:
        if termino in nombre.lower() or termino in str(uid):
            resultados.append((uid, nombre))
    return resultados

# ================= 🌌 SELECCION DE UNIVERSO =================

@requiere_admin
async def menu_regalar_recursos(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """⛏️ Menu principal para regalar recursos - PRIMERO SELECCIONAR UNIVERSO"""
    query = update.callback_query
    await safe_answer(query)
    
    universos = obtener_universos_activos()
    
    if not universos:
        await enviar_menu_con_foto(
            update,
            "❌ <b>No hay universos activos</b>\n\nPrimero crea un universo en el panel de administracion global.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_regalos_menu")]],
            "HTML",
            IMAGEN_LOGING
        )
        return ConversationHandler.END
    
    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"⛏️ <b>REGALAR RECURSOS</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"🌌 <b>SELECCIONA EL UNIVERSO</b>\n\n"
        f"Selecciona a que universo quieres regalar los recursos:\n"
    )
    
    keyboard = []
    for universo in universos:
        universo_id = universo.get("id")
        nombre = universo.get("nombre", f"Universo {universo_id}")
        keyboard.append([InlineKeyboardButton(
            f"🌌 {nombre}",
            callback_data=f"admin_recursos_universo_{universo_id}"
        )])
    
    keyboard.append([InlineKeyboardButton("◀️ CANCELAR", callback_data="admin_regalos_menu")])
    
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LOGING)
    
    return SELECCIONAR_UNIVERSO

async def seleccionar_universo_recursos(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🌌 Procesa la seleccion de universo y muestra tipo de recurso"""
    query = update.callback_query
    await safe_answer(query)
    
    data = query.data
    universo_id = int(data.split("_")[3])
    
    context.user_data['recursos_universo_id'] = universo_id
    
    universos = obtener_universos()
    universo_info = next((u for u in universos if u.get("id") == universo_id), None)
    nombre_universo = universo_info.get("nombre", f"Universo {universo_id}") if universo_info else f"Universo {universo_id}"
    
    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"⛏️ <b>REGALAR RECURSOS</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"🌌 <b>Universo seleccionado:</b> {nombre_universo}\n\n"
        f"Selecciona el tipo de recurso:\n\n"
        f"🔩 <b>Metal</b> - Recurso basico para construccion\n"
        f"💎 <b>Cristal</b> - Recurso usado en tecnologia\n"
        f"🧪 <b>Deuterio</b> - Combustible para naves\n"
    )
    
    keyboard = [
        [
            InlineKeyboardButton("🔩 METAL", callback_data="admin_recursos_tipo_metal"),
            InlineKeyboardButton("💎 CRISTAL", callback_data="admin_recursos_tipo_cristal"),
            InlineKeyboardButton("🧪 DEUTERIO", callback_data="admin_recursos_tipo_deuterio")
        ],
        [InlineKeyboardButton("◀️ CAMBIAR UNIVERSO", callback_data="admin_regalar_recursos")]
    ]
    
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LOGING)
    
    return SELECCIONANDO_TIPO

# ================= SELECCIONAR TIPO DE RECURSO =================

async def seleccionar_tipo_recurso(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📝 Selecciona el tipo de recurso y muestra selector de usuarios"""
    query = update.callback_query
    await safe_answer(query)
    
    tipo = query.data.replace("admin_recursos_tipo_", "")
    context.user_data['recursos_tipo'] = tipo
    context.user_data['recursos_config'] = TIPOS_RECURSO.get(tipo, {})
    context.user_data['busqueda_activa'] = False
    context.user_data['pagina_usuarios'] = 0
    universo_id = context.user_data.get('recursos_universo_id')
    
    usuarios = obtener_lista_usuarios_por_universo(universo_id)
    
    if not usuarios:
        universos = obtener_universos()
        universo_info = next((u for u in universos if u.get("id") == universo_id), None)
        nombre_universo = universo_info.get("nombre", f"Universo {universo_id}") if universo_info else f"Universo {universo_id}"
        
        await enviar_menu_con_foto(
            update,
            f"🌀 ──────────────── 🌀\n"
            f"❌ <b>NO HAY USUARIOS</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 {nombre_universo}\n\n"
            f"No hay usuarios registrados en este universo.\n\n"
            f"🌀 ──────────────── 🌀",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_regalar_recursos")]],
            "HTML",
            IMAGEN_LOGING
        )
        return ConversationHandler.END
    
    context.user_data['recursos_usuarios'] = usuarios
    
    return await mostrar_seleccion_usuario_recursos(update, context, pagina=0)

# ================= SELECCIONAR USUARIO (PAGINADO) =================

async def mostrar_seleccion_usuario_recursos(update: Update, context: ContextTypes.DEFAULT_TYPE, pagina: int = 0):
    """👤 Muestra lista paginada de usuarios para seleccionar.
    ✅ Acepta tanto update con callback_query como update con message."""
    universo_id = context.user_data.get('recursos_universo_id')
    usuarios = context.user_data.get('recursos_usuarios', [])
    
    if not usuarios:
        await enviar_menu_con_foto(
            update,
            "❌ <b>No hay usuarios en este universo</b>",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_regalar_recursos")]],
            "HTML",
            IMAGEN_LOGING
        )
        return ConversationHandler.END
    
    universos = obtener_universos()
    universo_info = next((u for u in universos if u.get("id") == universo_id), None)
    nombre_universo = universo_info.get("nombre", f"Universo {universo_id}") if universo_info else f"Universo {universo_id}"
    
    # Aplicar filtro de busqueda si existe
    busqueda = context.user_data.get('busqueda_termino', '')
    if busqueda:
        usuarios = buscar_usuarios_por_nombre(usuarios, busqueda)
        if not usuarios:
            mensaje_busqueda = (
                f"🌀 ──────────────── 🌀\n"
                f"🔍 <b>BUSQUEDA SIN RESULTADOS</b>\n"
                f"🌀 ──────────────── 🌀\n\n"
                f"🌌 {nombre_universo}\n"
                f"No se encontraron usuarios con: '{busqueda}'\n\n"
                f"<i>Intenta con otro termino</i>"
            )
            keyboard = [
                [InlineKeyboardButton("🔍 NUEVA BUSQUEDA", callback_data="admin_recursos_buscar")],
                [InlineKeyboardButton("📋 VER TODOS", callback_data="admin_recursos_limpiar_busqueda")],
                [InlineKeyboardButton("◀️ CANCELAR", callback_data="admin_regalos_menu")]
            ]
            await enviar_menu_con_foto(update, mensaje_busqueda, keyboard, "HTML", IMAGEN_LOGING)
            return SELECCIONANDO_USUARIO
    
    total_usuarios = len(usuarios)
    total_paginas = max(1, (total_usuarios + USUARIOS_POR_PAGINA - 1) // USUARIOS_POR_PAGINA)
    pagina = max(0, min(pagina, total_paginas - 1))
    start = pagina * USUARIOS_POR_PAGINA
    end = min(start + USUARIOS_POR_PAGINA, total_usuarios)
    usuarios_pagina = usuarios[start:end]
    
    config = context.user_data.get('recursos_config', {})
    
    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"⛏️ <b>REGALAR {config.get('icono', '⛏️')} {config.get('nombre', 'RECURSO')}</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"🌌 <b>{nombre_universo}</b>\n\n"
    )
    
    if busqueda:
        mensaje += f"🔍 <b>BUSQUEDA:</b> '{busqueda}'\n"
        mensaje += f"📊 <b>Resultados:</b> {total_usuarios} usuarios\n\n"
    
    mensaje += f"👥 <b>USUARIOS (pagina {pagina+1}/{total_paginas}):</b>\n"
    mensaje += f"────────────────────────\n"
    
    keyboard = []
    for uid, username in usuarios_pagina:
        display_name = username[:25] + ".." if len(username) > 25 else username
        keyboard.append([InlineKeyboardButton(
            f"👤 {display_name}",
            callback_data=f"admin_recursos_user_{uid}"
        )])
    
    nav_buttons = []
    if pagina > 0:
        nav_buttons.append(InlineKeyboardButton("⬅️ ANTERIOR", callback_data=f"admin_recursos_page:{pagina-1}"))
    if pagina < total_paginas - 1:
        nav_buttons.append(InlineKeyboardButton("➡️ SIGUIENTE", callback_data=f"admin_recursos_page:{pagina+1}"))
    if nav_buttons:
        keyboard.append(nav_buttons)
    
    keyboard.append([InlineKeyboardButton("🔍 BUSCAR POR NOMBRE", callback_data="admin_recursos_buscar")])
    
    if busqueda:
        keyboard.append([InlineKeyboardButton("📋 VER TODOS", callback_data="admin_recursos_limpiar_busqueda")])
    
    keyboard.append([InlineKeyboardButton("👥 REGALAR A TODOS", callback_data="admin_recursos_todos")])
    keyboard.append([InlineKeyboardButton("◀️ CANCELAR", callback_data="admin_regalos_menu")])
    
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LOGING)
    
    context.user_data['pagina_usuarios'] = pagina
    return SELECCIONANDO_USUARIO

async def cambiar_pagina_usuarios_recursos(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📄 Cambia de pagina en la lista de usuarios"""
    query = update.callback_query
    await safe_answer(query)
    try:
        pagina = int(query.data.split(':')[1])
    except (IndexError, ValueError):
        pagina = 0
    return await mostrar_seleccion_usuario_recursos(update, context, pagina)

async def iniciar_busqueda_usuarios_recursos(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🔍 Inicia el proceso de busqueda por nombre"""
    query = update.callback_query
    await safe_answer(query)
    
    universo_id = context.user_data.get('recursos_universo_id')
    universos = obtener_universos()
    universo_info = next((u for u in universos if u.get("id") == universo_id), None)
    nombre_universo = universo_info.get("nombre", f"Universo {universo_id}") if universo_info else f"Universo {universo_id}"
    
    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"🔍 <b>BUSCAR USUARIO</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"🌌 {nombre_universo}\n\n"
        f"Escribe el <b>NOMBRE</b> o <b>ID</b> del usuario que deseas buscar:\n\n"
        f"<i>Ejemplos: 'admin', '123456789', 'juan'</i>\n\n"
        f"Escribe /cancelar para cancelar.\n\n"
        f"🌀 ──────────────── 🌀"
    )
    
    keyboard = [[InlineKeyboardButton("◀️ CANCELAR", callback_data="admin_recursos_limpiar_busqueda")]]
    
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LOGING)
    
    return ESPERANDO_BUSQUEDA

async def procesar_busqueda_usuarios_recursos(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📝 Procesa el termino de busqueda.
    ✅ FIX: se elimino el FakeQuery; se pasa el update real a mostrar_seleccion_usuario_recursos
    (enviar_menu_con_foto maneja update.message igual que update.callback_query)."""
    termino = update.message.text.strip()
    
    if len(termino) < 2:
        await update.message.reply_text("❌ El termino de busqueda debe tener al menos 2 caracteres.")
        return ESPERANDO_BUSQUEDA
    
    context.user_data['busqueda_termino'] = termino
    context.user_data['busqueda_activa'] = True
    context.user_data['pagina_usuarios'] = 0
    
    # ✅ Pasamos el update real (de mensaje). mostrar_seleccion_usuario_recursos
    #    ya no asume que update.callback_query existe.
    return await mostrar_seleccion_usuario_recursos(update, context, 0)

async def limpiar_busqueda_usuarios_recursos(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🧹 Limpia la busqueda y muestra todos los usuarios"""
    query = update.callback_query
    await safe_answer(query)
    
    context.user_data.pop('busqueda_termino', None)
    context.user_data['busqueda_activa'] = False
    context.user_data['pagina_usuarios'] = 0
    
    return await mostrar_seleccion_usuario_recursos(update, context, 0)

# ================= SELECCIONAR USUARIO FINAL =================

async def seleccionar_usuario_recurso(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📝 Selecciona usuario y muestra pantalla de cantidad"""
    query = update.callback_query
    await safe_answer(query)
    
    data = query.data
    
    if data == "admin_recursos_todos":
        context.user_data['recursos_todos'] = True
        texto_usuario = "A TODOS los usuarios del universo"
    else:
        try:
            user_id = int(data.split("_")[3])
        except (IndexError, ValueError):
            await safe_answer(query, "❌ Usuario invalido", show_alert=True)
            return SELECCIONANDO_USUARIO
        context.user_data['recursos_user'] = user_id
        context.user_data['recursos_todos'] = False
        username = AuthSystem.obtener_username(user_id)
        texto_usuario = f"@{username}"
    
    config = context.user_data.get('recursos_config', {})
    universo_id = context.user_data.get('recursos_universo_id')
    
    universos = obtener_universos()
    universo_info = next((u for u in universos if u.get("id") == universo_id), None)
    nombre_universo = universo_info.get("nombre", f"Universo {universo_id}") if universo_info else f"Universo {universo_id}"
    
    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"⛏️ <b>REGALAR {config.get('icono', '⛏️')} {config.get('nombre', 'RECURSO')}</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"🌌 <b>Universo:</b> {nombre_universo}\n"
        f"👤 Usuario: {texto_usuario}\n\n"
        f"📝 Escribe la <b>CANTIDAD</b> a regalar:\n"
        f"└─ <i>Ej: 1000</i>\n\n"
        f"🌀 ──────────────── 🌀"
    )
    
    keyboard = [[InlineKeyboardButton("◀️ CANCELAR", callback_data="admin_regalos_menu")]]
    
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LOGING)
    
    return INGRESANDO_CANTIDAD

# ================= INGRESAR CANTIDAD =================

async def ingresar_cantidad_recurso(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📝 Recibe la cantidad y muestra confirmacion"""
    try:
        cantidad = int(update.message.text.strip())
    except ValueError:
        await update.message.reply_text("❌ Por favor, ingresa un numero valido.")
        return INGRESANDO_CANTIDAD
    
    if cantidad <= 0 or cantidad > 1000000000:
        await update.message.reply_text("❌ La cantidad debe ser entre 1 y 1.000.000.000.")
        return INGRESANDO_CANTIDAD
    
    context.user_data['recursos_cantidad'] = cantidad
    config = context.user_data.get('recursos_config', {})
    es_todos = context.user_data.get('recursos_todos', False)
    universo_id = context.user_data.get('recursos_universo_id')
    
    universos = obtener_universos()
    universo_info = next((u for u in universos if u.get("id") == universo_id), None)
    nombre_universo = universo_info.get("nombre", f"Universo {universo_id}") if universo_info else f"Universo {universo_id}"
    
    texto_usuario = "A TODOS los usuarios del universo" if es_todos else "Al usuario seleccionado"
    
    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"⛏️ <b>CONFIRMAR REGALO</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"🌌 <b>Universo:</b> {nombre_universo}\n"
        f"{config.get('icono', '⛏️')} <b>{config.get('nombre', 'RECURSO')}</b>\n"
        f"📦 Cantidad: {abreviar_numero(cantidad)}\n"
        f"👥 {texto_usuario}\n\n"
        f"¿Confirmas?"
    )
    
    keyboard = [
        [
            InlineKeyboardButton("✅ CONFIRMAR", callback_data="admin_recursos_confirmar"),
            InlineKeyboardButton("❌ CANCELAR", callback_data="admin_regalos_menu")
        ]
    ]
    
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LOGING)
    
    return CONFIRMAR_OPERACION

# ================= CONFIRMAR REGALO =================

async def confirmar_regalo_recurso(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """✅ Ejecuta el regalo confirmado en el universo seleccionado"""
    query = update.callback_query
    await safe_answer(query)
    
    tipo = context.user_data.get('recursos_tipo')
    config = context.user_data.get('recursos_config', {})
    cantidad = context.user_data.get('recursos_cantidad', 0)
    es_todos = context.user_data.get('recursos_todos', False)
    universo_id = context.user_data.get('recursos_universo_id')
    admin_id = query.from_user.id
    admin_username = AuthSystem.obtener_username(admin_id)
    
    campo = config.get('campo')
    
    universos = obtener_universos()
    universo_info = next((u for u in universos if u.get("id") == universo_id), None)
    nombre_universo = universo_info.get("nombre", f"Universo {universo_id}") if universo_info else f"Universo {universo_id}"
    
    # 🔥 El mensaje anterior tiene foto → usar edit_message_caption con fallback
    texto_procesando = f"🔄 Procesando regalo en {nombre_universo}..."
    try:
        if query.message and query.message.photo:
            await query.edit_message_caption(caption=texto_procesando, parse_mode="HTML")
        else:
            await query.edit_message_text(text=texto_procesando, parse_mode="HTML")
    except Exception as e:
        logger.warning(f"⚠️ No se pudo editar el mensaje 'Procesando': {e}")
    
    if es_todos:
        usuarios = obtener_todos_usuarios_por_universo(universo_id)
        usuarios_procesados = 0
        cantidad_total = 0
        
        for user_id in usuarios:
            try:
                recursos_data = load_json(RECURSOS_FILE, {}, universo_id=universo_id)
                usuario_recursos = recursos_data.get(str(user_id), {})
                nivel_anterior = usuario_recursos.get(campo, 0)
                usuario_recursos[campo] = nivel_anterior + cantidad
                recursos_data[str(user_id)] = usuario_recursos
                save_json(RECURSOS_FILE, recursos_data, universo_id=universo_id)
                
                usuarios_procesados += 1
                cantidad_total += cantidad
                
                try:
                    await context.bot.send_message(
                        chat_id=user_id,
                        text=(
                            f"🌀 ──────────────── 🌀\n"
                            f"⛏️ <b>¡HAS RECIBIDO {config.get('icono', '⛏️')} {config.get('nombre', 'RECURSO')}!</b>\n"
                            f"🌀 ──────────────── 🌀\n\n"
                            f"🌌 <b>Universo:</b> {nombre_universo}\n"
                            f"{config.get('icono', '⛏️')} Cantidad: +{abreviar_numero(cantidad)}\n"
                            f"📊 Antes: {abreviar_numero(nivel_anterior)}\n"
                            f"📊 Ahora: {abreviar_numero(usuario_recursos.get(campo, 0))}\n\n"
                            f"👑 Admin: {admin_username}\n\n"
                            f"🌀 ──────────────── 🌀"
                        ),
                        parse_mode="HTML"
                    )
                except Exception:
                    pass
                    
            except Exception as e:
                logger.error(f"❌ Error procesando usuario {user_id} en universo {universo_id}: {e}")
        
        # ✅ FIX: registrar UNA sola transaccion para "todos" (antes se registraba N veces)
        if usuarios_procesados > 0:
            registrar_transaccion_recursos(tipo, admin_id, None, cantidad, universo_id, es_todos=True)
        
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"✅ <b>RECURSO REGALADO A TODOS</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 <b>Universo:</b> {nombre_universo}\n"
            f"{config.get('icono', '⛏️')} <b>{config.get('nombre', 'RECURSO')}</b>\n"
            f"📦 Cantidad por usuario: +{abreviar_numero(cantidad)}\n"
            f"👥 Usuarios afectados: {usuarios_procesados}\n"
            f"📊 Total regalado: {abreviar_numero(cantidad_total)}\n\n"
            f"👑 Admin: {admin_username}\n\n"
            f"🌀 ──────────────── 🌀"
        )
        
    else:
        user_id = context.user_data.get('recursos_user')
        
        recursos_data = load_json(RECURSOS_FILE, {}, universo_id=universo_id)
        usuario_recursos = recursos_data.get(str(user_id), {})
        nivel_anterior = usuario_recursos.get(campo, 0)
        usuario_recursos[campo] = nivel_anterior + cantidad
        recursos_data[str(user_id)] = usuario_recursos
        save_json(RECURSOS_FILE, recursos_data, universo_id=universo_id)
        
        registrar_transaccion_recursos(tipo, admin_id, user_id, cantidad, universo_id, es_todos=False)
        
        username = AuthSystem.obtener_username(user_id)
        
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"✅ <b>RECURSO REGALADO</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 <b>Universo:</b> {nombre_universo}\n"
            f"👤 Usuario: {username}\n"
            f"{config.get('icono', '⛏️')} <b>{config.get('nombre', 'RECURSO')}</b>\n"
            f"📦 Cantidad: +{abreviar_numero(cantidad)}\n"
            f"📊 Antes: {abreviar_numero(nivel_anterior)}\n"
            f"📊 Ahora: {abreviar_numero(usuario_recursos.get(campo, 0))}\n\n"
            f"👑 Admin: {admin_username}\n\n"
            f"🌀 ──────────────── 🌀"
        )
        
        try:
            await context.bot.send_message(
                chat_id=user_id,
                text=(
                    f"🌀 ──────────────── 🌀\n"
                    f"⛏️ <b>¡HAS RECIBIDO {config.get('icono', '⛏️')} {config.get('nombre', 'RECURSO')}!</b>\n"
                    f"🌀 ──────────────── 🌀\n\n"
                    f"🌌 <b>Universo:</b> {nombre_universo}\n"
                    f"{config.get('icono', '⛏️')} Cantidad: +{abreviar_numero(cantidad)}\n"
                    f"📊 Antes: {abreviar_numero(nivel_anterior)}\n"
                    f"📊 Ahora: {abreviar_numero(usuario_recursos.get(campo, 0))}\n\n"
                    f"👑 Administrador: {admin_username}\n\n"
                    f"🌀 ──────────────── 🌀"
                ),
                parse_mode="HTML"
            )
        except Exception as e:
            logger.error(f"❌ Error notificando a {user_id} en universo {universo_id}: {e}")
    
    keyboard = [[InlineKeyboardButton("◀️ VOLVER AL PANEL", callback_data="admin_regalos_menu")]]
    
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LOGING)
    
    # Limpiar datos
    _limpiar_user_data_recursos(context)
    
    return ConversationHandler.END

# ================= CANCELAR =================

def _limpiar_user_data_recursos(context):
    """🧹 Limpia todas las claves usadas por el flujo de recursos"""
    keys = ['recursos_tipo', 'recursos_config', 'recursos_user', 'recursos_todos', 'recursos_cantidad',
            'busqueda_termino', 'busqueda_activa', 'pagina_usuarios', 'recursos_universo_id', 'recursos_usuarios']
    for key in keys:
        context.user_data.pop(key, None)

async def cancelar_operacion_recursos(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """❌ Cancela la operacion.
    ✅ FIX: maneja tanto update.callback_query como update.message (antes crasheaba con CommandHandler)."""
    _limpiar_user_data_recursos(context)
    
    keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_regalos_menu")]]
    texto = "❌ Operacion cancelada."
    
    if update.callback_query:
        await safe_answer(update.callback_query)
        try:
            if update.callback_query.message and update.callback_query.message.photo:
                await update.callback_query.edit_message_caption(
                    caption=texto,
                    reply_markup=InlineKeyboardMarkup(keyboard),
                    parse_mode="HTML"
                )
            else:
                await update.callback_query.edit_message_text(
                    text=texto,
                    reply_markup=InlineKeyboardMarkup(keyboard),
                    parse_mode="HTML"
                )
        except Exception as e:
            logger.warning(f"⚠️ No se pudo editar el mensaje de cancelacion: {e}")
            try:
                await enviar_menu_con_foto(update, texto, keyboard, "HTML", IMAGEN_LOGING)
            except Exception as e2:
                logger.error(f"❌ Fallback de cancelacion fallo: {e2}")
    elif update.message:
        try:
            await update.message.reply_text(
                texto,
                reply_markup=InlineKeyboardMarkup(keyboard),
                parse_mode="HTML"
            )
        except Exception as e:
            logger.error(f"❌ Error enviando mensaje de cancelacion: {e}")
    
    return ConversationHandler.END

# ================= CONVERSATION HANDLER =================

def obtener_conversation_handler_recursos():
    """🔄 Retorna el ConversationHandler para regalar recursos multi-universo"""
    return ConversationHandler(
        entry_points=[CallbackQueryHandler(menu_regalar_recursos, pattern="^admin_regalar_recursos$")],
        states={
            SELECCIONAR_UNIVERSO: [
                CallbackQueryHandler(seleccionar_universo_recursos, pattern="^admin_recursos_universo_"),
                # Permite volver a elegir universo si el usuario pulsa "cambiar universo"
                CallbackQueryHandler(menu_regalar_recursos, pattern="^admin_regalar_recursos$"),
            ],
            SELECCIONANDO_TIPO: [
                CallbackQueryHandler(seleccionar_tipo_recurso, pattern="^admin_recursos_tipo_"),
                # ✅ FIX: antes este callback no estaba manejado y rompia la conversacion
                CallbackQueryHandler(menu_regalar_recursos, pattern="^admin_regalar_recursos$"),
            ],
            SELECCIONANDO_USUARIO: [
                CallbackQueryHandler(cambiar_pagina_usuarios_recursos, pattern="^admin_recursos_page:"),
                CallbackQueryHandler(iniciar_busqueda_usuarios_recursos, pattern="^admin_recursos_buscar$"),
                CallbackQueryHandler(limpiar_busqueda_usuarios_recursos, pattern="^admin_recursos_limpiar_busqueda$"),
                CallbackQueryHandler(seleccionar_usuario_recurso, pattern="^admin_recursos_user_"),
                CallbackQueryHandler(seleccionar_usuario_recurso, pattern="^admin_recursos_todos$"),
                CallbackQueryHandler(menu_regalar_recursos, pattern="^admin_regalar_recursos$"),
            ],
            ESPERANDO_BUSQUEDA: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, procesar_busqueda_usuarios_recursos),
                CommandHandler("cancelar", cancelar_operacion_recursos),
                CallbackQueryHandler(limpiar_busqueda_usuarios_recursos, pattern="^admin_recursos_limpiar_busqueda$"),
            ],
            INGRESANDO_CANTIDAD: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, ingresar_cantidad_recurso),
                CommandHandler("cancelar", cancelar_operacion_recursos),
            ],
            CONFIRMAR_OPERACION: [
                CallbackQueryHandler(confirmar_regalo_recurso, pattern="^admin_recursos_confirmar$"),
                CallbackQueryHandler(cancelar_operacion_recursos, pattern="^admin_regalos_menu$"),
            ],
        },
        fallbacks=[
            CommandHandler("cancelar", cancelar_operacion_recursos),
            CallbackQueryHandler(cancelar_operacion_recursos, pattern="^admin_regalos_menu$"),
        ],
        name="admin_recursos",
        persistent=False
    )

# ================= EXPORTAR =================

__all__ = [
    'menu_regalar_recursos',
    'obtener_conversation_handler_recursos',
    'safe_answer',
]
