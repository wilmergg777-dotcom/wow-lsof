#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
🏦 BANCO RETIRO - Sistema de retiro de WAR Points
==========================================
✅ Retiro de WAR Points a CUP/TOM
✅ Verificación de fondo suficiente
✅ Asignación de tasa de conversión
✅ Solicitudes pendientes (admin)
✅ Notificaciones a administradores
✅ Logs de depuración
✅ Soporte para administradores (usan datos de admins_bancort.json)
✅ CONTROL DE RETIROS según estado de guerra (retiros_habilitados)
✅ AÑADIDO: guardado de estadística diaria para gráfico de tendencia bancaria
📸 MODIFICADO: Menús con imagen bancoretiro.jpg
🔧 CORREGIDO: Separadores ajustados a 20 caracteres
🔒 FIX: fondo.setdefault("estadisticas", {}) antes de escribir
🔒 FIX: [] en vez de None para keyboards vacíos
🔒 FIX: query.answer() con try/except en todos los handlers
🔒 FIX: verificación de admin bancario en confirmar/rechazar (permite admin bancario NO global)
🔒 FIX: notificar solo a admins activos
🔒 FIX: lógica simplificada de admin vs usuario
🔒 FIX: registrar transacción al rechazar un retiro
🔒 FIX: retiros_habilitados por defecto True si admin_guerra está disponible pero sin clave
🔒 FIX: keyboard con botón VOLVER cuando fondo insuficiente (evita quedar sin salida)
🔒 FIX: @requiere_login en recibir_war_points
"""

from pathlib import Path
import os
from datetime import datetime
from typing import Optional, Dict, Any
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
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
    cancelar_conversacion_banco,
    obtener_username,
    abreviar_numero,
    es_admin_global,
    requiere_login,
    ADMIN_USER_ID,
    get_current_universo,
    set_current_universo,
    clear_current_universo,
    # Estados de conversación compartidos
    RET_INGRESAR_WAR,
    RET_CONFIRMAR,
)

# ========== IMPORTAR FUNCIÓN AUXILIAR DE AUTH ==========
from auth_system import enviar_menu_con_foto

# ========== RUTA DE LA IMAGEN ==========
BASE_DIR = Path(__file__).resolve().parent
IMAGEN_BANCORETIRO = os.path.join(BASE_DIR, "themas", "bancoretiro.jpg")

# ========== NUEVO: IMPORTAR ESTADÍSTICAS PARA GRÁFICO ==========
from banco_estadisticas import guardar_estadistica_diaria

# ========== IMPORTACIÓN PARA CONTROL DE RETIROS ==========
try:
    from admin_guerra import cargar_config_guerra
    ADMIN_GUERRA_DISPONIBLE = True
    logger.info("✅ admin_guerra importado en banco_retiro para control de retiros")
except ImportError:
    ADMIN_GUERRA_DISPONIBLE = False
    logger.warning("⚠️ admin_guerra no disponible, retiros siempre habilitados por defecto")
    def cargar_config_guerra(universo_id):
        return {"retiros_habilitados": True}

# ================= FUNCIONES AUXILIARES =================

def _es_admin_bancario(user_id: int, universo_id: int) -> bool:
    """🔒 Verifica si el usuario es admin bancario del universo O admin global."""
    if es_admin_global(user_id):
        return True
    admin_data = obtener_admin_bancario(user_id, universo_id)
    return bool(admin_data)

# ================= FUNCIONES DE RETIRO =================

@requiere_login
async def iniciar_retiro(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """⚔️ Inicia el proceso de retiro - VERSIÓN CON SOPORTE PARA ADMINS Y CONTROL DE RETIROS"""
    try:
        query = update.callback_query
        try:
            await query.answer()
        except Exception:
            pass

        user_id = query.from_user.id
        universo_id = get_current_universo() or context.user_data.get('universo_id')

        if not universo_id:
            await enviar_menu_con_foto(
                update,
                "❌ No se pudo determinar el universo activo.",
                [],
                "HTML",
                IMAGEN_BANCORETIRO
            )
            return ConversationHandler.END

        # 🔥 VERIFICAR SI LOS RETIROS ESTÁN HABILITADOS (SEGÚN ESTADO DE GUERRA)
        retiros_habilitados = True
        if ADMIN_GUERRA_DISPONIBLE:
            try:
                config_guerra = cargar_config_guerra(universo_id)
                # 🔒 FIX: por defecto True si la clave no está (evita bloquear por error)
                retiros_habilitados = config_guerra.get("retiros_habilitados", True)
                logger.info(f"🔓 retiros_habilitados en iniciar_retiro: {retiros_habilitados} para universo {universo_id}")
            except Exception as e:
                logger.error(f"Error al leer config_guerra para retiros: {e}")
                retiros_habilitados = True
        else:
            retiros_habilitados = True
            logger.warning("⚠️ admin_guerra no disponible, retiros habilitados por defecto en iniciar_retiro")

        if not retiros_habilitados:
            await enviar_menu_con_foto(
                update,
                "🔒 <b>RETIROS NO DISPONIBLES</b>\n\n"
                "Los retiros de WAR Points solo están habilitados cuando la temporada de guerra ha finalizado.\n\n"
                "📌 Actualmente hay una temporada de guerra activa.\n"
                "Podrás retirar tus WAR Points cuando termine la guerra.\n\n"
                "📨 Recibirás una notificación cuando los retiros estén habilitados.",
                [[InlineKeyboardButton("◀️ VOLVER AL BANCO", callback_data="menu_banco")]],
                "HTML",
                IMAGEN_BANCORETIRO
            )
            return ConversationHandler.END

        # 🔥 Obtener datos según si es admin o usuario normal
        if es_admin_global(user_id):
            admin_data = obtener_admin_bancario(user_id, universo_id)
            if admin_data:
                tarjeta = admin_data.get("tarjeta", "No registrada")
                telefono = admin_data.get("telefono", "No registrado")
                moneda = admin_data.get("moneda_preferida", "CUP")
                war_points = admin_data.get("war_points", 0)
            else:
                tarjeta = "No registrada"
                telefono = "No registrado"
                moneda = "CUP"
                war_points = 0
        else:
            usuario_banco = obtener_usuario_banco(user_id, universo_id)
            tarjeta = usuario_banco.get("tarjeta", "No registrada")
            telefono = usuario_banco.get("telefono", "No registrado")
            moneda = usuario_banco.get("moneda_preferida", "CUP")
            war_points = usuario_banco.get("war_points", 0)

        if war_points <= 0:
            await enviar_menu_con_foto(
                update,
                f"❌ <b>SIN WAR POINTS DISPONIBLES</b>\n\n"
                f"Participa en guerras para ganar WAR Points.\n\n"
                f"🌀 ──────────────── 🌀",
                [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_banco")]],
                "HTML",
                IMAGEN_BANCORETIRO
            )
            return ConversationHandler.END

        if tarjeta == "No registrada" or telefono == "No registrado":
            await enviar_menu_con_foto(
                update,
                "⚠️ <b>DATOS INCOMPLETOS</b>\n\n"
                "Para retirar necesitas tener registrados:\n"
                "💳 Número de tarjeta\n"
                "📱 Teléfono de contacto\n\n"
                "Usa el botón <b>💱 Config Tarjeta</b> para registrarlos.",
                [
                    [InlineKeyboardButton("💱 CONFIGURAR TARJETA", callback_data="banco_config_tarjeta")],
                    [InlineKeyboardButton("◀️ VOLVER", callback_data="menu_banco")]
                ],
                "HTML",
                IMAGEN_BANCORETIRO
            )
            return ConversationHandler.END

        fondo = obtener_fondo_global(universo_id)
        tasa = fondo.get("tasa_conversion_war", 10)
        fondo_visible = fondo.get("fondo_visible", 0)

        max_retiro = min(war_points, fondo_visible // tasa)

        if max_retiro <= 0:
            await enviar_menu_con_foto(
                update,
                f"❌ <b>FONDO INSUFICIENTE</b>\n\n"
                f"El banco no tiene suficiente NXT-20 disponible.\n"
                f"💰 Fondo visible: {abreviar_numero(fondo_visible)} NXT-20\n"
                f"💱 Tasa: 1 WAR = {tasa} NXT-20\n\n"
                f"Espera nuevas inversiones para aumentar el fondo.",
                [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_banco")]],
                "HTML",
                IMAGEN_BANCORETIRO
            )
            return ConversationHandler.END

        context.user_data['ret_universo'] = universo_id
        context.user_data['ret_moneda'] = moneda
        context.user_data['ret_max_war'] = max_retiro

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"⚔️ <b>RETIRAR WAR POINTS</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 Universo: {universo_id}\n"
            f"💱 Moneda de pago: {moneda}\n\n"
            f"📊 <b>DISPONIBLE:</b>\n"
            f"   ⚔️ WAR Points: {abreviar_numero(war_points)}\n"
            f"   💰 Máximo retirable: {abreviar_numero(max_retiro)} WAR\n"
            f"   💵 Recibirás: {abreviar_numero(max_retiro * tasa)} {moneda}\n\n"
            f"📝 <b>Tus datos:</b>\n"
            f"   💳 Tarjeta: {tarjeta}\n"
            f"   📱 Teléfono: {telefono}\n\n"
            f"📝 Escribe la cantidad de WAR Points a retirar:\n"
            f"└─ <i>Máximo: {abreviar_numero(max_retiro)}</i>\n\n"
            f"🌀 ──────────────── 🌀"
        )

        keyboard = [[InlineKeyboardButton("◀️ CANCELAR", callback_data="menu_banco")]]

        await enviar_menu_con_foto(
            update,
            mensaje,
            keyboard,
            "HTML",
            IMAGEN_BANCORETIRO
        )

        return RET_INGRESAR_WAR
    except Exception as e:
        logger.error(f"❌ Error en iniciar_retiro: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(
                    update,
                    f"❌ Error interno: {str(e)[:200]}",
                    [],
                    "HTML",
                    IMAGEN_BANCORETIRO
                )
            except Exception:
                pass
        return ConversationHandler.END


@requiere_login
async def recibir_war_points(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """⚔️ Recibe la cantidad de WAR Points a retirar"""
    try:
        try:
            war_points = int(update.message.text.strip())
        except ValueError:
            await update.message.reply_text("❌ Por favor, ingresa un número válido.")
            return RET_INGRESAR_WAR

        max_war = context.user_data.get('ret_max_war', 0)

        if war_points <= 0 or war_points > max_war:
            await update.message.reply_text(f"❌ La cantidad debe ser entre 1 y {abreviar_numero(max_war)}.")
            return RET_INGRESAR_WAR

        user_id = update.effective_user.id
        universo_id = context.user_data.get('ret_universo')
        moneda = context.user_data.get('ret_moneda', 'CUP')

        fondo = obtener_fondo_global(universo_id)
        tasa = fondo.get("tasa_conversion_war", 10)
        nxt20_equivalente = war_points * tasa

        if fondo.get("fondo_visible", 0) < nxt20_equivalente:
            await update.message.reply_text(
                f"❌ <b>FONDO INSUFICIENTE</b>\n\n"
                f"El banco no tiene suficiente NXT-20 para este retiro.\n"
                f"💰 Necesario: {abreviar_numero(nxt20_equivalente)} NXT-20",
                parse_mode="HTML"
            )
            return RET_INGRESAR_WAR

        context.user_data['ret_war_points'] = war_points
        context.user_data['ret_nxt20'] = nxt20_equivalente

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
            f"⚔️ <b>CONFIRMAR RETIRO</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 Universo: {universo_id}\n"
            f"⚔️ WAR Points: {abreviar_numero(war_points)}\n"
            f"💰 Recibirás: {abreviar_numero(nxt20_equivalente)} {moneda}\n\n"
            f"📋 <b>Tus datos:</b>\n"
            f"   💳 Tarjeta: {tarjeta}\n"
            f"   📱 Teléfono: {telefono}\n\n"
            f"⚠️ ¿Confirmas este retiro?\n\n"
            f"🌀 ──────────────── 🌀"
        )

        keyboard = [
            [InlineKeyboardButton("✅ CONFIRMAR RETIRO", callback_data="banco_ret_confirmar"),
             InlineKeyboardButton("❌ CANCELAR", callback_data="menu_banco")]
        ]

        await enviar_menu_con_foto(
            update,
            mensaje,
            keyboard,
            "HTML",
            IMAGEN_BANCORETIRO
        )

        return RET_CONFIRMAR
    except Exception as e:
        logger.error(f"❌ Error en recibir_war_points: {e}", exc_info=True)
        await update.message.reply_text(f"❌ Error interno: {str(e)[:200]}")
        return ConversationHandler.END


@requiere_login
async def confirmar_retiro(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """✅ Confirma el retiro y crea la solicitud"""
    try:
        query = update.callback_query
        try:
            await query.answer()
        except Exception:
            pass

        user_id = query.from_user.id
        universo_id = context.user_data.get('ret_universo')
        war_points = context.user_data.get('ret_war_points')
        nxt20_equivalente = context.user_data.get('ret_nxt20')
        moneda = context.user_data.get('ret_moneda', 'CUP')

        if not all([universo_id, war_points, nxt20_equivalente]):
            await enviar_menu_con_foto(
                update,
                "❌ Sesión expirada. Vuelve a iniciar el retiro.",
                [[InlineKeyboardButton("◀️ VOLVER AL BANCO", callback_data="menu_banco")]],
                "HTML",
                IMAGEN_BANCORETIRO
            )
            return ConversationHandler.END

        pendientes = obtener_pendientes(universo_id)
        if "retiros" not in pendientes:
            pendientes["retiros"] = []
        solicitud_id = generar_id_transaccion()

        if es_admin_global(user_id):
            admin_data = obtener_admin_bancario(user_id, universo_id)
            tarjeta = admin_data.get("tarjeta", "No registrada") if admin_data else "No registrada"
            telefono = admin_data.get("telefono", "No registrado") if admin_data else "No registrado"
        else:
            usuario_banco = obtener_usuario_banco(user_id, universo_id)
            tarjeta = usuario_banco.get("tarjeta", "No registrada")
            telefono = usuario_banco.get("telefono", "No registrado")

        pendientes["retiros"].append({
            "id": solicitud_id,
            "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "usuario": user_id,
            "username": obtener_username(user_id),
            "war_points": war_points,
            "nxt20_equivalente": nxt20_equivalente,
            "moneda_pago": moneda,
            "tarjeta": tarjeta,
            "telefono": telefono,
            "estado": "pendiente"
        })

        if not guardar_pendientes(pendientes, universo_id):
            logger.error(f"❌ No se pudo guardar la solicitud de retiro para {user_id}")
            await enviar_menu_con_foto(
                update,
                "❌ Error al registrar tu solicitud. Intenta de nuevo.",
                [[InlineKeyboardButton("◀️ VOLVER AL BANCO", callback_data="menu_banco")]],
                "HTML",
                IMAGEN_BANCORETIRO
            )
            return ConversationHandler.END

        logger.info(f"📝 Solicitud de retiro creada: ID={solicitud_id}, usuario={user_id}, war={war_points}")

        # 🔒 FIX: notificar SOLO a admins activos
        admins = obtener_todos_admins_bancarios(universo_id)
        admins_activos = {uid: data for uid, data in admins.items() if data.get("activo", True)}
        for admin_id in admins_activos.keys():
            try:
                await context.bot.send_message(
                    chat_id=int(admin_id),
                    text=(
                        f"⚔️ <b>NUEVA SOLICITUD DE RETIRO</b>\n"
                        f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
                        f"🌌 Universo: {universo_id}\n"
                        f"👤 Usuario: @{obtener_username(user_id).replace('@', '')}\n"
                        f"⚔️ WAR Points: {abreviar_numero(war_points)}\n"
                        f"💰 A pagar: {abreviar_numero(nxt20_equivalente)} {moneda}\n"
                        f"💳 Tarjeta: {tarjeta}\n"
                        f"📱 Teléfono: {telefono}\n\n"
                        f"📅 Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M')}\n"
                        f"📋 Estado: PENDIENTE\n"
                        f"🆔 ID: <code>{solicitud_id}</code>"
                    ),
                    parse_mode="HTML",
                    reply_markup=InlineKeyboardMarkup([[
                        InlineKeyboardButton("⚔️ VER RETIROS", callback_data="banco_pendientes")
                    ]])
                )
            except Exception as e:
                logger.error(f"❌ Error notificando a admin {admin_id}: {e}")

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"✅ <b>SOLICITUD ENVIADA</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 Universo: {universo_id}\n"
            f"⚔️ WAR Points: {abreviar_numero(war_points)}\n"
            f"💰 Recibirás: {abreviar_numero(nxt20_equivalente)} {moneda}\n\n"
            f"⏳ Estado: <b>PENDIENTE</b>\n\n"
            f"📨 Los administradores revisarán tu solicitud.\n\n"
            f"🌀 ──────────────── 🌀"
        )

        keyboard = [[InlineKeyboardButton("🏦 IR AL BANCO", callback_data="menu_banco")]]

        await enviar_menu_con_foto(
            update,
            mensaje,
            keyboard,
            "HTML",
            IMAGEN_BANCORETIRO
        )

        for key in ['ret_universo', 'ret_moneda', 'ret_max_war', 'ret_war_points', 'ret_nxt20']:
            context.user_data.pop(key, None)

        return ConversationHandler.END
    except Exception as e:
        logger.error(f"❌ Error en confirmar_retiro: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(
                    update,
                    f"❌ Error interno: {str(e)[:200]}",
                    [],
                    "HTML",
                    IMAGEN_BANCORETIRO
                )
            except Exception:
                pass
        return ConversationHandler.END


# ================= FUNCIONES DE ADMIN PARA RETIROS =================

async def confirmar_retiro_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """✅ Admin confirma un retiro de WAR Points"""
    try:
        query = update.callback_query
        try:
            await query.answer()
        except Exception:
            pass

        # Extraer el ID correctamente (puede tener guiones bajos)
        data = query.data
        # El callback es "banco_confirmar_retiro_ID" -> eliminar el prefijo
        solicitud_id = data.replace("banco_confirmar_retiro_", "")
        admin_id = query.from_user.id
        admin_username = obtener_username(admin_id)
        universo_id = get_current_universo()

        if not universo_id:
            await enviar_menu_con_foto(
                update,
                "❌ No se pudo determinar el universo activo.",
                [],
                "HTML",
                IMAGEN_BANCORETIRO
            )
            return

        # 🔒 FIX: verificar admin bancario O admin global (no exigir ambos)
        if not _es_admin_bancario(admin_id, universo_id):
            await enviar_menu_con_foto(
                update,
                "❌ No tienes permisos para confirmar retiros.",
                [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_banco")]],
                "HTML",
                IMAGEN_BANCORETIRO
            )
            return

        logger.info(f"🔍 Admin {admin_id} intenta confirmar retiro {solicitud_id} en universo {universo_id}")

        pendientes = obtener_pendientes(universo_id)
        solicitud = None
        idx = None

        for i, s in enumerate(pendientes.get("retiros", [])):
            if s.get("id") == solicitud_id:
                solicitud = s
                idx = i
                break

        if not solicitud:
            logger.warning(f"⚠️ Solicitud de retiro {solicitud_id} no encontrada.")
            await enviar_menu_con_foto(
                update,
                "❌ <b>Solicitud no encontrada</b>\n\n"
                "La solicitud de retiro ya fue procesada o no existe.\n"
                "Si crees que es un error, contacta al administrador principal.",
                [[InlineKeyboardButton("🔙 VOLVER", callback_data="admin_panel")]],
                "HTML",
                IMAGEN_BANCORETIRO
            )
            return

        if solicitud.get("estado") != "pendiente":
            await enviar_menu_con_foto(
                update,
                f"❌ Esta solicitud ya fue {solicitud.get('estado')}.\n"
                "No se puede procesar nuevamente.",
                [[InlineKeyboardButton("🔙 VOLVER", callback_data="admin_panel")]],
                "HTML",
                IMAGEN_BANCORETIRO
            )
            return

        user_id = solicitud.get("usuario")
        war_points = solicitud.get("war_points", 0)
        nxt20_equivalente = solicitud.get("nxt20_equivalente", 0)
        moneda_pago = solicitud.get("moneda_pago", "CUP")

        fondo = obtener_fondo_global(universo_id)
        if fondo.get("fondo_visible", 0) < nxt20_equivalente:
            # 🔒 FIX: keyboard con botón VOLVER para no dejar sin salida
            await enviar_menu_con_foto(
                update,
                f"❌ <b>FONDO INSUFICIENTE</b>\n\n"
                f"🌌 Universo: {universo_id}\n"
                f"💰 Fondo visible: {abreviar_numero(fondo.get('fondo_visible', 0))} NXT-20\n"
                f"📥 Necesario: {abreviar_numero(nxt20_equivalente)} NXT-20\n\n"
                f"💡 El banco no tiene suficiente saldo para este retiro.",
                [[InlineKeyboardButton("🔙 VOLVER AL PANEL", callback_data="admin_panel")]],
                "HTML",
                IMAGEN_BANCORETIRO
            )
            return

        # 🔒 FIX: setdefault para evitar KeyError en "estadisticas"
        fondo["fondo_visible"] = fondo.get("fondo_visible", 0) - nxt20_equivalente
        fondo["fondo_total"] = fondo.get("fondo_total", 0) - nxt20_equivalente
        fondo.setdefault("estadisticas", {})
        fondo["estadisticas"]["total_retirado_nxt20"] = fondo["estadisticas"].get("total_retirado_nxt20", 0) + nxt20_equivalente
        guardar_fondo_global(fondo, universo_id)

        # ====== 🔥 GUARDAR ESTADÍSTICA DIARIA (RETIRO RESTA AL SALDO NETO) ======
        try:
            guardar_estadistica_diaria(universo_id, -nxt20_equivalente)
        except Exception as e:
            logger.error(f"⚠️ Error guardando estadística diaria: {e}")

        # 🔒 FIX: lógica simplificada admin vs usuario (evita duplicación)
        registro_retiro = {
            "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "war_points": war_points,
            "nxt20_recibido": nxt20_equivalente,
            "moneda_pago": moneda_pago,
            "admin": admin_username,
            "admin_id": admin_id,
            "tarjeta": solicitud.get("tarjeta", "N/A"),
            "telefono": solicitud.get("telefono", "N/A")
        }

        admin_data_usuario = obtener_admin_bancario(user_id, universo_id) if es_admin_global(user_id) else None

        if admin_data_usuario:
            admin_data_usuario["war_points"] = max(0, admin_data_usuario.get("war_points", 0) - war_points)
            admin_data_usuario.setdefault("retiros", [])
            admin_data_usuario["retiros"].append(registro_retiro)
            admin_data_usuario["total_retirado"] = admin_data_usuario.get("total_retirado", 0) + nxt20_equivalente
            guardar_admin_bancario(user_id, admin_data_usuario, universo_id)
        else:
            usuario_banco = obtener_usuario_banco(user_id, universo_id)
            usuario_banco["war_points"] = max(0, usuario_banco.get("war_points", 0) - war_points)
            usuario_banco.setdefault("retiros", [])
            usuario_banco["retiros"].append(registro_retiro)
            usuario_banco["total_retirado"] = usuario_banco.get("total_retirado", 0) + nxt20_equivalente
            guardar_usuario_banco(user_id, usuario_banco, universo_id)

        agregar_transaccion({
            "tipo": "retiro",
            "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "usuario": user_id,
            "username": obtener_username(user_id),
            "war_points": war_points,
            "nxt20": nxt20_equivalente,
            "moneda_pago": moneda_pago,
            "admin": admin_username,
            "admin_id": admin_id,
            "tarjeta": solicitud.get("tarjeta", "N/A"),
            "telefono": solicitud.get("telefono", "N/A")
        }, universo_id)

        pendientes["retiros"].pop(idx)
        guardar_pendientes(pendientes, universo_id)

        try:
            await context.bot.send_message(
                chat_id=user_id,
                text=(
                    f"🌀 ──────────────── 🌀\n"
                    f"✅ <b>RETIRO CONFIRMADO</b>\n"
                    f"🌀 ──────────────── 🌀\n\n"
                    f"🌌 Universo: {universo_id}\n"
                    f"⚔️ WAR Points: {abreviar_numero(war_points)}\n"
                    f"💰 Recibiste: {abreviar_numero(nxt20_equivalente)} {moneda_pago}\n"
                    f"👑 Admin: {admin_username}\n\n"
                    f"💳 Tarjeta: {solicitud.get('tarjeta', 'N/A')}\n"
                    f"📱 Teléfono: {solicitud.get('telefono', 'N/A')}\n"
                    f"📅 Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M')}\n\n"
                    f"🌀 ──────────────── 🌀"
                ),
                parse_mode="HTML"
            )
        except Exception as e:
            logger.error(f"❌ Error notificando a usuario {user_id}: {e}")

        await enviar_menu_con_foto(
            update,
            f"✅ <b>RETIRO CONFIRMADO</b>\n\n"
            f"🌌 Universo: {universo_id}\n"
            f"👤 Usuario: @{obtener_username(user_id).replace('@', '')}\n"
            f"⚔️ WAR Points: {abreviar_numero(war_points)}\n"
            f"💰 Pagado: {abreviar_numero(nxt20_equivalente)} {moneda_pago}\n\n"
            f"👑 Admin: {admin_username}\n"
            f"📊 Fondo visible restante: {abreviar_numero(fondo.get('fondo_visible', 0))} NXT-20\n\n"
            f"💡 El fondo del banco se ha desgastado en {abreviar_numero(nxt20_equivalente)} NXT-20.",
            [[InlineKeyboardButton("🏦 IR AL BANCO", callback_data="menu_banco")]],
            "HTML",
            IMAGEN_BANCORETIRO
        )
    except Exception as e:
        logger.error(f"❌ Error en confirmar_retiro_admin: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(
                    update,
                    f"❌ Error interno: {str(e)[:200]}",
                    [],
                    "HTML",
                    IMAGEN_BANCORETIRO
                )
            except Exception:
                pass


async def rechazar_retiro_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """❌ Admin rechaza un retiro de WAR Points"""
    try:
        query = update.callback_query
        try:
            await query.answer()
        except Exception:
            pass

        data = query.data
        solicitud_id = data.replace("banco_rechazar_retiro_", "")
        admin_id = query.from_user.id
        admin_username = obtener_username(admin_id)
        universo_id = get_current_universo()

        if not universo_id:
            await enviar_menu_con_foto(
                update,
                "❌ No se pudo determinar el universo activo.",
                [],
                "HTML",
                IMAGEN_BANCORETIRO
            )
            return

        # 🔒 FIX: verificar admin bancario O admin global (no exigir ambos)
        if not _es_admin_bancario(admin_id, universo_id):
            await enviar_menu_con_foto(
                update,
                "❌ No tienes permisos para rechazar retiros.",
                [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_banco")]],
                "HTML",
                IMAGEN_BANCORETIRO
            )
            return

        logger.info(f"🔍 Admin {admin_id} intenta rechazar retiro {solicitud_id} en universo {universo_id}")

        pendientes = obtener_pendientes(universo_id)
        solicitud = None
        idx = None

        for i, s in enumerate(pendientes.get("retiros", [])):
            if s.get("id") == solicitud_id:
                solicitud = s
                idx = i
                break

        if not solicitud:
            logger.warning(f"⚠️ Solicitud de retiro {solicitud_id} no encontrada para rechazar.")
            await enviar_menu_con_foto(
                update,
                "❌ <b>Solicitud no encontrada</b>\n\n"
                "La solicitud de retiro ya fue procesada o no existe.",
                [[InlineKeyboardButton("🔙 VOLVER", callback_data="admin_panel")]],
                "HTML",
                IMAGEN_BANCORETIRO
            )
            return

        if solicitud.get("estado") != "pendiente":
            await enviar_menu_con_foto(
                update,
                f"❌ Esta solicitud ya fue {solicitud.get('estado')}.\n"
                "No se puede procesar nuevamente.",
                [[InlineKeyboardButton("🔙 VOLVER", callback_data="admin_panel")]],
                "HTML",
                IMAGEN_BANCORETIRO
            )
            return

        user_id = solicitud.get("usuario")
        war_points = solicitud.get("war_points", 0)

        pendientes["retiros"].pop(idx)
        guardar_pendientes(pendientes, universo_id)

        # 🔒 FIX: registrar transacción de rechazo
        agregar_transaccion({
            "tipo": "retiro_rechazado",
            "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "usuario": user_id,
            "username": obtener_username(user_id),
            "war_points": war_points,
            "admin": admin_username,
            "admin_id": admin_id,
            "motivo": "Rechazado por el administrador"
        }, universo_id)

        try:
            await context.bot.send_message(
                chat_id=user_id,
                text=(
                    f"❌ <b>RETIRO RECHAZADO</b>\n\n"
                    f"🌌 Universo: {universo_id}\n"
                    f"⚔️ WAR Points: {abreviar_numero(war_points)}\n\n"
                    f"⚠️ Tu solicitud de retiro ha sido rechazada.\n"
                    f"Contacta a {admin_username} para más información.\n\n"
                    f"👑 Admin: {admin_username}"
                ),
                parse_mode="HTML"
            )
        except Exception as e:
            logger.error(f"❌ Error notificando a usuario {user_id}: {e}")

        await enviar_menu_con_foto(
            update,
            f"❌ <b>RETIRO RECHAZADO</b>\n\n"
            f"🌌 Universo: {universo_id}\n"
            f"👤 Usuario: @{obtener_username(user_id).replace('@', '')}\n"
            f"⚔️ WAR Points: {abreviar_numero(war_points)}\n\n"
            f"Se ha notificado al usuario del rechazo.",
            [[InlineKeyboardButton("🏦 IR AL BANCO", callback_data="menu_banco")]],
            "HTML",
            IMAGEN_BANCORETIRO
        )
    except Exception as e:
        logger.error(f"❌ Error en rechazar_retiro_admin: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(
                    update,
                    f"❌ Error interno: {str(e)[:200]}",
                    [],
                    "HTML",
                    IMAGEN_BANCORETIRO
                )
            except Exception:
                pass


# ================= CONVERSATION HANDLER =================

retiro_handler = ConversationHandler(
    entry_points=[CallbackQueryHandler(iniciar_retiro, pattern="^banco_retirar$")],
    states={
        RET_INGRESAR_WAR: [
            MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_war_points)
        ],
        RET_CONFIRMAR: [
            CallbackQueryHandler(confirmar_retiro, pattern="^banco_ret_confirmar$"),
            CallbackQueryHandler(cancelar_conversacion_banco, pattern="^menu_banco$")
        ],
    },
    fallbacks=[
        CommandHandler("cancelar", cancelar_conversacion_banco),
        CallbackQueryHandler(cancelar_conversacion_banco, pattern="^menu_banco$")
    ],
    name="banco_retiro",
    persistent=False
)

# ================= EXPORTAR =================

__all__ = [
    'iniciar_retiro',
    'recibir_war_points',
    'confirmar_retiro',
    'confirmar_retiro_admin',
    'rechazar_retiro_admin',
    'retiro_handler',
]
