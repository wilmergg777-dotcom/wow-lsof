#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
🏦 BANCO INVERSIÓN - Sistema de inversión (CUP → NXT-20)
==========================================
✅ Usuario deposita dinero REAL (CUP) y recibe NXT-20 virtual
✅ El usuario recibe el 100% del monto en NXT-20
✅ El fondo visible aumenta en el 70% del monto (para retiros)
✅ El 30% restante es comisión para la administración
✅ Solicitud pendiente (sin admin) notificada a todos los admins
✅ Primer admin que toma la solicitud se convierte en responsable
✅ Usuario recibe datos del admin y envía captura de transferencia REAL
✅ Admin confirma/deniega con foto
✅ Al confirmar: se acredita NXT-20 al usuario, se actualiza fondo visible y comisiones
✅ CORREGIDO: admin toma solicitud y envía tarjeta/telefono correctamente desde listas
✅ AÑADIDO: guardado de estadística diaria para gráfico de tendencia bancaria
📸 MODIFICADO: Menús con imagen bancoinversiones.jpg
🔧 CORREGIDO: Separadores ajustados a 20 caracteres
🔧 CORREGIDO: Importación de 'os' agregada (NameError)
🔒 FIX: query.answer() protegido con try/except en todos los handlers
🔒 FIX: acceso seguro a dicts con setdefault (evita KeyError en registros/operaciones/estadisticas)
🔒 FIX: keyboards con [] en vez de None para consistencia
🔒 FIX: eliminada constante muerta INV_ESPERANDO_FOTO
🔒 FIX: eliminadas funciones duplicadas admin_confirmar/cancelar_inversion_foto
        (ahora se importan desde banco_pendientes.py para evitar duplicación)
