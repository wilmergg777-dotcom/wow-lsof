#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
🎫 tickets.py - SISTEMA COMPLETO DE TICKETS MULTI-UNIVERSO
✅ Estados: PENDIENTE, EN_CURSO
✅ Un ticket abierto por usuario por universo
✅ Chat libre entre admin y usuario
📸 TODOS LOS MENÚS CON IMAGEN (tickets.jpg)
🔧 SEPARADORES UNIFICADOS (20 caracteres)
🔒 FIX: safe_answer envuelve query.answer() para evitar crash por "Query is too old"
🔒 FIX: todos los edit_message_text en callbacks → enviar_menu_con_foto (el mensaje tiene foto)
🔒 FIX: fallbacks con lambdas síncronos → función async cancelar_ticket_conversacion
🔒 FIX: tickets_callback_handler valida callback_query
"""

import os
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, ConversationHandler, CommandHandler, MessageHandler, filters, CallbackQueryHandler
from telegram.error import BadRequest

from log_config import setup_module_logger
logger = setup_module_logger(__name__)

# 🔥 CAMBIO IMPORTANTE: usar auth_system en lugar de login
from auth_system import (
    obtener_username, es_admin_global,
    requiere_login, requiere_admin,
    enviar_menu_con_foto
)
from database import load_json, save_json, get_current_universo, set_current_universo, clear_current_universo
from auth_system import cargar_admins_globales, obtener_sesion, obtener_usuario_global


# ================= HELPER SEGURO PARA ANSWER =================

async def safe_answer(query, text=None, show_alert=False):
    """Responde el callback_query de forma segura (evita crash por 'Query is too old').
    🔒 FIX: envuelve query.answer() en try/except para capturar BadRequest
    cuando el query ya expiró o ya fue respondido previamente."""
    if not query:
        return False
    try:
        await query.answer(text, show_alert=show_alert)
        return True
    except BadRequest as e:
        s = str(e)
        if "Query is too old" in s or "query id is invalid" in s or "query is too old" in s.lower():
            logger.warning("⚠️ [tickets] Query expirado, ignorando answer()")
            return False
        elif "already answered" in s.lower() or "query is already" in s.lower():
            logger.debug("ℹ️ [tickets] Query ya respondido, ignorando answer()")
            return False
        else:
            logger.error(f"❌ [tickets] Error al responder query: {e}")
            return False
    except Exception as e:
        logger.error(f"❌ [tickets] Error inesperado al responder query: {e}")
        return False


# ================= CONSTANTES =================
DATA_DIR = "data"
TICKETS_FILE = os.path.join(DATA_DIR, "tickets.json")

TITULO_TICKET, DESCRIPCION_TICKET, CHAT_TICKET = range(3)


# ================= FUNCIONES DE DATOS =================

def inicializar_tickets():
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(TICKETS_FILE):
        data = {"tickets": {}, "ultimo_id": 0}
        save_json(TICKETS_FILE, data)
        logger.info("✅ Archivo de tickets inicializado")

inicializar_tickets()


def guardar_tickets(data: dict) -> bool:
    return save_json(TICKETS_FILE, data)


def cargar_tickets() -> dict:
    data = load_json(TICKETS_FILE, {})
    if "tickets" not in data:
        data["tickets"] = {}
    if "ultimo_id" not in data:
        data["ultimo_id"] = 0
    return data


def obtener_ticket(ticket_id: int) -> dict:
    data = cargar_tickets()
    return data["tickets"].get(str(ticket_id))


def guardar_ticket(ticket_id: int, ticket_data: dict) -> bool:
    data = cargar_tickets()
    data["tickets"][str(ticket_id)] = ticket_data
    return guardar_tickets(data)


def eliminar_ticket(ticket_id: int) -> bool:
    data = cargar_tickets()
    if str(ticket_id) in data["tickets"]:
        del data["tickets"][str(ticket_id)]
        return guardar_tickets(data)
    return False


def obtener_tickets_usuario(user_id: int, universo_id: int = None) -> list:
    data = cargar_tickets()
    tickets = []
    for tid, ticket in data["tickets"].items():
        if ticket.get("user_id") == user_id:
            if universo_id is None or ticket.get("universo_id") == universo_id:
                if ticket.get("estado") in ["PENDIENTE", "EN_CURSO"]:
                    ticket["id"] = int(tid)
                    tickets.append(ticket)
    return tickets


def usuario_tiene_ticket_activo(user_id: int, universo_id: int) -> tuple:
    tickets = obtener_tickets_usuario(user_id, universo_id)
    for ticket in tickets:
        if ticket.get("estado") in ["PENDIENTE", "EN_CURSO"]:
            return True, ticket
    return False, None


def crear_ticket(user_id: int, username: str, titulo: str, descripcion: str, universo_id: int) -> dict:
    data = cargar_tickets()
    nuevo_id = data["ultimo_id"] + 1
    ahora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    ticket = {
        "id": nuevo_id,
        "user_id": user_id,
        "username": username,
        "universo_id": universo_id,
        "titulo": titulo,
        "descripcion": descripcion,
        "estado": "PENDIENTE",
        "admin_id": None,
        "admin_username": None,
        "fecha_creacion": ahora,
        "fecha_aceptacion": None,
        "mensajes": []
    }
    
    data["tickets"][str(nuevo_id)] = ticket
    data["ultimo_id"] = nuevo_id
    guardar_tickets(data)
    
    logger.info(f"✅ Ticket #{nuevo_id} creado por {username} en universo {universo_id}")
    return ticket


def aceptar_ticket(ticket_id: int, admin_id: int, admin_username: str) -> bool:
    ticket = obtener_ticket(ticket_id)
    if not ticket or ticket.get("estado") != "PENDIENTE":
        return False
    
    ticket["estado"] = "EN_CURSO"
    ticket["admin_id"] = admin_id
    ticket["admin_username"] = admin_username
    ticket["fecha_aceptacion"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    return guardar_ticket(ticket_id, ticket)


def agregar_mensaje(ticket_id: int, de: str, texto: str) -> bool:
    ticket = obtener_ticket(ticket_id)
    if not ticket:
        return False
    
    if "mensajes" not in ticket:
        ticket["mensajes"] = []
    
    ticket["mensajes"].append({
        "de": de,
        "texto": texto,
        "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    })
    
    return guardar_ticket(ticket_id, ticket)


def obtener_tickets_pendientes() -> list:
    data = cargar_tickets()
    pendientes = []
    for tid, ticket in data["tickets"].items():
        if ticket.get("estado") == "PENDIENTE":
            ticket["id"] = int(tid)
            pendientes.append(ticket)
    return pendientes


def obtener_tickets_en_curso() -> list:
    data = cargar_tickets()
    en_curso = []
    for tid, ticket in data["tickets"].items():
        if ticket.get("estado") == "EN_CURSO":
            ticket["id"] = int(tid)
            en_curso.append(ticket)
    return en_curso


# ================= FUNCIONES DE FORMATO =================

def formatear_ticket_resumen(ticket: dict) -> str:
    if ticket["estado"] == "PENDIENTE":
        emoji = "🟡"
        estado_texto = "PENDIENTE"
    else:
        emoji = "🔵"
        estado_texto = "EN CURSO"
    
    fecha = ticket.get("fecha_creacion", "")[:16]
    return f"{emoji} #{ticket['id']} - {ticket['titulo'][:30]}\n   📅 {fecha} | {estado_texto}"


def formatear_ticket_completo(ticket: dict) -> str:
    if ticket["estado"] == "PENDIENTE":
        emoji = "🟡"
        estado_texto = "PENDIENTE"
    else:
        emoji = "🔵"
        estado_texto = "EN CURSO"
    
    texto = (
        f"🌀 ──────────────── 🌀\n"
        f"🎫 <b>TICKET #{ticket['id']}</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"🌌 <b>Universo:</b> {ticket.get('universo_id', 'N/A')}\n"
        f"📌 <b>Titulo:</b> {ticket['titulo']}\n"
        f"📝 <b>Descripcion:</b>\n{ticket['descripcion']}\n\n"
        f"👤 <b>Usuario:</b> @{ticket['username']}\n"
        f"📅 <b>Creado:</b> {ticket['fecha_creacion'][:16]}\n"
        f"📊 <b>Estado:</b> {emoji} {estado_texto}\n"
    )
    
    if ticket.get("admin_username"):
        texto += f"👑 <b>Admin:</b> @{ticket['admin_username']}\n"
        texto += f"📅 <b>Aceptado:</b> {ticket.get('fecha_aceptacion', '')[:16]}\n"
    
    return texto


def formatear_chat(ticket: dict) -> str:
    if not ticket.get("mensajes"):
        return "📭 No hay mensajes en este ticket.\n\nEscribe tu primer mensaje usando el boton ✏️ ESCRIBIR."
    
    texto = f"💬 <b>CHAT DEL TICKET #{ticket['id']}</b>\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
    
    for msg in ticket["mensajes"][-30:]:
        if msg["de"] == "usuario":
            icono = "👤"
            nombre = f"@{ticket['username']}"
        else:
            icono = "👑"
            nombre = f"@{ticket['admin_username']}"
        
        fecha = msg["fecha"][5:16]
        texto += f"{icono} <b>{nombre}</b> [{fecha}]:\n{msg['texto']}\n\n"
    
    return texto


# ================= FUNCION PARA OBTENER UNIVERSO =================

async def obtener_universo_id(update: Update, context: ContextTypes.DEFAULT_TYPE, user_id: int) -> int:
    universo_id = get_current_universo()
    if not universo_id:
        universo_id = context.user_data.get('universo_id')
    if not universo_id:
        try:
            sesion = obtener_sesion(user_id)
            if sesion:
                universo_id = sesion.get('universo_id')
                context.user_data['universo_id'] = universo_id
        except Exception as e:
            logger.error(f"Error obteniendo sesion: {e}")
    if not universo_id:
        try:
            usuario = obtener_usuario_global(user_id)
            universos_usuario = usuario.get("universos", [])
            if universos_usuario:
                universo_id = universos_usuario[0]
                context.user_data['universo_id'] = universo_id
        except Exception as e:
            logger.error(f"Error obteniendo universos del usuario: {e}")
    return universo_id


# ================= CANCELAR CONVERSACION DE TICKET =================

async def cancelar_ticket_conversacion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🔒 FIX: función async para reemplazar los lambdas síncronos en fallbacks."""
    context.user_data.pop('ticket_titulo', None)
    context.user_data.pop('ticket_universo_id', None)
    context.user_data.pop('chat_escribiendo', None)
    
    mensaje = "❌ Operación cancelada."
    keyboard = [[InlineKeyboardButton("🎫 VOLVER A TICKETS", callback_data="menu_tickets")]]
    
    if update.callback_query:
        await safe_answer(update.callback_query)
        try:
            await update.callback_query.edit_message_text(
                text=mensaje,
                reply_markup=InlineKeyboardMarkup(keyboard),
                parse_mode="HTML"
            )
        except Exception:
            pass
    elif update.message:
        await update.message.reply_text(
            mensaje,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="HTML"
        )
    return ConversationHandler.END


