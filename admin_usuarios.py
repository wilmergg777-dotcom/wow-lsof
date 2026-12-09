#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
👥 GESTION DE USUARIOS Y ADMINISTRADORES - MULTI-UNIVERSO
- Lista de usuarios
- Gestion de administradores globales con roles: DESARROLLADOR y SOPORTE
- Pendientes (si aplica)
📸 MODIFICADO: Todos los menús muestran imagen loging.jpg
🔧 CORREGIDO: Separadores ajustados a 20 caracteres
🔒 FIX: safe_answer() helper para evitar crashes por query expirado
🔒 FIX: lambda u, c: ConversationHandler.END → _cancelar_conv (coroutine válida)
🔒 FIX: keyboards con [] en vez de None
🔒 FIX: guards `if not query: return` en handlers de callback
🔒 FIX: try/except global en handlers de callback
🔒 FIX: int(query.data.split("_")[3]) con try/except
🔒 FIX: estados renumerados a range(130, 133) (evita colisión)
🔒 FIX: logger central (setup_module_logger)
🔒 FIX: allow_reentry=True en ConversationHandler
🔒 FIX: eliminado código muerto (es_admin_principal, constantes de paths no usadas)
"""

import os
from pathlib import Path
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.error import BadRequest
from telegram.ext import ContextTypes, ConversationHandler, CallbackQueryHandler, CommandHandler

from log_config import setup_module_logger
logger = setup_module_logger(__name__)

from config import ADMIN_USER_ID
from auth_system import (
    es_admin_global,
    agregar_admin_global,
    remover_admin_global,
    obtener_usuario_global,
    obtener_universos,
    cargar_admins_globales,
    enviar_menu_con_foto
)
from database import load_json, save_json

# ========== RUTA DE LA IMAGEN ==========
BASE_DIR = Path(__file__).resolve().parent
IMAGEN_LOGING = os.path.join(BASE_DIR, "themas", "loging.jpg")

# ================= CONSTANTES =================
DATA_DIR = "data"
USUARIOS_GLOBAL_FILE = os.path.join(DATA_DIR, "usuarios_global.json")

# 🔒 FIX: estados en rango 130+ para evitar colisión con otros ConversationHandlers
SELECCIONAR_USUARIO_ADMIN, SELECCIONAR_ROL_ADMIN, CONFIRMAR_ADMIN = range(130, 133)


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
            logger.warning("⚠️ [admin_usuarios] Query expirado, ignorando answer()")
            return False
        elif "already answered" in s.lower() or "query is already" in s.lower():
            logger.debug("ℹ️ [admin_usuarios] Query ya respondido, ignorando answer()")
            return False
        logger.error(f"❌ [admin_usuarios] Error al responder query: {e}")
        return False
    except Exception as e:
        logger.error(f"❌ [admin_usuarios] Error inesperado al responder query: {e}")
        return False


# ================= 🔒 HELPER: cancelar conversación =================
async def _cancelar_conv(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🔒 FIX: cancelación válida como coroutine (reemplaza lambda u,c)."""
    if update.callback_query:
        await safe_answer(update.callback_query)
        # Redirigir al menú de gestión de admins
        try:
            await admin_gestionar_admins_menu(update, context)
        except Exception as e:
            logger.error(f"❌ [admin_usuarios] Error volviendo al panel: {e}")
    elif update.message:
        try:
            await update.message.reply_text("❌ Operación cancelada.")
        except Exception:
            pass
    # Limpiar claves de estado
    for key in ['admin_nuevo_user', 'admin_nuevo_rol']:
        context.user_data.pop(key, None)
    return ConversationHandler.END


# ================= FUNCIONES AUXILIARES =================