🔒 FIX: safe_answer() helper para evitar crashes por query expirado
🔒 FIX: _safe_edit_inversion robusto (maneja Message is not modified + query too old)
🔒 FIX: import de banco_pendientes con fallback (no rompe el módulo si falta)
🔒 FIX: allow_reentry=True en el ConversationHandler
🔒 FIX: limpieza de contexto inv_* garantizada con try/finally
🔒 FIX: guards `if not query: return` en handlers de callback
🔒 FIX: docstring documenta race condition esperada (el lock real debe ir en DB)
"""

import os
import random
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, Any
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.error import BadRequest
from telegram.ext import ContextTypes, ConversationHandler, CallbackQueryHandler, MessageHandler, filters, CommandHandler

from log_config import setup_module_logger
logger = setup_module_logger(__name__)

# Importar funciones y constantes desde banco_principal
from banco_principal import (
    obtener_fondo_global,
    guardar_fondo_global,
    obtener_usuario_banco,
    guardar_usuario_banco,
    obtener_admin_bancario,
    guardar_admin_bancario,
    obtener_todos_admins_bancarios,
    obtener_pendientes,
    guardar_pendientes,
    generar_id_transaccion,
    registrar_operacion_admin,
    agregar_transaccion,
    obtener_username,
    abreviar_numero,
    es_admin_global,
    requiere_login,
    ADMIN_USER_ID,
    get_current_universo,
    set_current_universo,
    clear_current_universo,
    # Estados de conversación compartidos
    INV_SELECCIONAR_MONEDA,
    INV_INGRESAR_MONTO,
    INV_CONFIRMAR,
    ADMIN_TARJETA_INGRESAR,
)

# 🔒 FIX: cancelar_conversacion_banco con fallback
try:
    from banco_principal import cancelar_conversacion_banco
except ImportError:
    async def cancelar_conversacion_banco(update, context):
        """Fallback: cancela y vuelve al menú del banco."""
        for key in ['inv_universo', 'inv_moneda', 'inv_monto', 'inv_nxt20']:
            context.user_data.pop(key, None)
        if update.callback_query:
            await safe_answer(update.callback_query)
            try:
                await update.callback_query.edit_message_text(
                    "❌ Operación cancelada.",
                    reply_markup=InlineKeyboardMarkup([[
                        InlineKeyboardButton("◀️ VOLVER AL BANCO", callback_data="menu_banco")
                    ]])
                )
            except Exception:
                pass
        elif update.message:
            await update.message.reply_text("❌ Operación cancelada.")
        return ConversationHandler.END

# ========== IMPORTAR FUNCIÓN AUXILIAR DE AUTH ==========
from auth_system import enviar_menu_con_foto

# ========== 🔥 IMPORTAR FUNCIONES DE CONFIRMACIÓN DESDE banco_pendientes ==========
# 🔒 FIX: import con fallback para no romper el módulo si falta banco_pendientes
try:
    from banco_pendientes import (
        admin_confirmar_inversion_foto,
        admin_cancelar_inversion_foto,
    )
    BANCO_PENDIENTES_DISPONIBLE = True
except ImportError as e:
    logger.warning(f"⚠️ [banco_inversion] banco_pendientes no disponible: {e}")

    async def admin_confirmar_inversion_foto(update, context):
        if update.callback_query:
            await safe_answer(update.callback_query, "❌ Módulo no disponible", show_alert=True)

    async def admin_cancelar_inversion_foto(update, context):
        if update.callback_query:
            await safe_answer(update.callback_query, "❌ Módulo no disponible", show_alert=True)

    BANCO_PENDIENTES_DISPONIBLE = False

# ========== RUTA DE LA IMAGEN ==========
BASE_DIR = Path(__file__).resolve().parent
IMAGEN_BANCOINVERSIONES = os.path.join(BASE_DIR, "themas", "bancoinversiones.jpg")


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
            logger.warning("⚠️ [banco_inversion] Query expirado, ignorando answer()")
            return False
        elif "already answered" in s.lower() or "query is already" in s.lower():
            logger.debug("ℹ️ [banco_inversion] Query ya respondido, ignorando answer()")
            return False
        logger.error(f"❌ [banco_inversion] Error al responder query: {e}")
        return False
    except Exception as e:
        logger.error(f"❌ [banco_inversion] Error inesperado al responder query: {e}")
        return False


# ================= 🔒 HELPER: edición segura (foto O texto) =================
async def _safe_edit_inversion(query, text=None, **kwargs):
    """
    🔒 FIX: edita mensaje sin fallar si tiene foto. Cae a edit_message_caption.
    Reemplaza el hack `type(query).edit_message_text(query, ...)`.
    """
    if not query:
        return None
    try:
        return await query.edit_message_text(text=text, **kwargs)
    except BadRequest as e:
        s = str(e).lower()
        if "no text in the message to edit" in s:
            cap_kwargs = {}
            for k in ("parse_mode", "reply_markup", "disable_notification"):
                if k in kwargs and kwargs[k] is not None:
                    cap_kwargs[k] = kwargs[k]
            try:
                return await query.edit_message_caption(caption=text, **cap_kwargs)
            except BadRequest as e2:
                s2 = str(e2).lower()
                if "message is not modified" in s2:
                    return None
                elif "query is too old" in s2 or "query id is invalid" in s2:
                    return None
                logger.error(f"❌ [banco_inversion] Error editando caption: {e2}")
                return None
        elif "message is not modified" in s:
            return None
        elif "query is too old" in s or "query id is invalid" in s:
            return None
        logger.error(f"❌ [banco_inversion] Error editando mensaje: {e}")
        return None
    except Exception as e:
        logger.error(f"❌ [banco_inversion] Error inesperado al editar: {e}")
        return None


# ================= FUNCIONES DE INVERSIÓN =================

@requiere_login
async def iniciar_inversion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📥 Inicia el proceso de inversión"""
    try:
        query = update.callback_query
        if not query:
            return ConversationHandler.END
        await safe_answer(query)

        user_id = query.from_user.id
        universo_id = get_current_universo() or context.user_data.get('universo_id')

        if not universo_id:
            await enviar_menu_con_foto(
                update,
                "❌ No se pudo determinar el universo activo.",
                [],
                "HTML",
                IMAGEN_BANCOINVERSIONES
            )
            return ConversationHandler.END

        # Obtener datos según si es admin o usuario normal
        if es_admin_global(user_id):
            admin_data = obtener_admin_bancario(user_id, universo_id)
            if admin_data:
                tarjeta = admin_data.get("tarjeta", "No registrada")
                telefono = admin_data.get("telefono", "No registrado")
                moneda = admin_data.get("moneda_preferida", "CUP")
            else:
                tarjeta = "No registrada"
                telefono = "No registrado"
                moneda = "CUP"
        else:
            usuario_banco = obtener_usuario_banco(user_id, universo_id)
            tarjeta = usuario_banco.get("tarjeta", "No registrada")
            telefono = usuario_banco.get("telefono", "No registrado")
            moneda = usuario_banco.get("moneda_preferida", "CUP")

        # Verificar datos completos
        if tarjeta == "No registrada" or telefono == "No registrado":
            mensaje = (
                f"⚠️ <b>DATOS INCOMPLETOS</b>\n\n"
                f"Para invertir necesitas tener registrados:\n"
                f"💳 Número de tarjeta\n"
                f"📱 Teléfono de contacto\n\n"
                f"Usa el botón <b>💱 Config Tarjeta</b> para registrarlos."
            )
            keyboard = [[
                InlineKeyboardButton("💱 CONFIGURAR TARJETA", callback_data="banco_config_tarjeta"),
                InlineKeyboardButton("◀️ VOLVER", callback_data="menu_banco")
            ]]
            await enviar_menu_con_foto(
                update,
                mensaje,
                keyboard,
                "HTML",
                IMAGEN_BANCOINVERSIONES
            )
            return ConversationHandler.END

        # Verificar si hay admins activos
        admins = obtener_todos_admins_bancarios(universo_id)
        admins_activos = {uid: data for uid, data in admins.items() if data.get("activo", True)}

        if not admins_activos:
            await enviar_menu_con_foto(
                update,
                f"❌ <b>NO HAY ADMINISTRADORES DISPONIBLES</b>\n\n"
                f"🌌 Universo: {universo_id}\n\n"
                f"Lo sentimos, no hay administradores registrados para procesar inversiones.\n\n"
                f"Contacta al administrador principal.\n\n"
                f"🌀 ──────────────── 🌀",
                [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_banco")]],
                "HTML",
                IMAGEN_BANCOINVERSIONES
            )
            return ConversationHandler.END

        context.user_data['inv_universo'] = universo_id
        context.user_data['inv_moneda'] = moneda
        context.user_data['admins_disponibles'] = list(admins_activos.keys())

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"📥 <b>REGISTRAR INVERSIÓN</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 Universo: {universo_id}\n"
            f"👤 Usuario: {obtener_username(user_id)}\n\n"
            f"💱 <b>Selecciona la moneda de inversión:</b>\n\n"
            f"🇨🇺 <b>CUP</b> - Moneda cubana ✅ <i>Disponible</i>\n"
            f"🇹🇴 <b>TOM</b> - Moneda virtual 🚧 <i>En desarrollo</i>\n\n"
            f"💳 Tarjeta registrada: {tarjeta}\n"
            f"📱 Teléfono: {telefono}\n\n"
            f"💡 Puedes ver los datos de contacto de los admins\n"
            f"usando el botón <b>📋 Ver datos de admins</b>\n\n"
            f"🌀 ──────────────── 🌀"
        )

        keyboard = [
            [InlineKeyboardButton("🇨🇺 CUP ✅", callback_data="banco_inv_moneda_CUP"),
             InlineKeyboardButton("🇹🇴 TOM 🚧", callback_data="banco_inv_moneda_TOM")],
            [InlineKeyboardButton("📋 VER DATOS DE ADMINS", callback_data="banco_ver_tarjetas_telefonos")],
            [InlineKeyboardButton("◀️ CANCELAR", callback_data="menu_banco")]
        ]

        await enviar_menu_con_foto(
            update,
            mensaje,
            keyboard,
            "HTML",
            IMAGEN_BANCOINVERSIONES
        )

        return INV_SELECCIONAR_MONEDA
    except Exception as e:
        logger.error(f"❌ Error en iniciar_inversion: {e}", exc_info=True)
        if update.callback_query:
            await enviar_menu_con_foto(
                update,
                f"❌ Error interno: {str(e)[:200]}",
                [],
                "HTML",
                IMAGEN_BANCOINVERSIONES
            )
        return ConversationHandler.END


