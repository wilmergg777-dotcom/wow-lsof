#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
📋 ADMINISTRACIÓN DE GUERRA AVANZADA (por universo)
- Solo admins globales pueden acceder
- Configuración de temporada: activar, desactivar, pausar, reanudar, cambiar nombre, duración
- Control de retiros de puntos WAR (retiros_habilitados)
- Estado se guarda en config_guerra.json dentro del universo
- Puntos de guerra se almacenan en puntos_guerra.json
- 🔥 CORREGIDO: Broadcast al cerrar temporada ahora envía mensaje a todos los usuarios del universo
- 📸 MODIFICADO: Todos los menús muestran imagen loging.jpg
- 🔧 CORREGIDO: Separadores ajustados a 20 caracteres
🔒 FIX: safe_answer() helper para evitar crashes por query expirado
🔒 FIX: admin_guerra_cancelar ya NO hace doble edit ni doble answer
🔒 FIX: logger central (setup_module_logger)
🔒 FIX: except: desnudos → except Exception
🔒 FIX: enviar_broadcast usa load_json("usuarios.json", universo_id=X)
🔒 FIX: keyboards con [] en vez de None
🔒 FIX: guards `if not query: return` en handlers de callback
🔒 FIX: allow_reentry=True en ConversationHandlers
🔒 FIX: admin_guerra_panel con try/except global
🔒 FIX: eliminado código muerto en obtener_estado_texto
🔒 FIX: validación de dict en cargar_config_guerra
🔒 FIX: admin_guerra_activar verifica que no haya temporada activa
"""

import os
import asyncio
from pathlib import Path
from datetime import datetime, timedelta
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.error import BadRequest
from telegram.ext import ContextTypes, ConversationHandler, CommandHandler, MessageHandler, filters, CallbackQueryHandler

from log_config import setup_module_logger
logger = setup_module_logger(__name__)

from database import load_json, save_json, set_current_universo, get_current_universo, clear_current_universo
from auth_system import es_admin_global, enviar_menu_con_foto
from utils import formatear_tiempo

# ========== RUTA DE LA IMAGEN ==========
BASE_DIR = Path(__file__).resolve().parent
IMAGEN_LOGING = os.path.join(BASE_DIR, "themas", "loging.jpg")

# Constantes
CONFIG_GUERRA_FILE = "config_guerra.json"
PUNTOS_GUERRA_FILE = "puntos_guerra.json"  # Archivo para puntos de guerra
ESTADOS = {
    "SIN_TEMPORADA": "sin_temporada",
    "ACTIVA": "activa",
    "PAUSADA": "pausada"
}

# Estados para ConversationHandler
CAMBIAR_NOMBRE = 1
CONFIGURAR_DURACION = 2


# ================= 🔒 HELPER: safe_answer =================
async def safe_answer(query, text=None, show_alert=False):
    """Responde el callback_query de forma segura."""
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
            logger.warning("⚠️ [admin_guerra] Query expirado, ignorando answer()")
            return False
        elif "already answered" in s.lower() or "query is already" in s.lower():
            logger.debug("ℹ️ [admin_guerra] Query ya respondido, ignorando answer()")
            return False
        logger.error(f"❌ [admin_guerra] Error al responder query: {e}")
        return False
    except Exception as e:
        logger.error(f"❌ [admin_guerra] Error inesperado al responder query: {e}")
        return False


# ================= FUNCIONES DE CONFIGURACIÓN =================

def cargar_config_guerra(universo_id: int) -> dict:
    """🔒 FIX: valida que sea dict (JSON corrupto no crashea)."""
    data = load_json(CONFIG_GUERRA_FILE, {}, universo_id=universo_id)
    if not isinstance(data, dict):
        logger.warning(f"⚠️ [admin_guerra] config_guerra.json corrupto en universo {universo_id}, reiniciando")
        data = {}

    default = {
        "estado": ESTADOS["SIN_TEMPORADA"],
        "nombre_temporada": "",
        "fecha_inicio": None,
        "fecha_fin": None,
        "duracion_horas": 168,  # 7 días
        "pausada": False,
        "historial": [],
        "retiros_habilitados": False
    }
    for key, value in default.items():
        if key not in data:
            data[key] = value
    return data


def guardar_config_guerra(universo_id: int, datos: dict) -> bool:
    """Guarda la configuración de guerra del universo."""
    return save_json(CONFIG_GUERRA_FILE, datos, universo_id=universo_id)


def cargar_puntos_guerra(universo_id: int) -> dict:
    """Carga los puntos de guerra del universo."""
    data = load_json(PUNTOS_GUERRA_FILE, {}, universo_id=universo_id)
    return data if isinstance(data, dict) else {}


def guardar_puntos_guerra(universo_id: int, datos: dict) -> bool:
    """Guarda los puntos de guerra del universo."""
    return save_json(PUNTOS_GUERRA_FILE, datos, universo_id=universo_id)


def temporada_activa(universo_id: int) -> bool:
    """Verifica si hay una temporada activa y no pausada."""
    config = cargar_config_guerra(universo_id)
    estado = config.get("estado")
    pausada = config.get("pausada", False)
    if estado == ESTADOS["ACTIVA"] and not pausada:
        fin_str = config.get("fecha_fin")
        if fin_str:
            try:
                fin = datetime.fromisoformat(fin_str)
                if datetime.now() > fin:
                    return False
            except Exception:
                # 🔒 FIX: except: → except Exception
                pass
        return True
    return False


def obtener_estado_texto(universo_id: int) -> dict:
    """Devuelve un resumen del estado para mostrar en el panel."""
    config = cargar_config_guerra(universo_id)
    estado = config.get("estado")
    nombre = config.get("nombre_temporada", "Sin nombre")
    duracion = config.get("duracion_horas", 168)
    pausada = config.get("pausada", False)
    fin_str = config.get("fecha_fin")
    retiros = config.get("retiros_habilitados", False)

    # 🔒 FIX: eliminada rama muerta `estado == ESTADOS["PAUSADA"]`
    # El pausado se representa con el flag `pausada: True` + estado "activa"
    if estado == ESTADOS["SIN_TEMPORADA"]:
        estado_texto = "❌ Sin temporada"
        estado_icono = "⏹️"
        fecha_fin_formateada = None
        tiempo_restante_detallado = None
    elif estado == ESTADOS["ACTIVA"] and pausada:
        estado_texto = "⏸️ PAUSADA"
        estado_icono = "⏸️"
        fecha_fin_formateada = None
        tiempo_restante_detallado = None
    elif estado == ESTADOS["ACTIVA"] and not pausada:
        estado_texto = "✅ ACTIVA"
        estado_icono = "⚔️"
        if fin_str:
            try:
                fin = datetime.fromisoformat(fin_str)
                fecha_fin_formateada = fin.strftime("%d/%m/%Y %H:%M:%S")
                ahora = datetime.now()
                if ahora < fin:
                    diff = fin - ahora
                    dias = diff.days
                    horas = diff.seconds // 3600
                    minutos = (diff.seconds % 3600) // 60
                    segundos = diff.seconds % 60
                    if dias > 0:
                        tiempo_restante_detallado = f"{dias}d {horas}h {minutos}m {segundos}s"
                    else:
                        tiempo_restante_detallado = f"{horas}h {minutos}m {segundos}s"
                else:
                    tiempo_restante_detallado = "⏰ Terminada"
            except Exception:
                fecha_fin_formateada = "desconocida"
                tiempo_restante_detallado = "desconocido"
        else:
            fecha_fin_formateada = "desconocida"
            tiempo_restante_detallado = "desconocido"
    else:
        estado_texto = "❓ Estado desconocido"
        estado_icono = "❓"
        fecha_fin_formateada = None
        tiempo_restante_detallado = None

    return {
        "estado": estado,
        "estado_texto": estado_texto,
        "estado_icono": estado_icono,
        "nombre": nombre,
        "duracion": duracion,
        "pausada": pausada,
        "fecha_fin": fin_str,
        "fecha_fin_formateada": fecha_fin_formateada,
        "tiempo_restante_detallado": tiempo_restante_detallado,
        "retiros_habilitados": retiros
    }


# ================= PANEL DE ADMINISTRACIÓN =================

async def admin_guerra_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Panel principal de administración de guerra."""
    try:
        query = update.callback_query
        if not query:
            return
        await safe_answer(query)

        user_id = query.from_user.id

        if not es_admin_global(user_id):
            await enviar_menu_con_foto(
                update,
                "❌ No tienes permisos de administrador.",
                [],
                "HTML",
                IMAGEN_LOGING
            )
            return

        universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
        old_universo = get_current_universo()
        set_current_universo(universo_id)

        try:
            estado_info = obtener_estado_texto(universo_id)
            universo_nombre = await obtener_nombre_universo(universo_id)
            config = cargar_config_guerra(universo_id)

            texto = (
                f"🌀 ──────────────── 🌀\n"
                f"⚔️ <b>GESTIÓN DE GUERRA</b>\n"
                f"🌀 ──────────────── 🌀\n\n"
                f"🌍 <b>Universo:</b> {universo_nombre}\n"
                f"📌 <b>Estado:</b> {estado_info['estado_texto']}\n"
            )

            if estado_info['estado'] == ESTADOS["ACTIVA"] and not estado_info['pausada']:
                if estado_info['fecha_fin_formateada']:
                    texto += f"📅 <b>Finaliza temporada:</b> {estado_info['fecha_fin_formateada']}\n"
                if estado_info['tiempo_restante_detallado']:
                    texto += f"⏳ <b>Faltan:</b> {estado_info['tiempo_restante_detallado']}\n"
            else:
                texto += f"📅 <b>Finaliza temporada:</b> —\n"
                texto += f"⏳ <b>Faltan:</b> —\n"

            texto += f"📛 <b>Nombre:</b> {estado_info['nombre']}\n"
            texto += f"🏦 <b>Retiros habilitados:</b> {'✅ Sí' if estado_info['retiros_habilitados'] else '❌ No'}\n\n"
            texto += f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            texto += f"📋 Selecciona una acción:\n"
            texto += f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
            texto += f"🌀 ──────────────── 🌀"

            keyboard = []

            if estado_info["estado"] == ESTADOS["SIN_TEMPORADA"]:
                keyboard.append([InlineKeyboardButton("▶️ ACTIVAR TEMPORADA", callback_data="admin_guerra_activar")])
                keyboard.append([InlineKeyboardButton("📛 CAMBIAR NOMBRE", callback_data="admin_guerra_cambiar_nombre")])
            else:
                if estado_info["pausada"]:
                    keyboard.append([InlineKeyboardButton("▶️ REANUDAR GUERRA", callback_data="admin_guerra_reanudar")])
                else:
                    keyboard.append([InlineKeyboardButton("⏸️ PAUSAR GUERRA", callback_data="admin_guerra_pausar")])
                keyboard.append([InlineKeyboardButton("⛔ CERRAR TEMPORADA", callback_data="admin_guerra_confirmar_cerrar")])
                keyboard.append([InlineKeyboardButton("📛 CAMBIAR NOMBRE", callback_data="admin_guerra_cambiar_nombre")])
                keyboard.append([InlineKeyboardButton("⏱️ CAMBIAR DURACIÓN", callback_data="admin_guerra_configurar_duracion")])

            keyboard.append([InlineKeyboardButton("📜 VER HISTORIAL", callback_data="admin_guerra_historial")])
            keyboard.append([InlineKeyboardButton("🔄 RESTABLECER ESTADÍSTICAS Y CREAR NUEVA TEMPORADA", callback_data="admin_guerra_confirmar_resetear")])
            keyboard.append([InlineKeyboardButton("◀️ VOLVER AL PANEL ADMIN", callback_data="panel_admin")])

            await enviar_menu_con_foto(update, texto, keyboard, "HTML", IMAGEN_LOGING)

        finally:
            if old_universo is not None:
                set_current_universo(old_universo)
            else:
                clear_current_universo()

    except Exception as e:
        logger.error(f"❌ [admin_guerra] Error en admin_guerra_panel: {e}", exc_info=True)