def obtener_username_display(user_id: int) -> str:
    """Obtiene username formateado para mostrar"""
    try:
        usuario = obtener_usuario_global(user_id)
        if not isinstance(usuario, dict):
            return f"@{user_id}"
        username = usuario.get("username", f"Usuario {user_id}")
        if not username.startswith('@'):
            return f"@{username}"
        return username
    except Exception as e:
        logger.error(f"❌ [admin_usuarios] Error obteniendo username de {user_id}: {e}")
        return f"@{user_id}"


def es_desarrollador(user_id: int) -> bool:
    """Verifica si un usuario es DESARROLLADOR (tiene permisos completos)"""
    try:
        if user_id == ADMIN_USER_ID:
            return True
        admins = cargar_admins_globales()
        if not isinstance(admins, list):
            return False
        for admin in admins:
            if admin.get("telegram_id") == user_id and admin.get("rol") == "desarrollador":
                return True
        return False
    except Exception as e:
        logger.error(f"❌ [admin_usuarios] Error verificando desarrollador {user_id}: {e}")
        return False


def es_soporte(user_id: int) -> bool:
    """Verifica si un usuario es SOPORTE"""
    try:
        admins = cargar_admins_globales()
        if not isinstance(admins, list):
            return False
        for admin in admins:
            if admin.get("telegram_id") == user_id and admin.get("rol") == "soporte":
                return True
        return False
    except Exception as e:
        logger.error(f"❌ [admin_usuarios] Error verificando soporte {user_id}: {e}")
        return False


def obtener_rol_usuario(user_id: int) -> str:
    """Obtiene el rol de un usuario (desarrollador, soporte, o None)"""
    try:
        if user_id == ADMIN_USER_ID:
            return "desarrollador"
        admins = cargar_admins_globales()
        if not isinstance(admins, list):
            return None
        for admin in admins:
            if admin.get("telegram_id") == user_id:
                return admin.get("rol", "soporte")
        return None
    except Exception as e:
        logger.error(f"❌ [admin_usuarios] Error obteniendo rol de {user_id}: {e}")
        return None


def obtener_lista_usuarios_autorizados() -> list:
    """Obtiene lista de todos los usuarios registrados"""
    try:
        data = load_json(USUARIOS_GLOBAL_FILE, {})
        if not isinstance(data, dict):
            return []
        usuarios = []
        for uid_str, info in data.items():
            try:
                uid = int(uid_str)
            except (ValueError, TypeError):
                continue
            if isinstance(info, dict):
                username = info.get("username", f"Usuario {uid}")
            else:
                username = f"Usuario {uid}"
            usuarios.append((uid, username))
        return usuarios
    except Exception as e:
        logger.error(f"❌ [admin_usuarios] Error obteniendo lista de usuarios: {e}")
        return []


def obtener_universos_usuario(user_id: int) -> list:
    """🌌 Obtiene la lista de universos en los que el usuario tiene cuenta"""
    try:
        usuario = obtener_usuario_global(user_id)
        if not isinstance(usuario, dict):
            return []
        universos = usuario.get("universos", [])
        return universos if isinstance(universos, list) else []
    except Exception as e:
        logger.error(f"❌ [admin_usuarios] Error obteniendo universos de {user_id}: {e}")
        return []


# ================= 📋 LISTA DE TODOS LOS USUARIOS =================