async def seleccionar_moneda_inversion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """💱 Selecciona la moneda para invertir"""
    try:
        query = update.callback_query
        if not query:
            return ConversationHandler.END
        await safe_answer(query)

        moneda = query.data.replace("banco_inv_moneda_", "")
        universo_id = context.user_data.get('inv_universo')

        if moneda == "TOM":
            await enviar_menu_con_foto(
                update,
                f"🌀 ──────────────── 🌀\n"
                f"🚧 <b>EN DESARROLLO</b>\n"
                f"🌀 ──────────────── 🌀\n\n"
                f"🌌 Universo: {universo_id}\n"
                f"💱 Moneda seleccionada: <b>TOM</b>\n\n"
                f"⚠️ La inversión en <b>TOM</b> está actualmente en desarrollo.\n\n"
                f"Por favor, selecciona <b>CUP</b> para realizar tu inversión.\n\n"
                f"💡 Estamos trabajando para habilitar esta funcionalidad pronto.\n\n"
                f"🌀 ──────────────── 🌀",
                [
                    [InlineKeyboardButton("🇨🇺 CUP (Disponible)", callback_data="banco_inv_moneda_CUP")],
                    [InlineKeyboardButton("📋 VER DATOS DE ADMINS", callback_data="banco_ver_tarjetas_telefonos")],
                    [InlineKeyboardButton("◀️ VOLVER AL BANCO", callback_data="menu_banco")]
                ],
                "HTML",
                IMAGEN_BANCOINVERSIONES
            )
            return INV_SELECCIONAR_MONEDA

        context.user_data['inv_moneda'] = moneda

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"📥 <b>REGISTRAR INVERSIÓN</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 Universo: {universo_id}\n"
            f"💱 Moneda: <b>CUP</b> ✅ Disponible\n\n"
            f"📝 Escribe el <b>MONTO</b> a invertir:\n"
            f"└─ <i>Ejemplo: 5000</i>\n\n"
            f"💰 Recibirás el <b>100%</b> del monto en NXT-20\n"
            f"📊 El <b>70%</b> se suma al fondo visible del banco\n"
            f"📊 El <b>30%</b> es comisión para la administración\n\n"
            f"🌀 ──────────────── 🌀"
        )

        keyboard = [[InlineKeyboardButton("◀️ CANCELAR", callback_data="menu_banco")]]

        await enviar_menu_con_foto(
            update,
            mensaje,
            keyboard,
            "HTML",
            IMAGEN_BANCOINVERSIONES
        )

        return INV_INGRESAR_MONTO
    except Exception as e:
        logger.error(f"❌ Error en seleccionar_moneda_inversion: {e}", exc_info=True)
        if update.callback_query:
            await enviar_menu_con_foto(
                update,
                f"❌ Error interno: {str(e)[:200]}",
                [],
                "HTML",
                IMAGEN_BANCOINVERSIONES
            )
        return ConversationHandler.END


