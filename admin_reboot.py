#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
🔄 SISTEMA DE REINICIO DEL SERVIDOR - admin_reboot.py
Permite a los administradores globales reiniciar el bot con aviso a todos los usuarios.
✅ Registro en sistema de tiempo real
✅ Broadcast durante el proceso
✅ Conteo regresivo interactivo
✅ Cancelación segura
📸 MODIFICADO: Menús con imagen loging.jpg
🔧 CORREGIDO: Separadores ajustados a 20 caracteres
🔧 CORREGIDO: safe_answer en TODAS las query.answer() (evita crash "Query is too old")
🔧 CORREGIDO: edit_message_caption cuando el mensaje tiene foto (antes crasheaba con edit_message_text)
🔧 CORREGIDO: eliminado acceso invalido a update.callback_query.message._context
🔧 CORREGIDO: reinicio cross-platform (Windows usa taskkill, Linux/Mac usa pkill)
🔧 CORREGIDO: gestor inicializado a None fuera del try (evita NameError)
🔧 CORREGIDO: reboot_task envuelto en try/except (evita crash silencioso en asyncio.create_task)
🔧 CORREGIDO: reboot_in_progress se libera solo al terminar la tarea o al cancelar
"""

import os
import sys
import asyncio
import logging
import platform
from pathlib import Path
from datetime import datetime, timedelta
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.error import BadRequest
from telegram.ext import ContextTypes, CallbackQueryHandler, CommandHandler

from auth_system import es_admin_global, obtener_sesion, USUARIOS_GLOBAL_FILE, enviar_menu_con_foto
from database import load_json

# ========== RUTA DE LA IMAGEN ==========
BASE_DIR = Path(__file__).resolve().parent
IMAGEN_LOGING = os.path.join(BASE_DIR, "themas", "loging.jpg")

logger = logging.getLogger(__name__)

# ============================================================
# HELPER: safe_answer
# ============================================================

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

# ============================================================
# HELPER: editar mensaje (con soporte para foto)
# ============================================================

async def editar_mensaje_seguro(message, texto: str, reply_markup=None, parse_mode="HTML"):
    """🛡️ Edita un mensaje usando caption si tiene foto, o text si no la tiene.
    Acepta un objeto Message de telegram. Devuelve el Message resultante o None."""
    if not message:
        return None
    try:
        if getattr(message, "photo", None):
            return await message.edit_caption(
                caption=texto,
                reply_markup=reply_markup,
                parse_mode=parse_mode
            )
        else:
            return await message.edit_text(
                text=texto,
                reply_markup=reply_markup,
                parse_mode=parse_mode
            )
    except BadRequest as e:
        s = str(e)
        if "message is not modified" in s.lower():
            logger.debug("ℹ️ Mensaje sin cambios, ignorando edit")
            return None
        logger.error(f"❌ BadRequest al editar mensaje: {e}")
        return None
    except Exception as e:
        logger.error(f"❌ Error al editar mensaje: {e}")
        return None

# ============================================================
# HELPER: matar el proceso del bot (cross-platform)
# ============================================================

def matar_proceso_bot():
    """🔪 Mata el proceso del bot de forma cross-platform.
    Windows: taskkill /F /IM python.exe /FI "WINDOWTITLE eq ..." (mas fragil)
    Linux/Mac: pkill -f
    NOTA: en Windows, si el bot corre como servicio/systemd, esto puede no matarlo.
    Ajustar según el entorno de despliegue."""
    sistema = platform.system().lower()
    try:
        if sistema == "windows":
            # Intentamos matar por línea de comando del script
            os.system('taskkill /F /FI "IMAGENAME eq python.exe" /FI "WINDOWTITLE eq *UltimateXnova*" >nul 2>&1')
            # Fallback adicional por si no mató nada
            os.system('wmic process where "commandline like \'%UltimateXnova%\'" call terminate >nul 2>&1')
        else:
            os.system("pkill -f UltimateXnova.py")
    except Exception as e:
        logger.error(f"❌ Error matando proceso: {e}")

# ============================================================
# FUNCIONES DE BROADCAST
# ============================================================

async def enviar_broadcast(context: ContextTypes.DEFAULT_TYPE, mensaje: str):
    """Envía un mensaje a TODOS los usuarios registrados en el sistema."""
    try:
        data = load_json(USUARIOS_GLOBAL_FILE, {})
    except Exception as e:
        logger.error(f"❌ No se pudo cargar usuarios para broadcast: {e}")
        return
    usuarios = list(data.keys())
    exito = 0
    for uid_str in usuarios:
        try:
            uid = int(uid_str)
            await context.bot.send_message(chat_id=uid, text=mensaje, parse_mode="HTML")
            exito += 1
            await asyncio.sleep(0.05)
        except Exception as e:
            # Silencioso: usuario bloqueó el bot, no es error crítico
            logger.debug(f"No se pudo enviar broadcast a {uid_str}: {e}")
    logger.info(f"📢 Broadcast enviado a {exito} usuarios de {len(usuarios)}")

# ============================================================
# FUNCIÓN DE REINICIO CON REGISTRO EN TIEMPO REAL
# ============================================================

async def reiniciar_servidor(update: Update = None, context: ContextTypes.DEFAULT_TYPE = None, tiempo_total: int = 50):
    """Reinicia el servidor y registra el evento en el sistema de tiempo real."""
    try:
        # ===== REGISTRAR EN SISTEMA DE TIEMPO REAL =====
        try:
            from sistema_tiempo_real import GestorAutoReboot
            from database import get_current_universo

            universo_id = get_current_universo() if get_current_universo else 1
            gestor = GestorAutoReboot(universo_id)
            gestor.registrar_reinicio()
            logger.info(f"🔄 Auto-reboot registrado. Próximo: {gestor.obtener_proximo_reinicio_str()}")
        except Exception as e:
            logger.warning(f"⚠️ No se pudo registrar reinicio en tiempo real: {e}")

        # ===== OBTENER CONTEXTO PARA BROADCAST =====
        # ✅ FIX: ya NO se accede a ._context (no existe en Message)
        # Si context es None pero hay update con bot, lo construimos
        if context is None and update is not None:
            bot = None
            if getattr(update, "callback_query", None):
                bot = update.callback_query.bot
            elif getattr(update, "message", None):
                bot = update.message.bot
            if bot is not None:
                # Contexto mínimo con bot para reutilizar enviar_broadcast
                class _MiniContext:
                    def __init__(self, b):
                        self.bot = b
                context = _MiniContext(bot)

        # ===== BROADCAST INICIAL =====
        if context:
            await enviar_broadcast(
                context,
                f"🌀 ──────────────── 🌀\n"
                f"<b>REINICIO DEL SERVIDOR</b>\n"
                f"🌀 ──────────────── 🌀\n\n"
                f"El servidor se reiniciará en {tiempo_total} segundos.\n"
                f"Por favor, guarda tu progreso. El bot dejará de responder momentáneamente.\n\n"
                f"⏱️ Reinicio en {tiempo_total}s..."
            )

        await asyncio.sleep(tiempo_total)

        if context:
            await enviar_broadcast(
                context,
                f"🌀 ──────────────── 🌀\n"
                f"🔄 El servidor se está reiniciando. El bot volverá en breve.\n"
                f"🌀 ──────────────── 🌀"
            )

        # ===== REINICIAR =====
        logger.info("🔄 Ejecutando reinicio forzado del bot...")
        matar_proceso_bot()
        sys.exit(0)

    except Exception as e:
        logger.error(f"❌ Error al reiniciar servidor: {e}")
        if update and getattr(update, "message", None):
            try:
                await update.message.reply_text(f"❌ Error al reiniciar servidor: {e}")
            except Exception:
                pass
        matar_proceso_bot()
        sys.exit(0)

# ============================================================
# TAREA DE REINICIO CON CONTEO REGRESIVO
# ============================================================

async def reboot_task(update: Update, context: ContextTypes.DEFAULT_TYPE, tiempo_total: int = 50):
    """Tarea asíncrona que muestra el conteo regresivo y luego reinicia."""
    query = update.callback_query
    gestor = None  # ✅ FIX: inicializado fuera del try para evitar NameError

    try:
        # ===== REGISTRAR EN SISTEMA DE TIEMPO REAL =====
        try:
            from sistema_tiempo_real import GestorAutoReboot
            from database import get_current_universo

            universo_id = get_current_universo() if get_current_universo else 1
            gestor = GestorAutoReboot(universo_id)
            gestor.registrar_reinicio()
            logger.info(f"🔄 Auto-reboot registrado. Próximo: {gestor.obtener_proximo_reinicio_str()}")
        except Exception as e:
            logger.warning(f"⚠️ No se pudo registrar reinicio en tiempo real: {e}")

        proximo_str = gestor.obtener_proximo_reinicio_str() if gestor else "Desconocido"

        # ===== MENSAJE INICIAL (con soporte foto) =====
        # ✅ FIX: si el mensaje original tiene foto (porque se mostró con enviar_menu_con_foto),
        #         hay que usar edit_message_caption, no edit_message_text
        mensaje = await editar_mensaje_seguro(
            query.message,
            f"🌀 ──────────────── 🌀\n"
            f"🔄 <b>REINICIANDO SERVIDOR</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"⏱️ El servidor se reiniciará en <b>{tiempo_total}</b> segundos.\n"
            f"⚠️ Por favor, guarda tu progreso y espera.\n\n"
            f"<i>No se perderán datos, solo se reiniciará el bot.</i>\n\n"
            f"📅 Próximo reinicio programado: {proximo_str}",
        )

        # Si el mensaje no se pudo editar, seguimos igual (broadcast funciona)

        # ===== BROADCAST INICIAL =====
        await enviar_broadcast(
            context,
            f"🌀 ──────────────── 🌀\n"
            f"<b>AVISO DEL SISTEMA</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"El servidor se reiniciará en {tiempo_total} segundos.\n"
            f"Por favor, guarda tu progreso. El bot dejará de responder momentáneamente.\n\n"
            f"⏱️ Reinicio en {tiempo_total}s..."
        )

        # ===== CONTEO REGRESIVO =====
        for i in range(tiempo_total, -1, -1):
            if i % 5 == 0 or i <= 5:
                # Reintentamos editar sobre el mensaje actual (o el original si mensaje es None)
                target = mensaje if mensaje is not None else query.message
                await editar_mensaje_seguro(
                    target,
                    f"🌀 ──────────────── 🌀\n"
                    f"🔄 <b>REINICIANDO SERVIDOR</b>\n"
                    f"🌀 ──────────────── 🌀\n\n"
                    f"⏱️ Reiniciando en <b>{i}</b> segundos...\n"
                    f"⚠️ Por favor, espera.\n\n"
                    f"<i>El bot se recuperará automáticamente.</i>",
                )

            if i == 10:
                await enviar_broadcast(
                    context,
                    f"🌀 ──────────────── 🌀\n"
                    f"⚠️ <b>ÚLTIMOS 10 SEGUNDOS</b>\n"
                    f"🌀 ──────────────── 🌀\n\n"
                    f"El servidor se reiniciará en 10 segundos.\n"
                    f"<b>¡GUARDA TODAS TUS ACCIONES AHORA!</b>\n"
                    f"El bot dejará de funcionar momentáneamente."
                )

            await asyncio.sleep(1)

        # ===== ÚLTIMO MENSAJE =====
        target = mensaje if mensaje is not None else query.message
        await editar_mensaje_seguro(
            target,
            f"🌀 ──────────────── 🌀\n"
            f"🔄 <b>REINICIANDO...</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"El bot se está reiniciando. Por favor, espera unos segundos.\n"
            f"Volverá a funcionar automáticamente.\n\n"
            f"📅 Próximo reinicio programado: {proximo_str}",
        )

        await enviar_broadcast(
            context,
            f"🌀 ──────────────── 🌀\n"
            f"🔄 El servidor se está reiniciando. El bot volverá en breve.\n"
            f"🌀 ──────────────── 🌀"
        )

        # ===== REINICIAR =====
        logger.info("🔄 Ejecutando reinicio forzado del bot...")
        matar_proceso_bot()
        sys.exit(0)

    except Exception as e:
        logger.error(f"❌ Error en reboot_task: {e}")
        # ✅ Aseguramos que el flag se libera si algo falla
        try:
            context.user_data["reboot_in_progress"] = False
        except Exception:
            pass
        # Intentar notificar al admin
        try:
            if query:
                await query.message.reply_text(f"❌ Error durante el reinicio: {e}")
        except Exception:
            pass

# ============================================================
# HANDLERS DE REINICIO
# ============================================================

async def reboot_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler para el botón de reinicio (solo admin global)."""
    query = update.callback_query
    await safe_answer(query)
    user_id = query.from_user.id

    if not es_admin_global(user_id):
        await enviar_menu_con_foto(
            update,
            "❌ No tienes permisos de administrador.",
            None,
            "HTML",
            IMAGEN_LOGING
        )
        return

    if context.user_data.get("reboot_in_progress", False):
        await enviar_menu_con_foto(
            update,
            "⚠️ Ya hay un reinicio en progreso. Espera.",
            None,
            "HTML",
            IMAGEN_LOGING
        )
        return

    # ===== OBTENER ESTADO DEL AUTO-REBOOT =====
    tiempo_restante = "Desconocido"
    try:
        from sistema_tiempo_real import obtener_estado_auto_reboot
        from database import get_current_universo
        universo_id = get_current_universo() if get_current_universo else 1
        estado = obtener_estado_auto_reboot(universo_id)
        tiempo_restante = estado.get("tiempo_restante", "Desconocido")
    except Exception:
        pass

    context.user_data["reboot_in_progress"] = True

    keyboard = [
        [InlineKeyboardButton("✅ SI, REINICIAR", callback_data="reboot_confirm")],
        [InlineKeyboardButton("❌ CANCELAR", callback_data="reboot_cancel")]
    ]

    await enviar_menu_con_foto(
        update,
        f"🌀 ──────────────── 🌀\n"
        f"🔄 <b>REINICIAR SERVIDOR</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"⚠️ <b>ATENCIÓN:</b> Esta acción reiniciará el bot.\n"
        f"Se enviará un aviso a todos los usuarios.\n"
        f"¿Estás seguro?\n\n"
        f"⏱️ Tiempo restante para auto-reboot: {tiempo_restante}\n"
        f"<i>El reinicio tomará 50 segundos.</i>",
        keyboard,
        "HTML",
        IMAGEN_LOGING
    )

