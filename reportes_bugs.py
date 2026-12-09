#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
🐞 SISTEMA DE REPORTES DE BUGS
- Usuarios: Crear reportes (estado "pendiente")
- Admin: Aceptar (→activo y visible), Solucionar (→solucionado), Cancelar (→cancelado), Eliminar (→eliminado)
- Usuarios: Ver lista de reportes activos y solucionados
- 🔥 Al aceptar un reporte, se envía notificación al grupo (tópico "reportes")
- 🔥 Al solucionar, se edita el mensaje del grupo automáticamente
- 🔥 Al cancelar, se notifica al usuario y se ofrece abrir ticket
- 🔥 Al eliminar un solucionado, se borra el mensaje del grupo y se notifica al usuario
- 🔥 Todos los menús tienen botón de VOLVER
- 🔥 En la conversación de creación, se usa botón CANCELAR en lugar de texto /cancelar
📸 TODOS LOS MENÚS CON IMAGEN (reportes_bugs.jpg)
🔧 SEPARADORES UNIFICADOS (20 caracteres)
🔒 FIX: safe_answer envuelve query.answer() para evitar crash por "Query is too old"
🔒 FIX: cancelar_reporte sync → cancelar_reporte_db (evita colisión con la versión async)
🔒 FIX: edit_message_text sobre mensajes con foto → enviar_menu_con_foto
🔒 FIX: listar_reportes ya no duplica cancelados
🔒 FIX: admin_eliminar_cancelar ya no hace doble answer
🔒 FIX: datetime.fromisoformat envuelto en try/except
"""

import os
import logging
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ContextTypes, ConversationHandler, CommandHandler,
    MessageHandler, filters, CallbackQueryHandler
)
from telegram.error import BadRequest

from auth_system import es_admin_global, obtener_username, enviar_menu_con_foto
from database import load_json, save_json, get_current_universo
from notificaciones_config import enviar_notificacion

logger = logging.getLogger(__name__)

REPORTES_FILE = "data/reportes_bugs.json"
ITEMS_POR_PAGINA = 5

# Estados para la conversación de creación de reportes
ESPERANDO_TITULO, ESPERANDO_DESCRIPCION, CONFIRMAR_ENVIO = range(50, 53)


# ================= HELPER SEGURO PARA ANSWER =================

async def safe_answer(query, text=None, show_alert=False):
    """Responde el callback_query de forma segura (evita crash por 'Query is too old').
    🔒 FIX: envuelve query.answer() en try/except para capturar BadRequest."""
    if not query:
        return False
    try:
        await query.answer(text, show_alert=show_alert)
        return True
    except BadRequest as e:
        s = str(e)
        if "Query is too old" in s or "query id is invalid" in s or "query is too old" in s.lower():
            logger.warning("⚠️ [reportes] Query expirado, ignorando answer()")
            return False
        elif "already answered" in s.lower() or "query is already" in s.lower():
            logger.debug("ℹ️ [reportes] Query ya respondido, ignorando answer()")
            return False
        else:
            logger.error(f"❌ [reportes] Error al responder query: {e}")
            return False
    except Exception as e:
        logger.error(f"❌ [reportes] Error inesperado al responder query: {e}")
        return False


def formatear_fecha_iso(fecha_iso, formato="%d/%m/%Y %H:%M"):
    """🔒 FIX: helper para parsear fechas ISO con fallback.
    Evita crashes por ValueError si la fecha es None o está corrupta."""
    if not fecha_iso:
        return "N/A"
    try:
        return datetime.fromisoformat(fecha_iso).strftime(formato)
    except (ValueError, TypeError):
        return "N/A"


# ================= FUNCIONES DE BASE DE DATOS =================
def cargar_reportes():
    """Carga el JSON de reportes."""
    return load_json(REPORTES_FILE, {})

def guardar_reportes(data):
    """Guarda el JSON de reportes."""
    return save_json(REPORTES_FILE, data)

def generar_id():
    """Genera un nuevo ID numérico para el reporte."""
    data = cargar_reportes()
    ids = [int(k) for k in data.keys() if k.isdigit()]
    return max(ids) + 1 if ids else 1

def crear_reporte(usuario_id, usuario_nombre, titulo, descripcion, universo_id=None):
    """Crea un nuevo reporte en estado 'pendiente'."""
    data = cargar_reportes()
    new_id = generar_id()
    now = datetime.now().isoformat()
    data[str(new_id)] = {
        "id": new_id,
        "usuario_id": usuario_id,
        "usuario_nombre": usuario_nombre,
        "titulo": titulo,
        "descripcion": descripcion,
        "estado": "pendiente",
        "fecha_creacion": now,
        "fecha_aceptacion": None,
        "fecha_solucion": None,
        "fecha_cancelacion": None,
        "universo_id": universo_id or get_current_universo(),
        "mensaje_grupo_id": None,
        "chat_grupo_id": None
    }
    guardar_reportes(data)
    return new_id

def obtener_reporte(reporte_id):
    """Obtiene un reporte por su ID (devuelve None si no existe)."""
    data = cargar_reportes()
    return data.get(str(reporte_id))

def actualizar_estado(reporte_id, nuevo_estado, fecha_campo=None):
    """Cambia el estado de un reporte y opcionalmente registra una fecha."""
    data = cargar_reportes()
    if str(reporte_id) not in data:
        return False
    data[str(reporte_id)]["estado"] = nuevo_estado
    if fecha_campo == "aceptacion":
        data[str(reporte_id)]["fecha_aceptacion"] = datetime.now().isoformat()
    elif fecha_campo == "solucion":
        data[str(reporte_id)]["fecha_solucion"] = datetime.now().isoformat()
    elif fecha_campo == "cancelacion":
        data[str(reporte_id)]["fecha_cancelacion"] = datetime.now().isoformat()
    guardar_reportes(data)
    return True

def aceptar_reporte(reporte_id, mensaje_grupo_id=None, chat_grupo_id=None):
    """Acepta un reporte: estado 'activo' y guarda IDs del mensaje en grupo."""
    data = cargar_reportes()
    if str(reporte_id) not in data:
        return False
    data[str(reporte_id)]["estado"] = "activo"
    data[str(reporte_id)]["fecha_aceptacion"] = datetime.now().isoformat()
    if mensaje_grupo_id is not None:
        data[str(reporte_id)]["mensaje_grupo_id"] = mensaje_grupo_id
    if chat_grupo_id is not None:
        data[str(reporte_id)]["chat_grupo_id"] = chat_grupo_id
    guardar_reportes(data)
    return True

def solucionar_reporte(reporte_id):
    """Marca un reporte como solucionado."""
    return actualizar_estado(reporte_id, "solucionado", "solucion")

def cancelar_reporte_db(reporte_id):
    """🔒 FIX: renombrada de cancelar_reporte → cancelar_reporte_db para evitar
    colisión de nombres con la versión async (handler de conversación).
    Cancela un reporte (estado 'cancelado')."""
    return actualizar_estado(reporte_id, "cancelado", "cancelacion")

def eliminar_reporte_permanentemente(reporte_id):
    """Elimina físicamente el reporte de la base de datos."""
    data = cargar_reportes()
    if str(reporte_id) not in data:
        return False
    del data[str(reporte_id)]
    guardar_reportes(data)
    return True

def listar_reportes(estado=None, incluir_cancelados=False, limite=100):
    """
    Lista reportes según estado.
    - estado=None: devuelve activos y solucionados (público)
    - estado='pendiente', 'activo', 'solucionado': filtra por ese estado
    - incluir_cancelados=True: incluye cancelados (solo admin)
    - Los eliminados físicamente no aparecen.
    🔒 FIX: ya no duplica cancelados (antes había dos `if` que añadían el mismo reporte)
    """
    data = cargar_reportes()
    resultados = []
    for r in data.values():
        if estado is None:
            if r["estado"] in ("activo", "solucionado"):
                resultados.append(r)
        else:
            if r["estado"] == estado:
                resultados.append(r)
    resultados.sort(key=lambda x: x["fecha_creacion"], reverse=True)
    return resultados[:limite]


# ================= MENUS Y TECLADOS =================
def menu_reportes_principal_keyboard(user_id):
    """
    Teclado del menú principal de reportes para un usuario.
    🔧 CORREGIDO: devuelve LISTA DE LISTAS (no InlineKeyboardMarkup)
    porque enviar_menu_con_foto se encarga de construir el InlineKeyboardMarkup.
    """
    keyboard = [
        [InlineKeyboardButton("🐞 REPORTAR BUG", callback_data="reporte_nuevo")],
        [InlineKeyboardButton("📋 VER LISTA DE BUGS", callback_data="reporte_lista_publica")],
        [InlineKeyboardButton("◀️ VOLVER", callback_data="cuenta_menu")]
    ]
    if es_admin_global(user_id):
        keyboard.insert(2, [InlineKeyboardButton("🔧 ADMIN REPORTES", callback_data="reporte_admin_panel")])
    return keyboard

def admin_panel_keyboard():
    """
    Teclado del panel de administración de reportes.
    🔧 CORREGIDO: devuelve LISTA DE LISTAS (no InlineKeyboardMarkup).
    """
    keyboard = [
        [InlineKeyboardButton("📋 PENDIENTES (gestionar)", callback_data="reporte_admin_pendientes")],
        [InlineKeyboardButton("⚙️ PENDIENTES Y ACTIVOS (solucionar)", callback_data="reporte_admin_activos")],
        [InlineKeyboardButton("✅ SOLUCIONADOS (ver y eliminar)", callback_data="reporte_admin_solucionados")],
        [InlineKeyboardButton("🗑️ CANCELADOS", callback_data="reporte_admin_cancelados")],
        [InlineKeyboardButton("📜 TODOS (gestionar)", callback_data="reporte_admin_todos")],
        [InlineKeyboardButton("◀️ VOLVER", callback_data="reporte_menu")]
    ]
    return keyboard

def generar_lista_reportes_admin(reportes, accion, pagina=0):
    """
    Genera el teclado para listar reportes en el panel admin (con paginación).
    🔧 CORREGIDO: devuelve LISTA DE LISTAS (no InlineKeyboardMarkup).
    """
    kb = []
    start = pagina * ITEMS_POR_PAGINA
    end = min(start + ITEMS_POR_PAGINA, len(reportes))
    for r in reportes[start:end]:
        texto = f"#{r['id']} - {r['titulo'][:35]}"
        callback = f"reporte_admin_detalle_{r['id']}"
        kb.append([InlineKeyboardButton(texto, callback_data=callback)])
    nav = []
    if pagina > 0:
        nav.append(InlineKeyboardButton("⬅️ ANTERIOR", callback_data=f"reporte_admin_page_{accion}_{pagina-1}"))
    if end < len(reportes):
        nav.append(InlineKeyboardButton("➡️ SIGUIENTE", callback_data=f"reporte_admin_page_{accion}_{pagina+1}"))
    if nav:
        kb.append(nav)
    kb.append([InlineKeyboardButton("◀️ VOLVER", callback_data="reporte_admin_panel")])
    return kb

def generar_lista_publica(reportes, pagina=0):
    """
    Genera el teclado para la lista pública de reportes (con paginación).
    🔧 CORREGIDO: devuelve LISTA DE LISTAS (no InlineKeyboardMarkup).
    """
    kb = []
    start = pagina * ITEMS_POR_PAGINA
    end = min(start + ITEMS_POR_PAGINA, len(reportes))
    for r in reportes[start:end]:
        estado_icono = "✅" if r["estado"] == "solucionado" else "⚠️"
        texto = f"{estado_icono} #{r['id']} - {r['titulo'][:40]}"
        kb.append([InlineKeyboardButton(texto, callback_data=f"reporte_detalle_{r['id']}")])
    nav = []
    if pagina > 0:
        nav.append(InlineKeyboardButton("⬅️ ANTERIOR", callback_data=f"reporte_public_page_{pagina-1}"))
    if end < len(reportes):
        nav.append(InlineKeyboardButton("➡️ SIGUIENTE", callback_data=f"reporte_public_page_{pagina+1}"))
    if nav:
        kb.append(nav)
    kb.append([InlineKeyboardButton("◀️ VOLVER", callback_data="reporte_menu")])
    return kb


# ================= HANDLERS PRINCIPALES =================
async def menu_reportes_principal(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Muestra el menú principal de reportes."""
    query = update.callback_query
    await safe_answer(query)
    user_id = query.from_user.id
    texto = (
        f"🌀 ──────────────── 🌀\n"
        f"🐞 SISTEMA DE REPORTES\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"Reporta errores para ayudarnos a mejorar.\n"
        f"Los reportes serán revisados por administradores.\n"
        f"Cuando un reporte sea aceptado, aparecerá aquí.\n"
        f"Luego podrá ser marcado como solucionado.\n"
        f"🌀 ──────────────── 🌀"
    )
    keyboard = menu_reportes_principal_keyboard(user_id)
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/reportes_bugs.jpg")

