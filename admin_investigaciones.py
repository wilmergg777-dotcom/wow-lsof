#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
🔬 REGALAR/MODIFICAR NIVEL DE INVESTIGACIONES - admin_investigaciones.py (MULTI-UNIVERSO)
Funciones para administradores: asignar niveles de investigaciones a usuarios
✅ SELECCIÓN DE UNIVERSO (usando auth_system.obtener_universos)
✅ SELECCIÓN DE USUARIO (paginado, búsqueda por nombre)
✅ SELECCIÓN DE INVESTIGACIÓN (de la lista INVESTIGACIONES)
✅ INGRESO DE NUEVO NIVEL (con validación de máximo)
✅ REGALAR A UN USUARIO O A TODOS
✅ REGISTRO DE TRANSACCIONES en archivo separado
📸 MODIFICADO: Todos los menús muestran imagen loging.jpg
🔧 CORREGIDO: Separadores ajustados a 20 caracteres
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

# ================= IMPORTAR CONFIGURACIÓN DE INVESTIGACIONES =================
try:
    from investigaciones import INVESTIGACIONES, obtener_datos_investigacion, guardar_investigacion
except ImportError:
    # Fallback por si no se puede importar
    INVESTIGACIONES = {}
    def obtener_datos_investigacion(user_id, universo_id): return {"investigaciones": {}}
    def guardar_investigacion(user_id, investigaciones, cola, universo_id): return True

# ================= CONSTANTES =================
TRANSACCIONES_INVESTIGACION_FILE = "transacciones_investigacion.json"
USUARIOS_POR_PAGINA = 10

# Estados para ConversationHandler
SELECCIONAR_UNIVERSO, SELECCIONANDO_USUARIO, SELECCIONANDO_INVESTIGACION, INGRESANDO_NIVEL, CONFIRMAR_OPERACION, ESPERANDO_BUSQUEDA = range(50, 56)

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

def obtener_nivel_investigacion(user_id: int, tipo: str, universo_id: int) -> int:
    """🔬 Obtiene el nivel actual de una investigación para un usuario en un universo"""
    datos = obtener_datos_investigacion(user_id, universo_id)
    return datos["investigaciones"].get(tipo, 0)

def guardar_nivel_investigacion(user_id: int, tipo: str, nuevo_nivel: int, universo_id: int) -> bool:
    """💾 Guarda el nuevo nivel de la investigación en el universo"""
    datos = obtener_datos_investigacion(user_id, universo_id)
    datos["investigaciones"][tipo] = nuevo_nivel
    return guardar_investigacion(user_id, datos["investigaciones"], None, universo_id)

def registrar_transaccion_investigacion(
    admin_id: int,
    user_id: int,
    tipo: str,
    nivel_anterior: int,
    nuevo_nivel: int,
    universo_id: int,
    es_todos: bool = False
):
    """📝 Registra la transacción en el archivo de historial"""
    try:
        transacciones = load_json(TRANSACCIONES_INVESTIGACION_FILE, {"transacciones": []}, universo_id=universo_id)
        transaccion = {
            "id": f"inv_{int(datetime.now().timestamp())}",
            "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "admin": admin_id,
            "admin_username": AuthSystem.obtener_username(admin_id),
            "usuario": user_id if not es_todos else None,
            "username": obtener_username_display(user_id) if not es_todos else "TODOS",
            "tipo_investigacion": tipo,
            "nivel_anterior": nivel_anterior,
            "nuevo_nivel": nuevo_nivel,
            "universo_id": universo_id,
            "es_todos": es_todos
        }
        transacciones["transacciones"].insert(0, transaccion)
        if len(transacciones["transacciones"]) > 1000:
            transacciones["transacciones"] = transacciones["transacciones"][:1000]
        save_json(TRANSACCIONES_INVESTIGACION_FILE, transacciones, universo_id=universo_id)
    except Exception as e:
        logger.error(f"Error registrando transacción de investigación: {e}")

def buscar_usuarios_por_nombre(usuarios: list, termino: str) -> list:
    termino = termino.lower().strip()
    return [(uid, nombre) for uid, nombre in usuarios if termino in nombre.lower() or termino in str(uid)]