# ================= MENU PRINCIPAL DEL USUARIO =================

@requiere_login
async def menu_tickets_principal(update: Update, context: ContextTypes.DEFAULT_TYPE):
    logger.info("🎫 Entrando a menu_tickets_principal")
    try:
        if update.callback_query:
            query = update.callback_query
            await safe_answer(query)
            user_id = query.from_user.id
        else:
            user_id = update.effective_user.id
        
        universo_id = await obtener_universo_id(update, context, user_id)
        
        if not universo_id:
            mensaje = (
                "❌ No se pudo determinar tu universo actual.\n\n"
                "Por favor, usa /start y selecciona tu universo nuevamente.\n\n"
                "Si el problema persiste, contacta al administrador."
            )
            keyboard = [[InlineKeyboardButton("🌍 IR AL INICIO", callback_data="start")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/tickets.jpg")
            return
        
        old_universo = get_current_universo()
        set_current_universo(universo_id)
        
        try:
            username_tag = obtener_username(user_id)
            tickets = obtener_tickets_usuario(user_id, universo_id)
            tiene_activo, ticket_activo = usuario_tiene_ticket_activo(user_id, universo_id)
            
            pendientes_count = sum(1 for t in tickets if t.get("estado") == "PENDIENTE")
            en_curso_count = sum(1 for t in tickets if t.get("estado") == "EN_CURSO")
            
            mensaje = (
                f"🌀 ──────────────── 🌀\n"
                f"🎫 <b>SISTEMA DE TICKETS</b> - {username_tag}\n"
                f"🌀 ──────────────── 🌀\n"
                f"🌌 Universo: {universo_id}\n\n"
                f"📊 <b>TUS TICKETS:</b>\n"
                f"   🟡 Pendientes: {pendientes_count}\n"
                f"   🔵 En curso: {en_curso_count}\n"
                f"   📦 Total: {len(tickets)}\n\n"
            )
            
            if tiene_activo:
                mensaje += f"📌 <b>TICKET ACTIVO:</b>\n"
                mensaje += f"   #{ticket_activo['id']} - {ticket_activo['titulo'][:40]}\n"
                mensaje += f"   Estado: {'🟡 PENDIENTE' if ticket_activo['estado'] == 'PENDIENTE' else '🔵 EN CURSO'}\n\n"
            else:
                mensaje += f"✅ No tienes tickets activos.\n\n"
            
            mensaje += f"🌀 ──────────────── 🌀"
            
            keyboard = []
            if not tiene_activo:
                keyboard.append([InlineKeyboardButton("➕ CREAR TICKET", callback_data="ticket_nuevo")])
            
            if tickets:
                keyboard.append([InlineKeyboardButton("📋 VER MIS TICKETS", callback_data="ticket_mis_tickets")])
            
            if tiene_activo:
                keyboard.append([InlineKeyboardButton("💬 CONTINUAR CHAT", callback_data=f"ticket_chat_{ticket_activo['id']}")])
            
            keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal")])
            
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/tickets.jpg")
            logger.info(f"✅ Menu de tickets mostrado a usuario {user_id}")
            
        finally:
            if old_universo is not None:
                set_current_universo(old_universo)
            else:
                clear_current_universo()
    except Exception as e:
        logger.error(f"❌ Error en menu_tickets_principal: {e}", exc_info=True)
        # 🔒 FIX: usar enviar_menu_con_foto en lugar de edit_message_text (el mensaje tiene foto)
        try:
            await enviar_menu_con_foto(
                update,
                f"❌ Error interno: {str(e)[:200]}",
                [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal")]],
                "HTML",
                imagen="themas/tickets.jpg"
            )
        except Exception:
            pass


# ================= CREAR TICKET =================

async def ticket_nuevo_inicio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    
    user_id = query.from_user.id
    universo_id = await obtener_universo_id(update, context, user_id)
    
    if not universo_id:
        mensaje = (
            "❌ No se pudo determinar tu universo. Usa /start y selecciona un universo."
        )
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_tickets")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/tickets.jpg")
        return ConversationHandler.END
    
    tiene_activo, _ = usuario_tiene_ticket_activo(user_id, universo_id)
    if tiene_activo:
        mensaje = (
            "❌ Ya tienes un ticket activo en este universo.\n\n"
            "Debes esperar a que sea atendido o cerrarlo para crear uno nuevo."
        )
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_tickets")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/tickets.jpg")
        return ConversationHandler.END
    
    context.user_data['ticket_universo_id'] = universo_id
    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"📝 <b>CREAR TICKET - PASO 1/2</b>\n"
        f"🌀 ──────────────── 🌀\n"
        f"🌌 Universo: {universo_id}\n\n"
        f"Escribe el <b>TITULO</b> de tu problema:\n"
        f"• Minimo 5 caracteres\n"
        f"• Maximo 100 caracteres\n\n"
        f"<i>Ejemplo: Problema con mis naves</i>\n\n"
        f"🌀 ──────────────── 🌀"
    )
    # 🔒 FIX: usar enviar_menu_con_foto en lugar de edit_message_text (el mensaje tiene foto)
    await enviar_menu_con_foto(
        update,
        mensaje,
        [[InlineKeyboardButton("❌ CANCELAR", callback_data="menu_tickets")]],
        "HTML",
        imagen="themas/tickets.jpg"
    )
    return TITULO_TICKET