# ---------- CREACIÓN DE REPORTE (Conversación) ----------
async def reporte_nuevo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Inicia la conversación para crear un nuevo reporte."""
    query = update.callback_query
    await safe_answer(query)
    context.user_data.pop('reporte_titulo', None)
    context.user_data.pop('reporte_descripcion', None)

    mensaje = (
        "🐞 <b>REPORTAR BUG</b>\n\n"
        "Escribe el <b>TITULO</b> del bug (max 100 caracteres):\n"
        "Ejemplo: \"Las minas no producen metal\""
    )
    keyboard = [[InlineKeyboardButton("◀️ CANCELAR", callback_data="reporte_cancelar")]]
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/reportes_bugs.jpg")
    return ESPERANDO_TITULO

async def recibir_titulo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Recibe el título del reporte."""
    titulo = update.message.text.strip()
    if len(titulo) > 100:
        await update.message.reply_text(
            "❌ El título es demasiado largo (max 100). Escribe otro:",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("◀️ CANCELAR", callback_data="reporte_cancelar")]])
        )
        return ESPERANDO_TITULO
    if len(titulo) < 5:
        await update.message.reply_text(
            "❌ El título debe tener al menos 5 caracteres:",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("◀️ CANCELAR", callback_data="reporte_cancelar")]])
        )
        return ESPERANDO_TITULO
    context.user_data['reporte_titulo'] = titulo
    mensaje = (
        "Ahora escribe la <b>DESCRIPCIÓN</b> del bug (max 1000 caracteres):\n"
        "Explica detalladamente qué ocurría, cómo reproducirlo, etc."
    )
    keyboard = [[InlineKeyboardButton("◀️ CANCELAR", callback_data="reporte_cancelar")]]
    await update.message.reply_text(
        text=mensaje,
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="HTML"
    )
    return ESPERANDO_DESCRIPCION

