from typing import Optional
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
🎯 CALLBACK HANDLER - Controla TODOS los botones del bot
- 🔧 CORREGIDO: Delegación de callbacks del pull de GitHub (pull_notificar_si/no/cancelar)
- 🔧 CORREGIDO: El else final ahora es seguro con mensajes que tienen foto (caption)
- 🔧 CORREGIDO: Fallback de reportes_bugs con detección de photo/caption
- 🔧 CORREGIDO: Bloque INVESTIGACIONES con sangría correcta
🔒 FIX: safe_answer marca context.user_data['query_answered'] para evitar doble answer
🔒 FIX: callback_handler continúa el despacho aunque safe_answer falle (los handlers son safe)
🔒 FIX: noop y modulo_desactivado ya no responden el query dos veces (alert ahora SÍ se muestra)
🔒 FIX: verificar_mantenimiento_y_bloquear protege update.effective_user
🔒 FIX: try/except amplio en ramas de delegación (luna, galaxia, investigacion, oficial, etc.)
🔒 FIX GLOBAL: safe_edit_query() detecta si el mensaje tiene foto y usa edit_message_caption
              → se acabó el crash "There is no text in the message to edit"
🔒 FIX: TODOS los except/módulos no disponibles usan safe_edit_query en vez de query.edit_message_text
🔒 FIX: bloque menu_puntuacion y puntuacion_* ahora maneja foto y errores de import correctamente
"""

import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from telegram.error import BadRequest

logger = logging.getLogger(__name__)

# ================= IMPORTACIONES DE PANEL ADMIN =================
from panel_admin import (
    panel_admin_menu,
    admin_universos_handler,
    admin_usuarios_handler,
    admin_gestionar_admins_handler,
    admin_regalos_menu,
    admin_mantenimiento_handler,
    admin_estadisticas_handler,
    admin_sistema_menu,
    admin_galaxias_menu,
    admin_galaxia_toggle,
    admin_galaxia_reiniciar,
    admin_galaxia_reiniciar_confirmar,
    mostrar_estado_banco,
    admin_modulos_panel,
    admin_modulo_toggle,
    admin_modulos_batalla,
    admin_resetear_contrasena_menu,
    admin_resetear_contrasena_pagina,
    admin_resetear_contrasena_ejecutar,
    admin_resetear_mi_contrasena,
    reboot_server,
    admin_editar_universo,
    admin_universo_mantenimiento,
    admin_universo_mantenimiento_ejecutar,
    admin_editar_universo_pedir_nombre,
    admin_crear_universo_inicio,
    admin_toggle_universo,
    admin_toggle_universo_ejecutar,
)

# ================= ADMIN GUERRA =================
try:
    from admin_guerra import (
        admin_guerra_panel,
        admin_guerra_activar,
        admin_guerra_confirmar_cerrar,
        admin_guerra_confirmar_resetear,
        admin_guerra_desactivar,
        admin_guerra_resetear,
        admin_guerra_pausar,
        admin_guerra_reanudar,
        admin_guerra_historial,
    )
    ADMIN_GUERRA_DISPONIBLE = True
    logger.info("✅ admin_guerra importado correctamente en callback_handler")
except ImportError as e:
    ADMIN_GUERRA_DISPONIBLE = False
    logger.warning(f"⚠️ admin_guerra no disponible en callback_handler: {e}")
    # Funciones dummy para evitar errores
    async def admin_guerra_panel(update, context):
        if update.callback_query:
            await safe_edit_query(
                update.callback_query,
                "❌ <b>PANEL DE GUERRA NO DISPONIBLE</b>\n\n"
                "El módulo de administración de guerra no está instalado.\n"
                "Contacta al administrador.",
                reply_markup=InlineKeyboardMarkup([[
                    InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")
                ]])
            )
    async def admin_guerra_activar(update, context):
        if update.callback_query:
            await safe_edit_query(update.callback_query, "❌ Módulo no disponible.")
    async def admin_guerra_confirmar_cerrar(update, context):
        if update.callback_query:
            await safe_edit_query(update.callback_query, "❌ Módulo no disponible.")
    async def admin_guerra_confirmar_resetear(update, context):
        if update.callback_query:
            await safe_edit_query(update.callback_query, "❌ Módulo no disponible.")
    async def admin_guerra_desactivar(update, context):
        if update.callback_query:
            await safe_edit_query(update.callback_query, "❌ Módulo no disponible.")
    async def admin_guerra_resetear(update, context):
        if update.callback_query:
            await safe_edit_query(update.callback_query, "❌ Módulo no disponible.")
    async def admin_guerra_pausar(update, context):
        if update.callback_query:
            await safe_edit_query(update.callback_query, "❌ Módulo no disponible.")
    async def admin_guerra_reanudar(update, context):
        if update.callback_query:
            await safe_edit_query(update.callback_query, "❌ Módulo no disponible.")
    async def admin_guerra_historial(update, context):
        if update.callback_query:
            await safe_edit_query(update.callback_query, "❌ Módulo no disponible.")

# ================= ADMIN ANUNCIOS =================
try:
    from admin_anuncios import enviar_anuncio_menu
    ADMIN_ANUNCIOS_DISPONIBLE = True
    logger.info("✅ admin_anuncios importado correctamente en callback_handler")
except ImportError as e:
    ADMIN_ANUNCIOS_DISPONIBLE = False
    logger.warning(f"⚠️ admin_anuncios no disponible en callback_handler: {e}")
    async def enviar_anuncio_menu(update, context):
        if update.callback_query:
            await safe_edit_query(
                update.callback_query,
                "❌ <b>MÓDULO DE ANUNCIOS NO DISPONIBLE</b>\n\n"
                "El módulo de anuncios no está instalado.\n"
                "Contacta al administrador.",
                reply_markup=InlineKeyboardMarkup([[
                    InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")
                ]])
            )

# ================= IMPORTAR FUNCIONES DE AUTH_SYSTEM =================
from auth_system import (
    ver_baneados_publicos,
    unirse_grupo
)

# ================= IMPORTAR FUNCIONES DE BANCO =================
from banco_principal import (
    menu_banco_principal,
    admin_panel,
    banco_callback_handler,
    iniciar_registro_admin_callback,
)

# ================= IMPORTACIÓN DE ALIANZA (CON MANEJO DE ERRORES) =================
try:
    from alianza import menu_alianza_principal, alianza_callback_handler
    ALIANZA_DISPONIBLE = True
    logger.info("✅ Alianza importada correctamente en callback_handler")
except ImportError as e:
    ALIANZA_DISPONIBLE = False
    logger.error(f"❌ Error importando alianza en callback_handler: {e}")
    # Definir funciones dummy
    async def menu_alianza_principal(update, context):
        if update.callback_query:
            await safe_edit_query(
                update.callback_query,
                "❌ <b>SISTEMA DE ALIANZAS NO DISPONIBLE</b>\n\n"
                "El módulo de alianzas no está instalado correctamente.\n"
                "Contacta al administrador.\n\n"
                "🌀 ━━━━━━━━━━━━━━━━━━━ 🌀",
                reply_markup=InlineKeyboardMarkup([[
                    InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal")
                ]])
            )
        else:
            await update.message.reply_text("❌ Sistema de alianzas no disponible.")
    async def alianza_callback_handler(update, context):
        if update.callback_query:
            await update.callback_query.answer("⛔ Sistema de alianzas no disponible.", show_alert=True)

# ================= IMPORTAR MENÚS (incluyendo inventario) =================
from menus import (
    menu_principal,
    menu_mop,
    menu_recursos_handler,
    menu_cuenta_principal,
    menu_mis_datos,
    menu_estadisticas_completas,
    menu_cambiar_contrasena,
    cerrar_sesion,
    menu_galaxia,
    galaxia_selector_handler,
    ver_todas_colas_handler,
    menu_inventario_cofres,
    ajustar_cantidad_cofre,
    confirmar_apertura_cofres,
)

# ================= FUNCIONES PARA OBTENER EL SISTEMA DE MISIONES =================
def _obtener_menu_misiones():
    try:
        import sistema_misiones
        if hasattr(sistema_misiones, 'menu_misiones_principal'):
            func = sistema_misiones.menu_misiones_principal
            if func is not None:
                logger.info("✅ menu_misiones_principal obtenida de sistema_misiones")
                return func
        logger.warning("⚠️ menu_misiones_principal no disponible en sistema_misiones")
    except Exception as e:
        logger.error(f"❌ Error importando sistema_misiones: {e}")
    return None

def _obtener_misiones_callback():
    try:
        import sistema_misiones
        if hasattr(sistema_misiones, 'misiones_callback_handler'):
            func = sistema_misiones.misiones_callback_handler
            if func is not None:
                return func
    except Exception:
        pass
    return None

def _obtener_mision_coordenadas_inicio():
    try:
        import sistema_misiones
        if hasattr(sistema_misiones, 'mision_coordenadas_inicio'):
            func = sistema_misiones.mision_coordenadas_inicio
            if func is not None:
                return func
    except Exception:
        pass
    return None

async def dummy_menu_misiones(update, context):
    if update.callback_query:
        await safe_edit_query(
            update.callback_query,
            "❌ <b>SISTEMA DE MISIONES NO DISPONIBLE</b>\n\n"
            "El módulo de misiones no está instalado correctamente.\n"
            "Contacta al administrador.\n\n"
            "🌀 ━━━━━━━━━━━━━━━━━━━ 🌀",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal")
            ]])
        )
    else:
        await update.message.reply_text("❌ Sistema de misiones no disponible.")

async def dummy_callback(update, context):
    if update.callback_query:
        await update.callback_query.answer("⛔ Sistema de misiones no disponible.", show_alert=True)

async def dummy_coordenadas(update, context):
    if update.callback_query:
        await safe_edit_query(update.callback_query, "⛔ Sistema de misiones no disponible.")

# ===== FUNCIÓN SEGURA PARA RESPONDER QUERY =====
async def safe_answer(query, text=None, show_alert=False, context=None):
    """Responde el callback_query de forma segura.
    🔒 FIX: marca context.user_data['query_answered'] = True cuando responde OK,
    para que los handlers sepan que ya no deben responder de nuevo."""
    if not query:
        return False
    try:
        await query.answer(text, show_alert=show_alert)
        if context is not None:
            try:
                context.user_data['query_answered'] = True
            except Exception:
                pass
        return True
    except BadRequest as e:
        s = str(e)
        if "Query is too old" in s or "query id is invalid" in s or "query is too old" in s.lower():
            logger.warning("⚠️ Query expirado, ignorando...")
            return False
        elif "query is already" in s.lower() or "already answered" in s.lower():
            logger.debug("ℹ️ Query ya respondido previamente, ignorando...")
            return False
        else:
            logger.error(f"❌ Error al responder query: {e}")
            return False
    except Exception as e:
        logger.error(f"❌ Error inesperado al responder query: {e}")
        return False

# ===== FUNCIÓN SEGURA PARA EDITAR MENSAJE (CON SOPORTE DE FOTO) =====
async def safe_edit_query(query, texto: str, parse_mode: str = "HTML", reply_markup=None):
    """
    🛡️ Edita el mensaje del callback de forma segura.
    - Detecta si el mensaje tiene foto → usa edit_message_caption
    - Si no tiene foto → usa edit_message_text
    - Captura BadRequest (query expirado, mensaje sin cambios, sin texto, etc.)
    Devuelve True si editó, False si no se pudo.
    """
    if not query:
        return False
    try:
        mensaje = getattr(query, "message", None)
        tiene_foto = bool(mensaje and getattr(mensaje, "photo", None))

        if tiene_foto:
            if reply_markup is not None:
                await query.edit_message_caption(
                    caption=texto, parse_mode=parse_mode, reply_markup=reply_markup
                )
            else:
                await query.edit_message_caption(caption=texto, parse_mode=parse_mode)
        else:
            if reply_markup is not None:
                await query.edit_message_text(
                    texto, parse_mode=parse_mode, reply_markup=reply_markup
                )
            else:
                await query.edit_message_text(texto, parse_mode=parse_mode)
        return True
    except BadRequest as e:
        s = str(e)
        if "Query is too old" in s or "query id is invalid" in s:
            logger.warning(f"⚠️ Query expirado al editar: {s}")
            return False
        if "message is not modified" in s.lower():
            logger.debug("ℹ️ Mensaje sin cambios")
            return False
        if "there is no text in the message" in s.lower():
            # 🔁 Fallback: por si acaso no lo detectamos antes
            try:
                if reply_markup is not None:
                    await query.edit_message_caption(
                        caption=texto, parse_mode=parse_mode, reply_markup=reply_markup
                    )
                else:
                    await query.edit_message_caption(caption=texto, parse_mode=parse_mode)
                return True
            except Exception as e2:
                logger.error(f"❌ Fallback caption también falló: {e2}")
                return False
        logger.error(f"❌ BadRequest al editar mensaje: {e}")
        return False
    except Exception as e:
        logger.error(f"❌ Error inesperado al editar mensaje: {e}")
        return False

# ===== VERIFICACIÓN DE MANTENIMIENTO Y ESTADO DEL UNIVERSO =====
async def verificar_mantenimiento_y_bloquear(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    from auth_system import es_admin_global, cerrar_sesion, obtener_sesion, obtener_universo
    from mantenimiento import universo_en_mantenimiento

    # 🔒 FIX: proteger update.effective_user
    if not update.effective_user:
        logger.warning("⚠️ verificar_mantenimiento_y_bloquear: update.effective_user es None, permitiendo")
        return True
    user_id = update.effective_user.id

    universo_id = context.user_data.get('universo_id')
    if not universo_id:
        sesion = obtener_sesion(user_id)
        if sesion:
            universo_id = sesion.get('universo_id')
            context.user_data['universo_id'] = universo_id

    if not universo_id:
        logger.info(f"ℹ️ Usuario {user_id} sin universo asignado (login) - permitido")
        return True

    if es_admin_global(user_id):
        logger.info(f"👑 ADMIN {user_id} pasa el bloqueo en universo {universo_id}")
        return True

    universo_info = obtener_universo(universo_id)
    if not universo_info:
        logger.warning(f"⚠️ Universo {universo_id} no encontrado")
        return True

    if not universo_info.get("activo", True):
        logger.warning(f"⛔ BLOQUEO: Usuario normal {user_id} intentó acceder a universo {universo_id} DESACTIVADO")

        # 🔒 FIX: proteger el clear y cerrar_sesion
        try:
            context.user_data.clear()
        except Exception:
            pass
        try:
            cerrar_sesion(user_id)
        except Exception as e:
            logger.error(f"⚠️ cerrar_sesion falló en bloqueo universo desactivado: {e}")

        nombre_universo = universo_info.get("nombre", f"Universo {universo_id}")

        texto_bloqueo = (
            f"🌀 ━━━━━━━━━━━━━━━━━━━ 🌀\n"
            f"🔒 <b>UNIVERSO CERRADO</b>\n"
            f"🌀 ━━━━━━━━━━━━━━━━━━━ 🌀\n\n"
            f"🌌 <b>{nombre_universo}</b>\n\n"
            f"⚠️ Este universo está actualmente <b>CERRADO</b>.\n"
            f"No se puede acceder a él en este momento.\n\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"📌 <b>MOTIVO:</b> El administrador ha desactivado el universo.\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
            f"<i>Por favor, selecciona otro universo disponible.</i>\n\n"
            f"🌀 ━━━━━━━━━━━━━━━━━━━ 🌀"
        )
        keyboard = [[InlineKeyboardButton("🌍 VOLVER AL INICIO", callback_data="start")]]

        try:
            if update.callback_query:
                await safe_answer(update.callback_query, "🔒 Acceso denegado - Universo cerrado", show_alert=True, context=context)
                await safe_edit_query(update.callback_query, texto_bloqueo, reply_markup=InlineKeyboardMarkup(keyboard))
            elif update.message:
                await update.message.reply_text(text=texto_bloqueo, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")
        except Exception as e:
            logger.error(f"Error enviando mensaje de bloqueo: {e}")

        return False

    en_mantenimiento, mensaje = universo_en_mantenimiento(universo_id)
    logger.info(f"🔧 MANTENIMIENTO: usuario={user_id}, universo={universo_id}, en_mantenimiento={en_mantenimiento}")

    if not en_mantenimiento:
        return True

    logger.warning(f"⛔ BLOQUEO: Usuario normal {user_id} intentó acceder a universo {universo_id} en mantenimiento")

    # 🔒 FIX: proteger el clear y cerrar_sesion
    try:
        context.user_data.clear()
    except Exception:
        pass
    try:
        cerrar_sesion(user_id)
    except Exception as e:
        logger.error(f"⚠️ cerrar_sesion falló en bloqueo mantenimiento: {e}")

    nombre_universo = universo_info.get("nombre", f"Universo {universo_id}")

    texto_bloqueo = (
        f"🌀 ━━━━━━━━━━━━━━━━━━━ 🌀\n"
        f"🔧 <b>UNIVERSO EN MANTENIMIENTO</b>\n"
        f"🌀 ━━━━━━━━━━━━━━━━━━━ 🌀\n\n"
        f"{mensaje if mensaje else 'El universo está en mantenimiento.'}\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🌌 <b>UNIVERSO AFECTADO:</b> {nombre_universo}\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"<i>No tienes permiso para acceder durante el mantenimiento.</i>\n"
        f"<i>Espera hasta que el administrador reactive el universo.</i>\n\n"
        f"🌀 ━━━━━━━━━━━━━━━━━━━ 🌀"
    )
    keyboard = [[InlineKeyboardButton("🌍 VOLVER AL INICIO", callback_data="start")]]

    try:
        if update.callback_query:
            await safe_answer(update.callback_query, "⛔ Acceso denegado por mantenimiento", show_alert=True, context=context)
            await safe_edit_query(update.callback_query, texto_bloqueo, reply_markup=InlineKeyboardMarkup(keyboard))
        elif update.message:
            await update.message.reply_text(text=texto_bloqueo, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")
    except Exception as e:
        logger.error(f"Error enviando mensaje de bloqueo: {e}")

    return False

# ===== CALLBACK HANDLER PRINCIPAL =====
async def callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.callback_query:
        return

    query = update.callback_query
    data = query.data
    user_id = query.from_user.id
    username = query.from_user.first_name

    # Marcar flag para que los handlers sepan si ya respondimos
    try:
        context.user_data['query_answered'] = False
    except Exception:
        pass

    # 🔒 FIX: no responder el query aún para callbacks que necesitan show_alert
    _necesita_alert = data in ("noop", "modulo_desactivado")
    if not _necesita_alert:
        await safe_answer(query, context=context)

    logger.info(f"📥 CALLBACK: {data} - Usuario: {username} (ID: {user_id})")
    logger.info(f"📥 CALLBACK BRUTO: {data}")

    # 🔒 FIX: try/except global para que ninguna excepción deje al usuario sin respuesta
    try:

        # ===== PRIORIDAD: TICKETS =====
        if data == "menu_tickets" or data == "ticket_nuevo" or data == "ticket_mis_tickets" or \
           data.startswith("ticket_chat_") or data.startswith("ticket_escribir_") or \
           data.startswith("ticket_aceptar_") or data.startswith("ticket_rechazar_") or \
           data.startswith("ticket_cerrar_") or data == "admin_tickets" or \
           data.startswith("admin_tickets_") or data.startswith("admin_ticket_ver_"):
            try:
                from tickets import tickets_callback_handler
                return await tickets_callback_handler(update, context)
            except Exception as e:
                logger.error(f"❌ Error en tickets_callback_handler: {e}")
                await safe_edit_query(query, "❌ Error al cargar tickets.")
                return

        # ===== IGNORAR SUB-CALLBACKS DE ADMIN =====
        if data.startswith("admin_flota_") or data.startswith("admin_defensa_") or \
           data.startswith("admin_edif_") or data.startswith("admin_investigacion_"):
            logger.info(f"🔄 Delegando al ConversationHandler: {data}")
            return

        # ===== DELEGAR CALLBACKS DEL PULL DE GITHUB (para que los capture sync_manager) =====
        if data in ["pull_notificar_si", "pull_notificar_no", "pull_cancelar"]:
            logger.info(f"🔄 Delegando callbacks de pull de GitHub: {data}")
            return

        # ===== EXCEPCIONES PARA MANTENIMIENTO =====
        excepciones = [
            "start", "accion_", "seleccionar_universo_", "crear_en_universo_", "accion_listar",
            "reboot_server", "reboot_confirm", "reboot_cancel", "banco_estado", "eliminar_cuenta",
            "admin_reiniciar_servidor",
            "ver_baneados",
            "unirse_grupo"
        ]
        es_excepcion = any(data.startswith(exc) or data == exc for exc in excepciones)

        if not es_excepcion:
            puede_continuar = await verificar_mantenimiento_y_bloquear(update, context)
            if not puede_continuar:
                return

        # ===== REINICIO REMOTO =====
        if data == "reboot_server":
            return await reboot_server(update, context)
        elif data == "reboot_confirm":
            try:
                from admin_reboot import reboot_confirm
                return await reboot_confirm(update, context)
            except Exception as e:
                logger.error(f"❌ Error en reboot_confirm: {e}")
                await safe_edit_query(query, "❌ Error al confirmar reinicio.")
                return
        elif data == "reboot_cancel":
            try:
                from admin_reboot import reboot_cancel
                return await reboot_cancel(update, context)
            except Exception as e:
                logger.error(f"❌ Error en reboot_cancel: {e}")
                await safe_edit_query(query, "❌ Error al cancelar reinicio.")
                return

        elif data == "admin_reiniciar_servidor":
            return await reboot_server(update, context)

        elif data == "ver_baneados":
            return await ver_baneados_publicos(update, context)

        elif data == "unirse_grupo":
            return await unirse_grupo(update, context)

        # ===== ESTADO DEL BANCO =====
        if data == "banco_estado":
            try:
                from panel_admin import mostrar_estado_banco
                return await mostrar_estado_banco(update, context)
            except Exception as e:
                logger.error(f"❌ Error en mostrar_estado_banco: {e}")
                await safe_edit_query(query, "❌ Error al obtener estado del banco.")
                return

        # ===== REPORTES DE BUGS =====
        if data.startswith("reporte_"):
            try:
                from reportes_bugs import reportes_callback_handler
                return await reportes_callback_handler(update, context)
            except Exception as e:
                logger.error(f"❌ Error en reportes_callback_handler: {e}")
                await safe_edit_query(query, "❌ Error al cargar reportes de bugs.")
                return

        # ===== AUTENTICACIÓN =====
        if data == "start":
            from auth_system import start_auth_handler
            return await start_auth_handler(update, context)
        elif data.startswith("accion_"):
            from auth_system import seleccionar_accion
            return await seleccionar_accion(update, context)
        elif data.startswith("seleccionar_universo_") or data.startswith("crear_en_universo_"):
            from auth_system import seleccionar_universo_handler
            return await seleccionar_universo_handler(update, context)
        elif data == "accion_listar":
            from auth_system import listar_universos_handler
            return await listar_universos_handler(update, context)

        # ===== MENÚ PRINCIPAL =====
        elif data == "menu_principal":
            return await menu_principal(update, context)

        # ===== MOP y MERCADO NEGRO =====
        elif data == "menu_mop":
            return await menu_mop(update, context)
        elif data == "mercado_principal":
            try:
                from mercado import mercado_principal
                return await mercado_principal(update, context)
            except Exception as e:
                logger.error(f"❌ Error en mercado_principal: {e}")
                await safe_edit_query(query, "❌ Mercado no disponible.")
                return
        elif data.startswith("mercado_"):
            try:
                from mercado import mercado_callback_handler
                return await mercado_callback_handler(update, context)
            except Exception as e:
                logger.error(f"❌ Error en mercado_callback_handler: {e}")
                await safe_edit_query(query, "❌ Mercado no disponible.")
                return

        # ===== COMERCIANTE =====
        elif data == "comerciante_inicio" or data.startswith("comerciante_"):
            # ⚠️ El ConversationHandler de comerciante DEBE estar registrado
            # ANTES que callback_handler en UltimateXnova.py. Si no, este
            # callback se captura aquí y el flujo del comerciante se rompe.
            try:
                from comerciante import comerciante_callback_handler
                return await comerciante_callback_handler(update, context)
            except ImportError:
                await safe_edit_query(query, "⛔ Módulo de comerciante no disponible.")
                return
            except Exception as e:
                logger.error(f"❌ Error en comerciante: {e}")
                await safe_edit_query(query, "❌ Error en comerciante.")
                return

        # ===== EDIFICIOS =====
        elif data == "menu_edificios":
            try:
                from edificios import menu_edificios_principal
                return await menu_edificios_principal(update, context)
            except Exception as e:
                logger.error(f"❌ Error en menu_edificios_principal: {e}")
                await safe_edit_query(query, "❌ Edificios no disponibles.")
                return
        elif data.startswith("edificio_"):
            try:
                from edificios import submenu_edificio
                return await submenu_edificio(update, context)
            except Exception as e:
                logger.error(f"❌ Error en submenu_edificio: {e}")
                await safe_edit_query(query, "❌ Edificios no disponibles.")
                return
        elif data.startswith("confirmar_construir_"):
            try:
                from edificios import confirmar_construccion_handler
                return await confirmar_construccion_handler(update, context)
            except Exception as e:
                logger.error(f"❌ Error en confirmar_construccion_handler: {e}")
                await safe_edit_query(query, "❌ Error al confirmar.")
                return
        elif data.startswith("construir_"):
            try:
                from edificios import construir_handler
                return await construir_handler(update, context)
            except Exception as e:
                logger.error(f"❌ Error en construir_handler: {e}")
                await safe_edit_query(query, "❌ Error al construir.")
                return
        elif data == "edificios_cola":
            try:
                from edificios import ver_cola_handler
                return await ver_cola_handler(update, context)
            except Exception as e:
                logger.error(f"❌ Error en ver_cola_handler: {e}")
                await safe_edit_query(query, "❌ Error al ver la cola.")
                return
        elif data.startswith("edificios_cancelar_"):
            try:
                from edificios import cancelar_construccion_handler
                return await cancelar_construccion_handler(update, context)
            except Exception as e:
                logger.error(f"❌ Error en cancelar_construccion_handler: {e}")
                await safe_edit_query(query, "❌ Error al cancelar.")
                return

        # ===== FLOTA =====
        elif data == "menu_flota":
            try:
                from flota import menu_flota_principal
                return await menu_flota_principal(update, context)
            except Exception as e:
                logger.error(f"❌ Error en menu_flota_principal: {e}")
                await safe_edit_query(query, "❌ Flota no disponible.")
                return
        elif data.startswith("nave_"):
            try:
                from flota import submenu_nave
                return await submenu_nave(update, context)
            except Exception as e:
                logger.error(f"❌ Error en submenu_nave: {e}")
                await safe_edit_query(query, "❌ Flota no disponible.")
                return
        elif data.startswith("confirmar_") and not data.startswith("confirmar_defensa_"):
            try:
                from flota import confirmar_construccion_nave_handler
                return await confirmar_construccion_nave_handler(update, context)
            except Exception as e:
                logger.error(f"❌ Error en confirmar_construccion_nave_handler: {e}")
                await safe_edit_query(query, "❌ Error al confirmar.")
                return
        elif data.startswith("comprar_") and not data.startswith("comprar_defensa_"):
            try:
                from flota import comprar_nave_handler
                return await comprar_nave_handler(update, context)
            except Exception as e:
                logger.error(f"❌ Error en comprar_nave_handler: {e}")
                await safe_edit_query(query, "❌ Error al comprar.")
                return
        elif data == "flota_cola":
            try:
                from flota import ver_cola_flota_handler
                return await ver_cola_flota_handler(update, context)
            except Exception as e:
                logger.error(f"❌ Error en ver_cola_flota_handler: {e}")
                await safe_edit_query(query, "❌ Error al ver la cola.")
                return
        elif data.startswith("flota_cancelar_"):
            try:
                from flota import cancelar_construccion_flota_handler
                return await cancelar_construccion_flota_handler(update, context)
            except Exception as e:
                logger.error(f"❌ Error en cancelar_construccion_flota_handler: {e}")
                await safe_edit_query(query, "❌ Error al cancelar.")
                return
        elif data.startswith("personalizar_") and not data.startswith("personalizar_defensa_"):
            try:
                from flota import personalizar_cantidad_handler
                return await personalizar_cantidad_handler(update, context)
            except Exception as e:
                logger.error(f"❌ Error en personalizar_cantidad_handler: {e}")
                await safe_edit_query(query, "❌ Error al personalizar.")
                return

        # ===== DEFENSAS =====
        elif data == "menu_defensa":
            from defensa import menu_defensa_principal
            return await menu_defensa_principal(update, context)
        elif data.startswith("defensa_"):
            if data.startswith("defensa_cancelar_"):
                from defensa import cancelar_construccion_defensa_handler
                return await cancelar_construccion_defensa_handler(update, context)
            elif data == "defensa_cola":
                from defensa import ver_cola_defensa_handler
                return await ver_cola_defensa_handler(update, context)
            elif data.startswith("personalizar_defensa_"):
                from defensa import personalizar_cantidad_defensa_handler
                return await personalizar_cantidad_defensa_handler(update, context)
            elif data.startswith("confirmar_defensa_"):
                from defensa import confirmar_construccion_defensa_handler
                return await confirmar_construccion_defensa_handler(update, context)
            elif data.startswith("comprar_defensa_"):
                from defensa import comprar_defensa_handler
                return await comprar_defensa_handler(update, context)
            else:
                from defensa import submenu_defensa
                return await submenu_defensa(update, context)

        # ===== INVESTIGACIONES =====
        elif data == "menu_investigaciones":
            try:
                from investigaciones import menu_investigaciones_principal
                return await menu_investigaciones_principal(update, context)
            except Exception as e:
                logger.error(f"❌ Error en menu_investigaciones_principal: {e}")
                await safe_edit_query(query, "❌ Investigaciones no disponibles.")
                return
        elif data == "investigaciones_cola":
            try:
                from investigaciones import ver_cola_investigacion_handler
                return await ver_cola_investigacion_handler(update, context)
            except Exception as e:
                logger.error(f"❌ Error en ver_cola_investigacion_handler: {e}")
                await safe_edit_query(query, "❌ Error al ver la cola.")
                return
        elif data.startswith("investigacion_cancelar_"):
            try:
                from investigaciones import cancelar_investigacion_handler
                return await cancelar_investigacion_handler(update, context)
            except Exception as e:
                logger.error(f"❌ Error en cancelar_investigacion_handler: {e}")
                await safe_edit_query(query, "❌ Error al cancelar.")
                return
        elif data.startswith("investigacion_"):
            try:
                from investigaciones import submenu_investigacion
                return await submenu_investigacion(update, context)
            except Exception as e:
                logger.error(f"❌ Error en submenu_investigacion: {e}")
                await safe_edit_query(query, "❌ Investigaciones no disponibles.")
                return
        elif data.startswith("investigar_"):
            try:
                from investigaciones import iniciar_investigacion_handler
                return await iniciar_investigacion_handler(update, context)
            except Exception as e:
                logger.error(f"❌ Error en iniciar_investigacion_handler: {e}")
                await safe_edit_query(query, "❌ Error al investigar.")
                return

        # ===== OFICIALES =====
        elif data == "menu_oficiales":
            try:
                from oficiales import menu_oficiales_principal
                return await menu_oficiales_principal(update, context)
            except Exception as e:
                logger.error(f"❌ Error en menu_oficiales_principal: {e}")
                await safe_edit_query(query, "❌ Oficiales no disponibles.")
                return
        elif data.startswith("oficial_"):
            try:
                from oficiales import oficial_callback_handler
                return await oficial_callback_handler(update, context)
            except Exception as e:
                logger.error(f"❌ Error en oficial_callback_handler: {e}")
                await safe_edit_query(query, "❌ Oficiales no disponibles.")
                return

        # ===== RECURSOS =====
        elif data == "menu_recursos":
            from menus import menu_recursos_handler
            return await menu_recursos_handler(update, context)

        # ===== MI CUENTA =====
        elif data == "cuenta_menu":
            from menus import menu_cuenta_principal
            return await menu_cuenta_principal(update, context)
        elif data == "cuenta_mis_datos":
            from menus import menu_mis_datos
            return await menu_mis_datos(update, context)
        elif data == "cuenta_estadisticas":
            from menus import menu_estadisticas_completas
            return await menu_estadisticas_completas(update, context)
        elif data == "cuenta_cambiar_contrasena":
            from menus import menu_cambiar_contrasena
            return await menu_cambiar_contrasena(update, context)
        elif data == "logout":
            from menus import cerrar_sesion
            return await cerrar_sesion(update, context)

        # ===== INVENTARIO DE COFRES =====
        elif data == "menu_inventario":
            return await menu_inventario_cofres(update, context)

        # ===== AJUSTAR CANTIDAD DE COFRES =====
        elif data.startswith("inventario_ajustar:"):
            return await ajustar_cantidad_cofre(update, context)

        # ===== CONFIRMAR APERTURA DE COFRES =====
        elif data == "inventario_confirmar":
            return await confirmar_apertura_cofres(update, context)

        # ===== REFERIDOS =====
        elif data == "cuenta_referidos" or data == "menu_referidos":
            from referidos import menu_referidos_handler
            return await menu_referidos_handler(update, context)
        elif data == "referidos_pagina_siguiente" or data == "referidos_pagina_anterior":
            from referidos import referidos_callback_handler
            return await referidos_callback_handler(update, context)

        # ===== CAMBIAR UNIVERSO =====
        elif data == "cambiar_universo":
            from menus import menu_cambiar_universo
            return await menu_cambiar_universo(update, context)

        # ===== ALIANZAS (CON MANEJO DE ERRORES) =====
        elif data == "menu_alianza":
            try:
                if not ALIANZA_DISPONIBLE:
                    raise ImportError("Módulo de alianzas no disponible")
                logger.info("🔍 Ejecutando menu_alianza_principal desde callback_handler")
                return await menu_alianza_principal(update, context)
            except Exception as e:
                logger.error(f"❌ Error en menu_alianza_principal: {e}")
                import traceback
                traceback.print_exc()
                await safe_edit_query(
                    query,
                    "❌ <b>ERROR AL CARGAR ALIANZAS</b>\n\n"
                    "Ocurrió un error al procesar tu solicitud.\n"
                    "Por favor, intenta de nuevo más tarde.\n\n"
                    "🌀 ━━━━━━━━━━━━━━━━━━━ 🌀",
                    reply_markup=InlineKeyboardMarkup([[
                        InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal")
                    ]])
                )
                return
        elif data.startswith("alianza_"):
            try:
                if not ALIANZA_DISPONIBLE:
                    raise ImportError("Módulo de alianzas no disponible")
                logger.info(f"🔍 Ejecutando alianza_callback_handler para {data}")
                return await alianza_callback_handler(update, context)
            except Exception as e:
                logger.error(f"❌ Error en alianza_callback_handler para {data}: {e}")
                import traceback
                traceback.print_exc()
                await safe_edit_query(
                    query,
                    "❌ <b>ERROR AL PROCESAR ALIANZA</b>\n\n"
                    "Ocurrió un error al procesar tu solicitud.\n"
                    "Por favor, intenta de nuevo más tarde.\n\n"
                    "🌀 ━━━━━━━━━━━━━━━━━━━ 🌀",
                    reply_markup=InlineKeyboardMarkup([[
                        InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal")
                    ]])
                )
                return

        # ================= MISIONES Y GUERRA (SISTEMA MISIONES) =================
        elif data == "menu_misiones":
            func = _obtener_menu_misiones()
            if func is None:
                func = dummy_menu_misiones
            await func(update, context)
            return

        elif data == "mision_expedicion_unificada":
            func = _obtener_mision_coordenadas_inicio()
            if func is None:
                func = dummy_coordenadas
            await func(update, context)
            return

        elif (data.startswith("mision_") or data.startswith("nav_") or data.startswith("misil_") or data.startswith("esp_") or
              data.startswith("estacionar:") or data.startswith("despliegue_") or data.startswith("transporte_") or
              data.startswith("sac_") or data == "simulador_batalla"):
            func = _obtener_misiones_callback()
            if func is None:
                func = dummy_callback
            await func(update, context)
            return

        # ===== PUNTUACIÓN Y RANKING =====
        elif data.startswith("puntuacion_") or data.startswith("ranking_"):
            try:
                from puntuacion import puntuacion_callback_handler
                return await puntuacion_callback_handler(update, context)
            except ImportError as e:
                logger.error(f"❌ puntuacion_callback_handler no disponible: {e}")
                await safe_edit_query(query, "❌ Sistema de puntuación no disponible.")
                return
            except Exception as e:
                logger.error(f"❌ Error en puntuacion_callback_handler: {e}")
                await safe_edit_query(query, "❌ Error en sistema de puntuación.")
                return

        elif data == "menu_puntuacion":
            try:
                from puntuacion import menu_puntuacion
                return await menu_puntuacion(update, context)
            except ImportError as e:
                logger.error(f"❌ menu_puntuacion no disponible: {e}")
                await safe_edit_query(query, "❌ Sistema de puntuación no disponible.")
                return
            except Exception as e:
                logger.error(f"❌ Error en menu_puntuacion: {e}", exc_info=True)
                await safe_edit_query(query, "❌ Error en sistema de puntuación.")
                return

        # ===== RECOLECTOR Y EXTRACCIÓN MO =====
        elif data.startswith("recolector_"):
            try:
                from sistema_misiones import recolector_callback_handler
                return await recolector_callback_handler(update, context)
            except ImportError:
                logger.error("❌ Recolector no disponible")
                await safe_edit_query(query, "❌ Sistema de recolector no disponible.")
                return
            except Exception as e:
                logger.error(f"❌ Error en recolector_callback_handler: {e}")
                await safe_edit_query(query, "❌ Error en recolector.")
                return

        elif data.startswith("exmo_"):
            try:
                from sistema_misiones import exmo_callback_handler
                return await exmo_callback_handler(update, context)
            except ImportError:
                logger.error("❌ Extracción MO no disponible")
                await safe_edit_query(query, "❌ Sistema de extracción MO no disponible.")
                return
            except Exception as e:
                logger.error(f"❌ Error en exmo_callback_handler: {e}")
                await safe_edit_query(query, "❌ Error en extracción MO.")
                return

        elif data == "menu_guerra":
            try:
                from sistema_misiones import menu_guerra
                return await menu_guerra(update, context)
            except ImportError:
                logger.error("❌ sistema_misiones no disponible")
                await safe_edit_query(query, "❌ Sistema de guerra no disponible.")
                return
            except Exception as e:
                logger.error(f"❌ Error en menu_guerra: {e}")
                await safe_edit_query(query, "❌ Error en sistema de guerra.")
                return

        elif data.startswith("guerra_"):
            try:
                from sistema_misiones import guerra_callback_handler
                return await guerra_callback_handler(update, context)
            except ImportError:
                logger.error("❌ sistema_misiones no disponible")
                await safe_edit_query(query, "❌ Sistema de guerra no disponible.")
                return
            except Exception as e:
                logger.error(f"❌ Error en guerra_callback_handler: {e}")
                await safe_edit_query(query, "❌ Error en sistema de guerra.")
                return

        # ===== NUEVO SISTEMA DE GUERRA AVANZADA (war_) =====
        elif data.startswith("war_"):
            try:
                from guerra import war_callback_handler
                return await war_callback_handler(update, context)
            except ImportError as e:
                logger.error(f"❌ Error importando guerra.py: {e}")
                await safe_edit_query(
                    query,
                    "❌ <b>SISTEMA DE GUERRA AVANZADA NO DISPONIBLE</b>\n\n"
                    "El módulo de guerra avanzada no está instalado correctamente.\n"
                    "Contacta al administrador.\n\n"
                    "🌀 ━━━━━━━━━━━━━━━━━━━ 🌀",
                    reply_markup=InlineKeyboardMarkup([[
                        InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal")
                    ]])
                )
                return
            except Exception as e:
                logger.error(f"❌ Error en war_callback_handler: {e}")
                await safe_edit_query(query, "❌ Error en sistema de guerra avanzada.")
                return

        # ===== BANEOS =====
        elif data == "admin_baneos":
            from baneo import menu_baneos_principal
            return await menu_baneos_principal(update, context)
        elif data.startswith("admin_baneo_") or data.startswith("admin_desbanear_"):
            from baneo import menu_baneos_callback_handler
            return await menu_baneos_callback_handler(update, context)

        # ================= BANCO =================
        elif data == "menu_banco":
            logger.info("🔥 ENTRANDO A menu_banco EN callback_handler")
            return await menu_banco_principal(update, context)
        elif data == "admin_panel":
            logger.info("🔥 ENTRANDO A admin_panel EN callback_handler")
            return await admin_panel(update, context)

        elif data == "banco_registro_iniciar":
            logger.info("🔥 ENTRANDO A banco_registro_iniciar EN callback_handler")
            return await iniciar_registro_admin_callback(update, context)

        elif data.startswith("banco_"):
            try:
                return await banco_callback_handler(update, context)
            except Exception as e:
                logger.error(f"❌ Error en banco_callback_handler para {data}: {e}")
                await safe_edit_query(query, "❌ Error al procesar la acción del banco.")
                return

        # ===== MISIONES DIARIAS =====
        elif data == "menu_misiones_diarias":
            from misiones_diarias import menu_misiones_diarias
            return await menu_misiones_diarias(update, context)

        # ===== RAZAS Y FACCIONES =====
        elif data == "menu_razas":
            from razas_facciones import menu_razas
            return await menu_razas(update, context)
        elif data == "menu_facciones":
            from razas_facciones import menu_facciones
            return await menu_facciones(update, context)
        elif data.startswith("raza_") or data.startswith("faccion_"):
            from razas_facciones import razas_facciones_callback_handler
            return await razas_facciones_callback_handler(update, context)

        # ===== VIP =====
        elif data == "menu_vip":
            from vip import menu_vip_principal
            return await menu_vip_principal(update, context)
        elif data.startswith("vip_"):
            from vip import vip_callback_handler
            return await vip_callback_handler(update, context)

        # ===== ADMIN RECURSOS, MONEDAS, ETC. =====
        elif data == "admin_regalar_monedas":
            from admin_monedas import menu_regalar_monedas
            return await menu_regalar_monedas(update, context)
        elif data == "admin_regalar_recursos":
            from admin_recursos import menu_regalar_recursos
            return await menu_regalar_recursos(update, context)
        elif data == "admin_regalar_edificio":
            from admin_edificios import menu_regalar_edificio
            return await menu_regalar_edificio(update, context)
        elif data == "admin_regalar_naves" or data == "admin_regalar_flota":
            from admin_flota import menu_regalar_flota
            return await menu_regalar_flota(update, context)
        elif data == "admin_regalar_defensas" or data == "admin_regalar_defensa":
            # ⚠️ NOTA: si tienes un ConversationHandler con entry_pattern "^admin_regalar_defensa$"
            # registrado ANTES que callback_handler en UltimateXnova.py, este branch nunca se
            # ejecutará (lo captura el ConversationHandler). Si está registrado DESPUÉS,
            # este branch sí se ejecuta.
            from admin_defensa import menu_regalar_defensa
            return await menu_regalar_defensa(update, context)
        elif data == "admin_mejorar_investigacion" or data == "admin_regalar_investigacion":
            from admin_investigaciones import menu_regalar_investigacion
            return await menu_regalar_investigacion(update, context)

        # ===== PANEL ADMIN =====
        elif data == "panel_admin":
            return await panel_admin_menu(update, context)

        # ================= ADMIN GUERRA =================
        elif data == "admin_guerra_panel":
            try:
                if not ADMIN_GUERRA_DISPONIBLE:
                    raise ImportError("Módulo admin_guerra no disponible")
                logger.info("⚔️ Ejecutando admin_guerra_panel desde callback_handler")
                return await admin_guerra_panel(update, context)
            except Exception as e:
                logger.error(f"❌ Error en admin_guerra_panel: {e}")
                import traceback
                traceback.print_exc()
                await safe_edit_query(
                    query,
                    "❌ <b>ERROR AL CARGAR PANEL DE GUERRA</b>\n\n"
                    "Ocurrió un error al procesar tu solicitud.\n"
                    "Por favor, intenta de nuevo más tarde.\n\n"
                    "🌀 ━━━━━━━━━━━━━━━━━━━ 🌀",
                    reply_markup=InlineKeyboardMarkup([[
                        InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")
                    ]])
                )
                return

        elif data == "admin_guerra_activar":
            if not ADMIN_GUERRA_DISPONIBLE:
                await safe_edit_query(query, "❌ Módulo de guerra no disponible.")
                return
            return await admin_guerra_activar(update, context)

        elif data == "admin_guerra_confirmar_cerrar":
            if not ADMIN_GUERRA_DISPONIBLE:
                await safe_edit_query(query, "❌ Módulo de guerra no disponible.")
                return
            return await admin_guerra_confirmar_cerrar(update, context)

        elif data == "admin_guerra_confirmar_resetear":
            if not ADMIN_GUERRA_DISPONIBLE:
                await safe_edit_query(query, "❌ Módulo de guerra no disponible.")
                return
            return await admin_guerra_confirmar_resetear(update, context)

        elif data == "admin_guerra_desactivar":
            if not ADMIN_GUERRA_DISPONIBLE:
                await safe_edit_query(query, "❌ Módulo de guerra no disponible.")
                return
            return await admin_guerra_desactivar(update, context)

        elif data == "admin_guerra_resetear":
            if not ADMIN_GUERRA_DISPONIBLE:
                await safe_edit_query(query, "❌ Módulo de guerra no disponible.")
                return
            return await admin_guerra_resetear(update, context)

        elif data == "admin_guerra_pausar":
            if not ADMIN_GUERRA_DISPONIBLE:
                await safe_edit_query(query, "❌ Módulo de guerra no disponible.")
                return
            return await admin_guerra_pausar(update, context)

        elif data == "admin_guerra_reanudar":
            if not ADMIN_GUERRA_DISPONIBLE:
                await safe_edit_query(query, "❌ Módulo de guerra no disponible.")
                return
            return await admin_guerra_reanudar(update, context)

        elif data == "admin_guerra_historial":
            if not ADMIN_GUERRA_DISPONIBLE:
                await safe_edit_query(query, "❌ Módulo de guerra no disponible.")
                return
            return await admin_guerra_historial(update, context)

        elif data in ["admin_guerra_cambiar_nombre", "admin_guerra_configurar_duracion"]:
            logger.info(f"🔄 Delegando al ConversationHandler: {data}")
            return

        # ===== GESTIÓN DE UNIVERSOS =====
        elif data == "admin_universos":
            return await admin_universos_handler(update, context)
        elif data == "admin_crear_universo":
            return await admin_crear_universo_inicio(update, context)
        elif data == "admin_editar_universo":
            return await admin_editar_universo(update, context)
        elif data.startswith("admin_editar_universo_nombre_"):
            return await admin_editar_universo_pedir_nombre(update, context)
        elif data == "admin_toggle_universo":
            return await admin_toggle_universo(update, context)
        elif data.startswith("admin_toggle_universo_ejecutar_"):
            return await admin_toggle_universo_ejecutar(update, context)
        elif data == "admin_universo_mantenimiento":
            return await admin_universo_mantenimiento(update, context)
        elif data.startswith("admin_mantenimiento_universo_"):
            return await admin_universo_mantenimiento_ejecutar(update, context)

        # ===== ADMIN UNIVERSOS (LEGACY - ELIMINADO) =====
        elif data == "admin_eliminar_universo" or data.startswith("admin_eliminar_universo_") or data == "admin_estadisticas_universos":
            await safe_edit_query(
                query,
                "🚧 <b>FUNCIÓN NO DISPONIBLE</b>\n\n"
                "Las operaciones de 'Eliminar universo' y 'Estadísticas de universos' no están disponibles en esta versión.\n"
                "Puedes gestionar universos a través de las opciones de 'Crear', 'Editar nombre', 'Activar/Desactivar' y 'Mantenimiento por universo'.\n\n"
                "Estas funciones serán implementadas en futuras actualizaciones.",
                reply_markup=InlineKeyboardMarkup([[
                    InlineKeyboardButton("◀️ VOLVER A UNIVERSOS", callback_data="admin_universos")
                ]])
            )
            return

        # ===== LISTA DE USUARIOS Y ADMINS =====
        elif data == "admin_lista_usuarios":
            return await admin_usuarios_handler(update, context)
        elif data == "admin_gestionar_admins":
            return await admin_gestionar_admins_handler(update, context)
        elif data == "admin_regalos_menu":
            return await admin_regalos_menu(update, context)
        elif data == "admin_modificar_nivel":
            from edificios import modificar_nivel_menu
            return await modificar_nivel_menu(update, context)
        elif data == "admin_mantenimiento":
            return await admin_mantenimiento_handler(update, context)
        elif data == "admin_estadisticas":
            return await admin_estadisticas_handler(update, context)
        elif data == "admin_sistema_menu":
            return await admin_sistema_menu(update, context)

        # ===== SISTEMA DE SINCRONIZACIÓN CON GITHUB =====
        elif data == "admin_push_code":
            from sync_manager import admin_push_code
            return await admin_push_code(update, context)
        elif data == "admin_pull_code":
            from sync_manager import admin_pull_code
            return await admin_pull_code(update, context)
        elif data == "admin_backup_db":
            from sync_manager import admin_backup_db
            return await admin_backup_db(update, context)

        # ===== RESETEO DE CONTRASEÑAS =====
        elif data == "admin_resetear_contrasena":
            return await admin_resetear_contrasena_menu(update, context)
        elif data.startswith("admin_resetear_pass_"):
            return await admin_resetear_contrasena_ejecutar(update, context)
        elif data.startswith("admin_resetear_contrasena_page"):
            return await admin_resetear_contrasena_pagina(update, context)
        elif data == "admin_resetear_mi_contrasena":
            return await admin_resetear_mi_contrasena(update, context)
        elif data == "admin_resetear_buscar":
            return

        # ===== GESTIÓN DE MÓDULOS =====
        elif data == "admin_modulos":
            try:
                return await admin_modulos_panel(update, context)
            except Exception as e:
                logger.error(f"❌ Error en admin_modulos_panel: {e}")
                await safe_edit_query(
                    query,
                    "❌ <b>GESTIÓN DE MÓDULOS NO DISPONIBLE</b>\n\n"
                    "Contacta al administrador.\n\n"
                    "🌀 ━━━━━━━━━━━━━━━━━━━ 🌀",
                    reply_markup=InlineKeyboardMarkup([[
                        InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")
                    ]])
                )
                return
        elif data == "admin_modulos_panel":
            try:
                return await admin_modulos_panel(update, context)
            except Exception as e:
                logger.error(f"❌ Error en admin_modulos_panel (directo): {e}")
                await safe_edit_query(
                    query,
                    "❌ <b>GESTIÓN DE MÓDULOS NO DISPONIBLE</b>\n\n"
                    "Contacta al administrador.\n\n"
                    "🌀 ━━━━━━━━━━━━━━━━━━━ 🌀",
                    reply_markup=InlineKeyboardMarkup([[
                        InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")
                    ]])
                )
                return
        elif data == "admin_modulos_batalla":
            try:
                return await admin_modulos_batalla(update, context)
            except Exception as e:
                logger.error(f"❌ Error en admin_modulos_batalla: {e}")
                await safe_edit_query(
                    query,
                    "❌ <b>MÓDULOS DE BATALLA NO DISPONIBLE</b>\n\n"
                    "Contacta al administrador.\n\n"
                    "🌀 ━━━━━━━━━━━━━━━━━━━ 🌀",
                    reply_markup=InlineKeyboardMarkup([[
                        InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")
                    ]])
                )
                return
        elif data.startswith("admin_modulo_toggle_"):
            try:
                return await admin_modulo_toggle(update, context)
            except Exception as e:
                logger.error(f"❌ Error en admin_modulo_toggle: {e}")
                await safe_edit_query(
                    query,
                    "❌ <b>ERROR</b>\n\n"
                    "No se puede alternar el estado del módulo.\n\n"
                    "🌀 ━━━━━━━━━━━━━━━━━━━ 🌀",
                    reply_markup=InlineKeyboardMarkup([[
                        InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")
                    ]])
                )
                return

        # ===== RECOMPENSA DIARIA =====
        elif data == "menu_recompensa_diaria":
            from recompensa_diaria import menu_recompensa_diaria
            return await menu_recompensa_diaria(update, context)
        elif data == "recompensa_reclamar":
            from recompensa_diaria import reclamar_recompensa_handler
            return await reclamar_recompensa_handler(update, context)

        # ===== GALAXIA =====
        elif data == "menu_galaxia":
            from menus import menu_galaxia
            return await menu_galaxia(update, context)
        elif data.startswith("galaxia_"):
            try:
                from menus import galaxia_selector_handler
                return await galaxia_selector_handler(update, context)
            except Exception as e:
                logger.error(f"❌ Error en galaxia_selector_handler: {e}")
                await safe_edit_query(query, "❌ Error en galaxia.")
                return

        # ===== LUNA =====
        elif data == "menu_luna":
            try:
                from luna import menu_luna_principal
                return await menu_luna_principal(update, context)
            except ImportError:
                await safe_edit_query(query, "⛔ Módulo de lunas no disponible.")
                return
            except Exception as e:
                logger.error(f"❌ Error en menu_luna_principal: {e}")
                await safe_edit_query(query, "❌ Error en módulo de lunas.")
                return
        elif data.startswith("luna_"):
            try:
                from luna import luna_callback_handler
                return await luna_callback_handler(update, context)
            except ImportError:
                await safe_edit_query(query, "⛔ Módulo de lunas no disponible.")
                return
            except Exception as e:
                logger.error(f"❌ Error en luna_callback_handler para {data}: {e}")
                await safe_edit_query(query, "❌ Error en módulo de lunas.")
                return

        # ===== ADMIN GALAXIAS =====
        elif data == "admin_galaxias":
            return await admin_galaxias_menu(update, context)
        elif data.startswith("admin_galaxia_toggle_"):
            return await admin_galaxia_toggle(update, context)
        elif data == "admin_galaxia_reiniciar":
            return await admin_galaxia_reiniciar(update, context)
        elif data == "admin_galaxia_reiniciar_confirmar":
            return await admin_galaxia_reiniciar_confirmar(update, context)

        # ===== ADMIN USUARIOS (Agregar/Remover admins) =====
        elif data == "admin_agregar_admin":
            from admin_usuarios import admin_agregar_admin_inicio
            return await admin_agregar_admin_inicio(update, context)
        elif data.startswith("admin_agregar_user_"):
            from admin_usuarios import seleccionar_usuario_admin
            return await seleccionar_usuario_admin(update, context)
        elif data.startswith("admin_rol_"):
            from admin_usuarios import seleccionar_rol_admin
            return await seleccionar_rol_admin(update, context)
        elif data == "admin_confirmar_agregar":
            from admin_usuarios import confirmar_agregar_admin
            return await confirmar_agregar_admin(update, context)
        elif data == "admin_remover_admin":
            from admin_usuarios import admin_remover_admin_menu
            return await admin_remover_admin_menu(update, context)
        elif data.startswith("admin_remover_admin_"):
            from admin_usuarios import admin_remover_admin_ejecutar
            return await admin_remover_admin_ejecutar(update, context)
        elif data == "admin_pendientes":
            from admin_usuarios import admin_pendientes_handler
            return await admin_pendientes_handler(update, context)

        # ===== MANTENIMIENTO =====
        elif data == "admin_mantenimiento_activar":
            from mantenimiento import admin_activar_mantenimiento
            return await admin_activar_mantenimiento(update, context)
        elif data == "admin_mantenimiento_desactivar":
            from mantenimiento import admin_desactivar_mantenimiento
            return await admin_desactivar_mantenimiento(update, context)
        elif data == "admin_mantenimiento_cambiar_mensaje":
            from mantenimiento import admin_cambiar_mensaje_mantenimiento
            return await admin_cambiar_mensaje_mantenimiento(update, context)
        elif data == "admin_mantenimiento_global_desactivar":
            from mantenimiento import admin_desactivar_mantenimiento_global
            return await admin_desactivar_mantenimiento_global(update, context)
        elif data.startswith("admin_mantenimiento_universo_desactivar_"):
            from mantenimiento import admin_desactivar_mantenimiento_universo
            return await admin_desactivar_mantenimiento_universo(update, context)

        # ===== VER TODAS LAS COLAS =====
        elif data == "ver_todas_colas":
            from menus import ver_todas_colas_handler
            return await ver_todas_colas_handler(update, context)

        # ===== NOOP =====
        elif data == "noop":
            # 🔒 FIX: el query NO se respondió arriba (para noop), así que
            # el alert SÍ se muestra al usuario.
            await safe_answer(query, "⛔ Opción no disponible", show_alert=True, context=context)
            return

        # ===== MÓDULO DESACTIVADO =====
        elif data == "modulo_desactivado":
            # 🔒 FIX: el query NO se respondió arriba (para modulo_desactivado),
            # así que el alert SÍ se muestra al usuario.
            await safe_answer(query, "🔒 Esta función no está disponible en este universo. Por favor, consulta con la administración si necesitas más información.", show_alert=True, context=context)
            await safe_edit_query(
                query,
                "🌀 ━━━━━━━━━━━━━━━━━━━ 🌀\n"
                "🔒 <b>MÓDULO DESACTIVADO</b>\n"
                "🌀 ━━━━━━━━━━━━━━━━━━━ 🌀\n\n"
                "Esta función no está disponible en este universo.\n"
                "Por favor, consulta con la administración para más información.\n\n"
                "🌀 ━━━━━━━━━━━━━━━━━━━ 🌀",
                reply_markup=InlineKeyboardMarkup([[
                    InlineKeyboardButton("◀️ VOLVER AL MENÚ", callback_data="menu_principal")
                ]])
            )
            return

        # ===== NOTICIAS =====
        elif data == "admin_noticias":
            from noticia import menu_noticias_admin
            return await menu_noticias_admin(update, context)
        elif data == "admin_noticias_global":
            from noticia import menu_noticias_global
            return await menu_noticias_global(update, context)
        elif data == "admin_noticias_universo":
            from noticia import menu_noticias_universo
            return await menu_noticias_universo(update, context)
        elif data.startswith("admin_noticia_") or data.startswith("noticia_"):
            from noticia import noticias_callback_handler
            return await noticias_callback_handler(update, context)

        # ===== ADMIN ANUNCIOS =====
        elif data == "admin_enviar_anuncio":
            if not ADMIN_ANUNCIOS_DISPONIBLE:
                await safe_edit_query(query, "❌ Módulo de anuncios no disponible.")
                return
            return await enviar_anuncio_menu(update, context)
        elif data == "admin_anuncios":
            if not ADMIN_ANUNCIOS_DISPONIBLE:
                await safe_edit_query(query, "❌ Módulo de anuncios no disponible.")
                return
            return await enviar_anuncio_menu(update, context)

        # ===== RIFAS =====
        elif data.startswith("rifa_") or data.startswith("admin_rifa_"):
            try:
                from rifas import rifas_callback_handler
                return await rifas_callback_handler(update, context)
            except ImportError as e:
                logger.error(f"❌ Error importando rifas_callback_handler: {e}")
                await safe_edit_query(
                    query,
                    "❌ <b>SISTEMA DE RIFAS NO DISPONIBLE</b>\n\n"
                    "El módulo de rifas no está instalado correctamente.\n"
                    "Contacta al administrador.\n\n"
                    "🌀 ━━━━━━━━━━━━━━━━━━━ 🌀",
                    reply_markup=InlineKeyboardMarkup([[
                        InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal")
                    ]])
                )
                return
            except Exception as e:
                logger.error(f"❌ Error en rifas_callback_handler: {e}")
                await safe_edit_query(query, "❌ Error en sistema de rifas.")
                return

        else:
            logger.warning(f"⚠️ Callback no manejado: {data}")
            try:
                texto = f"🚧 Función en desarrollo: {data}"
                keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal")]]
                await safe_edit_query(query, texto, reply_markup=InlineKeyboardMarkup(keyboard))
            except Exception as e:
                logger.error(f"❌ Error respondiendo callback no manejado: {e}")

    except Exception as e:
        # 🔒 FIX: fallback global para que ninguna excepción deje al usuario colgado
        logger.error(f"❌ Error no controlado en callback_handler para '{data}': {e}", exc_info=True)
        try:
            await safe_edit_query(
                query,
                "❌ Error inesperado procesando tu solicitud. Inténtalo de nuevo."
            )
        except Exception:
            pass