async def ticket_recibir_titulo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    titulo = update.message.text.strip()
    if len(titulo) < 5 or len(titulo) > 100:
        await update.message.reply_text("❌ El titulo debe tener entre 5 y 100 caracteres.\n\nEscribe otro titulo:")
        return TITULO_TICKET
    
    context.user_data['ticket_titulo'] = titulo
    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"📝 <b>CREAR TICKET - PASO 2/2</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"📌 <b>Titulo:</b> {titulo}\n\n"
        f"Escribe la <b>DESCRIPCION</b> detallada:\n"
        f"• Minimo 10 caracteres\n"
        f"• Maximo 1000 caracteres\n\n"
        f"<i>Describe tu problema con detalles...</i>\n\n"
        f"🌀 ──────────────── 🌀"
    )
    # Prompt sin botones
    await update.message.reply_text(text=mensaje, parse_mode="HTML")
    return DESCRIPCION_TICKET


async def ticket_recibir_descripcion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    descripcion = update.message.text.strip()
    if len(descripcion) < 10 or len(descripcion) > 1000:
        await update.message.reply_text("❌ La descripcion debe tener entre 10 y 1000 caracteres.\n\nEscribe otra descripcion:")
        return DESCRIPCION_TICKET
    
    user = update.effective_user
    user_id = user.id
    username = user.username or str(user_id)
    titulo = context.user_data.get('ticket_titulo')
    universo_id = context.user_data.get('ticket_universo_id') or await obtener_universo_id(update, context, user_id)
    
    tiene_activo, _ = usuario_tiene_ticket_activo(user_id, universo_id)
    if tiene_activo:
        await update.message.reply_text("❌ Ya tienes un ticket activo en este universo.")
        context.user_data.pop('ticket_titulo', None)
        context.user_data.pop('ticket_universo_id', None)
        return ConversationHandler.END
    
    ticket = crear_ticket(user_id, username, titulo, descripcion, universo_id)
    
    mensaje = (
        f"✅ <b>TICKET CREADO</b>\n\n"
        f"🎫 Ticket #{ticket['id']}\n"
        f"🌌 Universo: {universo_id}\n"
        f"📌 Titulo: {titulo}\n"
        f"📊 Estado: 🟡 PENDIENTE\n\n"
        f"Un administrador revisara tu ticket pronto.\n"
        f"Recibiras una notificacion cuando sea aceptado.\n\n"
        f"Usa el boton para volver a tickets."
    )
    keyboard = [[InlineKeyboardButton("🎫 VER MIS TICKETS", callback_data="menu_tickets")]]
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/tickets.jpg")
    
    admins = cargar_admins_globales()
    for admin in admins:
        admin_id = admin.get("telegram_id")
        if admin_id:
            try:
                await context.bot.send_message(
                    chat_id=admin_id,
                    text=(
                        f"📨 <b>NUEVO TICKET PENDIENTE</b>\n\n"
                        f"🎫 #{ticket['id']} | 🌌 Universo {universo_id}\n"
                        f"👤 @{username}\n"
                        f"📌 {titulo}\n\n"
                        f"📝 {descripcion[:200]}{'...' if len(descripcion)>200 else ''}\n\n"
                        f"Usa /admin y ve a 'GESTIONAR TICKETS' para aceptarlo."
                    ),
                    parse_mode="HTML"
                )
            except Exception as e:
                logger.error(f"Error notificando a admin {admin_id}: {e}")
    
    context.user_data.pop('ticket_titulo', None)
    context.user_data.pop('ticket_universo_id', None)
    return ConversationHandler.END


