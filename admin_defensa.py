#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
🛡️ REGALAR DEFENSAS - admin_defensa.py (MULTI-UNIVERSO)
Funciones para administradores: regalar defensas a usuarios en universos específicos
✅ SELECCIÓN DE UNIVERSO (usando auth_system.obtener_universos)
✅ SELECCIÓN DE USUARIO (paginado, búsqueda por nombre)
✅ SELECCIÓN DE DEFENSA (de la lista CONFIG_DEFENSAS)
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

# ================= IMPORTAR CONFIGURACIÓN DE DEFENSAS =================
try:
    from defensa import CONFIG_DEFENSAS, obtener_defensas, guardar_defensas
except ImportError:
    # Fallback por si no se puede importar
    CONFIG_DEFENSAS = {}
    def obtener_defensas(user_id, universo_id): return {}
    def guardar_defensas(user_id, defensas, universo_id): return True

# ================= CONSTANTES =================
TRANSACCIONES_DEFENSA_FILE = "transacciones_defensa.json"
USUARIOS_POR_PAGINA = 10

# Estados para ConversationHandler
SELECCIONAR_UNIVERSO, SELECCIONANDO_USUARIO, SELECCIONANDO_DEFENSA, INGRESANDO_CANTIDAD, CONFIRMAR_OPERACION, ESPERANDO_BUSQUEDA = range(40, 46)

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

def registrar_transaccion_defensa(
    admin_id: int,
    user_id: int,
    defensa_id: str,
    cantidad: int,
    universo_id: int,
    es_todos: bool = False
):
    """📝 Registra la transacción en el archivo de historial"""
    try:
        transacciones = load_json(TRANSACCIONES_DEFENSA_FILE, {"transacciones": []}, universo_id=universo_id)
        transaccion = {
            "id": f"defensa_{int(datetime.now().timestamp())}",
            "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "admin": admin_id,
            "admin_username": AuthSystem.obtener_username(admin_id),
            "usuario": user_id if not es_todos else None,
            "username": obtener_username_display(user_id) if not es_todos else "TODOS",
            "defensa": defensa_id,
            "cantidad": cantidad,
            "universo_id": universo_id,
            "es_todos": es_todos
        }
        transacciones["transacciones"].insert(0, transaccion)
        if len(transacciones["transacciones"]) > 1000:
            transacciones["transacciones"] = transacciones["transacciones"][:1000]
        save_json(TRANSACCIONES_DEFENSA_FILE, transacciones, universo_id=universo_id)
    except Exception as e:
        logger.error(f"Error registrando transacción de defensa: {e}")

def buscar_usuarios_por_nombre(usuarios: list, termino: str) -> list:
    termino = termino.lower().strip()
    return [(uid, nombre) for uid, nombre in usuarios if termino in nombre.lower() or termino in str(uid)]

# ================= MENÚ PRINCIPAL (ADMIN) =================