async def admin_lista_usuarios(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📋 Muestra lista de todos los usuarios con sus universos"""
    try:
        query = update.callback_query
        if not query:
            return
        await safe_answer(query)

        admin_id = query.from_user.id

        if not es_admin_global(admin_id):
            await enviar_menu_con_foto(
                update,
                "❌ No tienes permisos de administrador.",
                [],
                "HTML",
                IMAGEN_LOGING
            )
            return

        usuarios = obtener_lista_usuarios_autorizados()

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"📋 <b>TODOS LOS USUARIOS REGISTRADOS</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
        )

        if not usuarios:
            mensaje += "❌ No hay usuarios registrados.\n\n"
        else:
            for idx, (uid, username) in enumerate(usuarios[:20], 1):
                rol = obtener_rol_usuario(uid)
                if rol == "desarrollador":
                    icono = "👑"
                elif rol == "soporte":
                    icono = "🛡️"
                else:
                    icono = "  "
                universos = obtener_universos_usuario(uid)
                universos_str = f"🌌 {len(universos)}" if universos else "🌌 0"

                mensaje += f"{icono} {idx}. {username}\n"
                mensaje += f"   🆔 <code>{uid}</code>\n"
                mensaje += f"   {universos_str}\n\n"

            if len(usuarios) > 20:
                mensaje += f"📊 ... y {len(usuarios) - 20} usuarios mas\n\n"

            mensaje += f"📊 <b>Total:</b> {len(usuarios)} usuarios\n\n"

        mensaje += f"🌀 ──────────────── 🌀"

        keyboard = [
            [InlineKeyboardButton("👑 GESTIONAR ADMINS", callback_data="admin_gestionar_admins")],
            [InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")],
            [InlineKeyboardButton("🏠 MENU PRINCIPAL", callback_data="menu_principal")]
        ]

        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LOGING)

    except Exception as e:
        logger.error(f"❌ [admin_usuarios] Error en admin_lista_usuarios: {e}", exc_info=True)


# ================= 👑 LISTA DE ADMINISTRADORES =================

async def admin_gestionar_admins_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📋 Muestra la lista de administradores globales"""
    try:
        query = update.callback_query
        if not query:
            return
        await safe_answer(query)

        admin_id = query.from_user.id

        if not es_admin_global(admin_id):
            await enviar_menu_con_foto(
                update,
                "❌ No tienes permisos de administrador.",
                [],
                "HTML",
                IMAGEN_LOGING
            )
            return

        admins = cargar_admins_globales()
        if not isinstance(admins, list):
            admins = []

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"👑 <b>ADMINISTRADORES GLOBALES</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
        )

        if admins:
            mensaje += f"📋 <b>LISTA DE ADMINS ({len(admins)})</b>\n"
            mensaje += f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            for a in admins:
                if not isinstance(a, dict):
                    continue
                rol = a.get('rol', 'soporte')
                rol_icono = "👑" if rol == "desarrollador" else "🛡️"
                rol_nombre = "DESARROLLADOR" if rol == "desarrollador" else "SOPORTE"
                fecha = a.get('fecha_asignacion', '?')
                fecha_str = fecha[:10] if isinstance(fecha, str) else '?'
                mensaje += f"{rol_icono} <b>{a.get('nombre', 'Sin nombre')}</b>\n"
                mensaje += f"   🆔 {a.get('telegram_id')}\n"
                mensaje += f"   📅 {fecha_str}\n"
                mensaje += f"   🎭 Rol: {rol_nombre}\n\n"
        else:
            mensaje += "📭 No hay administradores globales.\n"
            mensaje += f"   👑 Admin principal: {ADMIN_USER_ID}\n\n"

        mensaje += f"🌀 ──────────────── 🌀"

        keyboard = []
        if es_desarrollador(admin_id):
            keyboard.append([InlineKeyboardButton("➕ AGREGAR ADMIN", callback_data="admin_agregar_admin")])
            keyboard.append([InlineKeyboardButton("🗑️ REMOVER ADMIN", callback_data="admin_remover_admin")])
        keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")])

        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LOGING)

    except Exception as e:
        logger.error(f"❌ [admin_usuarios] Error en admin_gestionar_admins_menu: {e}", exc_info=True)


# ================= ➕ AGREGAR ADMINISTRADOR CON ROLES =================