# ================= CHAT DEL TICKET =================

async def ticket_chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    data = query.data
    
    partes = data.split("_")
    ticket_id = int(partes[-1])
    
    user_id = query.from_user.id
    ticket = obtener_ticket(ticket_id)
    
    if not ticket:
        # 🔒 FIX: usar enviar_menu_con_foto en lugar de edit_message_text (el mensaje tiene foto)
        await enviar_menu_con_foto(
            update,
            "❌ Ticket no encontrado.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_tickets")]],
            "HTML",
            imagen="themas/tickets.jpg"
        )
        return
    
    es_usuario = ticket["user_id"] == user_id
    es_admin = ticket.get("admin_id") == user_id
    
    if not es_usuario and not es_admin:
        await safe_answer(query, "❌ No tienes permiso para ver este ticket.", show_alert=True)
        return
    
    if ticket["estado"] == "PENDIENTE" and es_usuario:
        mensaje = (
            f"🟡 <b>TICKET #{ticket_id} EN ESPERA</b>\n\n"
            f"Tu ticket esta pendiente de ser aceptado por un administrador.\n"
            f"Recibiras una notificacion cuando alguien lo acepte.\n\n"
            f"Paciencia..."
        )
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_tickets")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/tickets.jpg")
        return
    
    context.user_data['chat_ticket_id'] = ticket_id
    origen = "usuario" if es_usuario else "admin"
    
    texto_chat = formatear_chat(ticket)
    keyboard = [
        [InlineKeyboardButton("✏️ ESCRIBIR", callback_data=f"ticket_escribir_{ticket_id}")],
        [InlineKeyboardButton("🔄 ACTUALIZAR", callback_data=f"ticket_chat_{ticket_id}")],
    ]
    
    if origen == "admin":
        keyboard.append([InlineKeyboardButton("❌ RECHAZAR TICKET", callback_data=f"ticket_rechazar_{ticket_id}")])
        keyboard.append([InlineKeyboardButton("🔒 CERRAR TICKET", callback_data=f"ticket_cerrar_{ticket_id}")])
    else:
        keyboard.append([InlineKeyboardButton("🔒 CERRAR TICKET", callback_data=f"ticket_cerrar_{ticket_id}")])
    
    keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="menu_tickets")])
    
    await enviar_menu_con_foto(update, texto_chat, keyboard, "HTML", imagen="themas/tickets.jpg")