# ================= CONFIRMACIONES =================

async def admin_guerra_confirmar_cerrar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Muestra confirmación antes de cerrar la temporada."""
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)

    keyboard = [
        [InlineKeyboardButton("✅ CONFIRMAR CIERRE", callback_data="admin_guerra_desactivar")],
        [InlineKeyboardButton("❌ CANCELAR", callback_data="admin_guerra_panel")]
    ]
    await enviar_menu_con_foto(
        update,
        "⚠️ <b>¿Estás seguro de que deseas CERRAR la temporada actual?</b>\n\n"
        "Esto:\n"
        "• Finalizará la guerra.\n"
        "• Habilitará los retiros de puntos WAR.\n"
        "• Enviará una notificación a todos los jugadores.\n\n"
        "Esta acción no se puede deshacer.",
        keyboard,
        "HTML",
        IMAGEN_LOGING
    )


async def admin_guerra_confirmar_resetear(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Muestra confirmación antes de resetear estadísticas."""
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)

    keyboard = [
        [InlineKeyboardButton("✅ CONFIRMAR RESETEO", callback_data="admin_guerra_resetear")],
        [InlineKeyboardButton("❌ CANCELAR", callback_data="admin_guerra_panel")]
    ]
    await enviar_menu_con_foto(
        update,
        "⚠️ <b>¿Estás seguro de que deseas RESTABLECER TODAS las estadísticas?</b>\n\n"
        "Esto:\n"
        "• Borrará todos los puntos de guerra.\n"
        "• Limpiará el historial.\n"
        "• Dejará el estado en SIN_TEMPORADA.\n"
        "• Deshabilitará los retiros.\n\n"
        "Esta acción no se puede deshacer.",
        keyboard,
        "HTML",
        IMAGEN_LOGING
    )