async def admin_agregar_admin_inicio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """➕ Inicia el proceso para agregar un administrador global"""
    try:
        query = update.callback_query
        if not query:
            return ConversationHandler.END
        await safe_answer(query)

        admin_id = query.from_user.id

        if not es_desarrollador(admin_id):
            await enviar_menu_con_foto(
                update,
                "❌ <b>ACCESO DENEGADO</b>\n\n"
                "Solo los <b>DESARROLLADORES</b> pueden agregar nuevos administradores.\n\n"
                "Tu rol actual es <b>SOPORTE</b>.",
                [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_gestionar_admins")]],
                "HTML",
                IMAGEN_LOGING
            )
            return ConversationHandler.END

        usuarios = obtener_lista_usuarios_autorizados()
        admins_actuales = cargar_admins_globales()
        if not isinstance(admins_actuales, list):
            admins_actuales = []
        admins_ids = [a.get("telegram_id") for a in admins_actuales if isinstance(a, dict)]

        usuarios_no_admin = [
            (uid, username) for uid, username in usuarios
            if uid not in admins_ids and uid != ADMIN_USER_ID
        ]

        if not usuarios_no_admin:
            await enviar_menu_con_foto(
                update,
                "❌ <b>No hay usuarios disponibles</b>\n\n"
                "Todos los usuarios ya son administradores.\n\n"
                "Primero deben registrarse en el bot.",
                [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_gestionar_admins")]],
                "HTML",
                IMAGEN_LOGING
            )
            return ConversationHandler.END

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"👑 <b>AGREGAR ADMINISTRADOR GLOBAL</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"Selecciona el usuario que sera promovido:\n\n"
        )

        keyboard = []
        for uid, username in usuarios_no_admin[:10]:
            universos = obtener_universos_usuario(uid)
            univ_str = f" 🌌{len(universos)}" if universos else ""
            keyboard.append([InlineKeyboardButton(
                f"👤 {username}{univ_str}",
                callback_data=f"admin_agregar_user_{uid}"
            )])

        keyboard.append([InlineKeyboardButton("◀️ CANCELAR", callback_data="admin_gestionar_admins")])

        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LOGING)

        return SELECCIONAR_USUARIO_ADMIN

    except Exception as e:
        logger.error(f"❌ [admin_usuarios] Error en admin_agregar_admin_inicio: {e}", exc_info=True)
        return ConversationHandler.END