async def ticket_escribir(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    
    ticket_id = int(query.data.split("_")[2])
    ticket = obtener_ticket(ticket_id)
    
    if not ticket:
        # 🔒 FIX: enviar_menu_con_foto en lugar de edit_message_text
        await enviar_menu_con_foto(
            update,
            "❌ Ticket no encontrado.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_tickets")]],
            "HTML",
            imagen="themas/tickets.jpg"
        )
        return ConversationHandler.END
    
    if ticket["estado"] != "EN_CURSO":
        mensaje = (
            "❌ Este ticket no esta activo para chatear.\n"
            "Espera a que un administrador lo acepte."
        )
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_tickets")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/tickets.jpg")
        return ConversationHandler.END
    
    context.user_data['chat_escribiendo'] = ticket_id
    
    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"✏️ <b>ESCRIBIR MENSAJE</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"Ticket #{ticket_id}\n\n"
        f"Escribe tu mensaje:\n\n"
        f"<i>Puedes usar formato HTML: &lt;b&gt;negrita&lt;/b&gt;</i>\n\n"
        f"Escribe /cancelar para volver\n\n"
        f"🌀 ──────────────── 🌀"
    )
    # 🔒 FIX: usar enviar_menu_con_foto en lugar de edit_message_text (el mensaje tiene foto)
    await enviar_menu_con_foto(
        update,
        mensaje,
        [[InlineKeyboardButton("❌ CANCELAR", callback_data=f"ticket_chat_{ticket_id}")]],
        "HTML",
        imagen="themas/tickets.jpg"
    )
    return CHAT_TICKET