async def recibir_descripcion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Recibe la descripción del reporte."""
    descripcion = update.message.text.strip()
    if len(descripcion) > 1000:
        await update.message.reply_text(
            "❌ La descripción es demasiado larga (max 1000). Escribe otra:",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("◀️ CANCELAR", callback_data="reporte_cancelar")]])
        )
        return ESPERANDO_DESCRIPCION

    titulo = context.user_data.get('reporte_titulo')
    if not titulo:
        await update.message.reply_text(
            "❌ No se encontró el título. Por favor, empieza de nuevo desde el menú.",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("◀️ VOLVER", callback_data="reporte_menu")]])
        )
        return ConversationHandler.END

    context.user_data['reporte_descripcion'] = descripcion
    texto = (
        f"✅ <b>RESUMEN DEL REPORTE</b>\n\n"
        f"📌 Título: {titulo}\n"
        f"📝 Descripción: {descripcion[:200]}...\n\n"
        f"¿Enviar este reporte al administrador?\n"
        f"(El reporte no será visible para otros usuarios hasta que el admin lo acepte)."
    )
    keyboard = [
        [InlineKeyboardButton("✅ ENVIAR", callback_data="reporte_confirmar_envio")],
        [InlineKeyboardButton("❌ CANCELAR", callback_data="reporte_cancelar")]
    ]
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/reportes_bugs.jpg")
    return CONFIRMAR_ENVIO

async def confirmar_envio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Confirma el envío del reporte y lo guarda."""
    query = update.callback_query
    await safe_answer(query)
    user_id = query.from_user.id
    username = obtener_username(user_id)
    titulo = context.user_data.get('reporte_titulo')
    descripcion = context.user_data.get('reporte_descripcion')
    if not titulo or not descripcion:
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="reporte_menu")]]
        await enviar_menu_con_foto(update, "❌ Datos incompletos. Intenta de nuevo.", keyboard, "HTML", imagen="themas/reportes_bugs.jpg")
        return ConversationHandler.END
    reporte_id = crear_reporte(user_id, username, titulo, descripcion)
    texto = (
        f"✅ <b>Reporte #{reporte_id} enviado correctamente.</b>\n\n"
        f"El administrador lo revisará. Si es aceptado, aparecerá en la lista de bugs.\n"
        f"Cuando sea solucionado, se actualizará el estado."
    )
    keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="reporte_menu")]]
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/reportes_bugs.jpg")
    context.user_data.pop('reporte_titulo', None)
    context.user_data.pop('reporte_descripcion', None)
    return ConversationHandler.END

async def cancelar_reporte_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Cancela la creación del reporte.
    🔒 FIX: renombrada de `cancelar_reporte` a `cancelar_reporte_handler` para
    evitar colisión con la función de BD `cancelar_reporte_db`."""
    if update.callback_query:
        query = update.callback_query
        await safe_answer(query)
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="reporte_menu")]]
        await enviar_menu_con_foto(update, "❌ Reporte cancelado.", keyboard, "HTML", imagen="themas/reportes_bugs.jpg")
    else:
        await update.message.reply_text(
            "❌ Reporte cancelado.",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("◀️ VOLVER", callback_data="reporte_menu")]])
        )
    context.user_data.pop('reporte_titulo', None)
    context.user_data.pop('reporte_descripcion', None)
    return ConversationHandler.END

# ---------- LISTA PÚBLICA DE REPORTES ----------
async def lista_publica(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Muestra la lista pública de reportes (activos y solucionados)."""
    query = update.callback_query
    await safe_answer(query)
    activos = listar_reportes(estado="activo")
    solucionados = listar_reportes(estado="solucionado")
    todos = activos + solucionados
    todos.sort(key=lambda x: x["fecha_creacion"], reverse=True)
    if not todos:
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="reporte_menu")]]
        await enviar_menu_con_foto(update, "📭 No hay bugs reportados aún.", keyboard, "HTML", imagen="themas/reportes_bugs.jpg")
        return
    context.user_data['reportes_publicos'] = todos
    context.user_data['pagina_publica'] = 0
    await mostrar_pagina_publica(update, context, 0)

