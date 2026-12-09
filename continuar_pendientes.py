#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
🧩 CONTINUAR PENDIENTES - Reanudar procesos de inversión y retiro
==========================================
✅ Ver solicitudes activas del usuario (inversiones y retiros)
✅ Reenviar foto para inversiones en estado 'esperando_foto'
✅ Mostrar estado de retiros pendientes
📸 MODIFICADO: Menús con imagen banco.jpg
🔧 CORREGIDO: Separadores ajustados a 20 caracteres
"""

import os
from pathlib import Path
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, CallbackQueryHandler, MessageHandler, filters, ConversationHandler

from log_config import setup_module_logger
logger = setup_module_logger(__name__)

from banco_principal import (
    obtener_pendientes,
    obtener_usuario_banco,
    obtener_admin_bancario,
    obtener_username,
    abreviar_numero,
    es_admin_global,
    get_current_universo,
    guardar_pendientes,
    generar_id_transaccion,
    ADMIN_USER_ID,
)

# ========== IMPORTAR FUNCIÓN AUXILIAR DE AUTH ==========
from auth_system import enviar_menu_con_foto

# ========== RUTA DE LA IMAGEN ==========
BASE_DIR = Path(__file__).resolve().parent
IMAGEN_BANCO = os.path.join(BASE_DIR, "themas", "banco.jpg")

# Estados para el flujo de reenvío de foto
REENVIAR_FOTO = 80

# ============================================
# FUNCIÓN PRINCIPAL: VER MIS PENDIENTES
# ============================================

async def ver_mis_pendientes(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📋 Muestra al usuario sus solicitudes activas (inversiones y retiros)"""
    try:
        query = update.callback_query
        try:
            await query.answer()
        except Exception:
            pass  # Ya respondida o expirada; ignorar

        user_id = query.from_user.id
        universo_id = get_current_universo()

        if not universo_id:
            await enviar_menu_con_foto(
                update,
                "❌ No se pudo determinar el universo activo.",
                None,
                "HTML",
                IMAGEN_BANCO
            )
            return

        pendientes = obtener_pendientes(universo_id)

        # Inversiones activas del usuario (estados que aún no están completados)
        estados_inversion = ["pendiente", "en_proceso", "esperando_foto", "foto_enviada"]
        mis_inversiones = [
            s for s in pendientes.get("registros", [])
            if s.get("usuario") == user_id and s.get("estado") in estados_inversion
        ]

        # Retiros activos del usuario
        mis_retiros = [
            s for s in pendientes.get("retiros", [])
            if s.get("usuario") == user_id and s.get("estado") == "pendiente"
        ]

        if not mis_inversiones and not mis_retiros:
            await enviar_menu_con_foto(
                update,
                "📭 No tienes solicitudes activas en este momento.\n\n"
                "Puedes iniciar una nueva inversión o retiro desde el menú del banco.",
                [[InlineKeyboardButton("🏦 IR AL BANCO", callback_data="menu_banco")]],
                "HTML",
                IMAGEN_BANCO
            )
            return

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"📋 <b>MIS SOLICITUDES ACTIVAS</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 Universo: {universo_id}\n"
            f"👤 Usuario: {obtener_username(user_id)}\n\n"
        )

        keyboard = []

        # Mostrar inversiones
        if mis_inversiones:
            mensaje += "📥 <b>INVERSIONES</b>\n"
            mensaje += "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            for inv in mis_inversiones:
                estado = inv.get("estado", "desconocido")
                emoji = {
                    "pendiente": "🟡",
                    "en_proceso": "🟠",
                    "esperando_foto": "📸",
                    "foto_enviada": "🔵"
                }.get(estado, "⚪")

                # 🔒 FIX: str() para evitar TypeError si 'id' es None o no es str
                inv_id = str(inv.get("id", ""))
                inv_id_corto = inv_id[:8] if inv_id else "N/A"

                mensaje += (
                    f"{emoji} <b>ID:</b> <code>{inv_id_corto}...</code>\n"
                    f"   💰 {abreviar_numero(inv.get('monto', 0))} {inv.get('moneda', 'CUP')} → {abreviar_numero(inv.get('nxt20_entregado', 0))} NXT-20\n"
                    f"   📊 Estado: <b>{estado.replace('_', ' ').upper()}</b>\n"
                )
                if estado == "esperando_foto":
                    mensaje += f"   📸 <i>Esperando tu captura de transferencia.</i>\n"
                elif estado == "foto_enviada":
                    mensaje += f"   ⏳ <i>Foto enviada, esperando confirmación del admin.</i>\n"
                mensaje += "\n"

                # Botón para reenviar foto si está en esperando_foto
                if estado == "esperando_foto" and inv_id:
                    keyboard.append([
                        InlineKeyboardButton(
                            f"📸 REENVIAR FOTO ({inv_id_corto}...)",
                            callback_data=f"continuar_reenviar_foto_{inv_id}"
                        )
                    ])

        # Mostrar retiros
        if mis_retiros:
            mensaje += "⚔️ <b>RETIROS</b>\n"
            mensaje += "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            for ret in mis_retiros:
                # 🔒 FIX: str() para evitar TypeError
                ret_id = str(ret.get("id", ""))
                ret_id_corto = ret_id[:8] if ret_id else "N/A"

                mensaje += (
                    f"🆔 ID: <code>{ret_id_corto}...</code>\n"
                    f"   ⚔️ {abreviar_numero(ret.get('war_points', 0))} WAR → {abreviar_numero(ret.get('nxt20_equivalente', 0))} {ret.get('moneda_pago', 'CUP')}\n"
                    f"   📊 Estado: <b>PENDIENTE</b> (esperando confirmación del admin)\n"
                    f"   📅 {ret.get('fecha', '')[:16]}\n\n"
                )

        mensaje += f"🌀 ──────────────── 🌀"

        keyboard.append([InlineKeyboardButton("🏦 IR AL BANCO", callback_data="menu_banco")])

        await enviar_menu_con_foto(
            update,
            mensaje,
            keyboard,
            "HTML",
            IMAGEN_BANCO
        )

    except Exception as e:
        logger.error(f"❌ Error en ver_mis_pendientes: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(
                    update,
                    f"❌ Error interno: {str(e)[:200]}",
                    None,
                    "HTML",
                    IMAGEN_BANCO
                )
            except Exception:
                pass