@requiere_admin
async def menu_regalar_defensa(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🛡️ Menú principal para regalar defensas - SELECCIONAR UNIVERSO"""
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
        f"🛡️ <b>REGALAR DEFENSAS</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"🌌 <b>SELECCIONA EL UNIVERSO</b>\n\n"
        f"Selecciona el universo donde quieres regalar las defensas:\n"
    )
    
    keyboard = []
    for universo in universos:
        universo_id = universo.get("id")
        nombre = universo.get("nombre", f"Universo {universo_id}")
        keyboard.append([InlineKeyboardButton(
            f"🌌 {nombre}",
            callback_data=f"admin_defensa_universo_{universo_id}"
        )])
    
    keyboard.append([InlineKeyboardButton("◀️ CANCELAR", callback_data="admin_regalos_menu")])
    
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LOGING)
    return SELECCIONAR_UNIVERSO

# ================= SELECCIONAR UNIVERSO =================

async def seleccionar_universo_defensa(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    universo_id = int(query.data.split("_")[-1])
    context.user_data['defensa_universo_id'] = universo_id
    
    # Obtener nombre del universo
    universos = obtener_universos()
    universo_info = next((u for u in universos if u.get("id") == universo_id), None)
    nombre_universo = universo_info.get("nombre", f"Universo {universo_id}") if universo_info else f"Universo {universo_id}"
    context.user_data['defensa_nombre_universo'] = nombre_universo
    
    # Obtener usuarios
    usuarios = obtener_lista_usuarios_por_universo(universo_id)
    if not usuarios:
        await enviar_menu_con_foto(
            update,
            f"❌ No hay usuarios en {nombre_universo}",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_regalar_defensa")]],
            "HTML",
            IMAGEN_LOGING
        )
        return ConversationHandler.END
    
    context.user_data['defensa_usuarios'] = usuarios
    context.user_data['pagina_usuarios'] = 0
    context.user_data['busqueda_termino'] = ""
    
    return await mostrar_seleccion_usuario(update, context, 0)

# ================= SELECCIONAR USUARIO (PAGINADO) =================

async def mostrar_seleccion_usuario(update: Update, context: ContextTypes.DEFAULT_TYPE, pagina: int):
    query = update.callback_query
    
    universo_id = context.user_data.get('defensa_universo_id')
    nombre_universo = context.user_data.get('defensa_nombre_universo', f"Universo {universo_id}")
    usuarios = context.user_data.get('defensa_usuarios', [])
    busqueda = context.user_data.get('busqueda_termino', '')
    
    if busqueda:
        usuarios = buscar_usuarios_por_nombre(usuarios, busqueda)
        if not usuarios:
            await enviar_menu_con_foto(
                update,
                f"🔍 No se encontraron usuarios con '{busqueda}' en {nombre_universo}.",
                [
                    [InlineKeyboardButton("🔍 NUEVA BÚSQUEDA", callback_data="admin_defensa_buscar")],
                    [InlineKeyboardButton("📋 VER TODOS", callback_data="admin_defensa_limpiar_busqueda")],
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
        f"🛡️ <b>REGALAR DEFENSA</b>\n"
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
            callback_data=f"admin_defensa_user_{uid}"
        )])
    
    # Navegación
    nav = []
    if pagina > 0:
        nav.append(InlineKeyboardButton("⬅️", callback_data=f"admin_defensa_page:{pagina-1}"))
    nav.append(InlineKeyboardButton(f"{pagina+1}/{total_paginas}", callback_data="noop"))
    if pagina < total_paginas - 1:
        nav.append(InlineKeyboardButton("➡️", callback_data=f"admin_defensa_page:{pagina+1}"))
    if nav:
        keyboard.append(nav)
    
    keyboard.append([InlineKeyboardButton("🔍 BUSCAR POR NOMBRE", callback_data="admin_defensa_buscar")])
    if busqueda:
        keyboard.append([InlineKeyboardButton("📋 VER TODOS", callback_data="admin_defensa_limpiar_busqueda")])
    keyboard.append([InlineKeyboardButton("👥 REGALAR A TODOS", callback_data="admin_defensa_todos")])
    keyboard.append([InlineKeyboardButton("◀️ CANCELAR", callback_data="admin_regalos_menu")])
    
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LOGING)
    return SELECCIONANDO_USUARIO

async def cambiar_pagina_usuarios_defensa(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    pagina = int(query.data.split(':')[1])
    return await mostrar_seleccion_usuario(update, context, pagina)

async def iniciar_busqueda_defensa(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    mensaje = (
        "🔍 <b>BUSCAR USUARIO</b>\n\n"
        "Escribe el <b>NOMBRE</b> o <b>ID</b> del usuario:\n"
        "(Ej: admin, 123456789)\n\n"
        "Escribe /cancelar para cancelar."
    )
    keyboard = [[InlineKeyboardButton("◀️ CANCELAR", callback_data="admin_defensa_limpiar_busqueda")]]
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LOGING)
    return ESPERANDO_BUSQUEDA

async def procesar_busqueda_defensa(update: Update, context: ContextTypes.DEFAULT_TYPE):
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

async def limpiar_busqueda_defensa(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    context.user_data.pop('busqueda_termino', None)
    context.user_data['pagina_usuarios'] = 0
    return await mostrar_seleccion_usuario(update, context, 0)

# ================= SELECCIONAR USUARIO FINAL =================

async def seleccionar_usuario_defensa(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    
    if data == "admin_defensa_todos":
        context.user_data['defensa_todos'] = True
        texto_usuario = "A TODOS los usuarios"
    else:
        user_id = int(data.split("_")[-1])
        context.user_data['defensa_user'] = user_id
        context.user_data['defensa_todos'] = False
        texto_usuario = f"@{obtener_username_display(user_id)}"
    
    context.user_data['defensa_texto_usuario'] = texto_usuario
    
    # Mostrar lista de defensas
    return await mostrar_seleccion_defensa(update, context)

# ================= SELECCIONAR DEFENSA =================

async def mostrar_seleccion_defensa(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    universo_id = context.user_data.get('defensa_universo_id')
    nombre_universo = context.user_data.get('defensa_nombre_universo', f"Universo {universo_id}")
    texto_usuario = context.user_data.get('defensa_texto_usuario', "Usuario")
    es_todos = context.user_data.get('defensa_todos', False)
    
    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"🛡️ <b>SELECCIONA DEFENSA</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"🌌 <b>{nombre_universo}</b>\n"
        f"👤 <b>{texto_usuario}</b>\n\n"
        f"📋 <b>Selecciona la defensa a regalar:</b>\n"
    )
    
    keyboard = []
    # Agrupar por tipo (ligera, media, pesada, escudo, misil)
    for def_id, cfg in CONFIG_DEFENSAS.items():
        icono = cfg.get("icono", "🛡️")
        nombre = cfg.get("nombre", def_id)
        keyboard.append([InlineKeyboardButton(
            f"{icono} {nombre}",
            callback_data=f"admin_defensa_tipo_{def_id}"
        )])
    
    keyboard.append([InlineKeyboardButton("◀️ CAMBIAR USUARIO", callback_data="admin_regalar_defensa")])
    keyboard.append([InlineKeyboardButton("◀️ CANCELAR", callback_data="admin_regalos_menu")])
    
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LOGING)
    return SELECCIONANDO_DEFENSA

# ================= SELECCIONAR TIPO DE DEFENSA =================

async def seleccionar_defensa(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    def_id = query.data.replace("admin_defensa_tipo_", "")
    context.user_data['defensa_id'] = def_id
    config = CONFIG_DEFENSAS.get(def_id, {})
    nombre = config.get("nombre", def_id)
    context.user_data['defensa_nombre'] = nombre
    
    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"🛡️ <b>REGALAR {nombre}</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"🌌 Universo: {context.user_data.get('defensa_nombre_universo')}\n"
        f"👤 {context.user_data.get('defensa_texto_usuario')}\n\n"
        f"📝 Escribe la <b>CANTIDAD</b> a regalar:\n"
        f"<i>Ejemplo: 100</i>\n\n"
        f"🌀 ──────────────── 🌀"
    )
    keyboard = [[InlineKeyboardButton("◀️ CANCELAR", callback_data="admin_defensa_limpiar_defensa")]]
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LOGING)
    return INGRESANDO_CANTIDAD

async def limpiar_seleccion_defensa(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    # Volver a selección de defensa
    return await mostrar_seleccion_defensa(update, context)

# ================= INGRESAR CANTIDAD =================

async def ingresar_cantidad_defensa(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        cantidad = int(update.message.text.strip())
    except ValueError:
        await update.message.reply_text("❌ Ingresa un número entero válido.")
        return INGRESANDO_CANTIDAD
    
    if cantidad <= 0 or cantidad > 1000000:
        await update.message.reply_text("❌ La cantidad debe estar entre 1 y 1.000.000.")
        return INGRESANDO_CANTIDAD
    
    context.user_data['defensa_cantidad'] = cantidad
    
    # Mostrar confirmación
    user_id = context.user_data.get('defensa_user')
    es_todos = context.user_data.get('defensa_todos', False)
    def_id = context.user_data.get('defensa_id')
    nombre = context.user_data.get('defensa_nombre', def_id)
    universo_id = context.user_data.get('defensa_universo_id')
    nombre_universo = context.user_data.get('defensa_nombre_universo', f"Universo {universo_id}")
    texto_usuario = context.user_data.get('defensa_texto_usuario', "Usuario")
    
    if es_todos:
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"🛡️ <b>CONFIRMAR REGALO</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 <b>{nombre_universo}</b>\n"
            f"👥 <b>{texto_usuario}</b>\n\n"
            f"🛡️ <b>{nombre}</b>\n"
            f"📦 Cantidad: <b>{cantidad}</b>\n\n"
            f"⚠️ Se regalará a <b>TODOS</b> los usuarios.\n\n"
            f"¿Confirmas?"
        )
    else:
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"🛡️ <b>CONFIRMAR REGALO</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 <b>{nombre_universo}</b>\n"
            f"👤 <b>{texto_usuario}</b>\n\n"
            f"🛡️ <b>{nombre}</b>\n"
            f"📦 Cantidad: <b>{cantidad}</b>\n\n"
            f"¿Confirmas?"
        )
    
    keyboard = [
        [
            InlineKeyboardButton("✅ CONFIRMAR", callback_data="admin_defensa_confirmar"),
            InlineKeyboardButton("❌ CANCELAR", callback_data="admin_defensa_limpiar_defensa")
        ]
    ]
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LOGING)
    return CONFIRMAR_OPERACION

# ================= CONFIRMAR OPERACIÓN =================

async def confirmar_defensa(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    admin_id = query.from_user.id
    admin_username = AuthSystem.obtener_username(admin_id)
    universo_id = context.user_data.get('defensa_universo_id')
    nombre_universo = context.user_data.get('defensa_nombre_universo', f"Universo {universo_id}")
    def_id = context.user_data.get('defensa_id')
    nombre = context.user_data.get('defensa_nombre', def_id)
    cantidad = context.user_data.get('defensa_cantidad')
    es_todos = context.user_data.get('defensa_todos', False)
    user_id = context.user_data.get('defensa_user')
    texto_usuario = context.user_data.get('defensa_texto_usuario', "Usuario")
    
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
                defensas = obtener_defensas(uid, universo_id)
                defensas[def_id] = defensas.get(def_id, 0) + cantidad
                guardar_defensas(uid, defensas, universo_id)
                procesados += 1
                registrar_transaccion_defensa(
                    admin_id, uid, def_id, cantidad, universo_id, es_todos=True
                )
                try:
                    await context.bot.send_message(
                        chat_id=uid,
                        text=(
                            f"🌀 ──────────────── 🌀\n"
                            f"🛡️ <b>¡DEFENSAS RECIBIDAS!</b>\n"
                            f"🌀 ──────────────── 🌀\n\n"
                            f"🌌 <b>Universo:</b> {nombre_universo}\n"
                            f"🛡️ <b>{nombre}</b>\n"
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
            f"✅ <b>DEFENSAS REGALADAS A TODOS</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 <b>{nombre_universo}</b>\n"
            f"🛡️ <b>{nombre}</b>\n"
            f"📦 Cantidad por usuario: <b>{cantidad}</b>\n"
            f"👥 Usuarios afectados: {procesados}\n\n"
            f"👑 Admin: {admin_username}\n\n"
            f"🌀 ──────────────── 🌀"
        )
    else:
        # Un solo usuario
        defensas = obtener_defensas(user_id, universo_id)
        defensas[def_id] = defensas.get(def_id, 0) + cantidad
        guardar_defensas(user_id, defensas, universo_id)
        
        registrar_transaccion_defensa(
            admin_id, user_id, def_id, cantidad, universo_id, es_todos=False
        )
        
        username = obtener_username_display(user_id)
        mensaje_final = (
            f"🌀 ──────────────── 🌀\n"
            f"✅ <b>DEFENSAS REGALADAS</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 <b>{nombre_universo}</b>\n"
            f"👤 Usuario: {username}\n"
            f"🛡️ <b>{nombre}</b>\n"
            f"📦 Cantidad: +{cantidad}\n\n"
            f"👑 Admin: {admin_username}\n\n"
            f"🌀 ──────────────── 🌀"
        )
        try:
            await context.bot.send_message(
                chat_id=user_id,
                text=(
                    f"🌀 ──────────────── 🌀\n"
                    f"🛡️ <b>¡DEFENSAS RECIBIDAS!</b>\n"
                    f"🌀 ──────────────── 🌀\n\n"
                    f"🌌 <b>Universo:</b> {nombre_universo}\n"
                    f"🛡️ <b>{nombre}</b>\n"
                    f"📦 Cantidad: +{cantidad}\n\n"
                    f"👑 Admin: {admin_username}\n\n"
                    f"🌀 ──────────────── 🌀"
                ),
                parse_mode="HTML"
            )
        except:
            pass
    
    keyboard = [[InlineKeyboardButton("◀️ VOLVER AL PANEL", callback_data="admin_regalos_menu")]]
    # Reemplazar mensaje de proceso por el resultado con foto
    await enviar_menu_con_foto(update, mensaje_final, keyboard, "HTML", IMAGEN_LOGING)
    
    # Limpiar datos
    keys = ['defensa_universo_id', 'defensa_nombre_universo', 'defensa_usuarios', 'pagina_usuarios',
            'busqueda_termino', 'defensa_user', 'defensa_todos', 'defensa_texto_usuario',
            'defensa_id', 'defensa_nombre', 'defensa_cantidad']
    for k in keys:
        context.user_data.pop(k, None)
    
    return ConversationHandler.END

# ================= CANCELAR OPERACIÓN =================

async def cancelar_operacion_defensa(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    keys = ['defensa_universo_id', 'defensa_nombre_universo', 'defensa_usuarios', 'pagina_usuarios',
            'busqueda_termino', 'defensa_user', 'defensa_todos', 'defensa_texto_usuario',
            'defensa_id', 'defensa_nombre', 'defensa_cantidad']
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

def obtener_conversation_handler_defensa():
    return ConversationHandler(
        entry_points=[CallbackQueryHandler(menu_regalar_defensa, pattern="^admin_regalar_defensa$")],
        states={
            SELECCIONAR_UNIVERSO: [
                CallbackQueryHandler(seleccionar_universo_defensa, pattern="^admin_defensa_universo_")
            ],
            SELECCIONANDO_USUARIO: [
                CallbackQueryHandler(cambiar_pagina_usuarios_defensa, pattern="^admin_defensa_page:"),
                CallbackQueryHandler(iniciar_busqueda_defensa, pattern="^admin_defensa_buscar$"),
                CallbackQueryHandler(limpiar_busqueda_defensa, pattern="^admin_defensa_limpiar_busqueda$"),
                CallbackQueryHandler(seleccionar_usuario_defensa, pattern="^admin_defensa_user_"),
                CallbackQueryHandler(seleccionar_usuario_defensa, pattern="^admin_defensa_todos$"),
            ],
            ESPERANDO_BUSQUEDA: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, procesar_busqueda_defensa),
                CommandHandler("cancelar", lambda u,c: ConversationHandler.END)
            ],
            SELECCIONANDO_DEFENSA: [
                CallbackQueryHandler(seleccionar_defensa, pattern="^admin_defensa_tipo_"),
                CallbackQueryHandler(limpiar_seleccion_defensa, pattern="^admin_defensa_limpiar_defensa$"),
            ],
            INGRESANDO_CANTIDAD: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, ingresar_cantidad_defensa),
            ],
            CONFIRMAR_OPERACION: [
                CallbackQueryHandler(confirmar_defensa, pattern="^admin_defensa_confirmar$"),
                CallbackQueryHandler(cancelar_operacion_defensa, pattern="^admin_defensa_limpiar_defensa$"),
                CallbackQueryHandler(cancelar_operacion_defensa, pattern="^admin_regalos_menu$"),
            ],
        },
        fallbacks=[
            CommandHandler("cancelar", cancelar_operacion_defensa),
            CallbackQueryHandler(cancelar_operacion_defensa, pattern="^admin_regalos_menu$")
        ],
        name="admin_defensa",
        persistent=False
    )

# ================= EXPORTAR =================

__all__ = [
    'menu_regalar_defensa',
    'obtener_conversation_handler_defensa'
]