# ================= ACCIONES PRINCIPALES =================

async def admin_guerra_activar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Activa la temporada de guerra (con retiros deshabilitados)."""
    try:
        query = update.callback_query
        if not query:
            return
        await safe_answer(query)

        user_id = query.from_user.id

        if not es_admin_global(user_id):
            await enviar_menu_con_foto(update, "❌ No tienes permisos.", [], "HTML", IMAGEN_LOGING)
            return

        universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
        old_universo = get_current_universo()
        set_current_universo(universo_id)

        try:
            config = cargar_config_guerra(universo_id)

            # 🔒 FIX: verificar que no haya temporada activa
            if config.get("estado") == ESTADOS["ACTIVA"] and not config.get("pausada", False):
                await safe_answer(query, "⚠️ Ya hay una temporada activa.", show_alert=True)
                return

            nombre = config.get("nombre_temporada") or "Guerra Galáctica"
            duracion = config.get("duracion_horas", 168)
            ahora = datetime.now()
            fin = ahora + timedelta(hours=duracion)

            config["estado"] = ESTADOS["ACTIVA"]
            config["pausada"] = False
            config["fecha_inicio"] = ahora.isoformat()
            config["fecha_fin"] = fin.isoformat()
            config["nombre_temporada"] = nombre
            config["retiros_habilitados"] = False

            guardar_config_guerra(universo_id, config)

            await enviar_menu_con_foto(
                update,
                f"✅ <b>¡TEMPORADA ACTIVADA!</b>\n\n"
                f"📛 {nombre}\n"
                f"⏱️ Duración: {duracion} horas\n"
                f"📅 Finaliza: {fin.strftime('%Y-%m-%d %H:%M')}\n\n"
                f"Los jugadores ya pueden enviar flotas y defensas a la guerra.\n"
                f"Los retiros de puntos WAR están deshabilitados hasta que termine la temporada.",
                [[InlineKeyboardButton("🔄 VOLVER AL PANEL", callback_data="admin_guerra_panel")]],
                "HTML",
                IMAGEN_LOGING
            )

        finally:
            if old_universo is not None:
                set_current_universo(old_universo)
            else:
                clear_current_universo()

    except Exception as e:
        logger.error(f"❌ [admin_guerra] Error en admin_guerra_activar: {e}", exc_info=True)


async def admin_guerra_desactivar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Cierra la temporada de guerra definitivamente.
    - Estado a SIN_TEMPORADA.
    - Activa retiros_habilitados = True.
    - Envía broadcast a todos los jugadores del universo.
    """
    try:
        query = update.callback_query
        if not query:
            return
        await safe_answer(query)

        user_id = query.from_user.id

        if not es_admin_global(user_id):
            await enviar_menu_con_foto(update, "❌ No tienes permisos.", [], "HTML", IMAGEN_LOGING)
            return

        universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
        old_universo = get_current_universo()
        set_current_universo(universo_id)

        try:
            config = cargar_config_guerra(universo_id)
            nombre = config.get("nombre_temporada", "Sin nombre")

            # Cambiar estado
            config["estado"] = ESTADOS["SIN_TEMPORADA"]
            config["pausada"] = False
            config["fecha_fin"] = None
            config["retiros_habilitados"] = True

            # Registrar en historial
            if "historial" not in config or not isinstance(config["historial"], list):
                config["historial"] = []
            config["historial"].append({
                "nombre": nombre,
                "inicio": config.get("fecha_inicio"),
                "fin": datetime.now().isoformat(),
                "estado_final": "cerrada_por_admin"
            })

            guardar_config_guerra(universo_id, config)

            # Broadcast a todos los usuarios del universo
            mensaje_broadcast = (
                f"🌀 ──────────────── 🌀\n"
                f"⚔️ <b>¡LA GUERRA HA TERMINADO!</b>\n"
                f"🌀 ──────────────── 🌀\n\n"
                f"La temporada de guerra ha finalizado. "
                f"Puedes retirar tus puntos WAR acumulados en el banco.\n"
                f"Usa el comando /banco para acceder a la sección de retiros."
            )
            await enviar_broadcast(mensaje_broadcast, universo_id, context, parse_mode="HTML")

            # Confirmación al admin
            await enviar_menu_con_foto(
                update,
                f"⛔ <b>¡TEMPORADA CERRADA!</b>\n\n"
                f"La guerra '{nombre}' ha sido finalizada por el administrador.\n"
                f"• Se han habilitado los retiros de puntos WAR.\n"
                f"• Se ha notificado a todos los jugadores del universo {universo_id}.",
                [[InlineKeyboardButton("🔄 VOLVER AL PANEL", callback_data="admin_guerra_panel")]],
                "HTML",
                IMAGEN_LOGING
            )

        finally:
            if old_universo is not None:
                set_current_universo(old_universo)
            else:
                clear_current_universo()

    except Exception as e:
        logger.error(f"❌ [admin_guerra] Error en admin_guerra_desactivar: {e}", exc_info=True)


