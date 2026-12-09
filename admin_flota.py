#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
🚀 REGALAR NAVES - admin_flota.py (MULTI-UNIVERSO)
Funciones para administradores: regalar naves a usuarios en universos específicos
✅ SELECCIÓN DE UNIVERSO (usando auth_system.obtener_universos)
✅ SELECCIÓN DE USUARIO (paginado, búsqueda por nombre)
✅ SELECCIÓN DE NAVE (de la lista CONFIG_NAVES)
✅ INGRESO DE CANTIDAD (con validación)
✅ REGALAR A UN USUARIO O A TODOS
✅ REGISTRO DE TRANSACCIONES en archivo separado
📸 MODIFICADO: Todos los menús muestran imagen loging.jpg
🔧 CORREGIDO: Separadores ajustados a 20 caracteres
🔧 CORREGIDO: edit_message_text sobre mensaje con foto → ahora detecta y usa edit_message_caption
"""

import os
from pathlib import Path
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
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

# ================= IMPORTAR CONFIGURACIÓN DE NAVES =================
try:
    from flota import CONFIG_NAVES, obtener_flota, guardar_flota
except ImportError:
    # Fallback por si no se puede importar
    CONFIG_NAVES = {}
    def obtener_flota(user_id, universo_id): return {}
    def guardar_flota(user_id, flota, universo_id): return True

# ================= CONSTANTES =================
TRANSACCIONES_FLOTA_FILE = "transacciones_flota.json"
USUARIOS_POR_PAGINA = 10

# Estados para ConversationHandler
SELECCIONAR_UNIVERSO, SELECCIONANDO_USUARIO, SELECCIONANDO_NAVE, INGRESANDO_CANTIDAD, CONFIRMAR_OPERACION, ESPERANDO_BUSQUEDA = range(30, 36)

# ================= FUNCIONES AUXILIARES =================

def obtener_universos_activos() -> list:
    """🌌 Obtiene lista de universos activos"""
    universos = obtener_universos()
    return [u for u in universos if u.get("activo", True)]

def obtener_lista_usuarios_por_universo(universo_id: int) -> list:
    """👥 Obtiene lista de usuarios registrados en un universo"""
    usuarios_data = load_json("usuarios.json", {}, universo_id=universo_id)
    resultado = []
    for uid_str, data in usuarios_data.items():
        uid = int(uid_str)
        username = data.get("username", f"Usuario {uid}")
        resultado.append((uid, username))
    return resultado

def obtener_todos_usuarios_por_universo(universo_id: int) -> list:
    """👥 Obtiene lista de IDs de usuarios registrados en un universo"""
    usuarios_data = load_json("usuarios.json", {}, universo_id=universo_id)
    return [int(uid) for uid in usuarios_data.keys()]

def obtener_username_display(user_id: int) -> str:
    username = AuthSystem.obtener_username(user_id)
    if not username or username == f"@{user_id}":
        return f"Usuario {user_id}"
    return username

def registrar_transaccion_flota(
    admin_id: int,
    user_id: int,
    nave_id: str,
    cantidad: int,
    universo_id: int,
    es_todos: bool = False
):
    """📝 Registra la transacción en el archivo de historial"""
    try:
        transacciones = load_json(TRANSACCIONES_FLOTA_FILE, {"transacciones": []}, universo_id=universo_id)
        transaccion = {
            "id": f"flota_{int(datetime.now().timestamp())}",
            "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "admin": admin_id,
            "admin_username": AuthSystem.obtener_username(admin_id),
            "usuario": user_id if not es_todos else None,
            "username": obtener_username_display(user_id) if not es_todos else "TODOS",
            "nave": nave_id,
            "cantidad": cantidad,
            "universo_id": universo_id,
            "es_todos": es_todos
        }
        transacciones["transacciones"].insert(0, transaccion)
        if len(transacciones["transacciones"]) > 1000:
            transacciones["transacciones"] = transacciones["transacciones"][:1000]
        save_json(TRANSACCIONES_FLOTA_FILE, transacciones, universo_id=universo_id)
    except Exception as e:
        logger.error(f"Error registrando transacción de flota: {e}")

def buscar_usuarios_por_nombre(usuarios: list, termino: str) -> list:
    termino = termino.lower().strip()
    return [(uid, nombre) for uid, nombre in usuarios if termino in nombre.lower() or termino in str(uid)]

# ================= MENÚ PRINCIPAL (ADMIN) =================

@requiere_admin
async def menu_regalar_flota(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🚀 Menú principal para regalar naves - SELECCIONAR UNIVERSO"""
    query = update.callback_query
    await query.answer()
    
    universos = obtener_universos_activos()
    if not universos:
        await enviar_menu_con_foto(
            update,
            "❌ <b>No hay universos activos</b>",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_regalos_menu")]],
            "HTML",
            IMAGEN_LOGING
        )
        return
    
    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"🚀 <b>REGALAR NAVES</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"🌌 <b>SELECCIONA EL UNIVERSO</b>\n\n"
        f"Selecciona el universo donde quieres regalar las naves:\n"
    )
    
    keyboard = []
    for universo in universos:
        universo_id = universo.get("id")
        nombre = universo.get("nombre", f"Universo {universo_id}")
        keyboard.append([InlineKeyboardButton(
            f"🌌 {nombre}",
            callback_data=f"admin_flota_universo_{universo_id}"
        )])
    
    keyboard.append([InlineKeyboardButton("◀️ CANCELAR", callback_data="admin_regalos_menu")])
    
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LOGING)
    return SELECCIONAR_UNIVERSO