async def reboot_confirm(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Confirma el reinicio."""
    query = update.callback_query
    await safe_answer(query)
    user_id = query.from_user.id

    if not es_admin_global(user_id):
        await enviar_menu_con_foto(
            update,
            "❌ Acción cancelada.",
            None,
            "HTML",
            IMAGEN_LOGING
        )
        return

    # ✅ FIX: el flag se mantiene hasta que reboot_task termine (o falle).
    # Antes se ponía en False a los 1s, permitiendo reinicios paralelos.
    asyncio.create_task(reboot_task(update, context))

    await enviar_menu_con_foto(
        update,
        f"🌀 ──────────────── 🌀\n"
        f"🔄 <b>INICIANDO REINICIO...</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"El proceso de reinicio ha comenzado.\n"
        f"Se notificará a todos los usuarios.\n\n"
        f"<i>El bot se reiniciará en 50 segundos.</i>",
        None,
        "HTML",
        IMAGEN_LOGING
    )

async def reboot_cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Cancela el reinicio."""
    query = update.callback_query
    await safe_answer(query)
    user_id = query.from_user.id

    if not es_admin_global(user_id):
        await enviar_menu_con_foto(
            update,
            "❌ Acción cancelada.",
            None,
            "HTML",
            IMAGEN_LOGING
        )
        return

    context.user_data["reboot_in_progress"] = False

    await enviar_menu_con_foto(
        update,
        f"✅ Reinicio cancelado.",
        [[InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")]],
        "HTML",
        IMAGEN_LOGING
    )

# ============================================================
# COMANDO PARA VER ESTADO DEL AUTO-REBOOT
# ============================================================

async def cmd_auto_reboot_status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Muestra el estado del auto-reboot (comando /reboot_status)."""
    try:
        from sistema_tiempo_real import obtener_estado_auto_reboot
        from database import get_current_universo

        user_id = update.effective_user.id
        if not es_admin_global(user_id):
            await update.message.reply_text("❌ No tienes permisos de administrador.")
            return

        universo_id = get_current_universo() if get_current_universo else 1
        estado = obtener_estado_auto_reboot(universo_id)

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"🔄 <b>AUTO-REBOOT STATUS</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"📊 Estado: {'🟢 Activado' if estado['activado'] else '🔴 Desactivado'}\n"
            f"⏱️ Intervalo: {estado['intervalo']}\n"
            f"📅 Último reinicio: {estado['ultimo_reinicio']}\n"
            f"📅 Próximo reinicio: {estado['proximo_reinicio']}\n"
            f"⏱️ Tiempo restante: {estado['tiempo_restante']}\n\n"
            f"🌀 ──────────────── 🌀"
        )

        await update.message.reply_text(mensaje, parse_mode="HTML")

    except Exception as e:
        logger.error(f"❌ Error en cmd_auto_reboot_status: {e}")
        try:
            await update.message.reply_text(f"❌ Error al obtener estado: {e}")
        except Exception:
            pass

# ============================================================
# FUNCIÓN PARA OBTENER HANDLERS
# ============================================================

def obtener_conversation_handlers_reboot():
    """Retorna los CallbackQueryHandlers necesarios para el reinicio."""
    return [
        CallbackQueryHandler(reboot_handler, pattern="^reboot_server$"),
        CallbackQueryHandler(reboot_confirm, pattern="^reboot_confirm$"),
        CallbackQueryHandler(reboot_cancel, pattern="^reboot_cancel$"),
        CommandHandler("reboot_status", cmd_auto_reboot_status),
    ]

__all__ = [
    'reboot_handler',
    'reboot_confirm',
    'reboot_cancel',
    'cmd_auto_reboot_status',
    'obtener_conversation_handlers_reboot',
    'reiniciar_servidor',
    'enviar_broadcast',
    'safe_answer',
]