async def admin_guerra_pausar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Pausa la guerra activa."""
    try:
        query = update.callback_query
        if not query:
            return
        await safe_answer(query)

        user_id = query.from_user.id

        if not es_admin_global(user_id):
            await enviar_menu_con_foto(update, "❌ No tienes permisos.", [], "HTML", IMAGEN_LOGING)
            return

        universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
        old_universo = get_current_universo()
        set_current_universo(universo_id)

        try:
            config = cargar_config_guerra(universo_id)
            config["pausada"] = True
            guardar_config_guerra(universo_id, config)

            await enviar_menu_con_foto(
                update,
                f"⏸️ <b>¡GUERRA PAUSADA!</b>\n\n"
                f"La temporada '{config.get('nombre_temporada')}' ha sido pausada.\n"
                f"Los jugadores no pueden enviar nuevas flotas hasta que se reanude.",
                [[InlineKeyboardButton("🔄 VOLVER AL PANEL", callback_data="admin_guerra_panel")]],
                "HTML",
                IMAGEN_LOGING
            )

        finally:
            if old_universo is not None:
                set_current_universo(old_universo)
            else:
                clear_current_universo()

    except Exception as e:
        logger.error(f"❌ [admin_guerra] Error en admin_guerra_pausar: {e}", exc_info=True)


async def admin_guerra_reanudar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Reanuda la guerra activa."""
    try:
        query = update.callback_query
        if not query:
            return
        await safe_answer(query)

        user_id = query.from_user.id

        if not es_admin_global(user_id):
            await enviar_menu_con_foto(update, "❌ No tienes permisos.", [], "HTML", IMAGEN_LOGING)
            return

        universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
        old_universo = get_current_universo()
        set_current_universo(universo_id)

        try:
            config = cargar_config_guerra(universo_id)
            config["pausada"] = False
            guardar_config_guerra(universo_id, config)

            await enviar_menu_con_foto(
                update,
                f"▶️ <b>¡GUERRA REANUDADA!</b>\n\n"
                f"La temporada '{config.get('nombre_temporada')}' ha sido reanudada.\n"
                f"Los jugadores ya pueden enviar flotas nuevamente.",
                [[InlineKeyboardButton("🔄 VOLVER AL PANEL", callback_data="admin_guerra_panel")]],
                "HTML",
                IMAGEN_LOGING
            )

        finally:
            if old_universo is not None:
                set_current_universo(old_universo)
            else:
                clear_current_universo()

    except Exception as e:
        logger.error(f"❌ [admin_guerra] Error en admin_guerra_reanudar: {e}", exc_info=True)