async def recibir_monto_inversion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """💰 Recibe el monto y confirma la inversión"""
    try:
        if not update.message or not update.message.text:
            return INV_INGRESAR_MONTO

        try:
            monto = int(update.message.text.strip())
        except ValueError:
            await update.message.reply_text("❌ Por favor, ingresa un número válido.")
            return INV_INGRESAR_MONTO

        if monto <= 0 or monto > 10000000:
            await update.message.reply_text("❌ El monto debe ser entre 1 y 10,000,000.")
            return INV_INGRESAR_MONTO

        user_id = update.effective_user.id
        universo_id = context.user_data.get('inv_universo')
        moneda = context.user_data.get('inv_moneda', 'CUP')

        # El usuario recibe el 100% del monto en NXT-20
        nxt20_entregado = monto

        context.user_data['inv_monto'] = monto
        context.user_data['inv_nxt20'] = nxt20_entregado

        # Obtener datos del usuario
        if es_admin_global(user_id):
            admin_data = obtener_admin_bancario(user_id, universo_id)
            tarjeta = admin_data.get("tarjeta", "No registrada") if admin_data else "No registrada"
            telefono = admin_data.get("telefono", "No registrado") if admin_data else "No registrado"
        else:
            usuario_banco = obtener_usuario_banco(user_id, universo_id)
            tarjeta = usuario_banco.get("tarjeta", "No registrada")
            telefono = usuario_banco.get("telefono", "No registrado")

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"📥 <b>CONFIRMAR INVERSIÓN</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 Universo: {universo_id}\n"
            f"💱 Moneda: {moneda}\n"
            f"💰 Monto a invertir: {abreviar_numero(monto)} {moneda}\n"
            f"🔄 Recibirás: {abreviar_numero(nxt20_entregado)} NXT-20\n"
            f"📊 El banco suma al fondo: {abreviar_numero(int(monto * 0.7))} NXT-20 (70%)\n"
            f"📊 Comisión administración: {abreviar_numero(int(monto * 0.3))} {moneda} (30%)\n\n"
            f"📋 <b>Tus datos:</b>\n"
            f"   💳 Tarjeta: {tarjeta}\n"
            f"   📱 Teléfono: {telefono}\n\n"
            f"⚠️ ¿Confirmas esta inversión?\n\n"
            f"🌀 ──────────────── 🌀"
        )

        keyboard = [
            [InlineKeyboardButton("✅ CONFIRMAR", callback_data="banco_inv_confirmar"),
             InlineKeyboardButton("❌ CANCELAR", callback_data="menu_banco")]
        ]

        await enviar_menu_con_foto(
            update,
            mensaje,
            keyboard,
            "HTML",
            IMAGEN_BANCOINVERSIONES
        )

        return INV_CONFIRMAR
    except Exception as e:
        logger.error(f"❌ Error en recibir_monto_inversion: {e}", exc_info=True)
        if update.message:
            await update.message.reply_text(f"❌ Error interno: {str(e)[:200]}")
        return ConversationHandler.END


