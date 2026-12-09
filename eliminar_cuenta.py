#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
🗑️ ELIMINAR CUENTA
- Permite al usuario borrar todos sus datos permanentemente.
- Elimina registro global y datos en todos los universos donde tenga cuenta.
- Confirmacion doble.
📸 MODIFICADO: Menús con imagen eliminar.jpg
🔧 CORREGIDO: Separadores ajustados a 20 caracteres
🔒 FIX: safe_answer() para evitar crashes por query expirado
🔒 FIX: imports con fallback (obtener_universos, eliminar_usuario_global)
🔒 FIX: lista ampliada de archivos (inventario, lunas, colas de luna, etc.)
🔒 FIX: galaxia.json con estructura anidada se maneja correctamente
🔒 FIX: mercado SQLite limpia más tablas
🔒 FIX: verificación anti-eliminación de admin
🔒 FIX: try/except global + allow_reentry=True
🔒 FIX: logger central (setup_module_logger)
"""

import os
import logging
from pathlib import Path
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.error import BadRequest
from telegram.ext import (
    ContextTypes, ConversationHandler, CallbackQueryHandler,
    MessageHandler, filters, CommandHandler
)

from log_config import setup_module_logger
logger = setup_module_logger(__name__)

from database import load_json, save_json, clear_current_universo

# ========== 🔒 IMPORTS CON FALLBACK ==========
from auth_system import (
    obtener_usuario_global,
    cerrar_sesion,
    enviar_menu_con_foto
)

# 🔒 FIX: imports con fallback
try:
    from auth_system import obtener_universos
except ImportError:
    def obtener_universos():
        """Fallback: intenta leer desde el archivo de universos."""
        try:
            from database import load_json
            return load_json("universos_global.json", [])
        except Exception:
            return []

try:
    from auth_system import eliminar_usuario_global
except ImportError:
    def eliminar_usuario_global(user_id):
        """Fallback: elimina el usuario de usuarios_global.json manualmente."""
        try:
            data = load_json("usuarios_global.json", {})
            if isinstance(data, dict) and str(user_id) in data:
                del data[str(user_id)]
                save_json("usuarios_global.json", data)
                logger.info(f"🗑️ Usuario global {user_id} eliminado (fallback)")
                return True
        except Exception as e:
            logger.error(f"❌ Error en eliminar_usuario_global fallback: {e}")
        return False

try:
    from auth_system import es_admin_global
except ImportError:
    def es_admin_global(user_id):
        return False


# ========== RUTA DE LA IMAGEN ==========
BASE_DIR = Path(__file__).resolve().parent
IMAGEN_ELIMINAR = os.path.join(BASE_DIR, "themas", "eliminar.jpg")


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
            logger.warning("⚠️ [eliminar_cuenta] Query expirado, ignorando answer()")
            return False
        elif "already answered" in s.lower() or "query is already" in s.lower():
            logger.debug("ℹ️ [eliminar_cuenta] Query ya respondido, ignorando answer()")
            return False
        logger.error(f"❌ [eliminar_cuenta] Error al responder query: {e}")
        return False
    except Exception as e:
        logger.error(f"❌ [eliminar_cuenta] Error inesperado al responder query: {e}")
        return False


# Estados del ConversationHandler
CONFIRMAR_PRIMERA, CONFIRMAR_SEGUNDA = range(2)

# ================= 📁 ARCHIVOS A LIMPIAR =================

# Lista de archivos (por universo) que contienen datos del usuario
ARCHIVOS_USUARIO = [
    "recursos.json",
    "minas.json",
    "edificios_usuario.json",
    "flota_usuario.json",
    "defensa_usuario.json",
    "defensas_usuario.json",         # 🔒 FIX: alias por si acaso
    "investigaciones.json",
    "estadisticas.json",
    "campos.json",
    "colas_edificios.json",
    "colas_flota.json",
    "colas_defensa.json",
    "oficiales.json",
    "puntos_guerra.json",
    "alianza_miembros.json",
    "alianza_solicitudes.json",
    "inventario.json",                # 🔒 FIX: cofres
    "lunas.json",                     # 🔒 FIX: lunas del usuario
    "flota_luna.json",                # 🔒 FIX: flota en lunas
    "defensa_luna.json",              # 🔒 FIX: defensas en lunas
    "colas_luna.json",                # 🔒 FIX: colas de luna
    "modulos_config.json",            # 🔒 FIX: si guarda estado por usuario (raro, pero por si acaso)
    "banco.json",
]

# Archivos que tienen estructura ANIDADA: data[uid][...] en vez de data[uid]
ARCHIVOS_ANIDADOS = [
    "galaxia.json",   # Estructura: {"usuarios": {uid: {...}}, "ocupados": {...}, "galaxias": {...}}
]

# Archivos globales (no por universo) que contienen datos de usuario
ARCHIVOS_GLOBALES = [
    "usuarios_global.json",
    "sesiones.json",
    "tickets.json",
    "reportes_bugs.json",
    "referidos_global.json",
    "notificaciones_global.json",     # 🔒 FIX
]


# ================= 🔧 FUNCIONES DE LIMPIEZA =================

def eliminar_usuario_de_archivo_universo(universo_id: int, user_id: int, archivo: str) -> bool:
    """Elimina la entrada del usuario de un archivo JSON en un universo especifico."""
    try:
        data = load_json(archivo, {}, universo_id=universo_id)
        if not isinstance(data, dict):
            return False
        if str(user_id) in data:
            del data[str(user_id)]
            save_json(archivo, data, universo_id=universo_id)
            logger.debug(f"🗑️ Eliminado {user_id} de {archivo} (universo {universo_id})")
            return True
    except Exception as e:
        logger.error(f"❌ Error eliminando {user_id} de {archivo} en universo {universo_id}: {e}")
    return False


def eliminar_usuario_de_archivo_anidado(universo_id: int, user_id: int, archivo: str) -> bool:
    """
    🔒 FIX: elimina la entrada del usuario de archivos con estructura anidada
    (ej: galaxia.json → data["usuarios"][uid]).
    También limpia `ocupados` si la coordenada era del usuario.
    """
    try:
        data = load_json(archivo, {}, universo_id=universo_id)
        if not isinstance(data, dict):
            return False

        modificado = False

        # Caso galaxia.json: {"usuarios": {uid: {...}}, "ocupados": {"g_s_o": uid}}
        if "usuarios" in data and isinstance(data["usuarios"], dict):
            if str(user_id) in data["usuarios"]:
                del data["usuarios"][str(user_id)]
                modificado = True

        # Limpiar ocupados si existe (para galaxia)
        if "ocupados" in data and isinstance(data["ocupados"], dict):
            # Eliminar entradas donde el valor sea user_id
            claves_a_borrar = [
                k for k, v in data["ocupados"].items()
                if v == user_id or str(v) == str(user_id)
            ]
            for k in claves_a_borrar:
                del data["ocupados"][k]
                modificado = True

        # Limpiar la estructura de galaxias → sistemas → órbitas
        if "galaxias" in data and isinstance(data["galaxias"], dict):
            for g_key, g_info in data["galaxias"].items():
                if not isinstance(g_info, dict):
                    continue
                sistemas = g_info.get("sistemas", {})
                if not isinstance(sistemas, dict):
                    continue
                for s_key, s_info in list(sistemas.items()):
                    if not isinstance(s_info, dict):
                        continue
                    for o_key, o_info in list(s_info.items()):
                        if isinstance(o_info, dict) and (
                            o_info.get("propietario") == user_id
                            or str(o_info.get("propietario")) == str(user_id)
                        ):
                            del sistemas[s_key][o_key]
                            modificado = True

        if modificado:
            save_json(archivo, data, universo_id=universo_id)
            logger.debug(f"🗑️ Eliminado {user_id} (anidado) de {archivo} (universo {universo_id})")
            return True
    except Exception as e:
        logger.error(f"❌ Error eliminando (anidado) {user_id} de {archivo} en universo {universo_id}: {e}")
    return False


def eliminar_usuario_de_archivo_global(archivo: str, user_id: int) -> bool:
    """Elimina la entrada del usuario de un archivo global (sin universo)."""
    try:
        data = load_json(archivo, {})
        if not isinstance(data, dict):
            return False
        if str(user_id) in data:
            del data[str(user_id)]
            save_json(archivo, data)
            logger.debug(f"🗑️ Eliminado {user_id} de {archivo} (global)")
            return True
    except Exception as e:
        logger.error(f"❌ Error eliminando {user_id} de archivo global {archivo}: {e}")
    return False


def eliminar_datos_mercado_sqlite(universo_id: int, user_id: int) -> int:
    """
    🔒 FIX: elimina los datos del usuario en la BD SQLite del mercado.
    Retorna el número de tablas afectadas.
    """
    tablas_afectadas = 0
    try:
        import sqlite3
        from mercado import get_db_path
        db_path = get_db_path(universo_id)
        if not os.path.exists(db_path):
            return 0

        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # user_offers: eliminar ofertas del usuario
        try:
            cursor.execute("DELETE FROM user_offers WHERE user_id = ?", (user_id,))
            if cursor.rowcount > 0:
                tablas_afectadas += 1
        except sqlite3.OperationalError:
            pass  # Tabla no existe

        # system_offers: no tiene user_id, no tocar
        # project_fund: no tiene user_id, no tocar

        conn.commit()
        conn.close()
    except Exception as e:
        logger.error(f"❌ Error eliminando datos de mercado para {user_id} en universo {universo_id}: {e}")

    return tablas_afectadas


def eliminar_datos_usuario(user_id: int) -> dict:
    """
    Elimina todos los datos del usuario en TODOS los universos.
    Retorna un diccionario con estadisticas:
        { 'universos_afectados': int, 'archivos_modificados': int }
    """
    resultados = {'universos_afectados': 0, 'archivos_modificados': 0}

    # 🔒 FIX: try/except global
    try:
        universos = obtener_universos()
        if not isinstance(universos, list):
            universos = []
    except Exception as e:
        logger.error(f"❌ Error obteniendo universos para eliminar datos: {e}")
        universos = []

    for u in universos:
        try:
            uid = u.get('id') if isinstance(u, dict) else u
            if uid is None:
                continue
            uid = int(uid)

            # Verificar si el usuario tiene cuenta en este universo
            usuarios_universo = load_json("usuarios.json", {}, universo_id=uid)
            if not isinstance(usuarios_universo, dict) or str(user_id) not in usuarios_universo:
                continue

            resultados['universos_afectados'] += 1

            # Archivos normales (data[uid] = {...})
            for archivo in ARCHIVOS_USUARIO:
                if eliminar_usuario_de_archivo_universo(uid, user_id, archivo):
                    resultados['archivos_modificados'] += 1

            # Archivos con estructura anidada (galaxia.json)
            for archivo in ARCHIVOS_ANIDADOS:
                if eliminar_usuario_de_archivo_anidado(uid, user_id, archivo):
                    resultados['archivos_modificados'] += 1

            # 🔒 FIX: mercado SQLite (con mejor manejo)
            tablas_afectadas = eliminar_datos_mercado_sqlite(uid, user_id)
            resultados['archivos_modificados'] += tablas_afectadas

        except Exception as e:
            logger.error(f"❌ Error eliminando datos de {user_id} en universo {uid}: {e}")
            continue

    # 🔒 FIX: archivos globales
    for archivo in ARCHIVOS_GLOBALES:
        if eliminar_usuario_de_archivo_global(archivo, user_id):
            resultados['archivos_modificados'] += 1

    # 🔒 FIX: eliminar usuario global con try/except
    try:
        eliminar_usuario_global(user_id)
    except Exception as e:
        logger.error(f"❌ Error eliminando usuario global {user_id}: {e}")

    logger.info(
        f"🗑️ Cuenta eliminada: user_id={user_id}, "
        f"universos={resultados['universos_afectados']}, "
        f"archivos={resultados['archivos_modificados']}"
    )
    return resultados


# ================= HANDLERS =================

async def eliminar_cuenta_inicio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Muestra la primera pantalla de confirmacion."""
    query = update.callback_query
    if not query:
        return ConversationHandler.END
    await safe_answer(query)

    user_id = query.from_user.id

    # 🔒 FIX: verificación anti-eliminación de admin
    try:
        if es_admin_global(user_id):
            await enviar_menu_con_foto(
                update,
                "🚫 <b>ACCIÓN NO PERMITIDA</b>\n\n"
                "No puedes eliminar tu cuenta desde aquí mientras tengas rol de administrador global.\n\n"
                "Si realmente deseas eliminar tu cuenta, contacta al equipo técnico.\n\n"
                "🌀 ──────────────── 🌀",
                [[InlineKeyboardButton("◀️ VOLVER", callback_data="cuenta_menu")]],
                "HTML",
                IMAGEN_ELIMINAR
            )
            return ConversationHandler.END
    except Exception as e:
        logger.warning(f"⚠️ No se pudo verificar es_admin_global para {user_id}: {e}")

    texto = (
        f"🌀 ──────────────── 🌀\n"
        f"🗑️ <b>ELIMINAR CUENTA PERMANENTEMENTE</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"⚠️ <b>¡ATENCION! Esta accion es IRREVERSIBLE.</b>\n\n"
        f"Se eliminaran TODOS tus datos:\n\n"
        f"• Recursos (Metal, Cristal, Deuterio, NXT-20, Materia Oscura)\n"
        f"• Edificios y Minas (todos los niveles)\n"
        f"• Flota y Defensas\n"
        f"• Investigaciones completadas\n"
        f"• Puntuacion y estadisticas de combate\n"
        f"• Pertenencia a alianzas\n"
        f"• Misiones activas y flotas en vuelo\n"
        f"• Datos bancarios (inversiones, WAR Points, etc.)\n"
        f"• Tickets de soporte abiertos\n"
        f"• Reportes de bugs enviados\n"
        f"• Historial de referidos\n"
        f"• Cofres y lunas (si tienes)\n\n"
        f"Tambien se eliminara tu cuenta de acceso, por lo que <b>no podras iniciar sesion nuevamente</b> a menos que te registres otra vez.\n\n"
        f"¿Estas absolutamente seguro de que deseas eliminar tu cuenta?\n\n"
        f"🌀 ──────────────── 🌀"
    )
    keyboard = [
        [InlineKeyboardButton("✅ SI, QUIERO ELIMINARLA", callback_data="eliminar_cuenta_confirmar")],
        [InlineKeyboardButton("❌ NO, CANCELAR", callback_data="cancelar_eliminacion")]
    ]
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", IMAGEN_ELIMINAR)
    return CONFIRMAR_PRIMERA