async def ticket_enviar_mensaje(update: Update, context: ContextTypes.DEFAULT_TYPE):
    ticket_id = context.user_data.get('chat_escribiendo')
    if not ticket_id:
        return ConversationHandler.END
    
    texto = update.message.text.strip()
    if not texto:
        await update.message.reply_text("❌ El mensaje no puede estar vacio.")
        return CHAT_TICKET
    
    if texto.lower() == "/cancelar":
        await update.message.reply_text("❌ Envio cancelado.")
        context.user_data.pop('chat_escribiendo', None)
        return ConversationHandler.END
    
    user_id = update.effective_user.id
    ticket = obtener_ticket(ticket_id)
    
    if not ticket:
        await update.message.reply_text("❌ Ticket no encontrado.")
        return ConversationHandler.END
    
    if ticket["estado"] != "EN_CURSO":
        await update.message.reply_text("❌ Este ticket ya no esta activo.")
        return ConversationHandler.END
    
    if user_id == ticket["user_id"]:
        de = "usuario"
        receptor_id = ticket.get("admin_id")
    elif user_id == ticket.get("admin_id"):
        de = "admin"
        receptor_id = ticket["user_id"]
    else:
        await update.message.reply_text("❌ No tienes permiso.")
        return ConversationHandler.END
    
    agregar_mensaje(ticket_id, de, texto)
    
    mensaje = "✅ Mensaje enviado."
    keyboard = [[InlineKeyboardButton("💬 VOLVER AL CHAT", callback_data=f"ticket_chat_{ticket_id}")]]
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/tickets.jpg")
    
    if receptor_id:
        try:
            await context.bot.send_message(
                chat_id=receptor_id,
                text=(
                    f"📨 <b>Nuevo mensaje en ticket #{ticket_id}</b>\n\n"
                    f"De: {'👤 Usuario' if de=='usuario' else '👑 Admin'}\n\n"
                    f"{texto[:200]}{'...' if len(texto)>200 else ''}\n\n"
                    f"Usa el boton para responder:"
                ),
                parse_mode="HTML",
                reply_markup=InlineKeyboardMarkup([[
                    InlineKeyboardButton("💬 RESPONDER", callback_data=f"ticket_chat_{ticket_id}")
                ]])
            )
        except Exception as e:
            logger.error(f"Error notificando a {receptor_id}: {e}")
    
    context.user_data.pop('chat_escribiendo', None)
    return ConversationHandler.END


# ================= ADMIN - GESTION DE TICKETS =================

@requiere_admin
async def admin_tickets_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        query = update.callback_query
        await safe_answer(query)
        
        pendientes = obtener_tickets_pendientes()
        en_curso = obtener_tickets_en_curso()
        
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"👑 <b>ADMINISTRACION DE TICKETS</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🟡 <b>TICKETS PENDIENTES:</b> {len(pendientes)}\n"
            f"🔵 <b>TICKETS EN CURSO:</b> {len(en_curso)}\n\n"
            f"🌀 ──────────────── 🌀"
        )
        
        keyboard = [
            [InlineKeyboardButton(f"🟡 PENDIENTES ({len(pendientes)})", callback_data="admin_tickets_pendientes")],
            [InlineKeyboardButton(f"🔵 EN CURSO ({len(en_curso)})", callback_data="admin_tickets_en_curso")],
            [InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")]
        ]
        
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/tickets.jpg")
    except Exception as e:
        logger.error(f"❌ Error en admin_tickets_panel: {e}", exc_info=True)
        # 🔒 FIX: enviar_menu_con_foto en lugar de edit_message_text
        try:
            await enviar_menu_con_foto(
                update,
                f"❌ Error interno: {str(e)[:200]}",
                [[InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")]],
                "HTML",
                imagen="themas/tickets.jpg"
            )
        except Exception:
            pass


@requiere_admin
async def admin_tickets_listar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    
    estado = query.data.replace("admin_tickets_", "")
    
    if estado == "pendientes":
        tickets = obtener_tickets_pendientes()
        titulo = "TICKETS PENDIENTES 🟡"
    else:
        tickets = obtener_tickets_en_curso()
        titulo = "TICKETS EN CURSO 🔵"
    
    if not tickets:
        mensaje = f"📭 No hay {titulo.lower()}."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_tickets")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/tickets.jpg")
        return
    
    mensaje = f"🌀 ──────────────── 🌀\n👑 <b>{titulo}</b> ({len(tickets)})\n🌀 ──────────────── 🌀\n\n"
    
    keyboard = []
    for ticket in tickets[:10]:
        mensaje += f"{formatear_ticket_resumen(ticket)}\n"
        keyboard.append([InlineKeyboardButton(
            f"🎫 Ver #{ticket['id']} - {ticket['titulo'][:25]}",
            callback_data=f"admin_ticket_ver_{ticket['id']}"
        )])
    
    if len(tickets) > 10:
        mensaje += f"\n... y {len(tickets)-10} mas\n"
    
    mensaje += f"\n🌀 ──────────────── 🌀"
    keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="admin_tickets")])
    
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/tickets.jpg")