# ================= SELECCIONAR UNIVERSO =================

async def seleccionar_universo_flota(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    universo_id = int(query.data.split("_")[-1])
    context.user_data['flota_universo_id'] = universo_id
    
    # Obtener nombre del universo
    universos = obtener_universos()
    universo_info = next((u for u in universos if u.get("id") == universo_id), None)
    nombre_universo = universo_info.get("nombre", f"Universo {universo_id}") if universo_info else f"Universo {universo_id}"
    context.user_data['flota_nombre_universo'] = nombre_universo
    
    # Obtener usuarios
    usuarios = obtener_lista_usuarios_por_universo(universo_id)
    if not usuarios:
        await enviar_menu_con_foto(
            update,
            f"❌ No hay usuarios en {nombre_universo}",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_regalar_flota")]],
            "HTML",
            IMAGEN_LOGING
        )
        return ConversationHandler.END
    
    context.user_data['flota_usuarios'] = usuarios
    context.user_data['pagina_usuarios'] = 0
    context.user_data['busqueda_termino'] = ""
    
    return await mostrar_seleccion_usuario(update, context, 0)

# ================= SELECCIONAR USUARIO (PAGINADO) =================

async def mostrar_seleccion_usuario(update: Update, context: ContextTypes.DEFAULT_TYPE, pagina: int):
    query = update.callback_query
    
    universo_id = context.user_data.get('flota_universo_id')
    nombre_universo = context.user_data.get('flota_nombre_universo', f"Universo {universo_id}")
    usuarios = context.user_data.get('flota_usuarios', [])
    busqueda = context.user_data.get('busqueda_termino', '')
    
    if busqueda:
        usuarios = buscar_usuarios_por_nombre(usuarios, busqueda)
        if not usuarios:
            await enviar_menu_con_foto(
                update,
                f"🔍 No se encontraron usuarios con '{busqueda}' en {nombre_universo}.",
                [
                    [InlineKeyboardButton("🔍 NUEVA BÚSQUEDA", callback_data="admin_flota_buscar")],
                    [InlineKeyboardButton("📋 VER TODOS", callback_data="admin_flota_limpiar_busqueda")],
                    [InlineKeyboardButton("◀️ CANCELAR", callback_data="admin_regalos_menu")]
                ],
                "HTML",
                IMAGEN_LOGING
            )
            return SELECCIONANDO_USUARIO
    
    total = len(usuarios)
    total_paginas = max(1, (total + USUARIOS_POR_PAGINA - 1) // USUARIOS_POR_PAGINA)
    pagina = max(0, min(pagina, total_paginas - 1))
    start = pagina * USUARIOS_POR_PAGINA
    end = min(start + USUARIOS_POR_PAGINA, total)
    usuarios_pagina = usuarios[start:end]
    
    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"🚀 <b>REGALAR NAVE</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"🌌 <b>{nombre_universo}</b>\n"
    )
    if busqueda:
        mensaje += f"🔍 <b>BÚSQUEDA:</b> '{busqueda}' ({total} resultados)\n\n"
    mensaje += f"👥 <b>USUARIOS (pág {pagina+1}/{total_paginas}):</b>\n"
    mensaje += f"────────────────────────\n"
    
    keyboard = []
    for uid, username in usuarios_pagina:
        keyboard.append([InlineKeyboardButton(
            f"👤 {username[:30]}",
            callback_data=f"admin_flota_user_{uid}"
        )])
    
    # Navegación
    nav = []
    if pagina > 0:
        nav.append(InlineKeyboardButton("⬅️", callback_data=f"admin_flota_page:{pagina-1}"))
    nav.append(InlineKeyboardButton(f"{pagina+1}/{total_paginas}", callback_data="noop"))
    if pagina < total_paginas - 1:
        nav.append(InlineKeyboardButton("➡️", callback_data=f"admin_flota_page:{pagina+1}"))
    if nav:
        keyboard.append(nav)
    
    keyboard.append([InlineKeyboardButton("🔍 BUSCAR POR NOMBRE", callback_data="admin_flota_buscar")])
    if busqueda:
        keyboard.append([InlineKeyboardButton("📋 VER TODOS", callback_data="admin_flota_limpiar_busqueda")])
    keyboard.append([InlineKeyboardButton("👥 REGALAR A TODOS", callback_data="admin_flota_todos")])
    keyboard.append([InlineKeyboardButton("◀️ CANCELAR", callback_data="admin_regalos_menu")])
    
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LOGING)
    return SELECCIONANDO_USUARIO