async def seleccionar_usuario_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📝 Selecciona usuario para convertir en administrador"""
    try:
        query = update.callback_query
        if not query:
            return ConversationHandler.END
        await safe_answer(query)

        # 🔒 FIX: parseo robusto
        try:
            user_id = int(query.data.split("_")[-1])
        except (IndexError, ValueError):
            logger.error(f"❌ [admin_usuarios] seleccionar_usuario_admin: data inválido {query.data}")
            return ConversationHandler.END

        context.user_data['admin_nuevo_user'] = user_id

        usuario = obtener_usuario_global(user_id)
        if not isinstance(usuario, dict):
            usuario = {}
        username = usuario.get("username", f"Usuario {user_id}")
        universos = obtener_universos_usuario(user_id)

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"👑 <b>SELECCIONAR ROL</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"Usuario seleccionado: <b>{username}</b>\n"
            f"🆔 ID: <code>{user_id}</code>\n"
            f"🌌 Universos: {len(universos)}\n\n"
            f"¿Que rol quieres asignarle?\n\n"
            f"<b>👑 DESARROLLADOR</b>\n"
            f"   • Permisos COMPLETOS\n"
            f"   • Puede agregar/remover admins\n"
            f"   • Acceso a SISTEMA (logs, backup, GitHub)\n"
            f"   • Puede gestionar universos\n"
            f"   • Configurar guerra y mantenimiento\n\n"
            f"<b>🛡️ SOPORTE</b>\n"
            f"   • Permisos LIMITADOS\n"
            f"   • Gestion de usuarios (listar, ver)\n"
            f"   • Regalar recursos, naves, defensas\n"
            f"   • Modificar edificios e investigaciones\n"
            f"   • Enviar anuncios (noticias)\n"
            f"   • Ver estadisticas\n\n"
            f"Elige el rol:"
        )

        keyboard = [
            [
                InlineKeyboardButton("👑 DESARROLLADOR", callback_data="admin_rol_desarrollador"),
                InlineKeyboardButton("🛡️ SOPORTE", callback_data="admin_rol_soporte")
            ],
            [InlineKeyboardButton("◀️ CANCELAR", callback_data="admin_gestionar_admins")]
        ]

        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LOGING)

        return SELECCIONAR_ROL_ADMIN

    except Exception as e:
        logger.error(f"❌ [admin_usuarios] Error en seleccionar_usuario_admin: {e}", exc_info=True)
        return ConversationHandler.END


async def seleccionar_rol_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📝 Selecciona el rol para el nuevo admin"""
    try:
        query = update.callback_query
        if not query:
            return ConversationHandler.END
        await safe_answer(query)

        if "desarrollador" in query.data:
            rol = "desarrollador"
        else:
            rol = "soporte"

        context.user_data['admin_nuevo_rol'] = rol

        user_id = context.user_data.get('admin_nuevo_user')
        usuario = obtener_usuario_global(user_id)
        if not isinstance(usuario, dict):
            usuario = {}
        username = usuario.get("username", f"Usuario {user_id}")

        rol_nombre = "DESARROLLADOR" if rol == "desarrollador" else "SOPORTE"
        rol_icono = "👑" if rol == "desarrollador" else "🛡️"

        if rol == "desarrollador":
            permisos = (
                f"✅ <b>TODOS los permisos:</b>\n"
                f"   • Gestion de usuarios\n"
                f"   • Regalar recursos, naves, defensas\n"
                f"   • Agregar/remover administradores\n"
                f"   • Acceso a SISTEMA (logs, backup, GitHub)\n"
                f"   • Gestionar universos\n"
                f"   • Configurar guerra y mantenimiento\n"
            )
        else:
            permisos = (
                f"✅ <b>PERMISOS DE SOPORTE:</b>\n"
                f"   • Listar usuarios\n"
                f"   • Regalar recursos, naves, defensas\n"
                f"   • Modificar edificios e investigaciones\n"
                f"   • Enviar anuncios (noticias globales/por universo)\n"
                f"   • Ver estadisticas globales\n\n"
                f"❌ <b>NO podra:</b>\n"
                f"   • Acceder al menu SISTEMA\n"
                f"   • Agregar/remover administradores\n"
                f"   • Gestionar universos\n"
                f"   • Configurar guerra o mantenimiento\n"
            )

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"{rol_icono} <b>CONFIRMAR NUEVO {rol_nombre}</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"Usuario: <b>{username}</b>\n"
            f"🆔 ID: <code>{user_id}</code>\n"
            f"Rol seleccionado: {rol_icono} <b>{rol_nombre}</b>\n\n"
            f"{permisos}\n"
            f"¿Confirmas esta accion?\n\n"
            f"🌀 ──────────────── 🌀"
        )

        keyboard = [
            [
                InlineKeyboardButton("✅ SI, CONFIRMAR", callback_data="admin_confirmar_agregar"),
                InlineKeyboardButton("❌ NO, CANCELAR", callback_data="admin_gestionar_admins")
            ]
        ]

        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LOGING)

        return CONFIRMAR_ADMIN

    except Exception as e:
        logger.error(f"❌ [admin_usuarios] Error en seleccionar_rol_admin: {e}", exc_info=True)
        return ConversationHandler.END