@requiere_admin
async def admin_ticket_ver(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    
    ticket_id = int(query.data.split("_")[3])
    ticket = obtener_ticket(ticket_id)
    
    if not ticket:
        # 🔒 FIX: enviar_menu_con_foto en lugar de edit_message_text
        await enviar_menu_con_foto(
            update,
            "❌ Ticket no encontrado.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_tickets")]],
            "HTML",
            imagen="themas/tickets.jpg"
        )
        return
    
    mensaje = formatear_ticket_completo(ticket)
    
    keyboard = [
        [InlineKeyboardButton("💬 IR AL CHAT", callback_data=f"ticket_chat_{ticket_id}")],
    ]
    
    if ticket["estado"] == "PENDIENTE":
        keyboard.insert(0, [InlineKeyboardButton("✅ ACEPTAR TICKET", callback_data=f"ticket_aceptar_{ticket_id}"),
                            InlineKeyboardButton("❌ RECHAZAR", callback_data=f"ticket_rechazar_{ticket_id}")])
    
    keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="admin_tickets")])
    
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/tickets.jpg")


@requiere_admin
async def ticket_aceptar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    
    ticket_id = int(query.data.split("_")[2])
    admin_id = query.from_user.id
    admin_username = obtener_username(admin_id)
    
    ticket = obtener_ticket(ticket_id)
    if not ticket or ticket["estado"] != "PENDIENTE":
        # 🔒 FIX: enviar_menu_con_foto en lugar de edit_message_text
        await enviar_menu_con_foto(
            update,
            "❌ Ticket no valido o ya fue aceptado.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_tickets")]],
            "HTML",
            imagen="themas/tickets.jpg"
        )
        return
    
    aceptar_ticket(ticket_id, admin_id, admin_username)
    
    try:
        await context.bot.send_message(
            chat_id=ticket["user_id"],
            text=(
                f"✅ <b>¡TICKET ACEPTADO!</b>\n\n"
                f"🎫 Ticket #{ticket_id}\n"
                f"👑 Admin: @{admin_username}\n\n"
                f"Tu ticket ha sido aceptado. Ahora pueden chatear directamente.\n\n"
                f"Usa el boton para ir al chat:"
            ),
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("💬 IR AL CHAT", callback_data=f"ticket_chat_{ticket_id}")
            ]])
        )
    except Exception as e:
        logger.error(f"Error notificando a usuario: {e}")
    
    mensaje = (
        f"✅ Ticket #{ticket_id} aceptado.\n\nAhora puedes chatear con @{ticket['username']}."
    )
    keyboard = [[InlineKeyboardButton("💬 IR AL CHAT", callback_data=f"ticket_chat_{ticket_id}")]]
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/tickets.jpg")


@requiere_admin
async def ticket_rechazar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    
    ticket_id = int(query.data.split("_")[2])
    ticket = obtener_ticket(ticket_id)
    
    if not ticket:
        # 🔒 FIX: enviar_menu_con_foto en lugar de edit_message_text
        await enviar_menu_con_foto(
            update,
            "❌ Ticket no encontrado.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_tickets")]],
            "HTML",
            imagen="themas/tickets.jpg"
        )
        return
    
    user_id = ticket["user_id"]
    eliminar_ticket(ticket_id)
    
    try:
        await context.bot.send_message(
            chat_id=user_id,
            text=f"❌ <b>TICKET RECHAZADO</b>\n\nTicket #{ticket_id}\nTu ticket ha sido rechazado.\nPuedes crear uno nuevo si lo necesitas.",
            parse_mode="HTML"
        )
    except Exception as e:
        logger.error(f"Error notificando a usuario: {e}")
    
    mensaje = f"❌ Ticket #{ticket_id} rechazado y eliminado."
    keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_tickets")]]
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/tickets.jpg")


# ================= CERRAR TICKET =================

async def ticket_cerrar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    
    ticket_id = int(query.data.split("_")[2])
    user_id = query.from_user.id
    ticket = obtener_ticket(ticket_id)
    
    if not ticket:
        # 🔒 FIX: enviar_menu_con_foto en lugar de edit_message_text
        await enviar_menu_con_foto(
            update,
            "❌ Ticket no encontrado.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_tickets")]],
            "HTML",
            imagen="themas/tickets.jpg"
        )
        return
    
    es_usuario = ticket["user_id"] == user_id
    es_admin = ticket.get("admin_id") == user_id
    
    if not es_usuario and not es_admin:
        await safe_answer(query, "❌ No tienes permiso.", show_alert=True)
        return
    
    otro_id = ticket["admin_id"] if es_usuario else ticket["user_id"]
    eliminar_ticket(ticket_id)
    
    if otro_id:
        try:
            await context.bot.send_message(
                chat_id=otro_id,
                text=f"🔒 <b>TICKET CERRADO</b>\n\nTicket #{ticket_id}\nHa sido cerrado por {'el usuario' if es_usuario else 'el administrador'}.",
                parse_mode="HTML"
            )
        except Exception as e:
            logger.error(f"Error notificando: {e}")
    
    mensaje = f"🔒 Ticket #{ticket_id} cerrado."
    keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_tickets")]]
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/tickets.jpg")