async def cambiar_pagina_usuarios_flota(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    pagina = int(query.data.split(':')[1])
    return await mostrar_seleccion_usuario(update, context, pagina)

async def iniciar_busqueda_flota(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    mensaje = (
        "🔍 <b>BUSCAR USUARIO</b>\n\n"
        "Escribe el <b>NOMBRE</b> o <b>ID</b> del usuario:\n"
        "(Ej: admin, 123456789)\n\n"
        "Escribe /cancelar para cancelar."
    )
    keyboard = [[InlineKeyboardButton("◀️ CANCELAR", callback_data="admin_flota_limpiar_busqueda")]]
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LOGING)
    return ESPERANDO_BUSQUEDA

async def procesar_busqueda_flota(update: Update, context: ContextTypes.DEFAULT_TYPE):
    termino = update.message.text.strip()
    if len(termino) < 2:
        await update.message.reply_text("❌ Mínimo 2 caracteres.")
        return ESPERANDO_BUSQUEDA
    context.user_data['busqueda_termino'] = termino
    context.user_data['pagina_usuarios'] = 0
    # Simular callback
    class FakeQuery:
        def __init__(self, message, from_user):
            self.message = message
            self.from_user = from_user
        async def answer(self): pass
        async def edit_message_text(self, text, reply_markup, parse_mode):
            await self.message.reply_text(text, reply_markup=reply_markup, parse_mode=parse_mode)
    fake = FakeQuery(update.message, update.message.from_user)
    return await mostrar_seleccion_usuario(fake, context, 0)

async def limpiar_busqueda_flota(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    context.user_data.pop('busqueda_termino', None)
    context.user_data['pagina_usuarios'] = 0
    return await mostrar_seleccion_usuario(update, context, 0)

# ================= SELECCIONAR USUARIO FINAL =================

async def seleccionar_usuario_flota(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    
    if data == "admin_flota_todos":
        context.user_data['flota_todos'] = True
        texto_usuario = "A TODOS los usuarios"
    else:
        user_id = int(data.split("_")[-1])
        context.user_data['flota_user'] = user_id
        context.user_data['flota_todos'] = False
        texto_usuario = f"@{obtener_username_display(user_id)}"
    
    context.user_data['flota_texto_usuario'] = texto_usuario
    
    # Mostrar lista de naves
    return await mostrar_seleccion_nave(update, context)

# ================= SELECCIONAR NAVE =================

async def mostrar_seleccion_nave(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    universo_id = context.user_data.get('flota_universo_id')
    nombre_universo = context.user_data.get('flota_nombre_universo', f"Universo {universo_id}")
    texto_usuario = context.user_data.get('flota_texto_usuario', "Usuario")
    es_todos = context.user_data.get('flota_todos', False)
    
    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"🚀 <b>SELECCIONA NAVE</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"🌌 <b>{nombre_universo}</b>\n"
        f"👤 <b>{texto_usuario}</b>\n\n"
        f"📋 <b>Selecciona la nave a regalar:</b>\n"
    )
    
    keyboard = []
    for nave_id, cfg in CONFIG_NAVES.items():
        icono = cfg.get("icono", "🚀")
        nombre = cfg.get("nombre", nave_id)
        keyboard.append([InlineKeyboardButton(
            f"{icono} {nombre}",
            callback_data=f"admin_flota_nave_{nave_id}"
        )])
    
    keyboard.append([InlineKeyboardButton("◀️ CAMBIAR USUARIO", callback_data="admin_regalar_flota")])
    keyboard.append([InlineKeyboardButton("◀️ CANCELAR", callback_data="admin_regalos_menu")])
    
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LOGING)
    return SELECCIONANDO_NAVE

# ================= SELECCIONAR TIPO DE NAVE =================

async def seleccionar_nave_flota(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    nave_id = query.data.replace("admin_flota_nave_", "")
    context.user_data['flota_nave'] = nave_id
    config = CONFIG_NAVES.get(nave_id, {})
    nombre = config.get("nombre", nave_id)
    context.user_data['flota_nombre'] = nombre
    
    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"🚀 <b>REGALAR {nombre}</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"🌌 Universo: {context.user_data.get('flota_nombre_universo')}\n"
        f"👤 {context.user_data.get('flota_texto_usuario')}\n\n"
        f"📝 Escribe la <b>CANTIDAD</b> a regalar:\n"
        f"<i>Ejemplo: 100</i>\n\n"
        f"🌀 ──────────────── 🌀"
    )
    keyboard = [[InlineKeyboardButton("◀️ CANCELAR", callback_data="admin_flota_limpiar_nave")]]
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LOGING)
    return INGRESANDO_CANTIDAD

async def limpiar_seleccion_nave(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    # Volver a selección de nave
    return await mostrar_seleccion_nave(update, context)

# ================= INGRESAR CANTIDAD =================

async def ingresar_cantidad_flota(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        cantidad = int(update.message.text.strip())
    except ValueError:
        await update.message.reply_text("❌ Ingresa un número entero válido.")
        return INGRESANDO_CANTIDAD
    
    if cantidad <= 0 or cantidad > 1000000:
        await update.message.reply_text("❌ La cantidad debe estar entre 1 y 1.000.000.")
        return INGRESANDO_CANTIDAD
    
    context.user_data['flota_cantidad'] = cantidad
    
    # Mostrar confirmación
    user_id = context.user_data.get('flota_user')
    es_todos = context.user_data.get('flota_todos', False)
    nave_id = context.user_data.get('flota_nave')
    nombre = context.user_data.get('flota_nombre', nave_id)
    universo_id = context.user_data.get('flota_universo_id')
    nombre_universo = context.user_data.get('flota_nombre_universo', f"Universo {universo_id}")
    texto_usuario = context.user_data.get('flota_texto_usuario', "Usuario")
    
    if es_todos:
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"🚀 <b>CONFIRMAR REGALO</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 <b>{nombre_universo}</b>\n"
            f"👥 <b>{texto_usuario}</b>\n\n"
            f"🚀 <b>{nombre}</b>\n"
            f"📦 Cantidad: <b>{cantidad}</b>\n\n"
            f"⚠️ Se regalará a <b>TODOS</b> los usuarios.\n\n"
            f"¿Confirmas?"
        )
    else:
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"🚀 <b>CONFIRMAR REGALO</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 <b>{nombre_universo}</b>\n"
            f"👤 <b>{texto_usuario}</b>\n\n"
            f"🚀 <b>{nombre}</b>\n"
            f"📦 Cantidad: <b>{cantidad}</b>\n\n"
            f"¿Confirmas?"
        )
    
    keyboard = [
        [
            InlineKeyboardButton("✅ CONFIRMAR", callback_data="admin_flota_confirmar"),
            InlineKeyboardButton("❌ CANCELAR", callback_data="admin_flota_limpiar_nave")
        ]
    ]
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LOGING)
    return CONFIRMAR_OPERACION