async def eliminar_cuenta_confirmar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Segunda confirmacion: pedir que escriba 'ELIMINAR'."""
    query = update.callback_query
    if not query:
        return ConversationHandler.END
    await safe_answer(query)

    texto = (
        f"🌀 ──────────────── 🌀\n"
        f"⚠️ <b>ULTIMA ADVERTENCIA</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"Escribe <b>ELIMINAR</b> (en mayusculas) para confirmar la eliminacion definitiva de tu cuenta.\n\n"
        f"Esta accion no se puede deshacer.\n\n"
        f"<i>Escribe /cancelar para volver.</i>\n\n"
        f"🌀 ──────────────── 🌀"
    )
    keyboard = [[InlineKeyboardButton("❌ CANCELAR", callback_data="cancelar_eliminacion")]]
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", IMAGEN_ELIMINAR)
    return CONFIRMAR_SEGUNDA


async def eliminar_cuenta_ejecutar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Ejecuta la eliminacion despues de escribir 'ELIMINAR'."""
    if not update.message or not update.message.text:
        return CONFIRMAR_SEGUNDA

    texto = update.message.text.strip()
    if texto != "ELIMINAR":
        await update.message.reply_text(
            "❌ Confirmacion incorrecta. Operacion cancelada.\n\n"
            "Escribe exactamente 'ELIMINAR' para borrar tu cuenta."
        )
        return CONFIRMAR_SEGUNDA

    user_id = update.effective_user.id
    username = update.effective_user.first_name or f"Usuario_{user_id}"

    usuario_global = obtener_usuario_global(user_id)
    if not isinstance(usuario_global, dict):
        usuario_global = {}
    username_global = usuario_global.get("username", username)

    resultado = eliminar_datos_usuario(user_id)

    # 🔒 FIX: try/except en cleanup final
    try:
        cerrar_sesion(user_id)
    except Exception as e:
        logger.error(f"❌ Error cerrando sesión de {user_id}: {e}")
    context.user_data.clear()
    try:
        clear_current_universo()
    except Exception as e:
        logger.error(f"❌ Error limpiando universo de {user_id}: {e}")

    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"✅ <b>CUENTA ELIMINADA PERMANENTEMENTE</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"👤 Usuario: @{username_global}\n"
        f"🆔 ID: <code>{user_id}</code>\n\n"
        f"📊 <b>RESUMEN DE ELIMINACION:</b>\n"
        f"   🌌 Universos afectados: {resultado['universos_afectados']}\n"
        f"   📁 Archivos modificados: {resultado['archivos_modificados']}\n\n"
        f"Todos tus datos han sido borrados de forma segura.\n\n"
        f"Si deseas volver a jugar, puedes registrarte nuevamente con /start.\n\n"
        f"🌀 ──────────────── 🌀"
    )
    keyboard = [[InlineKeyboardButton("🌍 IR AL INICIO", callback_data="start")]]
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_ELIMINAR)
    return ConversationHandler.END