# ================= MIS TICKETS (USUARIO) =================

async def ticket_mis_tickets(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    
    user_id = query.from_user.id
    universo_id = await obtener_universo_id(update, context, user_id)
    
    if not universo_id:
        mensaje = "❌ No se pudo determinar tu universo."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_tickets")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/tickets.jpg")
        return
    
    tickets = obtener_tickets_usuario(user_id, universo_id)
    
    if not tickets:
        mensaje = f"📭 No tienes tickets en el universo {universo_id}."
        keyboard = [
            [InlineKeyboardButton("➕ CREAR TICKET", callback_data="ticket_nuevo")],
            [InlineKeyboardButton("◀️ VOLVER", callback_data="menu_tickets")]
        ]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/tickets.jpg")
        return
    
    mensaje = f"🌀 ──────────────── 🌀\n📋 <b>MIS TICKETS</b> (Univ {universo_id})\n🌀 ──────────────── 🌀\n\n"
    
    keyboard = []
    for ticket in tickets:
        mensaje += f"{formatear_ticket_resumen(ticket)}\n"
        keyboard.append([InlineKeyboardButton(
            f"💬 Ticket #{ticket['id']}",
            callback_data=f"ticket_chat_{ticket['id']}"
        )])
    
    mensaje += f"\n🌀 ──────────────── 🌀"
    keyboard.append([InlineKeyboardButton("➕ NUEVO TICKET", callback_data="ticket_nuevo")])
    keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="menu_tickets")])
    
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/tickets.jpg")


# ================= CONVERSATION HANDLERS =================

ticket_creacion_conv = ConversationHandler(
    entry_points=[CallbackQueryHandler(ticket_nuevo_inicio, pattern="^ticket_nuevo$")],
    states={
        TITULO_TICKET: [MessageHandler(filters.TEXT & ~filters.COMMAND, ticket_recibir_titulo)],
        DESCRIPCION_TICKET: [MessageHandler(filters.TEXT & ~filters.COMMAND, ticket_recibir_descripcion)],
    },
    # 🔒 FIX: función async en lugar de lambda síncrono
    fallbacks=[
        CommandHandler("cancelar", cancelar_ticket_conversacion),
        CallbackQueryHandler(cancelar_ticket_conversacion, pattern="^ticket_cancelar$")
    ],
    name="ticket_creacion",
    persistent=False
)

ticket_chat_conv = ConversationHandler(
    entry_points=[CallbackQueryHandler(ticket_escribir, pattern="^ticket_escribir_")],
    states={CHAT_TICKET: [MessageHandler(filters.TEXT & ~filters.COMMAND, ticket_enviar_mensaje)]},
    # 🔒 FIX: función async en lugar de lambda síncrono
    fallbacks=[
        CommandHandler("cancelar", cancelar_ticket_conversacion),
        CallbackQueryHandler(cancelar_ticket_conversacion, pattern="^ticket_cancelar$")
    ],
    name="ticket_chat",
    persistent=False
)


def obtener_conversation_handlers_tickets():
    return [ticket_creacion_conv, ticket_chat_conv]


# ================= CALLBACK HANDLER PRINCIPAL =================

async def tickets_callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # 🔒 FIX: validar callback_query antes de acceder a .data
    if not update.callback_query:
        return ConversationHandler.END
    query = update.callback_query
    data = query.data
    
    if data == "menu_tickets":
        await menu_tickets_principal(update, context)
    elif data == "ticket_nuevo":
        return await ticket_nuevo_inicio(update, context)
    elif data == "ticket_mis_tickets":
        await ticket_mis_tickets(update, context)
    elif data.startswith("ticket_chat_"):
        await ticket_chat(update, context)
    elif data.startswith("ticket_escribir_"):
        return await ticket_escribir(update, context)
    elif data.startswith("ticket_aceptar_"):
        await ticket_aceptar(update, context)
    elif data.startswith("ticket_rechazar_"):
        await ticket_rechazar(update, context)
    elif data.startswith("ticket_cerrar_"):
        await ticket_cerrar(update, context)
    elif data == "admin_tickets":
        await admin_tickets_panel(update, context)
    elif data.startswith("admin_tickets_"):
        await admin_tickets_listar(update, context)
    elif data.startswith("admin_ticket_ver_"):
        await admin_ticket_ver(update, context)
    
    return ConversationHandler.END


__all__ = [
    'menu_tickets_principal',
    'tickets_callback_handler',
    'obtener_conversation_handlers_tickets',
    'admin_tickets_panel',
    'safe_answer',
]
