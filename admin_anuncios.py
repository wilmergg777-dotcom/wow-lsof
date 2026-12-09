#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
📢 SISTEMA DE ANUNCIOS MULTI-UNIVERSO - admin_anuncios.py
Permite a los administradores enviar anuncios a usuarios de uno o todos los universos
🔔 Al crear un anuncio, se envía notificación al grupo (tópico "anuncios") y se fija el mensaje.
"""

import os
import asyncio
import html
from pathlib import Path
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, ConversationHandler, CommandHandler, MessageHandler, filters, CallbackQueryHandler
from telegram.error import TelegramError

from log_config import setup_module_logger
logger = setup_module_logger(__name__)

from database import load_json, save_json, set_current_universo, get_current_universo, clear_current_universo
from utils import abreviar_numero
from auth_system import obtener_universos, obtener_username, enviar_menu_con_foto

# ========== RUTA DE LA IMAGEN ==========
BASE_DIR = Path(__file__).resolve().parent
IMAGEN_LOGING = os.path.join(BASE_DIR, "themas", "loging.jpg")

# ========== 📢 IMPORTAR NOTIFICACIONES ==========
from notificaciones_config import enviar_notificacion, obtener_grupo_id

# Constantes
DATA_DIR = "data"
AUTHORIZED_USERS_FILE = os.path.join(DATA_DIR, "authorized_users.json")
USUARIOS_BASE = "usuarios.json"  # Archivo base, se usará con universo_id

# ================= ESTADOS PARA CONVERSATION HANDLER =================
SELECCIONAR_ALCANCE = 1
ESCRIBIENDO_ANUNCIO = 2
INGRESAR_ANUNCIO = 2  # Alias para compatibilidad

# ================= FUNCIONES AUXILIARES =================

def obtener_todos_usuarios_autorizados() -> list:
    """Obtiene lista de todos los usuarios autorizados globalmente"""
    return load_json(AUTHORIZED_USERS_FILE) or []

def obtener_usuarios_por_universo(universo_id: int) -> list:
    """
    🌌 Obtiene lista de usuarios registrados en un universo específico.
    Retorna lista vacía si no hay usuarios o hay error.
    """
    try:
        usuarios_data = load_json(USUARIOS_BASE, {}, universo_id=universo_id)
        if not usuarios_data:
            logger.info(f"📭 No hay usuarios en el universo {universo_id}")
            return []
        return [int(uid) for uid in usuarios_data.keys()]
    except Exception as e:
        logger.error(f"❌ Error obteniendo usuarios del universo {universo_id}: {e}")
        return []

def obtener_usuarios_todos_universos() -> dict:
    """
    🌍 Obtiene todos los usuarios de todos los universos
    Retorna: {universo_id: [lista de user_ids]}
    """
    resultado = {}
    universos = obtener_universos()  # Usamos auth_system

    if not universos:
        logger.warning("⚠️ No se encontraron universos activos.")
        return {}

    for universo in universos:
        universo_id = universo.get("id")
        if not universo_id:
            continue
        # Verificar que el universo esté activo (no en mantenimiento ni cerrado)
        if not universo.get("activo", True):
            logger.info(f"⏭️ Universo {universo_id} inactivo, saltando.")
            continue
        usuarios = obtener_usuarios_por_universo(universo_id)
        if usuarios:
            resultado[universo_id] = usuarios
            logger.info(f"📊 Universo {universo_id}: {len(usuarios)} usuarios")

    return resultado

def obtener_menu_alcance():
    """
    📡 Obtiene el teclado de selección de alcance del anuncio.
    🔥 FIX: devuelve la LISTA de listas de botones (no InlineKeyboardMarkup),
    porque enviar_menu_con_foto() se encarga de envolverlo en InlineKeyboardMarkup.
    """
    universos = obtener_universos()

    keyboard = [
        [InlineKeyboardButton("🌍 TODOS LOS UNIVERSOS", callback_data="anuncio_alcance_todos")],
    ]

    for universo in universos[:8]:  # Máximo 8 universos en el menú
        if universo.get("activo", True):
            nombre = universo.get("nombre", f"Universo {universo['id']}")
            keyboard.append([
                InlineKeyboardButton(f"🌌 {nombre}", callback_data=f"anuncio_alcance_universo_{universo['id']}")
            ])

    if len(universos) > 8:
        keyboard.append([
            InlineKeyboardButton(f"📋 +{len(universos)-8} universos más", callback_data="anuncio_alcance_listar")
        ])

    keyboard.append([InlineKeyboardButton("❌ CANCELAR", callback_data="panel_admin")])

    return keyboard  # 🔥 FIX: lista cruda, NO InlineKeyboardMarkup(keyboard)

async def listar_todos_universos_alcance(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📋 Lista todos los universos para seleccionar alcance"""
    query = update.callback_query
    universos = obtener_universos()

    if not universos:
        await enviar_menu_con_foto(
            update,
            "❌ No hay universos disponibles.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_enviar_anuncio")]],
            "HTML",
            IMAGEN_LOGING
        )
        return

    texto = (
        f"🌀 ──────────────── 🌀\n"
        f"🌌 <b>SELECCIONAR UNIVERSO</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"Selecciona el universo para el anuncio:\n\n"
    )

    keyboard = []
    for universo in universos:
        if universo.get("activo", True):
            nombre = universo.get("nombre", f"Universo {universo['id']}")
            keyboard.append([
                InlineKeyboardButton(
                    f"🌌 {nombre}",
                    callback_data=f"anuncio_alcance_universo_{universo['id']}"
                )
            ])

    keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="admin_enviar_anuncio")])

    await enviar_menu_con_foto(update, texto, keyboard, "HTML", IMAGEN_LOGING)

