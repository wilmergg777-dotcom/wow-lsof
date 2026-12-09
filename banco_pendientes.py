#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
🏦 BANCO PENDIENTES - Gestión de solicitudes de inversión y retiros
==========================================
✅ Ver solicitudes de inversión pendientes
✅ Ver solicitudes de retiro pendientes
✅ Paginación independiente para cada tipo
✅ Confirmar/Denegar inversiones desde el admin (con foto)
✅ Confirmar/Denegar retiros desde el admin
✅ Cancelar manualmente solicitudes trabadas (inversiones y retiros)
📸 MODIFICADO: Menús con imagen banco.jpg
🔧 CORREGIDO: Separadores ajustados a 20 caracteres
🔒 FIX: query.answer() único por callback (evita "Query is too old")
🔒 FIX: guard para update.callback_query None
🔒 FIX: fondo.setdefault("estadisticas", {}) evita KeyError
🔒 FIX: guardar_estadistica_diaria llamado al confirmar inversión
🔒 FIX: admin_cancelar_retiro conserva el registro (estado="cancelada")
🔒 FIX: _safe_edit_pendientes para editar mensajes con foto
🔒 FIX: [] en vez de None para keyboards vacíos
🔒 FIX CRÍTICO: alertas de error ahora usan enviar_menu_con_foto en lugar de
              query.answer(show_alert=True) porque el query ya fue respondido
              por callback_handler.safe_answer
🔒 FIX: str() defensivo en s.get('id') y s.get('fecha') para evitar TypeError
"""

from pathlib import Path
import os
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, CallbackQueryHandler

from log_config import setup_module_logger
logger = setup_module_logger(__name__)

from banco_principal import (
    obtener_fondo_global,
    guardar_fondo_global,
    obtener_usuario_banco,
    guardar_usuario_banco,
    obtener_admin_bancario,
    guardar_admin_bancario,
    obtener_pendientes,
    guardar_pendientes,
    generar_id_transaccion,
    registrar_operacion_admin,
    agregar_transaccion,
    obtener_username,
    abreviar_numero,
    es_admin_global,
    ADMIN_USER_ID,
    get_current_universo,
    set_current_universo,
    clear_current_universo,
)

# ========== NUEVO: IMPORTAR ESTADÍSTICAS PARA GRÁFICO ==========
from banco_estadisticas import guardar_estadistica_diaria

# ========== IMPORTAR FUNCIÓN AUXILIAR DE AUTH ==========
from auth_system import enviar_menu_con_foto

# ========== RUTA DE LA IMAGEN ==========
BASE_DIR = Path(__file__).resolve().parent
IMAGEN_BANCO = os.path.join(BASE_DIR, "themas", "banco.jpg")

# ===== IMPORTAR FUNCIONES DE RECURSOS =====
try:
    from recursos import obtener_recursos_usuario, guardar_recursos_usuario
except ImportError:
    def obtener_recursos_usuario(user_id, universo_id):
        return {}
    def guardar_recursos_usuario(user_id, data, universo_id):
        return True

ITEMS_POR_PAGINA = 5

# ================= 🔒 HELPER: edición segura (foto O texto) =================
async def _safe_edit_pendientes(query, text=None, **kwargs):
    """Edita mensaje sin fallar si tiene foto. Cae a edit_message_caption."""
    # 🔒 FIX: simplificado a query.edit_message_text (equivalente y más limpio)
    try:
        return await query.edit_message_text(text=text, **kwargs)
    except Exception as e:
        if "no text in the message to edit" in str(e).lower():
            cap_kwargs = {}
            for k in ("parse_mode", "reply_markup", "disable_notification"):
                if k in kwargs and kwargs[k] is not None:
                    cap_kwargs[k] = kwargs[k]
            return await query.edit_message_caption(caption=text, **cap_kwargs)
        raise

# ============================================
# MENÚ PRINCIPAL DE PENDIENTES
# ============================================

async def ver_pendientes(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📥 Menú principal de pendientes: elige entre inversiones y retiros"""
    try:
        query = update.callback_query
        if not query:
            return

        user_id = query.from_user.id
        if not es_admin_global(user_id):
            try:
                await query.answer("❌ Solo administradores pueden ver esto.", show_alert=True)
            except Exception:
                pass
            return

        try:
            await query.answer()
        except Exception:
            pass

        universo_id = get_current_universo()
        if not universo_id:
            await enviar_menu_con_foto(
                update,
                "❌ No se pudo determinar el universo activo.",
                [],
                "HTML",
                IMAGEN_BANCO
            )
            return

        # Contar pendientes para mostrar resumen
        pendientes = obtener_pendientes(universo_id)
        estados_inversion = ["pendiente", "en_proceso", "esperando_foto", "foto_enviada"]
        total_inversiones = len([s for s in pendientes.get("registros", []) if s.get("estado") in estados_inversion])
        total_retiros = len([s for s in pendientes.get("retiros", []) if s.get("estado") == "pendiente"])

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"📥 <b>GESTIÓN DE SOLICITUDES</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 Universo: {universo_id}\n\n"
            f"📊 <b>Resumen:</b>\n"
            f"   📥 Inversiones pendientes: {total_inversiones}\n"
            f"   ⚔️ Retiros pendientes: {total_retiros}\n\n"
            f"Selecciona qué tipo de solicitudes deseas revisar:\n\n"
            f"🌀 ──────────────── 🌀"
        )

        keyboard = [
            [InlineKeyboardButton(f"📥 INVERSIONES ({total_inversiones})", callback_data="banco_pend_inversiones")],
            [InlineKeyboardButton(f"⚔️ RETIROS ({total_retiros})", callback_data="banco_pend_retiros")],
            [InlineKeyboardButton("🔙 VOLVER AL PANEL", callback_data="admin_panel")]
        ]

        await enviar_menu_con_foto(
            update,
            mensaje,
            keyboard,
            "HTML",
            IMAGEN_BANCO
        )
    except Exception as e:
        logger.error(f"❌ Error en ver_pendientes: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(
                    update,
                    f"❌ Error interno: {str(e)[:200]}",
                    [],
                    "HTML",
                    IMAGEN_BANCO
                )
            except Exception:
                pass