async def cancelar_eliminacion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Cancela la eliminacion y vuelve al menu de cuenta."""
    if update.callback_query:
        await safe_answer(update.callback_query)
        await enviar_menu_con_foto(
            update,
            "✅ Operacion cancelada. Tu cuenta sigue intacta.",
            [[InlineKeyboardButton("◀️ VOLVER A MI CUENTA", callback_data="cuenta_menu")]],
            "HTML",
            IMAGEN_ELIMINAR
        )
    elif update.message:
        await update.message.reply_text(
            "✅ Operacion cancelada. Tu cuenta sigue intacta.",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("◀️ VOLVER A MI CUENTA", callback_data="cuenta_menu")
            ]])
        )
    return ConversationHandler.END


# ================= CONVERSATION HANDLER =================

def obtener_conversation_handlers_eliminar_cuenta():
    eliminar_conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(eliminar_cuenta_inicio, pattern="^eliminar_cuenta$")],
        states={
            CONFIRMAR_PRIMERA: [
                CallbackQueryHandler(eliminar_cuenta_confirmar, pattern="^eliminar_cuenta_confirmar$"),
                CallbackQueryHandler(cancelar_eliminacion, pattern="^cancelar_eliminacion$"),
            ],
            CONFIRMAR_SEGUNDA: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, eliminar_cuenta_ejecutar),
                CallbackQueryHandler(cancelar_eliminacion, pattern="^cancelar_eliminacion$"),
            ],
        },
        fallbacks=[
            CommandHandler("cancelar", cancelar_eliminacion),
            CallbackQueryHandler(cancelar_eliminacion, pattern="^cancelar_eliminacion$"),
        ],
        name="eliminar_cuenta",
        persistent=False,
        allow_reentry=True,   # 🔒 FIX
    )
    return [eliminar_conv]


# ================= EXPORTAR =================

__all__ = [
    'obtener_conversation_handlers_eliminar_cuenta',
    'eliminar_datos_usuario',
    'safe_answer',
]