# ================= FUNCIONES ASYNC PARA FALLBACKS =================
async def cancelar_anuncio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Cancela la conversación de anuncios y vuelve al panel admin."""
    query = update.callback_query
    if query:
        await query.answer()
        await enviar_menu_con_foto(
            update,
            "❌ Operación cancelada.",
            [[InlineKeyboardButton("◀️ VOLVER AL PANEL", callback_data="panel_admin")]],
            "HTML",
            IMAGEN_LOGING
        )
    else:
        await update.message.reply_text("❌ Operación cancelada.")
    return ConversationHandler.END

async def cancelar_anuncio_comando(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Maneja el comando /cancelar durante la conversación."""
    await update.message.reply_text("❌ Operación cancelada.")
    return ConversationHandler.END

# ================= HANDLERS =================

async def enviar_anuncio_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📢 Muestra el menú para seleccionar alcance del anuncio"""
    query = update.callback_query
    await query.answer()

    texto = (
        f"🌀 ──────────────── 🌀\n"
        f"📢 <b>ENVIAR ANUNCIO MULTI-UNIVERSO</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"Selecciona el alcance del anuncio:\n\n"
        f"🌍 <b>TODOS LOS UNIVERSOS</b> - Enviar a todos los jugadores\n"
        f"🌌 <b>UNIVERSO ESPECÍFICO</b> - Enviar solo a un universo\n\n"
        f"🌀 ──────────────── 🌀"
    )

    await enviar_menu_con_foto(update, texto, obtener_menu_alcance(), "HTML", IMAGEN_LOGING)

    return SELECCIONAR_ALCANCE

async def seleccionar_alcance_anuncio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📡 Procesa la selección de alcance y pide el mensaje"""
    query = update.callback_query
    await query.answer()

    data = query.data
    if data == "anuncio_alcance_todos":
        alcance = "todos"
        texto_alcance = "🌍 TODOS LOS UNIVERSOS"
    elif data.startswith("anuncio_alcance_universo_"):
        try:
            universo_id = int(data.split("_")[3])
        except (ValueError, IndexError):
            await enviar_menu_con_foto(
                update,
                "❌ ID de universo inválido.",
                [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_enviar_anuncio")]],
                "HTML",
                IMAGEN_LOGING
            )
            return ConversationHandler.END
        alcance = universo_id
        # Obtener nombre del universo
        universos = obtener_universos()
        universo_info = next((u for u in universos if u.get("id") == universo_id), None)
        nombre_universo = universo_info.get("nombre", f"Universo {universo_id}") if universo_info else f"Universo {universo_id}"
        texto_alcance = f"🌌 {nombre_universo}"
    elif data == "anuncio_alcance_listar":
        await listar_todos_universos_alcance(update, context)
        return SELECCIONAR_ALCANCE
    else:
        await enviar_menu_con_foto(
            update,
            "❌ Opción inválida.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_enviar_anuncio")]],
            "HTML",
            IMAGEN_LOGING
        )
        return ConversationHandler.END

    context.user_data['anuncio_alcance'] = alcance
    context.user_data['anuncio_alcance_texto'] = texto_alcance

    texto = (
        f"🌀 ──────────────── 🌀\n"
        f"📢 <b>ENVIAR ANUNCIO</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"📡 <b>Alcance seleccionado:</b> {texto_alcance}\n\n"
        f"✏️ <b>Escribe el anuncio:</b>\n\n"
        f"💡 Puedes usar:\n"
        f"• Texto normal\n"
        f"• Emojis\n"
        f"• Saltos de línea\n\n"
        f"📏 Máximo: 1000 caracteres\n\n"
        f"🌀 ──────────────── 🌀"
    )

    keyboard = [[InlineKeyboardButton("❌ CANCELAR", callback_data="panel_admin")]]

    await enviar_menu_con_foto(update, texto, keyboard, "HTML", IMAGEN_LOGING)

    return ESCRIBIENDO_ANUNCIO