# ============================================
# SOLICITUDES DE INVERSIÓN
# ============================================

async def ver_pendientes_inversiones(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📥 Muestra solo solicitudes de inversión pendientes"""
    try:
        query = update.callback_query
        if not query:
            return

        user_id = query.from_user.id
        if not es_admin_global(user_id):
            try:
                await query.answer("❌ Solo administradores pueden ver esto.", show_alert=True)
            except Exception:
                pass
            return

        try:
            await query.answer()
        except Exception:
            pass

        universo_id = get_current_universo()
        if not universo_id:
            await enviar_menu_con_foto(
                update,
                "❌ No se pudo determinar el universo activo.",
                [],
                "HTML",
                IMAGEN_BANCO
            )
            return

        pendientes = obtener_pendientes(universo_id)
        estados_validos = ["pendiente", "en_proceso", "esperando_foto", "foto_enviada"]
        inversiones = [
            {**s, "tipo": "inversion"}
            for s in pendientes.get("registros", [])
            if s.get("estado") in estados_validos
        ]

        if not inversiones:
            await enviar_menu_con_foto(
                update,
                "📭 No hay solicitudes de inversión pendientes o en proceso.",
                [[InlineKeyboardButton("🔙 VOLVER", callback_data="admin_panel")]],
                "HTML",
                IMAGEN_BANCO
            )
            return

        total = len(inversiones)
        total_paginas = max(1, (total + ITEMS_POR_PAGINA - 1) // ITEMS_POR_PAGINA)
        pagina = 0
        inicio = 0
        fin = min(ITEMS_POR_PAGINA, total)
        items_pagina = inversiones[inicio:fin]

        await mostrar_pagina_inversiones(update, context, items_pagina, pagina, total_paginas, total)
    except Exception as e:
        logger.error(f"❌ Error en ver_pendientes_inversiones: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(
                    update,
                    f"❌ Error interno: {str(e)[:200]}",
                    [],
                    "HTML",
                    IMAGEN_BANCO
                )
            except Exception:
                pass

async def mostrar_pagina_inversiones(update, context, items, pagina, total_paginas, total):
    """📊 Muestra una página de solicitudes de inversión"""
    query = update.callback_query
    universo_id = get_current_universo()

    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"📥 <b>SOLICITUDES DE INVERSIÓN</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"🌌 Universo: {universo_id}\n"
        f"Página {pagina+1}/{total_paginas} - Total: {total}\n\n"
    )

    keyboard = []
    for s in items:
        estado = s.get("estado", "desconocido")
        emoji_estado = {
            "pendiente": "🟡",
            "en_proceso": "🟠",
            "esperando_foto": "🟣",
            "foto_enviada": "🔵",
        }.get(estado, "⚪")

        usuario = s.get("username", f"@{s.get('usuario')}")
        monto = s.get("monto", 0)
        nxt20 = s.get("nxt20_entregado", 0)
        admin_asignado = s.get("admin_asignado")
        admin_nombre = "Ninguno"
        if admin_asignado:
            admin_data = obtener_admin_bancario(admin_asignado, universo_id)
            admin_nombre = admin_data.get("nombre", obtener_username(admin_asignado)) if admin_data else "Admin"

        # 🔒 FIX: str() defensivo para evitar TypeError si id/fecha son None
        sol_id = str(s.get("id", ""))
        sol_id_corto = sol_id[:8] if sol_id else "N/A"
        fecha_str = str(s.get("fecha", ""))[:16]

        mensaje += (
            f"{emoji_estado} <b>ID:</b> <code>{sol_id_corto}...</code>\n"
            f"   👤 {usuario}\n"
            f"   💰 {abreviar_numero(monto)} {s.get('moneda', 'CUP')} → {abreviar_numero(nxt20)} NXT-20\n"
            f"   👑 Admin: {admin_nombre}\n"
            f"   📊 Estado: <b>{estado.replace('_', ' ').upper()}</b>\n"
            f"   📅 {fecha_str}\n\n"
        )

        # Botones según estado
        if estado == "pendiente":
            keyboard.append([
                InlineKeyboardButton(f"📥 TOMAR ({usuario})", callback_data=f"banco_tomar_solicitud_{sol_id}")
            ])
        elif estado in ["en_proceso", "esperando_foto", "foto_enviada"]:
            keyboard.append([
                InlineKeyboardButton(
                    f"🗑️ CANCELAR ({usuario})",
                    callback_data=f"banco_admin_cancelar_inversion_{sol_id}"
                )
            ])

    # Navegación
    nav = []
    if pagina > 0:
        nav.append(InlineKeyboardButton("⬅️ ANTERIOR", callback_data=f"banco_pend_inv_page:{pagina-1}"))
    if pagina < total_paginas - 1:
        nav.append(InlineKeyboardButton("➡️ SIGUIENTE", callback_data=f"banco_pend_inv_page:{pagina+1}"))
    if nav:
        keyboard.append(nav)

    keyboard.append([InlineKeyboardButton("🔙 VOLVER", callback_data="admin_panel")])

    await enviar_menu_con_foto(
        update,
        mensaje,
        keyboard,
        "HTML",
        IMAGEN_BANCO
    )

async def pend_inv_cambiar_pagina(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📄 Cambia de página en la lista de inversiones pendientes"""
    try:
        query = update.callback_query
        if not query:
            return

        user_id = query.from_user.id
        if not es_admin_global(user_id):
            try:
                await query.answer("❌ Solo administradores pueden ver esto.", show_alert=True)
            except Exception:
                pass
            return

        try:
            await query.answer()
        except Exception:
            pass

        data = query.data
        pagina = int(data.split(":")[1])
        universo_id = get_current_universo()
        if not universo_id:
            await enviar_menu_con_foto(
                update,
                "❌ No se pudo determinar el universo activo.",
                [],
                "HTML",
                IMAGEN_BANCO
            )
            return

        pendientes = obtener_pendientes(universo_id)
        estados_validos = ["pendiente", "en_proceso", "esperando_foto", "foto_enviada"]
        inversiones = [
            {**s, "tipo": "inversion"}
            for s in pendientes.get("registros", [])
            if s.get("estado") in estados_validos
        ]

        total = len(inversiones)
        total_paginas = max(1, (total + ITEMS_POR_PAGINA - 1) // ITEMS_POR_PAGINA)
        if pagina < 0: pagina = 0
        if pagina >= total_paginas: pagina = total_paginas - 1

        inicio = pagina * ITEMS_POR_PAGINA
        fin = min(inicio + ITEMS_POR_PAGINA, total)
        items_pagina = inversiones[inicio:fin]

        await mostrar_pagina_inversiones(update, context, items_pagina, pagina, total_paginas, total)
    except Exception as e:
        logger.error(f"❌ Error en pend_inv_cambiar_pagina: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(
                    update,
                    f"❌ Error interno: {str(e)[:200]}",
                    [],
                    "HTML",
                    IMAGEN_BANCO
                )
            except Exception:
                pass

# ============================================
# SOLICITUDES DE RETIRO
# ============================================

async def ver_pendientes_retiros(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """⚔️ Muestra solo solicitudes de retiro pendientes"""
    try:
        query = update.callback_query
        if not query:
            return

        user_id = query.from_user.id
        if not es_admin_global(user_id):
            try:
                await query.answer("❌ Solo administradores pueden ver esto.", show_alert=True)
            except Exception:
                pass
            return

        try:
            await query.answer()
        except Exception:
            pass

        universo_id = get_current_universo()
        if not universo_id:
            await enviar_menu_con_foto(
                update,
                "❌ No se pudo determinar el universo activo.",
                [],
                "HTML",
                IMAGEN_BANCO
            )
            return

        pendientes = obtener_pendientes(universo_id)
        retiros = [
            {**s, "tipo": "retiro"}
            for s in pendientes.get("retiros", [])
            if s.get("estado") == "pendiente"
        ]

        if not retiros:
            await enviar_menu_con_foto(
                update,
                "📭 No hay solicitudes de retiro pendientes.",
                [[InlineKeyboardButton("🔙 VOLVER", callback_data="admin_panel")]],
                "HTML",
                IMAGEN_BANCO
            )
            return

        total = len(retiros)
        total_paginas = max(1, (total + ITEMS_POR_PAGINA - 1) // ITEMS_POR_PAGINA)
        pagina = 0
        inicio = 0
        fin = min(ITEMS_POR_PAGINA, total)
        items_pagina = retiros[inicio:fin]

        await mostrar_pagina_retiros(update, context, items_pagina, pagina, total_paginas, total)
    except Exception as e:
        logger.error(f"❌ Error en ver_pendientes_retiros: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(
                    update,
                    f"❌ Error interno: {str(e)[:200]}",
                    [],
                    "HTML",
                    IMAGEN_BANCO
                )
            except Exception:
                pass

async def mostrar_pagina_retiros(update, context, items, pagina, total_paginas, total):
    """📊 Muestra una página de solicitudes de retiro"""
    query = update.callback_query
    universo_id = get_current_universo()

    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"⚔️ <b>SOLICITUDES DE RETIRO</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"🌌 Universo: {universo_id}\n"
        f"Página {pagina+1}/{total_paginas} - Total: {total}\n\n"
    )

    keyboard = []
    for s in items:
        usuario = s.get("username", f"@{s.get('usuario')}")
        war_points = s.get("war_points", 0)
        nxt20_equivalente = s.get("nxt20_equivalente", 0)
        moneda = s.get("moneda_pago", "CUP")

        # 🔒 FIX: str() defensivo para id y fecha
        sol_id = str(s.get("id", ""))
        fecha_str = str(s.get("fecha", ""))[:16]

        mensaje += (
            f"🆔 ID: <code>{sol_id}</code>\n"
            f"   👤 {usuario}\n"
            f"   ⚔️ {abreviar_numero(war_points)} WAR → {abreviar_numero(nxt20_equivalente)} {moneda}\n"
            f"   📊 Estado: <b>PENDIENTE</b>\n"
            f"   📅 {fecha_str}\n\n"
        )

        keyboard.append([
            InlineKeyboardButton(
                f"✅ CONFIRMAR",
                callback_data=f"banco_confirmar_retiro_{sol_id}"
            ),
            InlineKeyboardButton(
                f"❌ RECHAZAR",
                callback_data=f"banco_rechazar_retiro_{sol_id}"
            ),
            InlineKeyboardButton(
                f"🗑️ CANCELAR",
                callback_data=f"banco_admin_cancelar_retiro_{sol_id}"
            )
        ])

    # Navegación
    nav = []
    if pagina > 0:
        nav.append(InlineKeyboardButton("⬅️ ANTERIOR", callback_data=f"banco_pend_ret_page:{pagina-1}"))
    if pagina < total_paginas - 1:
        nav.append(InlineKeyboardButton("➡️ SIGUIENTE", callback_data=f"banco_pend_ret_page:{pagina+1}"))
    if nav:
        keyboard.append(nav)

    keyboard.append([InlineKeyboardButton("🔙 VOLVER", callback_data="admin_panel")])

    await enviar_menu_con_foto(
        update,
        mensaje,
        keyboard,
        "HTML",
        IMAGEN_BANCO
    )

async def pend_ret_cambiar_pagina(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📄 Cambia de página en la lista de retiros pendientes"""
    try:
        query = update.callback_query
        if not query:
            return

        user_id = query.from_user.id
        if not es_admin_global(user_id):
            try:
                await query.answer("❌ Solo administradores pueden ver esto.", show_alert=True)
            except Exception:
                pass
            return

        try:
            await query.answer()
        except Exception:
            pass

        data = query.data
        pagina = int(data.split(":")[1])
        universo_id = get_current_universo()
        if not universo_id:
            await enviar_menu_con_foto(
                update,
                "❌ No se pudo determinar el universo activo.",
                [],
                "HTML",
                IMAGEN_BANCO
            )
            return

        pendientes = obtener_pendientes(universo_id)
        retiros = [
            {**s, "tipo": "retiro"}
            for s in pendientes.get("retiros", [])
            if s.get("estado") == "pendiente"
        ]

        total = len(retiros)
        total_paginas = max(1, (total + ITEMS_POR_PAGINA - 1) // ITEMS_POR_PAGINA)
        if pagina < 0: pagina = 0
        if pagina >= total_paginas: pagina = total_paginas - 1

        inicio = pagina * ITEMS_POR_PAGINA
        fin = min(inicio + ITEMS_POR_PAGINA, total)
        items_pagina = retiros[inicio:fin]

        await mostrar_pagina_retiros(update, context, items_pagina, pagina, total_paginas, total)
    except Exception as e:
        logger.error(f"❌ Error en pend_ret_cambiar_pagina: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(
                    update,
                    f"❌ Error interno: {str(e)[:200]}",
                    [],
                    "HTML",
                    IMAGEN_BANCO
                )
            except Exception:
                pass

# ============================================
# FUNCIONES DE CONFIRMACIÓN/DENEGACIÓN DE INVERSIONES (CON FOTO)
# ============================================

async def admin_confirmar_inversion_foto(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """✅ Admin confirma la inversión después de ver la foto."""
    try:
        query = update.callback_query
        if not query:
            return

        try:
            await query.answer()
        except Exception:
            pass

        admin_id = query.from_user.id
        solicitud_id = query.data.replace("banco_admin_confirmar_foto_", "")
        universo_id = get_current_universo()

        if not universo_id:
            await query.message.reply_text("❌ No se pudo determinar el universo activo.")
            return

        logger.info(f"🔍 Admin {admin_id} confirma inversión {solicitud_id} en universo {universo_id}")

        # Obtener solicitud
        pendientes = obtener_pendientes(universo_id)
        solicitud = None
        idx = None
        for i, s in enumerate(pendientes.get("registros", [])):
            if s.get("id") == solicitud_id:
                solicitud = s
                idx = i
                break

        if not solicitud:
            await query.message.reply_text("❌ Solicitud no encontrada.")
            return

        # 🔒 FIX: no usar query.answer(show_alert=True) porque ya está respondido.
        # Usamos enviar_menu_con_foto que edita el mensaje con el error.
        if solicitud.get("admin_asignado") != admin_id:
            await enviar_menu_con_foto(
                update,
                "❌ <b>Acceso denegado</b>\n\nNo eres el administrador responsable de esta solicitud.",
                [[InlineKeyboardButton("🔙 VOLVER AL PANEL", callback_data="admin_panel")]],
                "HTML",
                IMAGEN_BANCO
            )
            return

        # Verificar estado
        if solicitud.get("estado") != "foto_enviada":
            await enviar_menu_con_foto(
                update,
                "❌ <b>No se puede confirmar</b>\n\nEsta solicitud no está en estado 'foto_enviada'.",
                [[InlineKeyboardButton("🔙 VOLVER AL PANEL", callback_data="admin_panel")]],
                "HTML",
                IMAGEN_BANCO
            )
            return

        user_id = solicitud.get("usuario")
        monto = solicitud.get("monto")
        moneda = solicitud.get("moneda", "CUP")
        nxt20_entregado = solicitud.get("nxt20_entregado")

        logger.info(f"📊 Inversión: usuario={user_id}, monto={monto}, nxt20_entregado={nxt20_entregado}")

        # CALCULAR INCREMENTOS
        fondo_visible_incremento = int(monto * 0.7)
        fondo_reserva_incremento = int(monto * 0.3)

        # ACTUALIZAR FONDO GLOBAL
        fondo = obtener_fondo_global(universo_id)
        fondo.setdefault("estadisticas", {})
        fondo["fondo_visible"] = fondo.get("fondo_visible", 0) + fondo_visible_incremento
        fondo["fondo_reserva"] = fondo.get("fondo_reserva", 0) + fondo_reserva_incremento
        fondo["fondo_total"] = fondo.get("fondo_total", 0) + monto
        fondo["estadisticas"]["total_registrado_ars"] = fondo["estadisticas"].get("total_registrado_ars", 0) + monto
        fondo["estadisticas"]["total_registrado_nxt20"] = fondo["estadisticas"].get("total_registrado_nxt20", 0) + nxt20_entregado
        fondo["estadisticas"]["comisiones_acumuladas"] = fondo["estadisticas"].get("comisiones_acumuladas", 0) + fondo_reserva_incremento
        guardar_fondo_global(fondo, universo_id)
        logger.info(f"💰 Fondo actualizado: visible +{fondo_visible_incremento}, reserva +{fondo_reserva_incremento}")

        # 🔥 GUARDAR ESTADÍSTICA DIARIA (INVERSIÓN SUMA AL SALDO NETO)
        try:
            guardar_estadistica_diaria(universo_id, nxt20_entregado)
        except Exception as e:
            logger.error(f"⚠️ Error guardando estadística diaria: {e}")

        # ACTUALIZAR USUARIO (SOLO HISTORIAL)
        usuario_banco = obtener_usuario_banco(user_id, universo_id)
        if "registros" not in usuario_banco:
            usuario_banco["registros"] = []
        usuario_banco["registros"].append({
            "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "monto": monto,
            "moneda": moneda,
            "nxt20_recibido": nxt20_entregado,
            "admin": obtener_username(admin_id),
            "admin_id": admin_id,
            "solicitud_id": solicitud_id,
            "estado": "completada"
        })
        guardar_usuario_banco(user_id, usuario_banco, universo_id)

        # ACTUALIZAR RECURSOS DEL USUARIO (SALDO REAL)
        try:
            recursos = obtener_recursos_usuario(user_id, universo_id)
            recursos['nxt20'] = recursos.get('nxt20', 0) + nxt20_entregado
            guardar_recursos_usuario(user_id, recursos, universo_id)
        except Exception as e:
            logger.error(f"❌ Error actualizando recursos del usuario {user_id}: {e}")

        # ACTUALIZAR ADMIN
        admin_data = obtener_admin_bancario(admin_id, universo_id)
        admin_data["ars_recibido"] = admin_data.get("ars_recibido", 0) + monto
        if "operaciones" not in admin_data:
            admin_data["operaciones"] = []
        admin_data["operaciones"].append({
            "tipo": "inversion",
            "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "usuario": user_id,
            "username": obtener_username(user_id),
            "monto_ars": monto,
            "moneda": moneda,
            "nxt20_entregado": nxt20_entregado,
            "solicitud_id": solicitud_id
        })
        guardar_admin_bancario(admin_id, admin_data, universo_id)

        # REGISTRAR TRANSACCIÓN
        agregar_transaccion({
            "tipo": "inversion",
            "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "usuario": user_id,
            "username": obtener_username(user_id),
            "admin": admin_id,
            "admin_username": obtener_username(admin_id),
            "monto_ars": monto,
            "moneda": moneda,
            "nxt20_entregado": nxt20_entregado,
            "fondo_visible_incremento": fondo_visible_incremento,
            "fondo_reserva_incremento": fondo_reserva_incremento,
            "solicitud_id": solicitud_id,
            "estado": "completada"
        }, universo_id)

        # CAMBIAR ESTADO DE LA SOLICITUD
        solicitud["estado"] = "completada"
        pendientes["registros"][idx] = solicitud
        guardar_pendientes(pendientes, universo_id)

        # ELIMINAR BOTONES DE LA FOTO
        try:
            await query.edit_message_caption(
                caption=(query.message.caption or "") + "\n\n✅ <b>CONFIRMADA POR EL ADMIN</b>",
                reply_markup=None,
                parse_mode="HTML"
            )
        except Exception as e:
            logger.warning(f"⚠️ No se pudo editar el caption de la foto: {e}")

        # NOTIFICAR AL USUARIO
        try:
            recursos_actuales = obtener_recursos_usuario(user_id, universo_id)
            saldo_real = recursos_actuales.get('nxt20', 0)
            await context.bot.send_message(
                chat_id=user_id,
                text=(
                    f"🌀 ──────────────── 🌀\n"
                    f"✅ <b>INVERSIÓN CONFIRMADA</b>\n"
                    f"🌀 ──────────────── 🌀\n\n"
                    f"🌌 Universo: {universo_id}\n"
                    f"💰 Monto: {abreviar_numero(monto)} {moneda}\n"
                    f"🔄 NXT-20 recibidos: {abreviar_numero(nxt20_entregado)}\n"
                    f"👑 Admin: {obtener_username(admin_id)}\n\n"
                    f"📅 Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M')}\n\n"
                    f"💎 <b>Tu inversión ha sido completada exitosamente.</b>\n"
                    f"Los NXT-20 ya están disponibles en tu cuenta.\n\n"
                    f"📊 <b>Tu saldo actual:</b> {abreviar_numero(saldo_real)} NXT-20\n\n"
                    f"🌀 ──────────────── 🌀"
                ),
                parse_mode="HTML"
            )
        except Exception as e:
            logger.error(f"❌ Error notificando al usuario {user_id}: {e}")

        # NOTIFICAR AL ADMIN
        await enviar_menu_con_foto(
            update,
            f"✅ <b>INVERSIÓN CONFIRMADA CON ÉXITO</b>\n\n"
            f"🌌 Universo: {universo_id}\n"
            f"👤 Usuario: @{obtener_username(user_id).replace('@', '')}\n"
            f"💰 Monto: {abreviar_numero(monto)} {moneda}\n"
            f"🔄 NXT-20 entregados: {abreviar_numero(nxt20_entregado)}\n"
            f"📊 Fondo visible +{abreviar_numero(fondo_visible_incremento)} NXT-20 (70%)\n"
            f"📊 Reserva +{abreviar_numero(fondo_reserva_incremento)} NXT-20 (30%)\n"
            f"📈 Fondo visible total: {abreviar_numero(fondo.get('fondo_visible', 0))} NXT-20\n"
            f"🔒 Reserva total: {abreviar_numero(fondo.get('fondo_reserva', 0))} NXT-20\n"
            f"💵 Total ARS registrado: {abreviar_numero(fondo['estadisticas']['total_registrado_ars'])} ARS\n\n"
            f"✅ Operación completada.",
            [[InlineKeyboardButton("🏦 IR AL BANCO", callback_data="menu_banco")]],
            "HTML",
            IMAGEN_BANCO
        )
    except Exception as e:
        logger.error(f"❌ Error en admin_confirmar_inversion_foto: {e}", exc_info=True)
        if update.callback_query:
            try:
                await update.callback_query.message.reply_text(f"❌ Error interno: {str(e)[:200]}")
            except Exception:
                pass

async def admin_cancelar_inversion_foto(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """❌ Admin deniega la inversión después de ver la foto."""
    try:
        query = update.callback_query
        if not query:
            return

        try:
            await query.answer()
        except Exception:
            pass

        admin_id = query.from_user.id
        solicitud_id = query.data.replace("banco_admin_cancelar_foto_", "")
        universo_id = get_current_universo()

        if not universo_id:
            await query.message.reply_text("❌ No se pudo determinar el universo activo.")
            return

        pendientes = obtener_pendientes(universo_id)
        solicitud = None
        idx = None
        for i, s in enumerate(pendientes.get("registros", [])):
            if s.get("id") == solicitud_id:
                solicitud = s
                idx = i
                break

        if not solicitud:
            await query.message.reply_text("❌ Solicitud no encontrada.")
            return

        # 🔒 FIX: no usar query.answer(show_alert=True) porque ya está respondido
        if solicitud.get("admin_asignado") != admin_id:
            await enviar_menu_con_foto(
                update,
                "❌ <b>Acceso denegado</b>\n\nNo eres el administrador responsable de esta solicitud.",
                [[InlineKeyboardButton("🔙 VOLVER AL PANEL", callback_data="admin_panel")]],
                "HTML",
                IMAGEN_BANCO
            )
            return

        if solicitud.get("estado") != "foto_enviada":
            await enviar_menu_con_foto(
                update,
                "❌ <b>No se puede denegar</b>\n\nEsta solicitud no está en estado 'foto_enviada'.",
                [[InlineKeyboardButton("🔙 VOLVER AL PANEL", callback_data="admin_panel")]],
                "HTML",
                IMAGEN_BANCO
            )
            return

        user_id = solicitud.get("usuario")
        monto = solicitud.get("monto")
        moneda = solicitud.get("moneda", "CUP")

        solicitud["estado"] = "cancelada"
        pendientes["registros"][idx] = solicitud
        guardar_pendientes(pendientes, universo_id)

        try:
            await query.edit_message_caption(
                caption=(query.message.caption or "") + "\n\n❌ <b>DENEGADA POR EL ADMIN</b>",
                reply_markup=None,
                parse_mode="HTML"
            )
        except Exception as e:
            logger.warning(f"⚠️ No se pudo editar el caption de la foto: {e}")

        try:
            await context.bot.send_message(
                chat_id=user_id,
                text=(
                    f"❌ <b>INVERSIÓN DENEGADA</b>\n\n"
                    f"🌌 Universo: {universo_id}\n"
                    f"💰 Monto: {abreviar_numero(monto)} {moneda}\n\n"
                    f"⚠️ Tu solicitud de inversión ha sido denegada por el administrador.\n"
                    f"Si tienes dudas, puedes abrir un ticket para solicitar más detalles.\n\n"
                    f"👑 Admin responsable: {obtener_username(admin_id)}\n"
                    f"📅 Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M')}\n\n"
                    f"🌀 ──────────────── 🌀"
                ),
                parse_mode="HTML",
                reply_markup=InlineKeyboardMarkup([[
                    InlineKeyboardButton("🎫 ABRIR TICKET", callback_data="menu_tickets")
                ]])
            )
        except Exception as e:
            logger.error(f"❌ Error notificando al usuario {user_id}: {e}")

        await enviar_menu_con_foto(
            update,
            f"❌ <b>INVERSIÓN DENEGADA</b>\n\n"
            f"🌌 Universo: {universo_id}\n"
            f"👤 Usuario: @{obtener_username(user_id).replace('@', '')}\n"
            f"💰 Monto: {abreviar_numero(monto)} {moneda}\n\n"
            f"Se ha notificado al usuario y se le ha sugerido abrir un ticket.",
            [[InlineKeyboardButton("🏦 IR AL BANCO", callback_data="menu_banco")]],
            "HTML",
            IMAGEN_BANCO
        )
    except Exception as e:
        logger.error(f"❌ Error en admin_cancelar_inversion_foto: {e}", exc_info=True)
        if update.callback_query:
            try:
                await update.callback_query.message.reply_text(f"❌ Error interno: {str(e)[:200]}")
            except Exception:
                pass

# ============================================
# NUEVAS FUNCIONES: CANCELAR MANUALMENTE SOLICITUDES TRABADAS
# ============================================

async def admin_cancelar_inversion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    🗑️ Admin cancela manualmente una solicitud de inversión en cualquier estado activo.
    Esto permite limpiar solicitudes que quedaron trabadas (ej: usuario no envía foto).
    """
    try:
        query = update.callback_query
        if not query:
            return

        try:
            await query.answer()
        except Exception:
            pass

        admin_id = query.from_user.id
        solicitud_id = query.data.replace("banco_admin_cancelar_inversion_", "")
        universo_id = get_current_universo()

        if not universo_id:
            await enviar_menu_con_foto(
                update,
                "❌ No se pudo determinar el universo activo.",
                [],
                "HTML",
                IMAGEN_BANCO
            )
            return

        # 🔒 FIX: no usar query.answer(show_alert=True) porque ya está respondido
        if not es_admin_global(admin_id):
            await enviar_menu_con_foto(
                update,
                "❌ No tienes permisos para cancelar.",
                [[InlineKeyboardButton("🔙 VOLVER AL PANEL", callback_data="admin_panel")]],
                "HTML",
                IMAGEN_BANCO
            )
            return

        pendientes = obtener_pendientes(universo_id)
        solicitud = None
        idx = None
        for i, s in enumerate(pendientes.get("registros", [])):
            if s.get("id") == solicitud_id:
                solicitud = s
                idx = i
                break

        if not solicitud:
            await enviar_menu_con_foto(
                update,
                "❌ Solicitud no encontrada.",
                [],
                "HTML",
                IMAGEN_BANCO
            )
            return

        # Solo se puede cancelar si no está ya completada o cancelada
        if solicitud.get("estado") in ["completada", "cancelada"]:
            await enviar_menu_con_foto(
                update,
                "❌ Esta solicitud ya fue completada o cancelada.",
                [],
                "HTML",
                IMAGEN_BANCO
            )
            return

        user_id = solicitud.get("usuario")
        monto = solicitud.get("monto", 0)
        moneda = solicitud.get("moneda", "CUP")

        # Cambiar estado a cancelada
        solicitud["estado"] = "cancelada"
        solicitud["motivo_cancelacion"] = "Cancelada manualmente por administrador"
        solicitud["fecha_cancelacion"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        pendientes["registros"][idx] = solicitud
        guardar_pendientes(pendientes, universo_id)

        # Notificar al usuario
        try:
            await context.bot.send_message(
                chat_id=user_id,
                text=(
                    f"❌ <b>SOLICITUD DE INVERSIÓN CANCELADA</b>\n\n"
                    f"🆔 ID: <code>{solicitud_id}</code>\n"
                    f"🌌 Universo: {universo_id}\n"
                    f"💰 Monto: {abreviar_numero(monto)} {moneda}\n\n"
                    f"⚠️ Tu solicitud de inversión ha sido <b>cancelada</b> por el administrador.\n"
                    f"Si tienes dudas, abre un ticket.\n\n"
                    f"👑 Admin: {obtener_username(admin_id)}\n"
                    f"📅 Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M')}\n\n"
                    f"🌀 ──────────────── 🌀"
                ),
                parse_mode="HTML"
            )
        except Exception as e:
            logger.error(f"❌ Error notificando a usuario {user_id}: {e}")

        await enviar_menu_con_foto(
            update,
            f"✅ <b>SOLICITUD DE INVERSIÓN CANCELADA</b>\n\n"
            f"🆔 ID: <code>{solicitud_id}</code>\n"
            f"👤 Usuario: @{obtener_username(user_id).replace('@', '')}\n"
            f"💰 Monto: {abreviar_numero(monto)} {moneda}\n\n"
            f"📨 Se ha notificado al usuario.\n\n"
            f"🌀 ──────────────── 🌀",
            [],
            "HTML",
            IMAGEN_BANCO
        )
    except Exception as e:
        logger.error(f"❌ Error en admin_cancelar_inversion: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(
                    update,
                    f"❌ Error interno: {str(e)[:200]}",
                    [],
                    "HTML",
                    IMAGEN_BANCO
                )
            except Exception:
                pass

async def admin_cancelar_retiro(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    🗑️ Admin cancela manualmente una solicitud de retiro pendiente.
    🔥 FIX: conserva el registro con estado "cancelada" (en vez de eliminarlo)
    """
    try:
        query = update.callback_query
        if not query:
            return

        try:
            await query.answer()
        except Exception:
            pass

        admin_id = query.from_user.id
        solicitud_id = query.data.replace("banco_admin_cancelar_retiro_", "")
        universo_id = get_current_universo()

        if not universo_id:
            await enviar_menu_con_foto(
                update,
                "❌ No se pudo determinar el universo activo.",
                [],
                "HTML",
                IMAGEN_BANCO
            )
            return

        # 🔒 FIX: no usar query.answer(show_alert=True) porque ya está respondido
        if not es_admin_global(admin_id):
            await enviar_menu_con_foto(
                update,
                "❌ No tienes permisos para cancelar.",
                [[InlineKeyboardButton("🔙 VOLVER AL PANEL", callback_data="admin_panel")]],
                "HTML",
                IMAGEN_BANCO
            )
            return

        pendientes = obtener_pendientes(universo_id)
        solicitud = None
        idx = None
        for i, s in enumerate(pendientes.get("retiros", [])):
            if s.get("id") == solicitud_id:
                solicitud = s
                idx = i
                break

        if not solicitud:
            await enviar_menu_con_foto(
                update,
                "❌ Solicitud de retiro no encontrada.",
                [],
                "HTML",
                IMAGEN_BANCO
            )
            return

        if solicitud.get("estado") != "pendiente":
            await enviar_menu_con_foto(
                update,
                "❌ Esta solicitud ya no está pendiente.",
                [],
                "HTML",
                IMAGEN_BANCO
            )
            return

        user_id = solicitud.get("usuario")
        war_points = solicitud.get("war_points", 0)
        nxt20_equivalente = solicitud.get("nxt20_equivalente", 0)
        moneda = solicitud.get("moneda_pago", "CUP")

        # 🔥 FIX: conservar registro con estado "cancelada" (no pop)
        solicitud["estado"] = "cancelada"
        solicitud["motivo_cancelacion"] = "Cancelada manualmente por administrador"
        solicitud["fecha_cancelacion"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        pendientes["retiros"][idx] = solicitud
        guardar_pendientes(pendientes, universo_id)

        # Notificar al usuario
        try:
            await context.bot.send_message(
                chat_id=user_id,
                text=(
                    f"❌ <b>SOLICITUD DE RETIRO CANCELADA</b>\n\n"
                    f"🆔 ID: <code>{solicitud_id}</code>\n"
                    f"🌌 Universo: {universo_id}\n"
                    f"⚔️ WAR Points: {abreviar_numero(war_points)}\n"
                    f"💰 Equivalente: {abreviar_numero(nxt20_equivalente)} {moneda}\n\n"
                    f"⚠️ Tu solicitud de retiro ha sido <b>cancelada</b> por el administrador.\n"
                    f"Si tienes dudas, abre un ticket.\n\n"
                    f"👑 Admin: {obtener_username(admin_id)}\n"
                    f"📅 Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M')}\n\n"
                    f"🌀 ──────────────── 🌀"
                ),
                parse_mode="HTML"
            )
        except Exception as e:
            logger.error(f"❌ Error notificando a usuario {user_id}: {e}")

        await enviar_menu_con_foto(
            update,
            f"✅ <b>SOLICITUD DE RETIRO CANCELADA</b>\n\n"
            f"🆔 ID: <code>{solicitud_id}</code>\n"
            f"👤 Usuario: @{obtener_username(user_id).replace('@', '')}\n"
            f"⚔️ WAR Points: {abreviar_numero(war_points)}\n\n"
            f"📨 Se ha notificado al usuario.\n\n"
            f"🌀 ──────────────── 🌀",
            [],
            "HTML",
            IMAGEN_BANCO
        )
    except Exception as e:
        logger.error(f"❌ Error en admin_cancelar_retiro: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(
                    update,
                    f"❌ Error interno: {str(e)[:200]}",
                    [],
                    "HTML",
                    IMAGEN_BANCO
                )
            except Exception:
                pass

# ============================================
# EXPORTAR
# ============================================

__all__ = [
    'ver_pendientes',
    'ver_pendientes_inversiones',
    'ver_pendientes_retiros',
    'pend_inv_cambiar_pagina',
    'pend_ret_cambiar_pagina',
    'admin_confirmar_inversion_foto',
    'admin_cancelar_inversion_foto',
    'admin_cancelar_inversion',
    'admin_cancelar_retiro',
]