async def confirmar_inversion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """✅ Confirma la inversión y crea la solicitud PENDIENTE (sin admin asignado)"""
    try:
        query = update.callback_query
        if not query:
            return ConversationHandler.END
        await safe_answer(query)

        user_id = query.from_user.id
        universo_id = context.user_data.get('inv_universo')
        monto = context.user_data.get('inv_monto')
        moneda = context.user_data.get('inv_moneda', 'CUP')
        nxt20_entregado = context.user_data.get('inv_nxt20')

        if not universo_id or not monto:
            await enviar_menu_con_foto(
                update,
                "❌ Error: datos de inversión incompletos. Vuelve a intentarlo.",
                [],
                "HTML",
                IMAGEN_BANCOINVERSIONES
            )
            return ConversationHandler.END

        # Crear solicitud pendiente SIN admin asignado
        pendientes = obtener_pendientes(universo_id)
        if "registros" not in pendientes:
            pendientes["registros"] = []
        solicitud_id = generar_id_transaccion()

        # Obtener datos del usuario para mostrarlos a los admins
        if es_admin_global(user_id):
            admin_data = obtener_admin_bancario(user_id, universo_id)
            tarjeta_usuario = admin_data.get("tarjeta", "No registrada") if admin_data else "No registrada"
            telefono_usuario = admin_data.get("telefono", "No registrado") if admin_data else "No registrado"
        else:
            usuario_banco = obtener_usuario_banco(user_id, universo_id)
            tarjeta_usuario = usuario_banco.get("tarjeta", "No registrada")
            telefono_usuario = usuario_banco.get("telefono", "No registrado")

        pendientes["registros"].append({
            "id": solicitud_id,
            "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "usuario": user_id,
            "username": obtener_username(user_id),
            "moneda": moneda,
            "monto": monto,
            "nxt20_entregado": nxt20_entregado,
            "admin_asignado": None,
            "estado": "pendiente",
            "tarjeta_usuario": tarjeta_usuario,
            "telefono_usuario": telefono_usuario,
        })

        guardar_pendientes(pendientes, universo_id)

        # Notificar a TODOS los administradores
        admins = obtener_todos_admins_bancarios(universo_id)
        admins_activos = {uid: data for uid, data in admins.items() if data.get("activo", True)}

        for admin_id in admins_activos.keys():
            try:
                await context.bot.send_message(
                    chat_id=int(admin_id),
                    text=(
                        f"📥 <b>NUEVA SOLICITUD DE INVERSIÓN</b>\n"
                        f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
                        f"🆔 ID: <code>{solicitud_id}</code>\n"
                        f"🌌 Universo: {universo_id}\n"
                        f"👤 Usuario: @{obtener_username(user_id).replace('@', '')}\n"
                        f"💰 Monto: {abreviar_numero(monto)} {moneda}\n"
                        f"🔄 NXT-20 a entregar: {abreviar_numero(nxt20_entregado)}\n"
                        f"📅 Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M')}\n\n"
                        f"📋 <b>Datos del usuario:</b>\n"
                        f"   💳 Tarjeta: {tarjeta_usuario}\n"
                        f"   📱 Teléfono: {telefono_usuario}\n\n"
                        f"📋 Estado: <b>PENDIENTE</b> (sin administrador asignado)\n"
                        f"💡 El primer administrador que tome la solicitud será el responsable.\n"
                        f"🔹 <i>Una vez tomada, el usuario recibirá tus datos para hacer la transferencia REAL.</i>"
                    ),
                    parse_mode="HTML",
                    reply_markup=InlineKeyboardMarkup([[
                        InlineKeyboardButton("📥 TOMAR SOLICITUD", callback_data=f"banco_tomar_solicitud_{solicitud_id}")
                    ]])
                )
            except Exception as e:
                logger.error(f"❌ Error notificando a admin {admin_id}: {e}")

        # Mensaje al usuario
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"✅ <b>SOLICITUD CREADA</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🆔 ID: <code>{solicitud_id}</code>\n"
            f"🌌 Universo: {universo_id}\n"
            f"💰 Monto: {abreviar_numero(monto)} {moneda}\n"
            f"🔄 Recibirás: {abreviar_numero(nxt20_entregado)} NXT-20\n\n"
            f"⏳ <b>Estado: PENDIENTE</b>\n\n"
            f"📨 Se ha notificado a todos los administradores.\n"
            f"En cuanto un administrador tome tu solicitud, recibirás sus datos\n"
            f"para realizar la transferencia REAL a su tarjeta.\n\n"
            f"<i>Recuerda que deberás enviar una captura de la transferencia</i>\n\n"
            f"🌀 ──────────────── 🌀"
        )

        keyboard = [[InlineKeyboardButton("🏦 IR AL BANCO", callback_data="menu_banco")]]

        await enviar_menu_con_foto(
            update,
            mensaje,
            keyboard,
            "HTML",
            IMAGEN_BANCOINVERSIONES
        )

        return ConversationHandler.END
    except Exception as e:
        logger.error(f"❌ Error en confirmar_inversion: {e}", exc_info=True)
        if update.callback_query:
            await enviar_menu_con_foto(
                update,
                f"❌ Error interno: {str(e)[:200]}",
                [],
                "HTML",
                IMAGEN_BANCOINVERSIONES
            )
        return ConversationHandler.END
    finally:
        # 🔒 FIX: limpieza garantizada del contexto
        for key in ['inv_universo', 'inv_moneda', 'inv_monto', 'inv_nxt20']:
            context.user_data.pop(key, None)