async def mostrar_pagina_publica(update: Update, context: ContextTypes.DEFAULT_TYPE, pagina):
    """Muestra una página de la lista pública."""
    query = update.callback_query
    reportes = context.user_data.get('reportes_publicos', [])
    if not reportes:
        await lista_publica(update, context)
        return
    start = pagina * ITEMS_POR_PAGINA
    end = min(start + ITEMS_POR_PAGINA, len(reportes))
    texto = "🌀 ──────────────── 🌀\n📋 <b>REPORTES DE BUGS</b>\n🌀 ──────────────── 🌀\n\n"
    for r in reportes[start:end]:
        estado_texto = "✅ SOLUCIONADO" if r["estado"] == "solucionado" else "⚠️ ACTIVO (pendiente de solución)"
        # 🔒 FIX: usar helper con fallback
        fecha = formatear_fecha_iso(r.get("fecha_creacion"), "%d/%m/%Y")
        texto += (
            f"<b>#{r['id']}</b> - {r['titulo'][:50]}\n"
            f"👤 {r['usuario_nombre']} · {fecha}\n"
            f"🔹 Estado: {estado_texto}\n\n"
        )
    keyboard = generar_lista_publica(reportes, pagina)
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/reportes_bugs.jpg")

async def detalle_publico(update: Update, context: ContextTypes.DEFAULT_TYPE, reporte_id):
    """Muestra el detalle de un reporte desde la vista pública."""
    query = update.callback_query
    r = obtener_reporte(reporte_id)
    if not r or r["estado"] not in ("activo", "solucionado"):
        # 🔒 FIX: usar enviar_menu_con_foto
        await enviar_menu_con_foto(
            update,
            "❌ Reporte no disponible o aún no aceptado por el admin.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="reporte_lista_publica")]],
            "HTML",
            imagen="themas/reportes_bugs.jpg"
        )
        return
    # 🔒 FIX: helper con fallback
    fecha_crea = formatear_fecha_iso(r.get("fecha_creacion"))
    estadotext = "⚠️ ACTIVO (pendiente de solución)" if r["estado"] == "activo" else "✅ SOLUCIONADO"
    texto = (
        f"🌀 ──────────────── 🌀\n"
        f"🔍 <b>REPORTE #{r['id']}</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"📌 <b>Título:</b> {r['titulo']}\n"
        f"📝 <b>Descripción:</b>\n{r['descripcion']}\n\n"
        f"👤 <b>Reportado por:</b> {r['usuario_nombre']}\n"
        f"📅 <b>Fecha:</b> {fecha_crea}\n"
        f"🔹 <b>Estado:</b> {estadotext}\n"
        f"🌀 ──────────────── 🌀"
    )
    keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="reporte_lista_publica")]]
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/reportes_bugs.jpg")