# ================= MENÚ PRINCIPAL (ADMIN) =================

@requiere_admin
async def menu_regalar_investigacion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🔬 Menú principal para regalar/modificar niveles de investigación - SELECCIONAR UNIVERSO"""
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
        f"🔬 <b>REGALAR/MODIFICAR NIVEL DE INVESTIGACIÓN</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"🌌 <b>SELECCIONA EL UNIVERSO</b>\n\n"
        f"Selecciona el universo donde quieres modificar las investigaciones:\n"
    )
    
    keyboard = []
    for universo in universos:
        universo_id = universo.get("id")
        nombre = universo.get("nombre", f"Universo {universo_id}")
        keyboard.append([InlineKeyboardButton(
            f"🌌 {nombre}",
            callback_data=f"admin_investigacion_universo_{universo_id}"
        )])
    
    keyboard.append([InlineKeyboardButton("◀️ CANCELAR", callback_data="admin_regalos_menu")])
    
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LOGING)
    return SELECCIONAR_UNIVERSO

# ================= SELECCIONAR UNIVERSO =================

async def seleccionar_universo_investigacion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    universo_id = int(query.data.split("_")[-1])
    context.user_data['inv_universo_id'] = universo_id
    
    # Obtener nombre del universo
    universos = obtener_universos()
    universo_info = next((u for u in universos if u.get("id") == universo_id), None)
    nombre_universo = universo_info.get("nombre", f"Universo {universo_id}") if universo_info else f"Universo {universo_id}"
    context.user_data['inv_nombre_universo'] = nombre_universo
    
    # Obtener usuarios
    usuarios = obtener_lista_usuarios_por_universo(universo_id)
    if not usuarios:
        await enviar_menu_con_foto(
            update,
            f"❌ No hay usuarios en {nombre_universo}",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_regalar_investigacion")]],
            "HTML",
            IMAGEN_LOGING
        )
        return ConversationHandler.END
    
    context.user_data['inv_usuarios'] = usuarios
    context.user_data['pagina_usuarios'] = 0
    context.user_data['busqueda_termino'] = ""
    
    return await mostrar_seleccion_usuario(update, context, 0)

# ================= SELECCIONAR USUARIO (PAGINADO) =================

async def mostrar_seleccion_usuario(update: Update, context: ContextTypes.DEFAULT_TYPE, pagina: int):
    query = update.callback_query
    
    universo_id = context.user_data.get('inv_universo_id')
    nombre_universo = context.user_data.get('inv_nombre_universo', f"Universo {universo_id}")
    usuarios = context.user_data.get('inv_usuarios', [])
    busqueda = context.user_data.get('busqueda_termino', '')
    
    if busqueda:
        usuarios = buscar_usuarios_por_nombre(usuarios, busqueda)
        if not usuarios:
            await enviar_menu_con_foto(
                update,
                f"🔍 No se encontraron usuarios con '{busqueda}' en {nombre_universo}.",
                [
                    [InlineKeyboardButton("🔍 NUEVA BÚSQUEDA", callback_data="admin_investigacion_buscar")],
                    [InlineKeyboardButton("📋 VER TODOS", callback_data="admin_investigacion_limpiar_busqueda")],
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
        f"🔬 <b>MODIFICAR INVESTIGACIÓN</b>\n"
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
            callback_data=f"admin_investigacion_user_{uid}"
        )])
    
    # Navegación
    nav = []
    if pagina > 0:
        nav.append(InlineKeyboardButton("⬅️", callback_data=f"admin_investigacion_page:{pagina-1}"))
    nav.append(InlineKeyboardButton(f"{pagina+1}/{total_paginas}", callback_data="noop"))
    if pagina < total_paginas - 1:
        nav.append(InlineKeyboardButton("➡️", callback_data=f"admin_investigacion_page:{pagina+1}"))
    if nav:
        keyboard.append(nav)
    
    keyboard.append([InlineKeyboardButton("🔍 BUSCAR POR NOMBRE", callback_data="admin_investigacion_buscar")])
    if busqueda:
        keyboard.append([InlineKeyboardButton("📋 VER TODOS", callback_data="admin_investigacion_limpiar_busqueda")])
    keyboard.append([InlineKeyboardButton("👥 MODIFICAR A TODOS", callback_data="admin_investigacion_todos")])
    keyboard.append([InlineKeyboardButton("◀️ CANCELAR", callback_data="admin_regalos_menu")])
    
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LOGING)
    return SELECCIONANDO_USUARIO

async def cambiar_pagina_usuarios_inv(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    pagina = int(query.data.split(':')[1])
    return await mostrar_seleccion_usuario(update, context, pagina)

async def iniciar_busqueda_inv(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    mensaje = (
        "🔍 <b>BUSCAR USUARIO</b>\n\n"
        "Escribe el <b>NOMBRE</b> o <b>ID</b> del usuario:\n"
        "(Ej: admin, 123456789)\n\n"
        "Escribe /cancelar para cancelar."
    )
    keyboard = [[InlineKeyboardButton("◀️ CANCELAR", callback_data="admin_investigacion_limpiar_busqueda")]]
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LOGING)
    return ESPERANDO_BUSQUEDA

async def procesar_busqueda_inv(update: Update, context: ContextTypes.DEFAULT_TYPE):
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

async def limpiar_busqueda_inv(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    context.user_data.pop('busqueda_termino', None)
    context.user_data['pagina_usuarios'] = 0
    return await mostrar_seleccion_usuario(update, context, 0)

# ================= SELECCIONAR USUARIO FINAL =================

async def seleccionar_usuario_inv(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    
    if data == "admin_investigacion_todos":
        context.user_data['inv_todos'] = True
        texto_usuario = "A TODOS los usuarios"
    else:
        user_id = int(data.split("_")[-1])
        context.user_data['inv_user'] = user_id
        context.user_data['inv_todos'] = False
        texto_usuario = f"@{obtener_username_display(user_id)}"
    
    context.user_data['inv_texto_usuario'] = texto_usuario
    
    # Mostrar lista de investigaciones
    return await mostrar_seleccion_investigacion(update, context)

# ================= SELECCIONAR INVESTIGACIÓN =================

async def mostrar_seleccion_investigacion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    universo_id = context.user_data.get('inv_universo_id')
    nombre_universo = context.user_data.get('inv_nombre_universo', f"Universo {universo_id}")
    texto_usuario = context.user_data.get('inv_texto_usuario', "Usuario")
    es_todos = context.user_data.get('inv_todos', False)
    
    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"🔬 <b>SELECCIONA INVESTIGACIÓN</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"🌌 <b>{nombre_universo}</b>\n"
        f"👤 <b>{texto_usuario}</b>\n\n"
        f"📋 <b>Selecciona la investigación a modificar:</b>\n"
    )
    
    keyboard = []
    for key, cfg in INVESTIGACIONES.items():
        icono = cfg.get("icono", "🔬")
        nombre = cfg.get("nombre", key)
        keyboard.append([InlineKeyboardButton(
            f"{icono} {nombre}",
            callback_data=f"admin_investigacion_tipo_{key}"
        )])
    
    keyboard.append([InlineKeyboardButton("◀️ CAMBIAR USUARIO", callback_data="admin_regalar_investigacion")])
    keyboard.append([InlineKeyboardButton("◀️ CANCELAR", callback_data="admin_regalos_menu")])
    
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LOGING)
    return SELECCIONANDO_INVESTIGACION

# ================= SELECCIONAR TIPO DE INVESTIGACIÓN =================

async def seleccionar_tipo_investigacion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    tipo = query.data.replace("admin_investigacion_tipo_", "")
    context.user_data['inv_tipo'] = tipo
    config = INVESTIGACIONES.get(tipo, {})
    nombre = config.get("nombre", tipo)
    max_nivel = config.get("max_nivel", 20)
    context.user_data['inv_nombre'] = nombre
    context.user_data['inv_max_nivel'] = max_nivel
    
    # Si es "todos", pedir nivel directamente
    if context.user_data.get('inv_todos', False):
        await enviar_menu_con_foto(
            update,
            f"🌀 ──────────────── 🌀\n"
            f"🔬 <b>MODIFICAR {nombre}</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 Universo: {context.user_data.get('inv_nombre_universo')}\n"
            f"👥 A todos los usuarios\n\n"
            f"📝 Escribe el <b>NUEVO NIVEL</b> (0-{max_nivel}):\n\n"
            f"<i>Este nivel se asignará a TODOS los usuarios.</i>\n\n"
            f"🌀 ──────────────── 🌀",
            [[InlineKeyboardButton("◀️ CANCELAR", callback_data="admin_investigacion_limpiar_tipo")]],
            "HTML",
            IMAGEN_LOGING
        )
        return INGRESANDO_NIVEL
    
    # Para un solo usuario, mostrar nivel actual
    user_id = context.user_data.get('inv_user')
    universo_id = context.user_data.get('inv_universo_id')
    nivel_actual = obtener_nivel_investigacion(user_id, tipo, universo_id)
    context.user_data['inv_nivel_actual'] = nivel_actual
    
    await enviar_menu_con_foto(
        update,
        f"🌀 ──────────────── 🌀\n"
        f"🔬 <b>MODIFICAR {nombre}</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"👤 Usuario: {context.user_data.get('inv_texto_usuario')}\n"
        f"📊 Nivel actual: {nivel_actual}\n"
        f"📈 Nivel máximo: {max_nivel}\n\n"
        f"📝 Escribe el <b>NUEVO NIVEL</b> (0-{max_nivel}):\n"
        f"<i>0 = eliminar investigación</i>\n\n"
        f"🌀 ──────────────── 🌀",
        [[InlineKeyboardButton("◀️ CANCELAR", callback_data="admin_investigacion_limpiar_tipo")]],
        "HTML",
        IMAGEN_LOGING
    )
    return INGRESANDO_NIVEL

async def limpiar_seleccion_tipo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    # Volver a selección de investigación
    return await mostrar_seleccion_investigacion(update, context)

# ================= INGRESAR NIVEL =================

async def ingresar_nivel_investigacion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        nuevo_nivel = int(update.message.text.strip())
    except ValueError:
        await update.message.reply_text("❌ Ingresa un número entero válido.")
        return INGRESANDO_NIVEL
    
    max_nivel = context.user_data.get('inv_max_nivel', 20)
    if nuevo_nivel < 0 or nuevo_nivel > max_nivel:
        await update.message.reply_text(f"❌ El nivel debe estar entre 0 y {max_nivel}.")
        return INGRESANDO_NIVEL
    
    context.user_data['inv_nuevo_nivel'] = nuevo_nivel
    
    # Mostrar confirmación
    user_id = context.user_data.get('inv_user')
    es_todos = context.user_data.get('inv_todos', False)
    tipo = context.user_data.get('inv_tipo')
    nombre = context.user_data.get('inv_nombre', tipo)
    nivel_anterior = context.user_data.get('inv_nivel_actual', 0) if not es_todos else None
    universo_id = context.user_data.get('inv_universo_id')
    nombre_universo = context.user_data.get('inv_nombre_universo', f"Universo {universo_id}")
    texto_usuario = context.user_data.get('inv_texto_usuario', "Usuario")
    
    if es_todos:
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"🔬 <b>CONFIRMAR MODIFICACIÓN</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 <b>{nombre_universo}</b>\n"
            f"👥 <b>{texto_usuario}</b>\n\n"
            f"{INVESTIGACIONES[tipo].get('icono', '🔬')} <b>{nombre}</b>\n"
            f"📈 Nuevo nivel: <b>{nuevo_nivel}</b>\n\n"
            f"⚠️ Se asignará a <b>TODOS</b> los usuarios.\n\n"
            f"¿Confirmas?"
        )
    else:
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"🔬 <b>CONFIRMAR MODIFICACIÓN</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 <b>{nombre_universo}</b>\n"
            f"👤 <b>{texto_usuario}</b>\n\n"
            f"{INVESTIGACIONES[tipo].get('icono', '🔬')} <b>{nombre}</b>\n"
            f"📊 Nivel actual: {nivel_anterior}\n"
            f"📈 Nuevo nivel: <b>{nuevo_nivel}</b>\n\n"
            f"¿Confirmas?"
        )
    
    keyboard = [
        [
            InlineKeyboardButton("✅ CONFIRMAR", callback_data="admin_investigacion_confirmar"),
            InlineKeyboardButton("❌ CANCELAR", callback_data="admin_investigacion_limpiar_tipo")
        ]
    ]
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LOGING)
    return CONFIRMAR_OPERACION

# ================= CONFIRMAR OPERACIÓN =================

async def confirmar_investigacion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    admin_id = query.from_user.id
    admin_username = AuthSystem.obtener_username(admin_id)
    universo_id = context.user_data.get('inv_universo_id')
    nombre_universo = context.user_data.get('inv_nombre_universo', f"Universo {universo_id}")
    tipo = context.user_data.get('inv_tipo')
    nombre = context.user_data.get('inv_nombre', tipo)
    nuevo_nivel = context.user_data.get('inv_nuevo_nivel')
    es_todos = context.user_data.get('inv_todos', False)
    user_id = context.user_data.get('inv_user')
    texto_usuario = context.user_data.get('inv_texto_usuario', "Usuario")
    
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
                nivel_anterior = obtener_nivel_investigacion(uid, tipo, universo_id)
                if guardar_nivel_investigacion(uid, tipo, nuevo_nivel, universo_id):
                    procesados += 1
                    registrar_transaccion_investigacion(
                        admin_id, uid, tipo, nivel_anterior, nuevo_nivel, universo_id, es_todos=True
                    )
                    try:
                        await context.bot.send_message(
                            chat_id=uid,
                            text=(
                                f"🌀 ──────────────── 🌀\n"
                                f"🔬 <b>¡INVESTIGACIÓN MODIFICADA!</b>\n"
                                f"🌀 ──────────────── 🌀\n\n"
                                f"🌌 <b>Universo:</b> {nombre_universo}\n"
                                f"{INVESTIGACIONES[tipo].get('icono', '🔬')} <b>{nombre}</b>\n"
                                f"📊 Nivel anterior: {nivel_anterior}\n"
                                f"📈 Nuevo nivel: <b>{nuevo_nivel}</b>\n\n"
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
            f"✅ <b>INVESTIGACIÓN MODIFICADA A TODOS</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 <b>{nombre_universo}</b>\n"
            f"{INVESTIGACIONES[tipo].get('icono', '🔬')} <b>{nombre}</b>\n"
            f"📈 Nuevo nivel: <b>{nuevo_nivel}</b>\n"
            f"👥 Usuarios afectados: {procesados}\n\n"
            f"👑 Admin: {admin_username}\n\n"
            f"🌀 ──────────────── 🌀"
        )
    else:
        # Un solo usuario
        nivel_anterior = obtener_nivel_investigacion(user_id, tipo, universo_id)
        if guardar_nivel_investigacion(user_id, tipo, nuevo_nivel, universo_id):
            registrar_transaccion_investigacion(
                admin_id, user_id, tipo, nivel_anterior, nuevo_nivel, universo_id, es_todos=False
            )
            username = obtener_username_display(user_id)
            mensaje_final = (
                f"🌀 ──────────────── 🌀\n"
                f"✅ <b>INVESTIGACIÓN MODIFICADA</b>\n"
                f"🌀 ──────────────── 🌀\n\n"
                f"🌌 <b>{nombre_universo}</b>\n"
                f"👤 Usuario: {username}\n"
                f"{INVESTIGACIONES[tipo].get('icono', '🔬')} <b>{nombre}</b>\n"
                f"📊 Nivel anterior: {nivel_anterior}\n"
                f"📈 Nuevo nivel: <b>{nuevo_nivel}</b>\n\n"
                f"👑 Admin: {admin_username}\n\n"
                f"🌀 ──────────────── 🌀"
            )
            try:
                await context.bot.send_message(
                    chat_id=user_id,
                    text=(
                        f"🌀 ──────────────── 🌀\n"
                        f"🔬 <b>¡INVESTIGACIÓN MODIFICADA!</b>\n"
                        f"🌀 ──────────────── 🌀\n\n"
                        f"🌌 <b>Universo:</b> {nombre_universo}\n"
                        f"{INVESTIGACIONES[tipo].get('icono', '🔬')} <b>{nombre}</b>\n"
                        f"📊 Nivel anterior: {nivel_anterior}\n"
                        f"📈 Nuevo nivel: <b>{nuevo_nivel}</b>\n\n"
                        f"👑 Admin: {admin_username}\n\n"
                        f"🌀 ──────────────── 🌀"
                    ),
                    parse_mode="HTML"
                )
            except:
                pass
        else:
            await enviar_menu_con_foto(
                update,
                "❌ Error al guardar el nivel.",
                [[InlineKeyboardButton("◀️ REINTENTAR", callback_data="admin_investigacion_limpiar_tipo")]],
                "HTML",
                IMAGEN_LOGING
            )
            return
    
    keyboard = [[InlineKeyboardButton("◀️ VOLVER AL PANEL", callback_data="admin_regalos_menu")]]
    await enviar_menu_con_foto(update, mensaje_final, keyboard, "HTML", IMAGEN_LOGING)
    
    # Limpiar datos
    keys = ['inv_universo_id', 'inv_nombre_universo', 'inv_usuarios', 'pagina_usuarios',
            'busqueda_termino', 'inv_user', 'inv_todos', 'inv_texto_usuario',
            'inv_tipo', 'inv_nombre', 'inv_max_nivel', 'inv_nivel_actual', 'inv_nuevo_nivel']
    for k in keys:
        context.user_data.pop(k, None)
    
    return ConversationHandler.END

# ================= CANCELAR OPERACIÓN =================

async def cancelar_operacion_inv(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    keys = ['inv_universo_id', 'inv_nombre_universo', 'inv_usuarios', 'pagina_usuarios',
            'busqueda_termino', 'inv_user', 'inv_todos', 'inv_texto_usuario',
            'inv_tipo', 'inv_nombre', 'inv_max_nivel', 'inv_nivel_actual', 'inv_nuevo_nivel']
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

def obtener_conversation_handler_investigaciones():
    return ConversationHandler(
        entry_points=[CallbackQueryHandler(menu_regalar_investigacion, pattern="^admin_regalar_investigacion$")],
        states={
            SELECCIONAR_UNIVERSO: [
                CallbackQueryHandler(seleccionar_universo_investigacion, pattern="^admin_investigacion_universo_")
            ],
            SELECCIONANDO_USUARIO: [
                CallbackQueryHandler(cambiar_pagina_usuarios_inv, pattern="^admin_investigacion_page:"),
                CallbackQueryHandler(iniciar_busqueda_inv, pattern="^admin_investigacion_buscar$"),
                CallbackQueryHandler(limpiar_busqueda_inv, pattern="^admin_investigacion_limpiar_busqueda$"),
                CallbackQueryHandler(seleccionar_usuario_inv, pattern="^admin_investigacion_user_"),
                CallbackQueryHandler(seleccionar_usuario_inv, pattern="^admin_investigacion_todos$"),
            ],
            ESPERANDO_BUSQUEDA: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, procesar_busqueda_inv),
                CommandHandler("cancelar", lambda u,c: ConversationHandler.END)
            ],
            SELECCIONANDO_INVESTIGACION: [
                CallbackQueryHandler(seleccionar_tipo_investigacion, pattern="^admin_investigacion_tipo_"),
                CallbackQueryHandler(limpiar_seleccion_tipo, pattern="^admin_investigacion_limpiar_tipo$"),
            ],
            INGRESANDO_NIVEL: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, ingresar_nivel_investigacion),
            ],
            CONFIRMAR_OPERACION: [
                CallbackQueryHandler(confirmar_investigacion, pattern="^admin_investigacion_confirmar$"),
                CallbackQueryHandler(cancelar_operacion_inv, pattern="^admin_investigacion_limpiar_tipo$"),
                CallbackQueryHandler(cancelar_operacion_inv, pattern="^admin_regalos_menu$"),
            ],
        },
        fallbacks=[
            CommandHandler("cancelar", cancelar_operacion_inv),
            CallbackQueryHandler(cancelar_operacion_inv, pattern="^admin_regalos_menu$")
        ],
        name="admin_investigaciones",
        persistent=False
    )

# ================= EXPORTAR =================

__all__ = [
    'menu_regalar_investigacion',
    'obtener_conversation_handler_investigaciones'
]