async def confirmar_agregar_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """✅ Ejecuta la promocion a administrador con el rol seleccionado"""
    try:
        query = update.callback_query
        if not query:
            return ConversationHandler.END
        await safe_answer(query)

        admin_principal_id = query.from_user.id

        if not es_desarrollador(admin_principal_id):
            await enviar_menu_con_foto(
                update,
                "❌ <b>ACCESO DENEGADO</b>",
                [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_gestionar_admins")]],
                "HTML",
                IMAGEN_LOGING
            )
            return ConversationHandler.END

        user_id = context.user_data.get('admin_nuevo_user')
        rol = context.user_data.get('admin_nuevo_rol', 'soporte')

        if not user_id:
            await enviar_menu_con_foto(
                update,
                "❌ <b>Error</b>\n\nNo se encontro el usuario seleccionado.",
                [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_gestionar_admins")]],
                "HTML",
                IMAGEN_LOGING
            )
            return ConversationHandler.END

        usuario = obtener_usuario_global(user_id)
        if not isinstance(usuario, dict):
            usuario = {}
        username = usuario.get("username", f"Usuario {user_id}")

        if es_admin_global(user_id):
            await enviar_menu_con_foto(
                update,
                f"❌ <b>El usuario ya es administrador</b>\n\n{username}",
                [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_gestionar_admins")]],
                "HTML",
                IMAGEN_LOGING
            )
            return ConversationHandler.END

        ahora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        rol_nombre = "DESARROLLADOR" if rol == "desarrollador" else "SOPORTE"
        rol_icono = "👑" if rol == "desarrollador" else "🛡️"

        exito = agregar_admin_global(user_id, username, rol)

        if exito:
            mensaje_permisos = (
                f"📌 <b>TUS PERMISOS:</b>\n"
                f"   ✅ Gestion de usuarios\n"
                f"   ✅ Regalar recursos, naves, defensas\n"
                f"   ✅ Modificar edificios e investigaciones\n"
                f"   ✅ Enviar anuncios\n"
                f"   ✅ Ver logs y estadisticas\n"
            )
            if rol == "desarrollador":
                mensaje_permisos += (
                    f"   ✅ Agregar/remover administradores\n"
                    f"   ✅ Acceso a SISTEMA\n"
                    f"   ✅ Gestionar backups\n"
                    f"   ✅ Configurar guerra y mantenimiento\n"
                    f"   ✅ Subir a GitHub y clonar\n"
                    f"   ✅ Gestionar universos\n"
                )
            else:
                mensaje_permisos += (
                    f"\n❌ <b>NO PUEDES:</b>\n"
                    f"   • Acceder al menu SISTEMA\n"
                    f"   • Agregar/remover administradores\n"
                    f"   • Gestionar universos\n"
                    f"   • Configurar guerra o mantenimiento\n"
                )

            mensaje = (
                f"🌀 ──────────────── 🌀\n"
                f"{rol_icono} <b>{rol_nombre} AGREGADO</b>\n"
                f"🌀 ──────────────── 🌀\n\n"
                f"👤 Nuevo administrador: {username}\n"
                f"🆔 ID: <code>{user_id}</code>\n"
                f"{rol_icono} Rol: <b>{rol_nombre}</b>\n"
                f"👑 Agregado por: {obtener_username_display(admin_principal_id)}\n"
                f"📅 Fecha: {ahora}\n\n"
                f"🌀 ──────────────── 🌀"
            )

            try:
                await context.bot.send_message(
                    chat_id=user_id,
                    text=(
                        f"🌀 ──────────────── 🌀\n"
                        f"{rol_icono} <b>¡FELICIDADES!</b>\n"
                        f"🌀 ──────────────── 🌀\n\n"
                        f"Has sido promovido a <b>{rol_nombre}</b>.\n\n"
                        f"{mensaje_permisos}\n"
                        f"Promovido por: {obtener_username_display(admin_principal_id)}\n\n"
                        f"Usa /start para acceder al panel de administracion.\n\n"
                        f"🌀 ──────────────── 🌀"
                    ),
                    parse_mode="HTML"
                )
                logger.info(f"✅ Notificacion enviada a nuevo {rol_nombre} {user_id}")
            except Exception as e:
                logger.error(f"❌ Error notificando a nuevo admin {user_id}: {e}")

            logger.info(f"✅ {username} fue promovido a {rol_nombre} por {obtener_username_display(admin_principal_id)}")
        else:
            mensaje = "❌ <b>Error al guardar</b>\n\nNo se pudo agregar el administrador."

        keyboard = [[InlineKeyboardButton("◀️ VOLVER AL PANEL", callback_data="panel_admin")]]

        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LOGING)

        return ConversationHandler.END

    except Exception as e:
        logger.error(f"❌ [admin_usuarios] Error en confirmar_agregar_admin: {e}", exc_info=True)
        return ConversationHandler.END
    finally:
        # 🔒 FIX: limpieza garantizada del contexto
        for key in ['admin_nuevo_user', 'admin_nuevo_rol']:
            context.user_data.pop(key, None)


# ================= 🗑️ REMOVER ADMINISTRADOR =================

async def admin_remover_admin_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🗑️ Muestra lista de admins para remover"""
    try:
        query = update.callback_query
        if not query:
            return
        await safe_answer(query)

        admin_id = query.from_user.id

        if not es_desarrollador(admin_id):
            await enviar_menu_con_foto(
                update,
                "❌ <b>ACCESO DENEGADO</b>\n\n"
                "Solo los <b>DESARROLLADORES</b> pueden remover administradores.",
                [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_gestionar_admins")]],
                "HTML",
                IMAGEN_LOGING
            )
            return

        admins = cargar_admins_globales()
        if not isinstance(admins, list):
            admins = []
        admins_no_principal = [
            a for a in admins
            if isinstance(a, dict) and a.get("telegram_id") != ADMIN_USER_ID
        ]

        if not admins_no_principal:
            await enviar_menu_con_foto(
                update,
                "❌ <b>No hay administradores para remover</b>\n\n"
                "Solo existe el administrador principal.",
                [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_gestionar_admins")]],
                "HTML",
                IMAGEN_LOGING
            )
            return

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"🗑️ <b>REMOVER ADMIN GLOBAL</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"Selecciona el administrador a remover:\n\n"
        )

        keyboard = []
        for a in admins_no_principal:
            rol = a.get('rol', 'soporte')
            rol_icono = "👑" if rol == "desarrollador" else "🛡️"
            nombre = a.get('nombre', f"Usuario {a.get('telegram_id')}")
            keyboard.append([InlineKeyboardButton(
                f"{rol_icono} {nombre}",
                callback_data=f"admin_remover_admin_{a.get('telegram_id')}"
            )])

        keyboard.append([InlineKeyboardButton("◀️ CANCELAR", callback_data="admin_gestionar_admins")])

        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LOGING)

    except Exception as e:
        logger.error(f"❌ [admin_usuarios] Error en admin_remover_admin_menu: {e}", exc_info=True)


async def admin_remover_admin_ejecutar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """✅ Ejecuta la remocion de un admin"""
    try:
        query = update.callback_query
        if not query:
            return
        await safe_answer(query)

        # 🔒 FIX: parseo robusto
        try:
            admin_a_remover = int(query.data.split("_")[-1])
        except (IndexError, ValueError):
            logger.error(f"❌ [admin_usuarios] admin_remover_admin_ejecutar: data inválido {query.data}")
            return

        admin_actual = query.from_user.id

        if not es_desarrollador(admin_actual):
            await enviar_menu_con_foto(
                update,
                "❌ No autorizado.",
                [],
                "HTML",
                IMAGEN_LOGING
            )
            return

        usuario = obtener_usuario_global(admin_a_remover)
        if not isinstance(usuario, dict):
            usuario = {}
        nombre = usuario.get("username", f"Admin_{admin_a_remover}")

        if remover_admin_global(admin_a_remover):
            mensaje = f"✅ Administrador <b>{nombre}</b> removido correctamente."

            try:
                await context.bot.send_message(
                    chat_id=admin_a_remover,
                    text=(
                        f"🌀 ──────────────── 🌀\n"
                        f"⚠️ <b>HAS SIDO REMOVIDO</b>\n"
                        f"🌀 ──────────────── 🌀\n\n"
                        f"Has sido removido como administrador global.\n\n"
                        f"Ya no tienes acceso al panel de administracion.\n\n"
                        f"Removido por: {obtener_username_display(admin_actual)}\n\n"
                        f"🌀 ──────────────── 🌀"
                    ),
                    parse_mode="HTML"
                )
            except Exception as e:
                logger.error(f"❌ Error notificando a {admin_a_remover}: {e}")
        else:
            mensaje = "❌ Error al remover el administrador."

        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_gestionar_admins")]]

        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LOGING)

    except Exception as e:
        logger.error(f"❌ [admin_usuarios] Error en admin_remover_admin_ejecutar: {e}", exc_info=True)


# ================= 📋 USUARIOS PENDIENTES =================

async def admin_pendientes_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📋 Muestra lista de usuarios pendientes"""
    try:
        query = update.callback_query
        if not query:
            return
        await safe_answer(query)

        await enviar_menu_con_foto(
            update,
            f"🌀 ──────────────── 🌀\n"
            f"📋 <b>USUARIOS PENDIENTES</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"✅ No hay usuarios pendientes de autorizacion.\n"
            f"   (Todos los usuarios registrados entran automaticamente)\n\n"
            f"🌀 ──────────────── 🌀",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")]],
            "HTML",
            IMAGEN_LOGING
        )

    except Exception as e:
        logger.error(f"❌ [admin_usuarios] Error en admin_pendientes_handler: {e}", exc_info=True)


# ================= CONVERSATION HANDLERS =================

def obtener_conversation_handlers_admin_usuarios():
    """Retorna los ConversationHandlers para gestion de administradores"""
    try:
        agregar_admin_conv = ConversationHandler(
            entry_points=[CallbackQueryHandler(admin_agregar_admin_inicio, pattern="^admin_agregar_admin$")],
            states={
                SELECCIONAR_USUARIO_ADMIN: [
                    CallbackQueryHandler(seleccionar_usuario_admin, pattern="^admin_agregar_user_"),
                    CallbackQueryHandler(_cancelar_conv, pattern="^admin_gestionar_admins$"),
                ],
                SELECCIONAR_ROL_ADMIN: [
                    CallbackQueryHandler(seleccionar_rol_admin, pattern="^admin_rol_"),
                    CallbackQueryHandler(_cancelar_conv, pattern="^admin_gestionar_admins$"),
                ],
                CONFIRMAR_ADMIN: [
                    CallbackQueryHandler(confirmar_agregar_admin, pattern="^admin_confirmar_agregar$"),
                    CallbackQueryHandler(_cancelar_conv, pattern="^admin_gestionar_admins$"),
                ],
            },
            fallbacks=[
                CommandHandler("cancelar", _cancelar_conv),
                CallbackQueryHandler(_cancelar_conv, pattern="^admin_gestionar_admins$"),
            ],
            name="admin_agregar",
            persistent=False,
            allow_reentry=True,  # 🔒 FIX
        )

        return [agregar_admin_conv]
    except Exception as e:
        logger.error(f"❌ [admin_usuarios] Error creando ConversationHandlers: {e}", exc_info=True)
        return []


# ================= EXPORTAR =================

__all__ = [
    'admin_lista_usuarios',
    'admin_pendientes_handler',
    'admin_gestionar_admins_menu',
    'admin_agregar_admin_inicio',
    'admin_remover_admin_menu',
    'admin_remover_admin_ejecutar',
    'obtener_conversation_handlers_admin_usuarios',
    'es_desarrollador',
    'es_soporte',
    'obtener_rol_usuario',
    # Helpers
    'safe_answer',
]