# ================= ADMINISTRACIÓN =================
async def admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Muestra el panel de administración de reportes."""
    query = update.callback_query
    await safe_answer(query)
    if not es_admin_global(query.from_user.id):
        # 🔒 FIX: usar enviar_menu_con_foto
        await enviar_menu_con_foto(
            update,
            "❌ Solo administradores.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="reporte_menu")]],
            "HTML",
            imagen="themas/reportes_bugs.jpg"
        )
        return
    texto = (
        f"🌀 ──────────────── 🌀\n"
        f"🐞 <b>GESTIÓN DE REPORTES (ADMIN)</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"📋 Pendientes: esperando aceptación.\n"
        f"⚙️ Activos: ya visibles, puedes solucionarlos.\n"
        f"✅ Solucionados: históricos.\n"
        f"🗑️ Cancelados: reportes no aceptados.\n\n"
        f"Selecciona una opción:"
    )
    keyboard = admin_panel_keyboard()
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/reportes_bugs.jpg")

async def admin_listar(update: Update, context: ContextTypes.DEFAULT_TYPE, estado_accion):
    """Lista reportes según la categoría seleccionada en el panel admin."""
    query = update.callback_query
    await safe_answer(query)
    if estado_accion == 'pendientes':
        reportes = listar_reportes(estado="pendiente")
        titulo = "📋 REPORTES PENDIENTES"
        accion = "pendiente"
    elif estado_accion == 'activos':
        data = cargar_reportes()
        reportes = [r for r in data.values() if r["estado"] in ("pendiente", "activo")]
        reportes.sort(key=lambda x: x["fecha_creacion"], reverse=True)
        titulo = "⚙️ REPORTES PENDIENTES Y ACTIVOS (solucionar)"
        accion = "activos"
    elif estado_accion == 'solucionados':
        reportes = listar_reportes(estado="solucionado")
        titulo = "✅ REPORTES SOLUCIONADOS"
        accion = "solucionado"
    elif estado_accion == 'cancelados':
        # 🔒 FIX: ya no duplica cancelados (listar_reportes corregido)
        reportes = listar_reportes(estado="cancelado")
        titulo = "🗑️ REPORTES CANCELADOS"
        accion = "cancelado"
    elif estado_accion == 'todos':
        data = cargar_reportes()
        reportes = list(data.values())
        reportes.sort(key=lambda x: x["fecha_creacion"], reverse=True)
        titulo = "📜 TODOS LOS REPORTES (gestionar)"
        accion = "todos"
    else:
        data = cargar_reportes()
        reportes = list(data.values())
        reportes.sort(key=lambda x: x["fecha_creacion"], reverse=True)
        titulo = "📜 TODOS LOS REPORTES"
        accion = "todos"

    if not reportes:
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="reporte_admin_panel")]]
        await enviar_menu_con_foto(update, f"{titulo}\n\n📭 No hay reportes.", keyboard, "HTML", imagen="themas/reportes_bugs.jpg")
        return
    context.user_data['admin_reportes_lista'] = reportes
    context.user_data['admin_accion'] = accion
    await mostrar_pagina_admin(update, context, 0, titulo, reportes, accion)

async def mostrar_pagina_admin(update: Update, context: ContextTypes.DEFAULT_TYPE, pagina, titulo, reportes, accion):
    """Muestra una página de la lista de administración."""
    query = update.callback_query
    start = pagina * ITEMS_POR_PAGINA
    end = min(start + ITEMS_POR_PAGINA, len(reportes))
    texto = f"{titulo}\n\n"
    for r in reportes[start:end]:
        estado_nombre = {
            "pendiente": "⏳ Pendiente",
            "activo": "⚠️ Activo",
            "solucionado": "✅ Solucionado",
            "cancelado": "❌ Cancelado"
        }.get(r["estado"], r["estado"])
        texto += f"🔹 <b>#{r['id']}</b> - {r['titulo'][:40]}\n   👤 {r['usuario_nombre']} · {estado_nombre}\n\n"
    keyboard = generar_lista_reportes_admin(reportes, accion, pagina)
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/reportes_bugs.jpg")

# ---------- DETALLE DE REPORTE PARA ADMIN ----------
async def admin_detalle(update: Update, context: ContextTypes.DEFAULT_TYPE, reporte_id: int):
    """Muestra el detalle de un reporte con botones según su estado."""
    query = update.callback_query
    await safe_answer(query)
    r = obtener_reporte(reporte_id)
    if not r:
        # 🔒 FIX: usar enviar_menu_con_foto
        await enviar_menu_con_foto(
            update,
            "❌ Reporte no encontrado (posiblemente eliminado).",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="reporte_admin_panel")]],
            "HTML",
            imagen="themas/reportes_bugs.jpg"
        )
        return

    # 🔒 FIX: usar helper con fallback
    fecha_crea = formatear_fecha_iso(r.get("fecha_creacion"))
    fecha_acep = formatear_fecha_iso(r.get("fecha_aceptacion"))
    fecha_sol = formatear_fecha_iso(r.get("fecha_solucion"))
    fecha_can = formatear_fecha_iso(r.get("fecha_cancelacion"))

    texto = (
        f"🌀 ──────────────── 🌀\n"
        f"🔍 <b>REPORTE #{r['id']}</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"📌 <b>Título:</b> {r['titulo']}\n"
        f"📝 <b>Descripción:</b>\n{r['descripcion']}\n\n"
        f"👤 <b>Reportado por:</b> {r['usuario_nombre']} (ID: {r['usuario_id']})\n"
        f"📅 <b>Creación:</b> {fecha_crea}\n"
        f"✅ <b>Aceptado:</b> {fecha_acep}\n"
        f"🔧 <b>Solucionado:</b> {fecha_sol}\n"
        f"❌ <b>Cancelado:</b> {fecha_can}\n"
        f"🔹 <b>Estado actual:</b> {r['estado'].upper()}\n"
        f"🌀 ──────────────── 🌀"
    )

    keyboard = []
    if r["estado"] == "pendiente":
        keyboard.append([
            InlineKeyboardButton("✅ ACEPTAR", callback_data=f"reporte_admin_aceptar_{r['id']}"),
            InlineKeyboardButton("❌ CANCELAR", callback_data=f"reporte_admin_cancelar_{r['id']}")
        ])
        keyboard.append([InlineKeyboardButton("🔧 SOLUCIONAR DIRECTAMENTE", callback_data=f"reporte_admin_solucionar_directo_{r['id']}")])
    elif r["estado"] == "activo":
        keyboard.append([InlineKeyboardButton("🔧 SOLUCIONAR", callback_data=f"reporte_admin_solucionar_{r['id']}")])
    elif r["estado"] == "solucionado":
        keyboard.append([InlineKeyboardButton("🗑️ ELIMINAR REPORTE", callback_data=f"reporte_admin_eliminar_solicitar_{r['id']}")])
    keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="reporte_admin_panel")])

    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/reportes_bugs.jpg")

# ---------- ACCIONES SOBRE REPORTES ----------
async def admin_aceptar(update: Update, context: ContextTypes.DEFAULT_TYPE, reporte_id: int):
    """Acepta un reporte pendiente: notifica al grupo y al usuario."""
    query = update.callback_query
    await safe_answer(query)
    r = obtener_reporte(reporte_id)
    if not r or r["estado"] != "pendiente":
        # 🔒 FIX: usar enviar_menu_con_foto
        await enviar_menu_con_foto(
            update,
            "❌ Este reporte ya no está pendiente o no existe.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="reporte_admin_panel")]],
            "HTML",
            imagen="themas/reportes_bugs.jpg"
        )
        return

    # 🔒 FIX: helper con fallback
    fecha = formatear_fecha_iso(r.get("fecha_creacion"))
    texto_grupo = (
        f"🐞 <b>NUEVO REPORTE DE BUG</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🔹 <b>#{r['id']}</b> - {r['titulo']}\n"
        f"👤 Reportado por: {r['usuario_nombre']}\n"
        f"📅 Fecha: {fecha}\n"
        f"🔹 Estado: <b>PENDIENTE</b> ⏳\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━━"
    )
    msg = await enviar_notificacion(
        tipo="reportes",
        mensaje=texto_grupo,
        bot=context.bot,
        parse_mode="HTML"
    )
    if msg:
        aceptar_reporte(reporte_id, mensaje_grupo_id=msg.message_id, chat_grupo_id=msg.chat_id)
        logger.info(f"📨 Reporte #{reporte_id} aceptado y notificado al grupo.")
    else:
        aceptar_reporte(reporte_id)
        logger.warning(f"⚠️ No se pudo enviar notificación para reporte #{reporte_id}, pero se aceptó.")

    try:
        await context.bot.send_message(
            chat_id=r['usuario_id'],
            text=f"✅ <b>Tu reporte #{r['id']} ha sido ACEPTADO</b>.\n\n"
                 f"Ahora es visible para todos. Pronto será solucionado.\n"
                 f"Gracias por tu colaboración.",
            parse_mode="HTML"
        )
    except Exception as e:
        logger.error(f"❌ No se pudo notificar al usuario {r['usuario_id']}: {e}")

    texto = f"✅ Reporte #{reporte_id} ACEPTADO.\n\nSe notificó al grupo y al usuario creador."
    keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="reporte_admin_panel")]]
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/reportes_bugs.jpg")

async def admin_cancelar(update: Update, context: ContextTypes.DEFAULT_TYPE, reporte_id: int):
    """Cancela un reporte pendiente: notifica al usuario y ofrece ticket."""
    query = update.callback_query
    await safe_answer(query)
    r = obtener_reporte(reporte_id)
    if not r or r["estado"] != "pendiente":
        # 🔒 FIX: usar enviar_menu_con_foto
        await enviar_menu_con_foto(
            update,
            "❌ Este reporte ya no está pendiente o no existe.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="reporte_admin_panel")]],
            "HTML",
            imagen="themas/reportes_bugs.jpg"
        )
        return

    # 🔒 FIX: llamar a la versión DB correcta (antes colisionaba con la async)
    cancelar_reporte_db(reporte_id)

    try:
        ticket_keyboard = InlineKeyboardMarkup([[
            InlineKeyboardButton("📩 ABRIR TICKET", callback_data=f"ticket_reporte_{r['id']}")
        ]])
        await context.bot.send_message(
            chat_id=r['usuario_id'],
            text=f"❌ <b>Tu reporte #{r['id']} ha sido CANCELADO</b> por el administrador.\n\n"
                 f"Si deseas saber el motivo, presiona el botón para abrir un ticket.\n"
                 f"Un administrador te atenderá.",
            parse_mode="HTML",
            reply_markup=ticket_keyboard
        )
    except Exception as e:
        logger.error(f"❌ No se pudo notificar al usuario {r['usuario_id']}: {e}")

    texto = f"❌ Reporte #{reporte_id} CANCELADO.\n\nSe notificó al usuario creador."
    keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="reporte_admin_panel")]]
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/reportes_bugs.jpg")

async def admin_solucionar(update: Update, context: ContextTypes.DEFAULT_TYPE, reporte_id: int):
    """Soluciona un reporte activo: edita mensaje en grupo y notifica al usuario."""
    query = update.callback_query
    await safe_answer(query)
    r = obtener_reporte(reporte_id)
    if not r or r["estado"] != "activo":
        # 🔒 FIX: usar enviar_menu_con_foto
        await enviar_menu_con_foto(
            update,
            "❌ Solo puedes solucionar reportes en estado ACTIVO.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="reporte_admin_panel")]],
            "HTML",
            imagen="themas/reportes_bugs.jpg"
        )
        return

    solucionar_reporte(reporte_id)

    if r.get("mensaje_grupo_id") and r.get("chat_grupo_id"):
        try:
            # 🔒 FIX: helper con fallback
            fecha = formatear_fecha_iso(r.get("fecha_creacion"))
            texto_editado = (
                f"🐞 <b>NUEVO REPORTE DE BUG</b>\n"
                f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                f"🔹 <b>#{r['id']}</b> - {r['titulo']}\n"
                f"👤 Reportado por: {r['usuario_nombre']}\n"
                f"📅 Fecha: {fecha}\n"
                f"🔹 Estado: <b>SOLUCIONADO</b> ✅\n"
                f"━━━━━━━━━━━━━━━━━━━━━━━━━━"
            )
            await context.bot.edit_message_text(
                chat_id=r['chat_grupo_id'],
                message_id=r['mensaje_grupo_id'],
                text=texto_editado,
                parse_mode="HTML"
            )
            logger.info(f"📝 Mensaje del reporte #{reporte_id} actualizado a SOLUCIONADO.")
        except Exception as e:
            logger.error(f"❌ Error al editar mensaje en grupo: {e}")

    try:
        await context.bot.send_message(
            chat_id=r['usuario_id'],
            text=f"🔧 <b>Tu reporte #{r['id']} ha sido SOLUCIONADO</b>.\n\n"
                 f"El bug ha sido corregido. ¡Gracias por reportarlo!",
            parse_mode="HTML"
        )
    except Exception as e:
        logger.error(f"❌ No se pudo notificar al usuario {r['usuario_id']}: {e}")

    texto = f"✅ Reporte #{reporte_id} marcado como SOLUCIONADO.\n\nEl mensaje en el grupo ha sido actualizado y el usuario fue notificado."
    keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="reporte_admin_panel")]]
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/reportes_bugs.jpg")

async def admin_solucionar_directo(update: Update, context: ContextTypes.DEFAULT_TYPE, reporte_id: int):
    """Soluciona directamente un reporte pendiente (sin pasar por activo)."""
    query = update.callback_query
    await safe_answer(query)
    r = obtener_reporte(reporte_id)
    if not r or r["estado"] != "pendiente":
        # 🔒 FIX: usar enviar_menu_con_foto
        await enviar_menu_con_foto(
            update,
            "❌ Este reporte ya no está pendiente o no existe.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="reporte_admin_panel")]],
            "HTML",
            imagen="themas/reportes_bugs.jpg"
        )
        return

    solucionar_reporte(reporte_id)

    # 🔒 FIX: helper con fallback
    fecha = formatear_fecha_iso(r.get("fecha_creacion"))
    texto_grupo = (
        f"🐞 <b>REPORTE DE BUG SOLUCIONADO</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🔹 <b>#{r['id']}</b> - {r['titulo']}\n"
        f"👤 Reportado por: {r['usuario_nombre']}\n"
        f"📅 Fecha: {fecha}\n"
        f"🔹 Estado: <b>SOLUCIONADO</b> ✅\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━━"
    )
    msg = await enviar_notificacion(
        tipo="reportes",
        mensaje=texto_grupo,
        bot=context.bot,
        parse_mode="HTML"
    )
    if msg:
        data = cargar_reportes()
        if str(reporte_id) in data:
            data[str(reporte_id)]["mensaje_grupo_id"] = msg.message_id
            data[str(reporte_id)]["chat_grupo_id"] = msg.chat_id
            guardar_reportes(data)
        logger.info(f"📨 Reporte #{reporte_id} solucionado directamente y notificado al grupo.")
    else:
        logger.warning(f"⚠️ No se pudo enviar notificación para reporte #{reporte_id} (solución directa).")

    try:
        await context.bot.send_message(
            chat_id=r['usuario_id'],
            text=f"🔧 <b>Tu reporte #{r['id']} ha sido SOLUCIONADO</b>.\n\n"
                 f"El bug ha sido corregido. ¡Gracias por reportarlo!",
            parse_mode="HTML"
        )
    except Exception as e:
        logger.error(f"❌ No se pudo notificar al usuario {r['usuario_id']}: {e}")

    texto = f"✅ Reporte #{reporte_id} marcado como SOLUCIONADO (directo).\n\nSe envió notificación al grupo y al usuario."
    keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="reporte_admin_panel")]]
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/reportes_bugs.jpg")

# ---------- ELIMINACIÓN DE REPORTE SOLUCIONADO ----------
async def admin_eliminar_solicitar(update: Update, context: ContextTypes.DEFAULT_TYPE, reporte_id: int):
    """Solicita confirmación para eliminar un reporte solucionado."""
    query = update.callback_query
    await safe_answer(query)
    r = obtener_reporte(reporte_id)
    if not r or r.get("estado") != "solucionado":
        # 🔒 FIX: usar enviar_menu_con_foto
        await enviar_menu_con_foto(
            update,
            "❌ Solo puedes eliminar reportes SOLUCIONADOS.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="reporte_admin_panel")]],
            "HTML",
            imagen="themas/reportes_bugs.jpg"
        )
        return

    texto = (
        f"⚠️ <b>¿Seguro que quieres eliminar el reporte #{r.get('id', '?')}?</b>\n\n"
        f"📌 {r.get('titulo', 'Sin título')}\n"
        f"👤 {r.get('usuario_nombre', 'Desconocido')}\n\n"
        f"Esta acción eliminará el reporte de la base de datos y borrará el mensaje del grupo.\n"
        f"<b>No se puede deshacer.</b>"
    )
    keyboard = [
        [
            InlineKeyboardButton("✅ SÍ, ELIMINAR", callback_data=f"reporte_admin_eliminar_confirmar_{r.get('id')}"),
            InlineKeyboardButton("❌ NO, CANCELAR", callback_data=f"reporte_admin_eliminar_cancelar_{r.get('id')}")
        ]
    ]
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/reportes_bugs.jpg")

async def admin_eliminar_confirmar(update: Update, context: ContextTypes.DEFAULT_TYPE, reporte_id: int):
    """Confirma la eliminación del reporte: borra de BD y elimina mensaje del grupo."""
    query = update.callback_query
    await safe_answer(query)
    r = obtener_reporte(reporte_id)
    if not r or r.get("estado") != "solucionado":
        # 🔒 FIX: usar enviar_menu_con_foto
        await enviar_menu_con_foto(
            update,
            "❌ Este reporte ya no existe o no está solucionado.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="reporte_admin_panel")]],
            "HTML",
            imagen="themas/reportes_bugs.jpg"
        )
        return

    if r.get("mensaje_grupo_id") and r.get("chat_grupo_id"):
        try:
            await context.bot.delete_message(
                chat_id=r['chat_grupo_id'],
                message_id=r['mensaje_grupo_id']
            )
            logger.info(f"🗑️ Mensaje del reporte #{reporte_id} eliminado del grupo.")
        except Exception as e:
            logger.error(f"❌ Error al eliminar mensaje del grupo: {e}")

    try:
        await context.bot.send_message(
            chat_id=r.get('usuario_id'),
            text=f"🗑️ <b>Tu reporte #{r.get('id')} ha sido ELIMINADO</b> del sistema por el administrador.\n\n"
                 f"El bug ya fue solucionado y el reporte ha sido retirado.",
            parse_mode="HTML"
        )
    except Exception as e:
        logger.error(f"❌ No se pudo notificar al usuario {r.get('usuario_id')}: {e}")

    if eliminar_reporte_permanentemente(reporte_id):
        texto = f"🗑️ Reporte #{reporte_id} ELIMINADO permanentemente.\n\nEl mensaje del grupo fue borrado y el usuario fue notificado."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="reporte_admin_panel")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/reportes_bugs.jpg")
    else:
        texto = f"❌ No se pudo eliminar el reporte #{reporte_id}. Es posible que ya no exista."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="reporte_admin_panel")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/reportes_bugs.jpg")

async def admin_eliminar_cancelar(update: Update, context: ContextTypes.DEFAULT_TYPE, reporte_id: int):
    """Cancela la eliminación y vuelve al detalle del reporte.
    🔒 FIX: no llamar a safe_answer aquí porque admin_detalle ya lo hace.
    Antes había doble query.answer() → BadRequest 'already answered'."""
    # 🔒 No hacemos safe_answer aquí; admin_detalle lo hace internamente.
    await admin_detalle(update, context, reporte_id)

# ---------- TICKET POR CANCELACIÓN ----------
async def ticket_reporte(update: Update, context: ContextTypes.DEFAULT_TYPE, reporte_id: int):
    """Abre un ticket para que el usuario pregunte por qué se canceló su reporte."""
    query = update.callback_query
    await safe_answer(query)
    r = obtener_reporte(reporte_id)
    if not r:
        # 🔒 FIX: usar enviar_menu_con_foto
        await enviar_menu_con_foto(
            update,
            "❌ Reporte no encontrado.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="reporte_menu")]],
            "HTML",
            imagen="themas/reportes_bugs.jpg"
        )
        return
    texto_ticket = (
        f"📩 <b>SOLICITUD DE TICKET</b>\n"
        f"Usuario: {r['usuario_nombre']} (ID: {r['usuario_id']})\n"
        f"Reporte cancelado: #{r['id']} - {r['titulo']}\n"
        f"Motivo: El usuario desea saber por qué fue cancelado.\n"
        f"Por favor, atiende a este usuario en privado."
    )
    await enviar_notificacion(
        tipo="reportes",
        mensaje=texto_ticket,
        bot=context.bot,
        parse_mode="HTML"
    )
    keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="reporte_menu")]]
    await enviar_menu_con_foto(update, "✅ Tu solicitud ha sido enviada. Un administrador te contactará en breve.\n\n◀️ Puedes volver al menú principal.", keyboard, "HTML", imagen="themas/reportes_bugs.jpg")


# ================= CALLBACK ROUTER =================
async def reportes_callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Router principal para todos los callbacks relacionados con reportes.
    """
    # 🔒 FIX: validar callback_query
    if not update.callback_query:
        return ConversationHandler.END
    query = update.callback_query
    data = query.data
    user_id = query.from_user.id
    es_admin = es_admin_global(user_id)

    # Menú principal
    if data == "reporte_menu":
        await menu_reportes_principal(update, context)
        return
    if data == "reporte_nuevo":
        return await reporte_nuevo(update, context)
    if data == "reporte_lista_publica":
        await lista_publica(update, context)
        return
    if data == "reporte_confirmar_envio":
        return await confirmar_envio(update, context)
    if data == "reporte_cancelar":
        await cancelar_reporte_handler(update, context)
        return

    # Navegación pública
    if data.startswith("reporte_public_page_"):
        try:
            pagina = int(data.split("_")[3])
        except (IndexError, ValueError):
            pagina = 0
        await mostrar_pagina_publica(update, context, pagina)
        return
    if data.startswith("reporte_detalle_"):
        try:
            rid = int(data.rsplit('_', 1)[1])
        except (IndexError, ValueError):
            await safe_answer(query, "❌ Datos inválidos.", show_alert=True)
            return
        await detalle_publico(update, context, rid)
        return

    # Ticket
    if data.startswith("ticket_reporte_"):
        try:
            rid = int(data.rsplit('_', 1)[1])
        except (IndexError, ValueError):
            await safe_answer(query, "❌ Datos inválidos.", show_alert=True)
            return
        await ticket_reporte(update, context, rid)
        return

    # Admin: solo permitir si es admin
    if not es_admin:
        await safe_answer(query, "No autorizado", show_alert=True)
        return

    # Panel admin y listados
    if data == "reporte_admin_panel":
        await admin_panel(update, context)
        return
    if data == "reporte_admin_pendientes":
        await admin_listar(update, context, "pendientes")
        return
    if data == "reporte_admin_activos":
        await admin_listar(update, context, "activos")
        return
    if data == "reporte_admin_solucionados":
        await admin_listar(update, context, "solucionados")
        return
    if data == "reporte_admin_cancelados":
        await admin_listar(update, context, "cancelados")
        return
    if data == "reporte_admin_todos":
        await admin_listar(update, context, "todos")
        return

    # Paginación admin
    if data.startswith("reporte_admin_page_"):
        parts = data.split("_")
        try:
            accion = parts[3]
            pagina = int(parts[4])
        except (IndexError, ValueError):
            await safe_answer(query, "❌ Datos inválidos.", show_alert=True)
            return
        reportes = context.user_data.get('admin_reportes_lista', [])
        titulo = {
            "pendiente": "📋 REPORTES PENDIENTES",
            "activos": "⚙️ REPORTES PENDIENTES Y ACTIVOS",
            "solucionado": "✅ REPORTES SOLUCIONADOS",
            "cancelado": "🗑️ REPORTES CANCELADOS",
            "todos": "📜 TODOS LOS REPORTES"
        }.get(accion, "📜 REPORTES")
        await mostrar_pagina_admin(update, context, pagina, titulo, reportes, accion)
        return

    # Detalle de reporte (admin)
    if data.startswith("reporte_admin_detalle_"):
        try:
            rid = int(data.rsplit('_', 1)[1])
        except (IndexError, ValueError):
            await safe_answer(query, "❌ Datos inválidos.", show_alert=True)
            return
        await admin_detalle(update, context, rid)
        return

    # Acciones sobre reporte (admin)
    # 🔒 CRÍTICO: ORDEN importa. Los patrones más específicos PRIMERO.
    if data.startswith("reporte_admin_solucionar_directo_"):
        try:
            rid = int(data.rsplit('_', 1)[1])
        except (IndexError, ValueError):
            await safe_answer(query, "❌ Datos inválidos.", show_alert=True)
            return
        await admin_solucionar_directo(update, context, rid)
        return
    if data.startswith("reporte_admin_solucionar_"):
        try:
            rid = int(data.rsplit('_', 1)[1])
        except (IndexError, ValueError):
            await safe_answer(query, "❌ Datos inválidos.", show_alert=True)
            return
        await admin_solucionar(update, context, rid)
        return
    if data.startswith("reporte_admin_aceptar_"):
        try:
            rid = int(data.rsplit('_', 1)[1])
        except (IndexError, ValueError):
            await safe_answer(query, "❌ Datos inválidos.", show_alert=True)
            return
        await admin_aceptar(update, context, rid)
        return
    if data.startswith("reporte_admin_cancelar_"):
        try:
            rid = int(data.rsplit('_', 1)[1])
        except (IndexError, ValueError):
            await safe_answer(query, "❌ Datos inválidos.", show_alert=True)
            return
        await admin_cancelar(update, context, rid)
        return
    # 🔒 CRÍTICO: _confirmar_ y _cancelar_ ANTES del genérico _solicitar_
    if data.startswith("reporte_admin_eliminar_confirmar_"):
        try:
            rid = int(data.rsplit('_', 1)[1])
        except (IndexError, ValueError):
            await safe_answer(query, "❌ Datos inválidos.", show_alert=True)
            return
        await admin_eliminar_confirmar(update, context, rid)
        return
    if data.startswith("reporte_admin_eliminar_cancelar_"):
        try:
            rid = int(data.rsplit('_', 1)[1])
        except (IndexError, ValueError):
            await safe_answer(query, "❌ Datos inválidos.", show_alert=True)
            return
        await admin_eliminar_cancelar(update, context, rid)
        return
    if data.startswith("reporte_admin_eliminar_solicitar_"):
        try:
            rid = int(data.rsplit('_', 1)[1])
        except (IndexError, ValueError):
            await safe_answer(query, "❌ Datos inválidos.", show_alert=True)
            return
        await admin_eliminar_solicitar(update, context, rid)
        return

    logger.warning(f"Callback no manejado en reportes: {data}")
    await safe_answer(query, "❌ Opción no válida.", show_alert=True)
    return ConversationHandler.END


# ================= CONVERSATION HANDLER =================
def obtener_conversation_handlers_reportes():
    """
    Devuelve una lista con el ConversationHandler para la creación de reportes.
    """
    reporte_conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(reporte_nuevo, pattern="^reporte_nuevo$")],
        states={
            ESPERANDO_TITULO: [MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_titulo)],
            ESPERANDO_DESCRIPCION: [MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_descripcion)],
            CONFIRMAR_ENVIO: [CallbackQueryHandler(confirmar_envio, pattern="^reporte_confirmar_envio$")],
        },
        fallbacks=[
            CommandHandler("cancelar", cancelar_reporte_handler),
            CallbackQueryHandler(cancelar_reporte_handler, pattern="^reporte_cancelar$")
        ],
        name="reportes_conversation",
        persistent=False
    )
    return [reporte_conv]


# ================= EXPORTACIÓN =================
__all__ = [
    'reportes_callback_handler',
    'obtener_conversation_handlers_reportes',
    'menu_reportes_principal',
    'safe_answer',
]