async def recibir_anuncio_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📝 Recibe el anuncio y lo envía a los usuarios seleccionados + notificación al grupo fijada"""

    logger.info("📢 INICIANDO ENVÍO DE ANUNCIO")

    anuncio = update.message.text.strip()

    if len(anuncio) < 5 or len(anuncio) > 1000:
        await update.message.reply_text("❌ El anuncio debe tener entre 5 y 1000 caracteres.")
        return ESCRIBIENDO_ANUNCIO

    # 🔥 ESCAPAR HTML PARA EVITAR ERRORES DE PARSEO
    anuncio_escapado = html.escape(anuncio)

    admin_id = update.effective_user.id
    admin_username = obtener_username(admin_id)
    alcance = context.user_data.get('anuncio_alcance', 'todos')
    alcance_texto = context.user_data.get('anuncio_alcance_texto', 'Desconocido')

    # ========== OBTENER USUARIOS ==========
    logger.info(f"📡 Alcance seleccionado: {alcance}")

    usuarios_dict = {}

    if alcance == "todos":
        usuarios_dict = obtener_usuarios_todos_universos()
        total_usuarios = sum(len(u) for u in usuarios_dict.values())
        texto_alcance_detalle = "🌍 TODOS LOS UNIVERSOS"
    else:
        universo_id = int(alcance)
        usuarios = obtener_usuarios_por_universo(universo_id)
        if usuarios:
            usuarios_dict[universo_id] = usuarios
        total_usuarios = len(usuarios)
        texto_alcance_detalle = alcance_texto

    logger.info(f"📊 TOTAL USUARIOS ENCONTRADOS: {total_usuarios}")
    logger.info(f"📊 USUARIOS_DICT: {usuarios_dict}")

    # Verificar que haya usuarios
    if total_usuarios == 0:
        await update.message.reply_text(
            f"❌ No hay usuarios en {texto_alcance_detalle} para enviar el anuncio.\n\n"
            f"💡 Asegúrate de que haya jugadores registrados en ese universo."
        )
        context.user_data.pop('anuncio_alcance', None)
        context.user_data.pop('anuncio_alcance_texto', None)
        return ConversationHandler.END

    # Mensaje de proceso (sin foto)
    msg_proceso = await update.message.reply_text(
        f"📤 Enviando anuncio a {total_usuarios} usuarios...\n"
        f"📡 Alcance: {texto_alcance_detalle}\n"
        f"⏱️ Esto puede tomar unos segundos."
    )

    # Formatear anuncio con el texto escapado
    anuncio_completo = (
        f"📢 <b>ANUNCIO GLOBAL</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n\n"
        f"{anuncio_escapado}\n\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"📡 {texto_alcance_detalle}\n"
        f"👑 Admin: {admin_username}\n"
        f"📅 {datetime.now().strftime('%d/%m/%Y %H:%M')}"
    )

    # ========== ENVIAR A TODOS LOS USUARIOS ==========
    enviados = 0
    fallidos = 0
    detalle_universos = []

    for universo_id, usuarios in usuarios_dict.items():
        enviados_universo = 0
        fallidos_universo = 0

        for user_id in usuarios:
            logger.info(f"📨 Enviando a {user_id} (Univ:{universo_id})...")
            try:
                await context.bot.send_message(
                    chat_id=user_id,
                    text=anuncio_completo,
                    parse_mode="HTML"
                )
                enviados += 1
                enviados_universo += 1
                await asyncio.sleep(0.05)
            except Exception as e:
                fallidos += 1
                fallidos_universo += 1
                logger.error(f"❌ Error enviando a {user_id} (Univ:{universo_id}): {e}")
                if "bot was blocked by the user" in str(e).lower():
                    logger.info(f"🚫 Usuario {user_id} bloqueó al bot, omitido.")
                elif "can't initiate conversation" in str(e).lower():
                    logger.info(f"🚫 Usuario {user_id} no inició conversación, omitido.")
                else:
                    logger.warning(f"⚠️ Error enviando a {user_id} (Univ:{universo_id}): {e}")

        if enviados_universo > 0 or fallidos_universo > 0:
            detalle_universos.append(f"   • Univ {universo_id}: ✅{enviados_universo} ❌{fallidos_universo}")

    # ========== ENVIAR NOTIFICACIÓN AL GRUPO (FIJADA) ==========
    mensaje_grupo = (
        f"📢 <b>NUEVO ANUNCIO OFICIAL</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        f"{anuncio_escapado}\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        f"👑 Administrador: {admin_username}\n"
        f"📡 Alcance: {texto_alcance_detalle}\n"
        f"📅 {datetime.now().strftime('%d/%m/%Y %H:%M')}"
    )

    grupo_id = obtener_grupo_id()
    msg_fijado = None
    if grupo_id:
        try:
            msg_fijado = await enviar_notificacion(
                tipo="anuncios",
                mensaje=mensaje_grupo,
                bot=context.bot,
                parse_mode="HTML"
            )

            if msg_fijado:
                try:
                    await context.bot.pin_chat_message(
                        chat_id=grupo_id,
                        message_id=msg_fijado.message_id,
                        disable_notification=True
                    )
                    logger.info(f"📌 Mensaje de anuncio fijado en el grupo (msg_id={msg_fijado.message_id})")
                except TelegramError as e:
                    logger.error(f"❌ Error al fijar el mensaje en el grupo: {e}")
            else:
                logger.warning("⚠️ No se pudo enviar la notificación al grupo, no se fijó nada.")
        except Exception as e:
            logger.error(f"❌ Error al enviar notificación de anuncio: {e}")
    else:
        logger.warning("⚠️ GRUPO_NOTIFICACIONES_ID no configurado, no se envió notificación al grupo.")

    # ========== MOSTRAR RESULTADO AL ADMIN (CON FOTO) ==========
    resultado = (
        f"🌀 ──────────────── 🌀\n"
        f"✅ <b>ANUNCIO ENVIADO</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"📡 <b>Alcance:</b> {texto_alcance_detalle}\n"
        f"📊 <b>ESTADÍSTICAS:</b>\n"
        f"   📨 Total usuarios: {total_usuarios}\n"
        f"   ✅ Enviados: {enviados}\n"
        f"   ❌ Fallidos: {fallidos}\n"
    )

    if detalle_universos:
        resultado += f"\n📋 <b>DETALLE POR UNIVERSO:</b>\n" + "\n".join(detalle_universos) + "\n"

    if msg_fijado:
        resultado += f"\n📌 Notificación fijada en el grupo (ID: {msg_fijado.message_id})"
    else:
        resultado += "\n⚠️ No se pudo fijar la notificación en el grupo."

    resultado += (
        f"\n\n📝 <b>ANUNCIO:</b>\n"
        f"{anuncio_escapado}\n\n"
        f"👑 Admin: {admin_username}\n"
        f"🌀 ──────────────── 🌀"
    )

    keyboard = [[InlineKeyboardButton("◀️ VOLVER AL PANEL", callback_data="panel_admin")]]

    # Eliminar mensaje de proceso y enviar resultado con foto
    try:
        await msg_proceso.delete()
    except Exception:
        pass

    await enviar_menu_con_foto(update, resultado, keyboard, "HTML", IMAGEN_LOGING)

    # Limpiar datos
    context.user_data.pop('anuncio_alcance', None)
    context.user_data.pop('anuncio_alcance_texto', None)

    logger.info("✅ ANUNCIO FINALIZADO")
    return ConversationHandler.END

# ================= CONVERSATION HANDLER =================

def obtener_conversation_handler_anuncios():
    """🔄 Retorna el ConversationHandler para enviar anuncios multi-universo"""

    anuncio_conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(enviar_anuncio_menu, pattern="^admin_enviar_anuncio$")],
        states={
            SELECCIONAR_ALCANCE: [
                CallbackQueryHandler(seleccionar_alcance_anuncio, pattern="^anuncio_alcance_"),
            ],
            ESCRIBIENDO_ANUNCIO: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_anuncio_handler)
            ],
        },
        fallbacks=[
            CommandHandler("cancelar", cancelar_anuncio_comando),
            CallbackQueryHandler(cancelar_anuncio, pattern="^panel_admin$")
        ],
        name="admin_anuncios",
        persistent=False
    )

    return anuncio_conv

# ================= EXPORTAR =================

__all__ = [
    'enviar_anuncio_menu',
    'recibir_anuncio_handler',
    'obtener_conversation_handler_anuncios',
    'SELECCIONAR_ALCANCE',
    'ESCRIBIENDO_ANUNCIO',
    'INGRESAR_ANUNCIO'
]