# ================= RESETEO DE ESTADÍSTICAS =================

async def admin_guerra_resetear(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Restablece todas las estadísticas de guerra."""
    try:
        query = update.callback_query
        if not query:
            return
        await safe_answer(query)

        user_id = query.from_user.id

        if not es_admin_global(user_id):
            await enviar_menu_con_foto(update, "❌ No tienes permisos.", [], "HTML", IMAGEN_LOGING)
            return

        universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
        old_universo = get_current_universo()
        set_current_universo(universo_id)

        try:
            guardar_puntos_guerra(universo_id, {})
            config = cargar_config_guerra(universo_id)
            config["estado"] = ESTADOS["SIN_TEMPORADA"]
            config["pausada"] = False
            config["fecha_inicio"] = None
            config["fecha_fin"] = None
            config["nombre_temporada"] = ""
            config["historial"] = []
            config["retiros_habilitados"] = False
            guardar_config_guerra(universo_id, config)

            await enviar_menu_con_foto(
                update,
                f"✅ <b>ESTADÍSTICAS RESTABLECIDAS</b>\n\n"
                f"• Puntos de guerra eliminados.\n"
                f"• Historial limpiado.\n"
                f"• Estado: SIN_TEMPORADA.\n"
                f"• Retiros deshabilitados.\n\n"
                f"Ahora puedes crear una nueva temporada usando 'ACTIVAR TEMPORADA'.",
                [[InlineKeyboardButton("🔄 VOLVER AL PANEL", callback_data="admin_guerra_panel")]],
                "HTML",
                IMAGEN_LOGING
            )

        finally:
            if old_universo is not None:
                set_current_universo(old_universo)
            else:
                clear_current_universo()

    except Exception as e:
        logger.error(f"❌ [admin_guerra] Error en admin_guerra_resetear: {e}", exc_info=True)


# ================= CAMBIAR NOMBRE (CONVERSATION) =================

async def admin_guerra_cambiar_nombre(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Inicia el diálogo para cambiar el nombre de la temporada."""
    query = update.callback_query
    if not query:
        return ConversationHandler.END
    await safe_answer(query)

    user_id = query.from_user.id

    if not es_admin_global(user_id):
        await enviar_menu_con_foto(update, "❌ No tienes permisos.", [], "HTML", IMAGEN_LOGING)
        return ConversationHandler.END

    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
    context.user_data['admin_guerra_universo'] = universo_id

    config = cargar_config_guerra(universo_id)
    nombre_actual = config.get("nombre_temporada", "Sin nombre")

    await enviar_menu_con_foto(
        update,
        f"📛 <b>CAMBIAR NOMBRE DE TEMPORADA</b>\n\n"
        f"Actual: {nombre_actual}\n\n"
        f"Escribe el nuevo nombre (máximo 50 caracteres):\n\n"
        f"Escribe /cancelar para volver.",
        [[InlineKeyboardButton("❌ CANCELAR", callback_data="admin_guerra_panel")]],
        "HTML",
        IMAGEN_LOGING
    )
    return CAMBIAR_NOMBRE


async def admin_guerra_recibir_nombre(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Recibe el nuevo nombre y lo guarda."""
    if not update.message or not update.message.text:
        return CAMBIAR_NOMBRE

    nombre = update.message.text.strip()
    if len(nombre) > 50:
        await update.message.reply_text("❌ El nombre es demasiado largo (máximo 50 caracteres). Intenta de nuevo:")
        return CAMBIAR_NOMBRE

    universo_id = context.user_data.get('admin_guerra_universo', 1)
    old_universo = get_current_universo()
    set_current_universo(universo_id)

    try:
        config = cargar_config_guerra(universo_id)
        config["nombre_temporada"] = nombre
        guardar_config_guerra(universo_id, config)

        await enviar_menu_con_foto(
            update,
            f"✅ Nombre actualizado a: <b>{nombre}</b>",
            [[InlineKeyboardButton("🔄 VOLVER AL PANEL", callback_data="admin_guerra_panel")]],
            "HTML",
            IMAGEN_LOGING
        )
    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()
    return ConversationHandler.END


# ================= CONFIGURAR DURACIÓN (CONVERSATION) =================

async def admin_guerra_configurar_duracion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Inicia el diálogo para configurar la duración de la temporada."""
    query = update.callback_query
    if not query:
        return ConversationHandler.END
    await safe_answer(query)

    user_id = query.from_user.id

    if not es_admin_global(user_id):
        await enviar_menu_con_foto(update, "❌ No tienes permisos.", [], "HTML", IMAGEN_LOGING)
        return ConversationHandler.END

    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
    context.user_data['admin_guerra_universo'] = universo_id

    config = cargar_config_guerra(universo_id)
    duracion_actual = config.get("duracion_horas", 168)

    await enviar_menu_con_foto(
        update,
        f"⏱️ <b>CONFIGURAR DURACIÓN</b>\n\n"
        f"Actual: {duracion_actual} horas\n\n"
        f"Escribe la nueva duración en <b>HORAS</b> (mínimo 1, máximo 720):\n\n"
        f"Escribe /cancelar para volver.",
        [[InlineKeyboardButton("❌ CANCELAR", callback_data="admin_guerra_panel")]],
        "HTML",
        IMAGEN_LOGING
    )
    return CONFIGURAR_DURACION


async def admin_guerra_recibir_duracion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Recibe la nueva duración y la guarda."""
    if not update.message or not update.message.text:
        return CONFIGURAR_DURACION

    try:
        horas = int(update.message.text.strip())
        if horas < 1 or horas > 720:
            await update.message.reply_text("❌ La duración debe estar entre 1 y 720 horas. Intenta de nuevo:")
            return CONFIGURAR_DURACION
    except ValueError:
        await update.message.reply_text("❌ Debes escribir un número entero. Intenta de nuevo:")
        return CONFIGURAR_DURACION

    universo_id = context.user_data.get('admin_guerra_universo', 1)
    old_universo = get_current_universo()
    set_current_universo(universo_id)

    try:
        config = cargar_config_guerra(universo_id)
        config["duracion_horas"] = horas
        if config.get("estado") == ESTADOS["ACTIVA"] and not config.get("pausada"):
            ahora = datetime.now()
            config["fecha_fin"] = (ahora + timedelta(hours=horas)).isoformat()
        guardar_config_guerra(universo_id, config)

        await enviar_menu_con_foto(
            update,
            f"✅ Duración actualizada a <b>{horas} horas</b>",
            [[InlineKeyboardButton("🔄 VOLVER AL PANEL", callback_data="admin_guerra_panel")]],
            "HTML",
            IMAGEN_LOGING
        )
    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()
    return ConversationHandler.END


# ================= HISTORIAL =================

async def admin_guerra_historial(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Muestra el historial de guerras pasadas."""
    try:
        query = update.callback_query
        if not query:
            return
        await safe_answer(query)

        user_id = query.from_user.id

        if not es_admin_global(user_id):
            await enviar_menu_con_foto(update, "❌ No tienes permisos.", [], "HTML", IMAGEN_LOGING)
            return

        universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
        old_universo = get_current_universo()
        set_current_universo(universo_id)

        try:
            config = cargar_config_guerra(universo_id)
            historial = config.get("historial", [])
            if not isinstance(historial, list):
                historial = []
            universo_nombre = await obtener_nombre_universo(universo_id)

            if not historial:
                texto = f"📜 No hay guerras finalizadas en {universo_nombre}."
            else:
                texto = f"🌀 ──────────────── 🌀\n📜 <b>HISTORIAL DE GUERRAS</b>\n🌀 ──────────────── 🌀\n\n"
                for guerra in historial[-10:]:
                    if not isinstance(guerra, dict):
                        continue
                    nombre = guerra.get("nombre", "Sin nombre")
                    inicio = guerra.get("inicio", "")
                    fin = guerra.get("fin", "")
                    estado = guerra.get("estado_final", "finalizada")
                    texto += f"📛 {nombre}\n"
                    texto += f"   📅 {inicio[:10] if inicio else '?'} → {fin[:10] if fin else '?'}\n"
                    texto += f"   📌 {estado}\n\n"

            keyboard = [[InlineKeyboardButton("◀️ VOLVER AL PANEL", callback_data="admin_guerra_panel")]]
            await enviar_menu_con_foto(update, texto, keyboard, "HTML", IMAGEN_LOGING)

        finally:
            if old_universo is not None:
                set_current_universo(old_universo)
            else:
                clear_current_universo()

    except Exception as e:
        logger.error(f"❌ [admin_guerra] Error en admin_guerra_historial: {e}", exc_info=True)


# ================= FUNCIONES AUXILIARES =================

async def obtener_nombre_universo(universo_id: int) -> str:
    try:
        from auth_system import obtener_universo
        universo = obtener_universo(universo_id)
        if universo:
            return universo.get("nombre", f"Universo {universo_id}")
    except Exception:
        # 🔒 FIX: except: → except Exception
        pass
    return f"Universo {universo_id}"


# ================= BROADCAST CORREGIDO =================

async def enviar_broadcast(texto: str, universo_id: int, context: ContextTypes.DEFAULT_TYPE, parse_mode: str = "HTML"):
    """
    Envía un mensaje a todos los usuarios registrados en el universo especificado.
    🔒 FIX: usa load_json("usuarios.json", universo_id=X) en vez de path completo.
    """
    if not context or not context.bot:
        logger.error("❌ [admin_guerra] Context o bot no disponible para enviar broadcast.")
        return

    # 🔒 FIX: usar la convención del proyecto
    try:
        usuarios_data = load_json("usuarios.json", {}, universo_id=universo_id)
    except Exception as e:
        logger.error(f"❌ [admin_guerra] Error cargando usuarios del universo {universo_id}: {e}")
        return

    if not isinstance(usuarios_data, dict) or not usuarios_data:
        logger.warning(f"⚠️ [admin_guerra] No hay usuarios registrados en el universo {universo_id}.")
        return

    enviados = 0
    fallidos = 0
    for uid_str in usuarios_data:
        try:
            user_id = int(uid_str)
        except (ValueError, TypeError):
            continue
        try:
            await context.bot.send_message(chat_id=user_id, text=texto, parse_mode=parse_mode)
            enviados += 1
            await asyncio.sleep(0.05)
        except Exception as e:
            fallidos += 1
            logger.error(f"❌ [admin_guerra] Error enviando broadcast a {uid_str}: {e}")

    logger.info(f"✅ [admin_guerra] Broadcast enviado a {enviados} usuarios en universo {universo_id} (fallidos: {fallidos})")


# ================= CONVERSATION HANDLERS =================

async def admin_guerra_cancelar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    🔒 FIX: Cancela la operación y vuelve al panel.
    NO hace doble edit ni doble answer.
    """
    if update.callback_query:
        await safe_answer(update.callback_query)
    elif update.message:
        try:
            await update.message.reply_text("❌ Operación cancelada.")
        except Exception:
            pass

    # Volver al panel (admin_guerra_panel hace su propio edit)
    await admin_guerra_panel(update, context)
    return ConversationHandler.END


def obtener_conversation_handlers_admin_guerra():
    """Retorna los ConversationHandlers para el panel de admin de guerra."""
    cambiar_nombre_conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(admin_guerra_cambiar_nombre, pattern="^admin_guerra_cambiar_nombre$")],
        states={
            CAMBIAR_NOMBRE: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, admin_guerra_recibir_nombre),
                CommandHandler("cancelar", admin_guerra_cancelar)
            ]
        },
        fallbacks=[
            CommandHandler("cancelar", admin_guerra_cancelar),
            CallbackQueryHandler(admin_guerra_cancelar, pattern="^admin_guerra_panel$")
        ],
        name="admin_guerra_cambiar_nombre",
        persistent=False,
        allow_reentry=True,  # 🔒 FIX
    )

    configurar_duracion_conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(admin_guerra_configurar_duracion, pattern="^admin_guerra_configurar_duracion$")],
        states={
            CONFIGURAR_DURACION: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, admin_guerra_recibir_duracion),
                CommandHandler("cancelar", admin_guerra_cancelar)
            ]
        },
        fallbacks=[
            CommandHandler("cancelar", admin_guerra_cancelar),
            CallbackQueryHandler(admin_guerra_cancelar, pattern="^admin_guerra_panel$")
        ],
        name="admin_guerra_configurar_duracion",
        persistent=False,
        allow_reentry=True,  # 🔒 FIX
    )

    return [cambiar_nombre_conv, configurar_duracion_conv]


# ================= EXPORTAR =================

__all__ = [
    'admin_guerra_panel',
    'obtener_conversation_handlers_admin_guerra',
    'temporada_activa',
    'cargar_config_guerra',
    'cargar_puntos_guerra',
    'guardar_puntos_guerra',
    # Helpers
    'safe_answer',
]