# ================= FUNCIONES PARA TOMAR SOLICITUD Y ESPERAR FOTO =================

async def tomar_solicitud_inversion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    📥 Admin toma una solicitud pendiente.
    Se asigna como responsable y se envían los datos al usuario.
    CORREGIDO: ahora obtiene tarjeta y teléfono desde tarjetas_magneticas y telefonos
    🔒 NOTA: si dos admins pulsan a la vez, el segundo verá "ya fue tomada".
    """
    try:
        query = update.callback_query
        if not query:
            return
        await safe_answer(query)

        admin_id = query.from_user.id
        solicitud_id = query.data.replace("banco_tomar_solicitud_", "")
        universo_id = get_current_universo()

        if not universo_id:
            await enviar_menu_con_foto(
                update,
                "❌ No se pudo determinar el universo activo.",
                [],
                "HTML",
                IMAGEN_BANCOINVERSIONES
            )
            return

        # Obtener solicitud
        pendientes = obtener_pendientes(universo_id)
        solicitud = None
        solicitud_idx = None

        for idx, s in enumerate(pendientes.get("registros", [])):
            if s.get("id") == solicitud_id:
                solicitud = s
                solicitud_idx = idx
                break

        if not solicitud:
            await enviar_menu_con_foto(
                update,
                "❌ Solicitud no encontrada.",
                [],
                "HTML",
                IMAGEN_BANCOINVERSIONES
            )
            return

        # Verificar que esté pendiente y sin admin
        if solicitud.get("estado") != "pendiente":
            await enviar_menu_con_foto(
                update,
                f"❌ Esta solicitud ya fue tomada o cancelada.\nEstado actual: {solicitud.get('estado')}",
                [],
                "HTML",
                IMAGEN_BANCOINVERSIONES
            )
            return

        if solicitud.get("admin_asignado") is not None:
            await enviar_menu_con_foto(
                update,
                "❌ Esta solicitud ya tiene un administrador asignado.",
                [],
                "HTML",
                IMAGEN_BANCOINVERSIONES
            )
            return

        # Obtener datos del admin
        admin_data = obtener_admin_bancario(admin_id, universo_id)
        if not admin_data:
            await enviar_menu_con_foto(
                update,
                "❌ No se encontraron tus datos de administrador. Contacta al admin principal.",
                [],
                "HTML",
                IMAGEN_BANCOINVERSIONES
            )
            return

        # OBTENER TARJETA Y TELÉFONO DESDE LAS LISTAS
        tarjetas = admin_data.get("tarjetas_magneticas", [])
        telefonos = admin_data.get("telefonos", [])

        tarjeta_admin = "No registrada"
        if tarjetas and len(tarjetas) > 0:
            tarjeta_admin = tarjetas[0].get("numero", "No registrada")

        telefono_admin = "No registrado"
        if telefonos and len(telefonos) > 0:
            telefono_admin = telefonos[0].get("numero", "No registrado")

        # Verificar que el admin tenga tarjeta registrada
        if tarjeta_admin == "No registrada":
            await safe_answer(
                query,
                "❌ No tienes una tarjeta registrada. Registra una tarjeta en 'MIS TARJETAS' antes de tomar solicitudes.",
                show_alert=True
            )
            return

        nombre_admin = admin_data.get("nombre", obtener_username(admin_id))
        banco_admin = admin_data.get("banco", "No especificado")

        # Asignar admin
        solicitud["admin_asignado"] = admin_id
        solicitud["estado"] = "en_proceso"
        pendientes["registros"][solicitud_idx] = solicitud
        guardar_pendientes(pendientes, universo_id)

        user_id = solicitud.get("usuario")
        monto = solicitud.get("monto")
        nxt20_entregado = solicitud.get("nxt20_entregado")
        moneda = solicitud.get("moneda", "CUP")

        # ENVIAR DATOS DEL ADMIN AL USUARIO (con instrucciones)
        try:
            await context.bot.send_message(
                chat_id=user_id,
                text=(
                    f"🌀 ──────────────── 🌀\n"
                    f"📥 <b>SOLICITUD TOMADA POR UN ADMIN</b>\n"
                    f"🌀 ──────────────── 🌀\n\n"
                    f"🆔 ID: <code>{solicitud_id}</code>\n"
                    f"🌌 Universo: {universo_id}\n"
                    f"💰 Monto: {abreviar_numero(monto)} {moneda}\n"
                    f"🔄 Recibirás: {abreviar_numero(nxt20_entregado)} NXT-20\n\n"
                    f"👤 <b>Administrador responsable:</b>\n"
                    f"   👑 {nombre_admin}\n"
                    f"   🏦 Banco: {banco_admin}\n"
                    f"   💳 Tarjeta: <code>{tarjeta_admin}</code>\n"
                    f"   📱 Teléfono: {telefono_admin}\n\n"
                    f"📌 <b>Instrucciones para completar tu inversión:</b>\n"
                    f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                    f"1️⃣ Realiza la transferencia del monto <b>{abreviar_numero(monto)} {moneda}</b>\n"
                    f"   a la tarjeta del administrador mostrada arriba.\n"
                    f"2️⃣ Toma una <b>captura de pantalla</b> de la transferencia.\n"
                    f"3️⃣ Envía la foto aquí mismo, en este chat.\n\n"
                    f"⚠️ <i>La foto será enviada al administrador para confirmar el pago REAL.</i>\n"
                    f"⏳ Una vez confirmado, recibirás {abreviar_numero(nxt20_entregado)} NXT-20 en tu cuenta.\n\n"
                    f"🌀 ──────────────── 🌀"
                ),
                parse_mode="HTML"
            )
        except Exception as e:
            logger.error(f"❌ Error enviando datos del admin al usuario {user_id}: {e}")
            await enviar_menu_con_foto(
                update,
                "❌ No se pudo contactar al usuario. La solicitud queda en proceso.",
                [],
                "HTML",
                IMAGEN_BANCOINVERSIONES
            )
            return

        # Cambiar estado a "esperando_foto"
        solicitud["estado"] = "esperando_foto"
        pendientes["registros"][solicitud_idx] = solicitud
        guardar_pendientes(pendientes, universo_id)

        # Confirmar al admin
        await enviar_menu_con_foto(
            update,
            f"✅ <b>SOLICITUD TOMADA CON ÉXITO</b>\n\n"
            f"🆔 ID: <code>{solicitud_id}</code>\n"
            f"🌌 Universo: {universo_id}\n"
            f"👤 Usuario: @{obtener_username(user_id).replace('@', '')}\n"
            f"💰 Monto: {abreviar_numero(monto)} {moneda}\n\n"
            f"📨 Se han enviado tus datos de contacto al usuario.\n"
            f"📸 El usuario debe enviar una captura de la transferencia REAL.\n"
            f"Te notificaremos cuando llegue la foto.\n\n"
            f"💡 <i>Recuerda verificar que la transferencia coincida con el monto.</i>",
            [[InlineKeyboardButton("◀️ VOLVER AL BANCO", callback_data="menu_banco")]],
            "HTML",
            IMAGEN_BANCOINVERSIONES
        )

    except Exception as e:
        logger.error(f"❌ Error en tomar_solicitud_inversion: {e}", exc_info=True)
        if update.callback_query:
            await enviar_menu_con_foto(
                update,
                f"❌ Error interno: {str(e)[:200]}",
                [],
                "HTML",
                IMAGEN_BANCOINVERSIONES
            )


async def recibir_foto_inversion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    📸 Recibe la foto del usuario (captura de transferencia REAL) y la reenvía al admin responsable.
    """
    try:
        if not update.message or not update.message.photo:
            return

        user_id = update.effective_user.id
        universo_id = get_current_universo()

        if not universo_id:
            await update.message.reply_text("❌ No se pudo determinar el universo activo.")
            return

        # Buscar solicitud activa del usuario en estado "esperando_foto"
        pendientes = obtener_pendientes(universo_id)
        solicitud = None
        solicitud_idx = None

        for idx, s in enumerate(pendientes.get("registros", [])):
            if s.get("usuario") == user_id and s.get("estado") == "esperando_foto":
                solicitud = s
                solicitud_idx = idx
                break

        if not solicitud:
            await update.message.reply_text(
                "❌ No tienes ninguna solicitud de inversión activa en espera de foto.\n"
                "Si crees que es un error, contacta a un administrador."
            )
            return

        admin_id = solicitud.get("admin_asignado")
        if not admin_id:
            await update.message.reply_text("❌ Error: la solicitud no tiene administrador asignado.")
            return

        solicitud_id = solicitud.get("id")
        monto = solicitud.get("monto")
        nxt20_entregado = solicitud.get("nxt20_entregado")
        moneda = solicitud.get("moneda", "CUP")

        # Obtener la foto
        photo = update.message.photo[-1]
        file = await photo.get_file()

        # Reenviar la foto al administrador responsable
        await context.bot.send_photo(
            chat_id=admin_id,
            photo=file.file_id,
            caption=(
                f"📸 <b>NUEVA CAPTURA DE TRANSFERENCIA REAL</b>\n"
                f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
                f"🆔 ID: <code>{solicitud_id}</code>\n"
                f"🌌 Universo: {universo_id}\n"
                f"👤 Usuario: @{obtener_username(user_id).replace('@', '')}\n"
                f"💰 Monto transferido: {abreviar_numero(monto)} {moneda}\n"
                f"🔄 NXT-20 a entregar: {abreviar_numero(nxt20_entregado)}\n"
                f"📅 Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M')}\n\n"
                f"✅ <b>Verifica que la transferencia coincida con el monto.</b>\n"
                f"🔹 <i>Si es correcto, confirma la inversión.</i>\n"
                f"🔹 <i>Si hay algún problema, deniega la solicitud.</i>"
            ),
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup([
                [
                    InlineKeyboardButton("✅ CONFIRMAR TRANSFERENCIA", callback_data=f"banco_admin_confirmar_foto_{solicitud_id}"),
                    InlineKeyboardButton("❌ DENEGAR TRANSFERENCIA", callback_data=f"banco_admin_cancelar_foto_{solicitud_id}")
                ]
            ])
        )

        # Cambiar estado de la solicitud a "foto_enviada" para que no se pueda reenviar
        solicitud["estado"] = "foto_enviada"
        pendientes["registros"][solicitud_idx] = solicitud
        guardar_pendientes(pendientes, universo_id)

        # Confirmar al usuario
        await enviar_menu_con_foto(
            update,
            f"✅ <b>CAPTURA ENVIADA</b>\n\n"
            f"📸 Tu captura de transferencia ha sido enviada al administrador.\n"
            f"⏳ El administrador verificará el pago y confirmará la inversión.\n"
            f"Recibirás una notificación cuando sea confirmada.\n\n"
            f"🌀 ──────────────── 🌀",
            [],
            "HTML",
            IMAGEN_BANCOINVERSIONES
        )

    except Exception as e:
        logger.error(f"❌ Error en recibir_foto_inversion: {e}", exc_info=True)
        try:
            await update.message.reply_text(f"❌ Error interno: {str(e)[:200]}")
        except Exception:
            pass