# ============================================
# REENVIAR FOTO PARA INVERSIÓN
# ============================================

async def iniciar_reenvio_foto(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📸 Inicia el proceso de reenvío de foto para una inversión en espera"""
    try:
        query = update.callback_query
        try:
            await query.answer()
        except Exception:
            pass  # Ya respondida o expirada; ignorar

        user_id = query.from_user.id
        solicitud_id = query.data.replace("continuar_reenviar_foto_", "")
        universo_id = get_current_universo()

        if not universo_id:
            await enviar_menu_con_foto(
                update,
                "❌ No se pudo determinar el universo activo.",
                None,
                "HTML",
                IMAGEN_BANCO
            )
            return ConversationHandler.END

        # Verificar que la solicitud existe y pertenece al usuario
        pendientes = obtener_pendientes(universo_id)
        solicitud = None
        for s in pendientes.get("registros", []):
            if s.get("id") == solicitud_id and s.get("usuario") == user_id:
                solicitud = s
                break

        if not solicitud:
            await enviar_menu_con_foto(
                update,
                "❌ Solicitud no encontrada o no te pertenece.",
                [[InlineKeyboardButton("🔙 VOLVER", callback_data="menu_banco")]],
                "HTML",
                IMAGEN_BANCO
            )
            return ConversationHandler.END

        if solicitud.get("estado") != "esperando_foto":
            await enviar_menu_con_foto(
                update,
                f"❌ Esta solicitud está en estado '{solicitud.get('estado')}', no se puede reenviar foto.",
                [[InlineKeyboardButton("🔙 VOLVER", callback_data="menu_banco")]],
                "HTML",
                IMAGEN_BANCO
            )
            return ConversationHandler.END

        # Guardar contexto
        context.user_data['reenvio_solicitud_id'] = solicitud_id
        context.user_data['reenvio_universo'] = universo_id

        mensaje = (
            f"📸 <b>REENVIAR CAPTURA DE TRANSFERENCIA</b>\n\n"
            f"🆔 ID: <code>{solicitud_id}</code>\n"
            f"💰 Monto: {abreviar_numero(solicitud.get('monto', 0))} {solicitud.get('moneda', 'CUP')}\n\n"
            f"Por favor, envía la <b>captura de pantalla</b> de la transferencia REAL que realizaste.\n"
            f"La foto será reenviada al administrador para su verificación.\n\n"
            f"📌 <i>La foto debe ser clara y mostrar el monto y la tarjeta de destino.</i>\n\n"
            f"⚠️ Si no deseas continuar, usa el botón de cancelar."
        )

        keyboard = [[InlineKeyboardButton("❌ CANCELAR", callback_data="menu_banco")]]

        await enviar_menu_con_foto(
            update,
            mensaje,
            keyboard,
            "HTML",
            IMAGEN_BANCO
        )

        return REENVIAR_FOTO

    except Exception as e:
        logger.error(f"❌ Error en iniciar_reenvio_foto: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(
                    update,
                    f"❌ Error interno: {str(e)[:200]}",
                    None,
                    "HTML",
                    IMAGEN_BANCO
                )
            except Exception:
                pass
        # 🔒 FIX: retornar END para no dejar la conversación colgada
        return ConversationHandler.END


async def recibir_reenvio_foto(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📸 Recibe la nueva foto y la reenvía al admin responsable"""
    try:
        user_id = update.effective_user.id
        universo_id = context.user_data.get('reenvio_universo')
        solicitud_id = context.user_data.get('reenvio_solicitud_id')

        if not universo_id or not solicitud_id:
            await update.message.reply_text("❌ Sesión expirada. Vuelve a intentar desde 'Mis Pendientes'.")
            return ConversationHandler.END

        pendientes = obtener_pendientes(universo_id)
        solicitud = None
        idx = None
        for i, s in enumerate(pendientes.get("registros", [])):
            if s.get("id") == solicitud_id and s.get("usuario") == user_id:
                solicitud = s
                idx = i
                break

        if not solicitud:
            await update.message.reply_text("❌ Solicitud no encontrada.")
            return ConversationHandler.END

        admin_id = solicitud.get("admin_asignado")
        if not admin_id:
            await update.message.reply_text("❌ Error: la solicitud no tiene administrador asignado.")
            return ConversationHandler.END

        # Obtener la foto
        if not update.message.photo:
            # 🟠 FIX: mensaje más claro indicando cómo cancelar
            await update.message.reply_text(
                "❌ Por favor, envía una <b>foto</b> (captura de pantalla).\n\n"
                "Si deseas cancelar, pulsa el botón <b>❌ CANCELAR</b> del mensaje anterior.",
                parse_mode="HTML"
            )
            return REENVIAR_FOTO

        photo = update.message.photo[-1]
        file = await photo.get_file()

        # 🔒 FIX: envolver el envío al admin en try/except
        try:
            await context.bot.send_photo(
                chat_id=admin_id,
                photo=file.file_id,
                caption=(
                    f"📸 <b>REENVÍO DE CAPTURA DE TRANSFERENCIA</b>\n"
                    f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
                    f"🆔 ID: <code>{solicitud_id}</code>\n"
                    f"🌌 Universo: {universo_id}\n"
                    f"👤 Usuario: @{obtener_username(user_id).replace('@', '')}\n"
                    f"💰 Monto transferido: {abreviar_numero(solicitud.get('monto', 0))} {solicitud.get('moneda', 'CUP')}\n"
                    f"🔄 NXT-20 a entregar: {abreviar_numero(solicitud.get('nxt20_entregado', 0))}\n"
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
        except Exception as e:
            logger.error(f"❌ No se pudo enviar la foto al admin {admin_id}: {e}", exc_info=True)
            await update.message.reply_text(
                "⚠️ No se pudo contactar al administrador en este momento.\n"
                "Tu foto fue recibida pero no entregada. Intenta de nuevo más tarde."
            )
            return ConversationHandler.END

        # 🔒 FIX: guardar el file_id de la nueva foto para futuras verificaciones
        solicitud["foto_reenviada_file_id"] = file.file_id
        solicitud["foto_reenviada_fecha"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        solicitud["estado"] = "foto_enviada"

        if idx is not None:
            pendientes["registros"][idx] = solicitud

        # 🔒 FIX: verificar que el guardado fue exitoso
        if not guardar_pendientes(pendientes, universo_id):
            logger.error(f"⚠️ Falló guardar_pendientes para solicitud {solicitud_id}")
            # Aun así confirmamos al usuario porque la foto YA llegó al admin
            # (mejor que el usuario reenvíe a que quede sin notificar)

        # Confirmar al usuario
        await enviar_menu_con_foto(
            update,
            f"✅ <b>CAPTURA REENVIADA</b>\n\n"
            f"📸 Tu captura de transferencia ha sido reenviada al administrador.\n"
            f"⏳ El administrador verificará el pago y confirmará la inversión.\n"
            f"Recibirás una notificación cuando sea confirmada.\n\n"
            f"🌀 ──────────────── 🌀",
            [[InlineKeyboardButton("🏦 IR AL BANCO", callback_data="menu_banco")]],
            "HTML",
            IMAGEN_BANCO
        )

        # Limpiar contexto
        context.user_data.pop('reenvio_solicitud_id', None)
        context.user_data.pop('reenvio_universo', None)

        return ConversationHandler.END

    except Exception as e:
        logger.error(f"❌ Error en recibir_reenvio_foto: {e}", exc_info=True)
        # 🔒 FIX: proteger update.message por si no existe
        try:
            if update.message:
                await update.message.reply_text(f"❌ Error interno: {str(e)[:200]}")
        except Exception:
            pass
        return ConversationHandler.END


# ============================================
# CONVERSATION HANDLER
# ============================================

continuar_pendientes_handler = ConversationHandler(
    entry_points=[
        CallbackQueryHandler(iniciar_reenvio_foto, pattern="^continuar_reenviar_foto_")
    ],
    states={
        REENVIAR_FOTO: [
            MessageHandler(filters.PHOTO, recibir_reenvio_foto),
            # También aceptamos texto para que pueda cancelar o enviar mensaje de texto (aunque no sea foto)
            MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_reenvio_foto)
        ],
    },
    fallbacks=[
        CallbackQueryHandler(lambda u,c: ConversationHandler.END, pattern="^menu_banco$"),
        MessageHandler(filters.COMMAND, lambda u,c: ConversationHandler.END)
    ],
    name="continuar_pendientes",
    persistent=False,
    allow_reentry=True
)

# ============================================
# EXPORTAR
# ============================================

__all__ = [
    'ver_mis_pendientes',
    'iniciar_reenvio_foto',
    'recibir_reenvio_foto',
    'continuar_pendientes_handler',
]