# ================= CONFIRMAR OPERACIÓN =================

async def confirmar_flota(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    admin_id = query.from_user.id
    admin_username = AuthSystem.obtener_username(admin_id)
    universo_id = context.user_data.get('flota_universo_id')
    nombre_universo = context.user_data.get('flota_nombre_universo', f"Universo {universo_id}")
    nave_id = context.user_data.get('flota_nave')
    nombre = context.user_data.get('flota_nombre', nave_id)
    cantidad = context.user_data.get('flota_cantidad')
    es_todos = context.user_data.get('flota_todos', False)
    user_id = context.user_data.get('flota_user')
    texto_usuario = context.user_data.get('flota_texto_usuario', "Usuario")
    
    # 🔥 CORREGIDO: el mensaje anterior tiene foto → usar edit_message_caption con fallback
    texto_procesando = f"🔄 Procesando en {nombre_universo}..."
    try:
        if query.message and query.message.photo:
            await query.edit_message_caption(caption=texto_procesando, parse_mode="HTML")
        else:
            await query.edit_message_text(texto_procesando, parse_mode="HTML")
    except Exception as e:
        logger.warning(f"⚠️ No se pudo editar el mensaje 'Procesando': {e}")
    
    if es_todos:
        usuarios = obtener_todos_usuarios_por_universo(universo_id)
        procesados = 0
        for uid in usuarios:
            try:
                flota = obtener_flota(uid, universo_id)
                flota[nave_id] = flota.get(nave_id, 0) + cantidad
                guardar_flota(uid, flota, universo_id)
                procesados += 1
                registrar_transaccion_flota(
                    admin_id, uid, nave_id, cantidad, universo_id, es_todos=True
                )
                try:
                    await context.bot.send_message(
                        chat_id=uid,
                        text=(
                            f"🌀 ──────────────── 🌀\n"
                            f"🚀 <b>¡NAVES RECIBIDAS!</b>\n"
                            f"🌀 ──────────────── 🌀\n\n"
                            f"🌌 <b>Universo:</b> {nombre_universo}\n"
                            f"🚀 <b>{nombre}</b>\n"
                            f"📦 Cantidad: +{cantidad}\n\n"
                            f"👑 Admin: {admin_username}\n\n"
                            f"🌀 ──────────────── 🌀"
                        ),
                        parse_mode="HTML"
                    )
                except:
                    pass
            except Exception as e:
                logger.error(f"Error con usuario {uid}: {e}")
        
        mensaje_final = (
            f"🌀 ──────────────── 🌀\n"
            f"✅ <b>NAVES REGALADAS A TODOS</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 <b>{nombre_universo}</b>\n"
            f"🚀 <b>{nombre}</b>\n"
            f"📦 Cantidad por usuario: <b>{cantidad}</b>\n"
            f"👥 Usuarios afectados: {procesados}\n\n"
            f"👑 Admin: {admin_username}\n\n"
            f"🌀 ──────────────── 🌀"
        )
    else:
        # Un solo usuario
        flota = obtener_flota(user_id, universo_id)
        flota[nave_id] = flota.get(nave_id, 0) + cantidad
        guardar_flota(user_id, flota, universo_id)
        
        registrar_transaccion_flota(
            admin_id, user_id, nave_id, cantidad, universo_id, es_todos=False
        )
        
        username = obtener_username_display(user_id)
        mensaje_final = (
            f"🌀 ──────────────── 🌀\n"
            f"✅ <b>NAVES REGALADAS</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 <b>{nombre_universo}</b>\n"
            f"👤 Usuario: {username}\n"
            f"🚀 <b>{nombre}</b>\n"
            f"📦 Cantidad: +{cantidad}\n\n"
            f"👑 Admin: {admin_username}\n\n"
            f"🌀 ──────────────── 🌀"
        )
        try:
            await context.bot.send_message(
                chat_id=user_id,
                text=(
                    f"🌀 ──────────────── 🌀\n"
                    f"🚀 <b>¡NAVES RECIBIDAS!</b>\n"
                    f"🌀 ──────────────── 🌀\n\n"
                    f"🌌 <b>Universo:</b> {nombre_universo}\n"
                    f"🚀 <b>{nombre}</b>\n"
                    f"📦 Cantidad: +{cantidad}\n\n"
                    f"👑 Admin: {admin_username}\n\n"
                    f"🌀 ──────────────── 🌀"
                ),
                parse_mode="HTML"
            )
        except:
            pass
    
    keyboard = [[InlineKeyboardButton("◀️ VOLVER AL PANEL", callback_data="admin_regalos_menu")]]
    await enviar_menu_con_foto(update, mensaje_final, keyboard, "HTML", IMAGEN_LOGING)
    
    # Limpiar datos
    keys = ['flota_universo_id', 'flota_nombre_universo', 'flota_usuarios', 'pagina_usuarios',
            'busqueda_termino', 'flota_user', 'flota_todos', 'flota_texto_usuario',
            'flota_nave', 'flota_nombre', 'flota_cantidad']
    for k in keys:
        context.user_data.pop(k, None)
    
    return ConversationHandler.END

# ================= CANCELAR OPERACIÓN =================

async def cancelar_operacion_flota(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    keys = ['flota_universo_id', 'flota_nombre_universo', 'flota_usuarios', 'pagina_usuarios',
            'busqueda_termino', 'flota_user', 'flota_todos', 'flota_texto_usuario',
            'flota_nave', 'flota_nombre', 'flota_cantidad']
    for k in keys:
        context.user_data.pop(k, None)
    await enviar_menu_con_foto(
        update,
        "❌ Operación cancelada.",
        [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_regalos_menu")]],
        "HTML",
        IMAGEN_LOGING
    )
    return ConversationHandler.END

# ================= CONVERSATION HANDLER =================

def obtener_conversation_handler_flota():
    return ConversationHandler(
        entry_points=[CallbackQueryHandler(menu_regalar_flota, pattern="^admin_regalar_flota$")],
        states={
            SELECCIONAR_UNIVERSO: [
                CallbackQueryHandler(seleccionar_universo_flota, pattern="^admin_flota_universo_")
            ],
            SELECCIONANDO_USUARIO: [
                CallbackQueryHandler(cambiar_pagina_usuarios_flota, pattern="^admin_flota_page:"),
                CallbackQueryHandler(iniciar_busqueda_flota, pattern="^admin_flota_buscar$"),
                CallbackQueryHandler(limpiar_busqueda_flota, pattern="^admin_flota_limpiar_busqueda$"),
                CallbackQueryHandler(seleccionar_usuario_flota, pattern="^admin_flota_user_"),
                CallbackQueryHandler(seleccionar_usuario_flota, pattern="^admin_flota_todos$"),
            ],
            ESPERANDO_BUSQUEDA: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, procesar_busqueda_flota),
                CommandHandler("cancelar", lambda u,c: ConversationHandler.END)
            ],
            SELECCIONANDO_NAVE: [
                CallbackQueryHandler(seleccionar_nave_flota, pattern="^admin_flota_nave_"),
                CallbackQueryHandler(limpiar_seleccion_nave, pattern="^admin_flota_limpiar_nave$"),
            ],
            INGRESANDO_CANTIDAD: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, ingresar_cantidad_flota),
            ],
            CONFIRMAR_OPERACION: [
                CallbackQueryHandler(confirmar_flota, pattern="^admin_flota_confirmar$"),
                CallbackQueryHandler(cancelar_operacion_flota, pattern="^admin_flota_limpiar_nave$"),
                CallbackQueryHandler(cancelar_operacion_flota, pattern="^admin_regalos_menu$"),
            ],
        },
        fallbacks=[
            CommandHandler("cancelar", cancelar_operacion_flota),
            CallbackQueryHandler(cancelar_operacion_flota, pattern="^admin_regalos_menu$")
        ],
        name="admin_flota",
        persistent=False
    )

# ================= EXPORTAR =================

__all__ = [
    'menu_regalar_flota',
    'obtener_conversation_handler_flota'
]