# ================= CONVERSATION HANDLER =================

inversion_handler = ConversationHandler(
    entry_points=[CallbackQueryHandler(iniciar_inversion, pattern="^banco_invertir$")],
    states={
        INV_SELECCIONAR_MONEDA: [
            CallbackQueryHandler(seleccionar_moneda_inversion, pattern="^banco_inv_moneda_")
        ],
        INV_INGRESAR_MONTO: [
            MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_monto_inversion)
        ],
        INV_CONFIRMAR: [
            CallbackQueryHandler(confirmar_inversion, pattern="^banco_inv_confirmar$"),
            CallbackQueryHandler(cancelar_conversacion_banco, pattern="^menu_banco$")
        ],
    },
    fallbacks=[
        CommandHandler("cancelar", cancelar_conversacion_banco),
        CallbackQueryHandler(cancelar_conversacion_banco, pattern="^menu_banco$")
    ],
    name="banco_inversion",
    persistent=False,
    allow_reentry=True,   # 🔒 FIX
)

# ================= EXPORTAR =================

__all__ = [
    'iniciar_inversion',
    'seleccionar_moneda_inversion',
    'recibir_monto_inversion',
    'confirmar_inversion',
    'tomar_solicitud_inversion',
    'recibir_foto_inversion',
    # 🔥 Re-exportadas desde banco_pendientes (versión canónica)
    'admin_confirmar_inversion_foto',
    'admin_cancelar_inversion_foto',
    'inversion_handler',
    # Helpers
    'safe_answer',
    '_safe_edit_inversion',
]
