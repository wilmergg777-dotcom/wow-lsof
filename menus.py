#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
🎮 MENÚS DEL JUEGO - ULTIMATE XNOVA
- Menú principal con verificación de mantenimiento
- SOLO ADMINISTRADORES pueden acceder cuando hay mantenimiento
- Colas visibles de edificios, flota, defensas e investigaciones
- Cambiar Universo movido a MI CUENTA
- 👥 SISTEMA DE REFERIDOS integrado
- 🔧 MOP - Mercado Negro y Comerciante
- 📢 SISTEMA DE NOTICIAS integrado (IGUAL QUE LOGIN)
- 🐞 SISTEMA DE REPORTES DE BUGS
- 🗑️ SISTEMA DE ELIMINACIÓN DE CUENTA
- 👑 SISTEMA VIP integrado
- 🌍 SISTEMA DE RAZAS Y FACCIONES
- 📋 SISTEMA DE MISIONES DIARIAS Y SEMANALES
- 🌌 SISTEMA DE GALAXIAS (ACTUALIZADO: 500 sistemas, 16 órbitas fijas, órbita 16 para expediciones)
- 🌙 SISTEMA DE LUNAS INTEGRADO: botón en menú principal y visualización en mapa galáctico
- 🪤 SIMULADOR DE BATALLAS: botón en el menú de misiones (con verificación de módulo)
- ✅ ESPIONAJE: Ahora se activa contextualmente desde misiones.py (NO botón dedicado)
- ✅ RECOLECTOR DE ESCOMBROS: Ahora se activa contextualmente desde misiones.py (NO botón dedicado)
- ✅ EXTRACCIÓN DE MO: Ahora se activa contextualmente desde misiones.py (NO botón dedicado)
- 🎰 SISTEMA DE RIFAS: botón en MI CUENTA y en panel de admin
- 🛠️ GESTIÓN DE MÓDULOS: activar/desactivar botones por universo (solo desarrolladores)
- 🏆 SISTEMA DE PUNTUACIÓN: ranking global y salón estructura
- ⚔️ PASE DE BATALLA: botón en MI CUENTA (gestionable con sistema de módulos)
- 🔒 VERIFICACIÓN DE UNIVERSO ACTIVO: bloquea acceso a universos desactivados (excepto admins)
- 🆕 SISTEMA DE GUERRA AVANZADA: botón con candado (desactivado por defecto) - sustituye al WAR clásico
- 🎁 INVENTARIO DE COFRES: botón en MI CUENTA con selector interactivo (+ y -) para abrir cofres
- ✏️ CAMBIO DE NOMBRE DE USUARIO: botón en MI CUENTA con conversación de 2 pasos
- 📸 MODIFICADO: Todos los menús muestran imagen personalizada (asignación por submenú)
- 🔧 CORREGIDO: Separadores ajustados a 20 caracteres (emoji y línea larga)
🔒 FIX: safe_answer envuelve query.answer() para evitar crash por "Query is too old"
🔒 FIX: recibir_busqueda_manual define universo_id correctamente
🔒 FIX: cancelar_galaxia ya no duplica answer() ni edit_message_text()
🔒 FIX: _safe_edit_menus() reemplaza a query.edit_message_text() directo (cae a edit_message_caption)
🔒 FIX: menu_principal except usa _safe_edit_menus en vez de send_func
🔒 FIX: menu_cuenta_principal/menu_mis_datos/menu_estadisticas_completas no crashean al reportar error
🔒 FIX: menu_galaxia usa enviar_menu_con_foto también cuando viene de mensaje
🔒 FIX: galaxia_selector_handler usa _safe_edit_menus
🔒 FIX: guards `if not query: return` en handlers de callback
🔒 FIX: obtener_total_usuarios except simplificado

🔒 FIX NUEVO: 🎲 imagen del menú principal ahora es aleatoria POR USUARIO y PERMANENTE.
                - Se asigna UNA sola vez por usuario (por universo).
                - Se guarda en imagenes_menu.json.
                - Solo aplica al MENÚ PRINCIPAL. Los submenús (MOP, CUENTA, GALAXIA,
                  EDIFICIO, FLOTA, MISIONES) mantienen sus imágenes fijas.
🔒 FIX NUEVO: corregido "⚠️ ⚠️ UNIVERSO EN MANTENIMIENTO ⚠️" (doble emoji) y la
                indentación rara de 3 espacios en el mensaje de mantenimiento.
🔒 FIX NUEVO: cancelar_galaxia ya no hace doble answer() sobre el mismo query.
🔒 FIX NUEVO: fallback de obtener_coordenadas_usuario usa "orbita" (no "planeta").
"""

import os
import random
from pathlib import Path
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, ConversationHandler, CommandHandler, MessageHandler, filters, CallbackQueryHandler
from telegram.error import BadRequest

from config import VERSION
from database import load_json, save_json, set_current_universo, get_current_universo, clear_current_universo
from utils import abreviar_numero, barra_progreso_3c, formatear_tiempo_corto

# ========== IMPORTAR FUNCIÓN AUXILIAR DE AUTH_SYSTEM ==========
from auth_system import enviar_menu_con_foto

# ========== RUTAS DE IMÁGENES ==========
BASE_DIR = Path(__file__).resolve().parent
IMAGENES_DIR = os.path.join(BASE_DIR, "themas")
IMAGEN_MENUSS = os.path.join(IMAGENES_DIR, "menuss.jpg")
IMAGEN_MOP = os.path.join(IMAGENES_DIR, "mop.jpg")
IMAGEN_EDIFICIO = os.path.join(IMAGENES_DIR, "edificio.jpg")
IMAGEN_GALAXIAS = os.path.join(IMAGENES_DIR, "galaxias.jpg")
IMAGEN_CUENTA = os.path.join(IMAGENES_DIR, "cuenta.jpg")
IMAGEN_FLOTA = os.path.join(IMAGENES_DIR, "flota.jpg")
IMAGEN_MICIONES = os.path.join(IMAGENES_DIR, "miciones.jpg")

# ========== 🎲 IMÁGENES ALEATORIAS DEL MENÚ PRINCIPAL (POR USUARIO, PERMANENTE) ==========
# Solo el MENÚ PRINCIPAL usará una de estas imágenes, asignada al azar UNA vez
# por usuario y guardada de forma permanente en imagenes_menu.json.
# Los submenús (MOP, CUENTA, GALAXIA, EDIFICIO, FLOTA, MISIONES) NO se ven afectados.
IMAGENES_MENU_PRINCIPAL = [
    "m.jpg", "m1.jpg", "m2.jpg", "m3.jpg", "m4.jpg",
    "m5.jpg", "m6.jpg", "m7.jpg", "m8.jpg", "m9.jpg",
    "m10.jpg", "m11.jpg", "m12.jpg", "m13.jpg", "m14.jpg",
    "m15.jpg",
]
ARCHIVO_IMAGENES_MENU = "imagenes_menu.json"

# ========== IMPORTAR INVENTARIO (COFRES) ==========
from inventario import (
    mostrar_inventario_texto,
    obtener_inventario_usuario,
    ORDEN_RAREZA,
    EMOJI_COFRE,
    abrir_multiples_cofres,
    TIPOS_COFRE
)

# ========== IMPORTAR VIP ==========
from vip import es_vip_activo, obtener_nivel_vip

# ========== IMPORTAR GALAXIA ==========
from galaxia import (
    inicializar_planeta_principal,
    obtener_planeta_principal,
    obtener_galaxias_activas,
    obtener_info_orbita,
    colonizar_planeta,
    SISTEMAS_POR_GALAXIA,
    ORBITAS_POR_SISTEMA
)

# ========== IMPORTAR LUNAS ==========
try:
    from luna import obtener_lunas_usuario, obtener_luna_por_coordenadas
    LUNA_DISPONIBLE = True
except ImportError:
    LUNA_DISPONIBLE = False
    def obtener_lunas_usuario(*args, **kwargs):
        return []
    def obtener_luna_por_coordenadas(*args, **kwargs):
        return None

# ========== IMPORTAR GESTIÓN DE MÓDULOS ==========
from modulos_config import esta_activo, MODULOS_DISPONIBLES

# ========== 🆕 IMPORTAR SISTEMA DE GUERRA AVANZADA ==========
try:
    from guerra import war_menu
    GUERRA_AVANZADA_DISPONIBLE = True
except ImportError:
    GUERRA_AVANZADA_DISPONIBLE = False
    async def war_menu(update, context):
        pass

# Archivos
RECURSOS_FILE = "recursos.json"
GALAXIA_FILE = "galaxia.json"
MINAS_FILE = "minas.json"
EDIFICIOS_USUARIO_FILE = "edificios_usuario.json"
CAMPOS_FILE = "campos.json"
COLAS_EDIFICIOS_FILE = "colas_edificios.json"
COLAS_FLOTA_FILE = "colas_flota.json"
COLAS_DEFENSA_FILE = "colas_defensa.json"
INVESTIGACIONES_FILE = "investigaciones.json"
ESTADISTICAS_FILE = "estadisticas.json"

# Logger
import logging
logger = logging.getLogger(__name__)

# ================= 🎲 HELPER: IMAGEN PERMANENTE DEL MENÚ PRINCIPAL =================

def _obtener_imagen_menu_principal(user_id: int, universo_id: int = None) -> str:
    """
    🎲 Devuelve la imagen PERMANENTE del menú principal para un usuario.

    Comportamiento:
    - La primera vez que un usuario entra al menú principal, se le asigna una
      imagen aleatoria de IMAGENES_MENU_PRINCIPAL y se guarda en imagenes_menu.json.
    - Las siguientes veces, siempre recibe la MISMA imagen.
    - Si la imagen asignada ya no existe en disco, se le asigna otra nueva.
    - Si no hay ninguna imagen disponible en disco, cae a IMAGEN_MENUSS.

    IMPORTANTE: Solo aplica al MENÚ PRINCIPAL. Los submenús siguen usando
    sus imágenes fijas (IMAGEN_MOP, IMAGEN_CUENTA, IMAGEN_GALAXIAS, etc.).
    """
    if universo_id is None:
        universo_id = get_current_universo()

    # Filtrar solo las imágenes que existen realmente en disco
    disponibles = [
        img for img in IMAGENES_MENU_PRINCIPAL
        if os.path.isfile(os.path.join(IMAGENES_DIR, img))
    ]

    if not disponibles:
        logger.warning("⚠️ [menus] No hay imágenes del menú principal en disco. Usando menuss.jpg")
        return IMAGEN_MENUSS

    user_id_str = str(user_id)
    data = load_json(ARCHIVO_IMAGENES_MENU, {}, universo_id=universo_id)
    if not isinstance(data, dict):
        data = {}

    # ¿Ya tiene una imagen asignada y sigue existiendo?
    imagen_guardada = data.get(user_id_str)
    if imagen_guardada and imagen_guardada in disponibles:
        return os.path.join(IMAGENES_DIR, imagen_guardada)

    # Primera vez (o imagen ya no existe) → sortear y guardar
    elegida = random.choice(disponibles)
    data[user_id_str] = elegida
    save_json(ARCHIVO_IMAGENES_MENU, data, universo_id=universo_id)
    logger.info(f"🎲 [menus] Imagen del menú principal asignada a {user_id_str}: {elegida}")
    return os.path.join(IMAGENES_DIR, elegida)

# ================= HELPER SEGURO PARA ANSWER =================

async def safe_answer(query, text=None, show_alert=False):
    """Responde el callback_query de forma segura (evita crash por 'Query is too old').
    🔒 FIX: envuelve query.answer() en try/except para capturar BadRequest
    cuando el query ya expiró o ya fue respondido previamente."""
    if not query:
        return False
    try:
        await query.answer(text, show_alert=show_alert)
        return True
    except BadRequest as e:
        s = str(e)
        if "Query is too old" in s or "query id is invalid" in s or "query is too old" in s.lower():
            logger.warning("⚠️ [menus] Query expirado, ignorando answer()")
            return False
        elif "already answered" in s.lower() or "query is already" in s.lower():
            logger.debug("ℹ️ [menus] Query ya respondido, ignorando answer()")
            return False
        else:
            logger.error(f"❌ [menus] Error al responder query: {e}")
            return False
    except Exception as e:
        logger.error(f"❌ [menus] Error inesperado al responder query: {e}")
        return False

# ================= 🔒 HELPER: EDICIÓN SEGURA (TEXTO O CAPTION) =================

async def _safe_edit_menus(query, text=None, **kwargs):
    """
    🔒 FIX: edita un mensaje de forma segura.
    - Si el mensaje tiene TEXTO → usa edit_message_text.
    - Si el mensaje tiene FOTO/CAPTION → cae a edit_message_caption.
    - Ignora "Message is not modified".
    - Ignora si el query ya expiró (BadRequest por query too old al obtener el mensaje).
    """
    if not query:
        return None
    try:
        return await query.edit_message_text(text=text, **kwargs)
    except BadRequest as e:
        s = str(e).lower()
        if "no text in the message to edit" in s:
            # El mensaje tiene foto → editar el caption
            cap_kwargs = {}
            for k in ("parse_mode", "reply_markup", "disable_notification"):
                if k in kwargs and kwargs[k] is not None:
                    cap_kwargs[k] = kwargs[k]
            try:
                return await query.edit_message_caption(caption=text, **cap_kwargs)
            except BadRequest as e2:
                s2 = str(e2).lower()
                if "message is not modified" in s2:
                    logger.debug("ℹ️ [menus] Mensaje sin cambios (caption).")
                    return None
                elif "query is too old" in s2 or "query id is invalid" in s2:
                    logger.warning("⚠️ [menus] Query expirado al editar caption.")
                    return None
                else:
                    logger.error(f"❌ [menus] Error editando caption: {e2}")
                    return None
        elif "message is not modified" in s:
            logger.debug("ℹ️ [menus] Mensaje sin cambios, no se editó.")
            return None
        elif "query is too old" in s or "query id is invalid" in s:
            logger.warning("⚠️ [menus] Query expirado al editar, ignorando.")
            return None
        else:
            logger.error(f"❌ [menus] Error editando mensaje: {e}")
            return None
    except Exception as e:
        logger.error(f"❌ [menus] Error inesperado al editar: {e}")
        return None

# ================= ESTADOS PARA CAMBIO DE CONTRASEÑA =================
CAMBIAR_CONTRASENA_ACTUAL = 30
CAMBIAR_CONTRASENA_NUEVA = 31
CAMBIAR_CONTRASENA_CONFIRMAR = 32

# ================= ESTADOS PARA CAMBIO DE NOMBRE =================
CAMBIAR_NOMBRE_NUEVO = 40
CAMBIAR_NOMBRE_CONFIRMAR = 41

# ================= FUNCIONES DE VERIFICACIÓN DE MANTENIMIENTO Y ESTADO =================

def verificar_mantenimiento_universo(universo_id: int) -> tuple:
    try:
        from mantenimiento import universo_en_mantenimiento
        return universo_en_mantenimiento(universo_id)
    except ImportError:
        return False, ""

async def verificar_acceso_por_mantenimiento(update: Update, context: ContextTypes.DEFAULT_TYPE, universo_id: int) -> bool:
    """
    🔒 Verifica si el usuario puede acceder al universo.
    - Bloquea si el universo está desactivado (activo: False) - EXCEPTO ADMINISTRADORES
    - Bloquea si el universo está en mantenimiento (solo admins pasan)
    - Los administradores siempre pueden acceder
    """
    from auth_system import es_admin_global, cerrar_sesion, obtener_universo, clear_current_universo

    user_id = update.effective_user.id
    en_mantenimiento, mensaje = verificar_mantenimiento_universo(universo_id)

    # Obtener información del universo
    universo_info = obtener_universo(universo_id)
    if not universo_info:
        logger.warning(f"⚠️ Universo {universo_id} no encontrado")
        return True

    # ===== VERIFICAR SI EL UNIVERSO ESTÁ ACTIVO =====
    if not universo_info.get("activo", True):
        # 🔥 PRIMERO: Verificar si es administrador (los admins SIEMPRE pasan)
        es_admin = es_admin_global(user_id)
        if es_admin:
            logger.info(f"👑 Admin {user_id} accediendo a universo {universo_id} DESACTIVADO")
            nombre_universo = universo_info.get("nombre", f"Universo {universo_id}")
            texto_advertencia = (
                f"⚠️ <b>UNIVERSO DESACTIVADO</b>\n\n"
                f"🌌 <b>{nombre_universo}</b>\n\n"
                f"Este universo está actualmente <b>DESACTIVADO</b>.\n"
                f"Los usuarios normales no pueden acceder.\n\n"
                f"<i>Estás accediendo como ADMINISTRADOR.</i>\n"
                f"<i>Puedes reactivarlo desde: Sistema → Gestionar universos → Activar/Desactivar</i>"
            )
            if update.callback_query:
                await safe_answer(update.callback_query, "⚠️ Universo desactivado - Acceso como Admin", show_alert=True)
                # 🔒 FIX: usar _safe_edit_menus para no crashear con foto
                await _safe_edit_menus(
                    update.callback_query,
                    text=texto_advertencia,
                    parse_mode="HTML",
                    reply_markup=InlineKeyboardMarkup([[
                        InlineKeyboardButton("🛠️ IR AL PANEL ADMIN", callback_data="panel_admin")
                    ]])
                )
            else:
                await update.message.reply_text(texto_advertencia, parse_mode="HTML")
            return True

        # Si no es admin, bloquear
        logger.warning(f"⛔ BLOQUEO: Usuario normal {user_id} intentó acceder a universo {universo_id} DESACTIVADO")
        context.user_data.clear()
        try:
            cerrar_sesion(user_id)
        except Exception:
            pass
        clear_current_universo()

        nombre_universo = universo_info.get("nombre", f"Universo {universo_id}")

        texto_bloqueo = (
            f"🌀 ──────────────── 🌀\n"
            f"🔒 <b>UNIVERSO CERRADO</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 <b>{nombre_universo}</b>\n\n"
            f"⚠️ Este universo está actualmente <b>CERRADO</b>.\n"
            f"No se puede acceder a él en este momento.\n\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"📌 <b>MOTIVO:</b> El administrador ha desactivado el universo.\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
            f"<i>Por favor, selecciona otro universo disponible.</i>\n\n"
            f"🌀 ──────────────── 🌀"
        )
        keyboard = [[InlineKeyboardButton("🌍 VOLVER AL INICIO", callback_data="start")]]

        try:
            if update.callback_query:
                await safe_answer(update.callback_query, "🔒 Acceso denegado - Universo cerrado", show_alert=True)
                # 🔒 FIX: _safe_edit_menus
                await _safe_edit_menus(
                    update.callback_query,
                    text=texto_bloqueo,
                    reply_markup=InlineKeyboardMarkup(keyboard),
                    parse_mode="HTML"
                )
            elif update.message:
                await update.message.reply_text(text=texto_bloqueo, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")
        except Exception as e:
            logger.error(f"Error enviando mensaje de bloqueo: {e}")

        return False

    # Si el universo está activo, verificar mantenimiento
    if not en_mantenimiento:
        return True

    es_admin = es_admin_global(user_id)
    if es_admin:
        logger.info(f"👑 Admin {user_id} accediendo a universo {universo_id} EN MANTENIMIENTO")
        # 🔥 Mensaje limpio SIN instrucciones internas
        texto_advertencia = (
            f"⚠️ <b>UNIVERSO EN MANTENIMIENTO</b>\n\n"
            f"{mensaje}\n\n"
        )
        if update.callback_query:
            await safe_answer(update.callback_query, "⚠️ Universo en mantenimiento - Acceso como Admin", show_alert=True)
            # 🔒 FIX: _safe_edit_menus
            await _safe_edit_menus(
                update.callback_query,
                text=texto_advertencia,
                parse_mode="HTML"
            )
        else:
            await update.message.reply_text(texto_advertencia, parse_mode="HTML")
        return True

    # Si está en mantenimiento y no es admin, bloquear
    logger.warning(f"⛔ BLOQUEO: Usuario normal {user_id} intentó acceder a universo {universo_id} en mantenimiento")
    context.user_data.clear()
    try:
        cerrar_sesion(user_id)
    except Exception:
        pass
    clear_current_universo()

    nombre_universo = universo_info.get("nombre", f"Universo {universo_id}")

    texto_bloqueo = (
        f"🌀 ──────────────── 🌀\n"
        f"🔧 <b>UNIVERSO EN MANTENIMIENTO</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"{mensaje if mensaje else 'El universo está en mantenimiento.'}\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🌌 <b>UNIVERSO AFECTADO:</b> {nombre_universo}\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"<i>No tienes permiso para acceder durante el mantenimiento.</i>\n"
        f"<i>Espera hasta que el administrador reactive el universo.</i>\n\n"
        f"🌀 ──────────────── 🌀"
    )
    keyboard = [[InlineKeyboardButton("🌍 VOLVER AL INICIO", callback_data="start")]]

    try:
        if update.callback_query:
            await safe_answer(update.callback_query, "⛔ Acceso denegado por mantenimiento", show_alert=True)
            # 🔒 FIX: _safe_edit_menus
            await _safe_edit_menus(
                update.callback_query,
                text=texto_bloqueo,
                reply_markup=InlineKeyboardMarkup(keyboard),
                parse_mode="HTML"
            )
        elif update.message:
            await update.message.reply_text(text=texto_bloqueo, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")
    except Exception as e:
        logger.error(f"Error enviando mensaje de bloqueo: {e}")

    return False

# ================= FUNCIONES BÁSICAS (CORREGIDAS) =================

def obtener_coordenadas_usuario(user_id: int, universo_id: int = None) -> dict:
    """Obtiene las coordenadas del planeta principal del usuario usando el nuevo sistema de galaxias."""
    if universo_id is None:
        universo_id = get_current_universo()
    try:
        from galaxia import obtener_planeta_principal, inicializar_planeta_principal
        from auth_system import obtener_usuario_global
        planeta = obtener_planeta_principal(user_id, universo_id)
        if planeta:
            return planeta["coordenadas"]
        else:
            # Usuario nuevo, asignar primer planeta
            usuario_global = obtener_usuario_global(user_id)
            username = usuario_global.get("username", f"Usuario_{user_id}")
            coords = inicializar_planeta_principal(user_id, username, universo_id)
            if coords:
                return coords["coordenadas"]
            else:
                # Fallback: coordenadas por defecto
                return {"galaxia": 1, "sistema": 1, "orbita": 1}
    except ImportError:
        # 🔒 FIX: usar "orbita" (no "planeta"), consistente con el resto del proyecto
        return {"galaxia": 1, "sistema": random.randint(1, 100), "orbita": random.randint(1, 15)}

def obtener_recursos_usuario(user_id: int, universo_id: int = None) -> dict:
    if universo_id is None:
        universo_id = get_current_universo()
    recursos_data = load_json(RECURSOS_FILE, {}, universo_id=universo_id)
    if not isinstance(recursos_data, dict):
        recursos_data = {}
    return recursos_data.get(str(user_id), {"metal": 800, "cristal": 500, "deuterio": 0, "nxt20": 0, "energia": 0, "materia_oscura": 0})

def obtener_total_usuarios(universo_id: int = None) -> int:
    """
    Obtiene el total de usuarios registrados en el universo.
    🔥 AHORA usa el caché de puntuación para mantener consistencia con el ranking.
    """
    if universo_id is None:
        universo_id = get_current_universo()

    try:
        # Usar el caché de puntuación (consistente con el ranking)
        from puntuacion import obtener_ranking_cache
        ranking, _ = obtener_ranking_cache(universo_id)
        return max(1, len(ranking))
    except Exception as e:
        # 🔒 FIX: except simplificado (Exception ya cubre ImportError)
        logger.warning(f"⚠️ Error obteniendo ranking desde caché en obtener_total_usuarios: {e}, usando fallback")
        # Fallback: leer desde galaxia.json
        galaxia_data = load_json(GALAXIA_FILE, {}, universo_id=universo_id)
        if not isinstance(galaxia_data, dict):
            return 1
        return max(1, len(galaxia_data.get("usuarios", {})))

def obtener_nombre_universo(universo_id: int) -> str:
    try:
        from auth_system import obtener_universo
        universo = obtener_universo(universo_id)
        if universo:
            return universo.get("nombre", f"Universo {universo_id}")
    except Exception:
        pass
    return f"Universo {universo_id}"

def obtener_campos_usuario(user_id: int, universo_id: int = None) -> dict:
    if universo_id is None:
        universo_id = get_current_universo()
    campos_data = load_json(CAMPOS_FILE, {}, universo_id=universo_id)
    if not isinstance(campos_data, dict):
        campos_data = {}
    return campos_data.get(str(user_id), {"total": 163, "usados": 0, "adicionales": 0})

def calcular_campos_usados(user_id: int, universo_id: int = None) -> int:
    if universo_id is None:
        universo_id = get_current_universo()
    user_id_str = str(user_id)
    minas_data = load_json(MINAS_FILE, {}, universo_id=universo_id)
    if not isinstance(minas_data, dict):
        minas_data = {}
    minas = minas_data.get(user_id_str, {})
    if not isinstance(minas, dict):
        minas = {}
    edificios_data = load_json(EDIFICIOS_USUARIO_FILE, {}, universo_id=universo_id)
    if not isinstance(edificios_data, dict):
        edificios_data = {}
    edificios = edificios_data.get(user_id_str, {})
    if not isinstance(edificios, dict):
        edificios = {}
    total = 0
    for nivel in minas.values():
        if isinstance(nivel, dict):
            total += nivel.get("nivel", 0)
        elif isinstance(nivel, (int, float)):
            total += int(nivel) if nivel else 0
    for nivel in edificios.values():
        if isinstance(nivel, dict):
            total += nivel.get("nivel", 0)
        elif isinstance(nivel, (int, float)):
            total += int(nivel) if nivel else 0
    return total

def obtener_estadisticas_usuario(user_id: int, universo_id: int = None) -> dict:
    """📊 Obtiene estadísticas del usuario - CORREGIDO"""
    if universo_id is None:
        universo_id = get_current_universo()

    estadisticas_data = load_json(ESTADISTICAS_FILE, {}, universo_id=universo_id)

    if not isinstance(estadisticas_data, dict):
        estadisticas_data = {}

    data = estadisticas_data.get(str(user_id), {})
    if isinstance(data, list):
        data = {}
    if not isinstance(data, dict):
        data = {}

    return {
        "puntuacion": data.get("puntuacion", 0),
        "batallas_ganadas": data.get("batallas_ganadas", 0),
        "batallas_perdidas": data.get("batallas_perdidas", 0),
        "naves_destruidas": data.get("naves_destruidas", 0),
        "defensas_destruidas": data.get("defensas_destruidas", 0),
        "naves_perdidas": data.get("naves_perdidas", 0),
        "metal_producido": data.get("metal_producido", 0),
        "cristal_producido": data.get("cristal_producido", 0),
        "deuterio_producido": data.get("deuterio_producido", 0),
        "nxt20_gastado": data.get("nxt20_gastado", 0),
    }

def obtener_posicion_ranking(user_id: int, universo_id: int = None) -> tuple:
    """🏆 Obtiene posición en el ranking - CORREGIDO (usa caché)"""
    if universo_id is None:
        universo_id = get_current_universo()

    try:
        from puntuacion import obtener_ranking_cache
        ranking, _ = obtener_ranking_cache(universo_id)
        for i, jugador in enumerate(ranking, 1):
            if jugador.get("user_id") == user_id:
                return i, max(1, len(ranking))
        return 1, max(1, len(ranking))
    except Exception as e:
        logger.warning(f"⚠️ Error obteniendo ranking desde caché en obtener_posicion_ranking: {e}, usando fallback")
        # Fallback: galaxia.json
        galaxia_data = load_json(GALAXIA_FILE, {}, universo_id=universo_id)
        if not isinstance(galaxia_data, dict):
            return 1, 1
        return 1, max(1, len(galaxia_data.get("usuarios", {})))

# ================= FUNCIONES DE COLAS =================

def obtener_colas_usuario(user_id: int, universo_id: int = None) -> dict:
    if universo_id is None:
        universo_id = get_current_universo()
    user_id_str = str(user_id)
    colas_edificios = load_json(COLAS_EDIFICIOS_FILE, {}, universo_id=universo_id)
    colas_flota = load_json(COLAS_FLOTA_FILE, {}, universo_id=universo_id)
    colas_defensa = load_json(COLAS_DEFENSA_FILE, {}, universo_id=universo_id)
    colas_investigacion = load_json(INVESTIGACIONES_FILE, {}, universo_id=universo_id)
    return {
        "edificios": colas_edificios.get(user_id_str, []),
        "flota": colas_flota.get(user_id_str, []),
        "defensa": colas_defensa.get(user_id_str, []),
        "investigacion": colas_investigacion.get("colas", {}).get(user_id_str, [])
    }

def formatear_cola_para_menu(cola: list, tipo: str, max_items: int = 2) -> list:
    if not cola:
        return []
    resultados = []
    ahora = datetime.now()
    for item in cola[:max_items]:
        try:
            fin = datetime.strptime(item.get("fin", ""), "%Y-%m-%d %H:%M:%S")
            segundos = max(0, (fin - ahora).total_seconds())
            tiempo = formatear_tiempo_corto(int(segundos))
            progreso = item.get("tiempo_total", 1) - item.get("tiempo_restante", 0)
            barra = barra_progreso_3c(progreso, item.get("tiempo_total", 1))
            if tipo == "edificios":
                nombre = item.get("tipo", "Edificio").capitalize()
                nivel = item.get("nivel_objetivo", 0)
                resultados.append(f"🏗️ {nombre}: {barra} {tiempo} (N.{nivel})")
            elif tipo == "flota":
                nombre = item.get("nave", "Nave").replace("_", " ").title()
                cantidad = item.get("cantidad", 0)
                resultados.append(f"🚀 {nombre}: {barra} {tiempo} (x{cantidad})")
            elif tipo == "defensa":
                nombre = item.get("defensa", "Defensa").replace("_", " ").title()
                cantidad = item.get("cantidad", 0)
                resultados.append(f"🛡️ {nombre}: {barra} {tiempo} (x{cantidad})")
            elif tipo == "investigacion":
                nombre = item.get("tipo", "Tecnología").replace("_", " ").title()
                nivel = item.get("nivel", 0)
                resultados.append(f"🔬 {nombre}: {barra} {tiempo} (N.{nivel})")
        except Exception:
            continue
    return resultados

# ================= 🏠 MENÚ PRINCIPAL =================

async def menu_principal(update: Update, context: ContextTypes.DEFAULT_TYPE,
                         universo_id: int = None, user_id: int = None, username: str = None):
    """🏠 MENÚ PRINCIPAL - CON NOTICIAS, LUNA Y GESTIÓN DE MÓDULOS - ESTRUCTURA VIEJA"""

    if update.callback_query:
        query = update.callback_query
        await safe_answer(query)
        from_user = query.from_user
    else:
        query = None
        from_user = update.effective_user

    if user_id is None:
        user_id = from_user.id
    if username is None:
        from auth_system import obtener_username
        username = obtener_username(user_id) or from_user.first_name
    if universo_id is None:
        universo_id = context.user_data.get('universo_id', 1)

    puede_acceder = await verificar_acceso_por_mantenimiento(update, context, universo_id)
    if not puede_acceder:
        return

    old_universo = get_current_universo()
    set_current_universo(universo_id)

    try:
        from auth_system import es_admin_global, obtener_universo
        from noticia import obtener_noticia_activa, formatear_noticia_para_menu

        es_admin = es_admin_global(user_id)
        en_mantenimiento, mensaje_mantenimiento = verificar_mantenimiento_universo(universo_id)

        # 🔥 Solo mostrar noticia si NO hay mantenimiento
        noticia_texto = ""
        if not en_mantenimiento:
            noticia_global = obtener_noticia_activa(None)
            if noticia_global and noticia_global.get("activa"):
                noticia_texto = formatear_noticia_para_menu(noticia_global, None)
                logger.info(f"📢 Mostrando noticia GLOBAL en menú principal: {noticia_global.get('titulo')}")
            else:
                noticia_universo = obtener_noticia_activa(universo_id)
                if noticia_universo and noticia_universo.get("activa"):
                    noticia_texto = formatear_noticia_para_menu(noticia_universo, universo_id)
                    logger.info(f"📢 Mostrando noticia del UNIVERSO {universo_id}: {noticia_universo.get('titulo')}")

        username_tag = f"@{username}" if not username.startswith('@') else username
        coords = obtener_coordenadas_usuario(user_id, universo_id)
        recursos = obtener_recursos_usuario(user_id, universo_id)
        universo_info = obtener_universo(universo_id)
        nombre_universo = universo_info.get("nombre", f"Universo {universo_id}") if universo_info else f"Universo {universo_id}"
        total_usuarios = obtener_total_usuarios(universo_id)

        campos = obtener_campos_usuario(user_id, universo_id)
        campos_usados = calcular_campos_usados(user_id, universo_id)
        campos_totales = campos.get("total", 163)
        barra_campos = barra_progreso_3c(campos_usados, campos_totales)

        colas = obtener_colas_usuario(user_id, universo_id)
        colas_edificios = formatear_cola_para_menu(colas["edificios"], "edificios", 2)
        colas_flota = formatear_cola_para_menu(colas["flota"], "flota", 1)
        colas_defensa = formatear_cola_para_menu(colas["defensa"], "defensa", 1)
        colas_investigacion = formatear_cola_para_menu(colas["investigacion"], "investigacion", 1)

        # 🔒 FIX: advertencia de mantenimiento (sin doble ⚠️, sin indentación rara)
        advertencia_mantenimiento = ""
        if en_mantenimiento and es_admin:
            advertencia_mantenimiento = (
                f"\n<b>⚠️ UNIVERSO EN MANTENIMIENTO ⚠️</b>\n"
                f"{mensaje_mantenimiento}\n\n"
            )

        # ===== Verificar si el usuario tiene lunas =====
        tiene_lunas = False
        if LUNA_DISPONIBLE:
            lunas = obtener_lunas_usuario(user_id, universo_id)
            tiene_lunas = len(lunas) > 0

        metal = abreviar_numero(recursos.get('metal', 0))
        cristal = abreviar_numero(recursos.get('cristal', 0))
        deuterio = abreviar_numero(recursos.get('deuterio', 0))
        energia = abreviar_numero(recursos.get('energia', 0))
        nxt20 = abreviar_numero(recursos.get('nxt20', 0))
        materia_oscura = abreviar_numero(recursos.get('materia_oscura', 0))

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"🚀 <b>ULTIMATE XNOVA {VERSION}</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
        )
        if noticia_texto:
            mensaje += f"{noticia_texto}\n"
        mensaje += (
            f"👤 {username_tag}\n"
            f"🌌 {nombre_universo}\n"
            f"🪐 {coords['galaxia']}:{coords['sistema']}:{coords['orbita']}  •  👥 {total_usuarios}\n\n"
            f"{advertencia_mantenimiento}"
            f"🌀 ──────────────── 🌀\n\n"
            f"💰 <b>RECURSOS</b>\n"
            f"🔩 {metal}      💎 {cristal}      🧪 {deuterio}\n"
            f"⚡ {energia}\n"
            f"🪙 {nxt20}      🌑 {materia_oscura}\n\n"
            f"🌀 ──────────────── 🌀\n\n"
        )

        hay_colas = False
        if colas_edificios:
            mensaje += f"🏗️ <b>EN CONSTRUCCIÓN:</b>\n"
            for item in colas_edificios:
                mensaje += f"   {item}\n"
            hay_colas = True
        if colas_flota:
            mensaje += f"🚀 <b>NAVES EN PRODUCCIÓN:</b>\n"
            for item in colas_flota:
                mensaje += f"   {item}\n"
            hay_colas = True
        if colas_defensa:
            mensaje += f"🛡️ <b>DEFENSAS EN PRODUCCIÓN:</b>\n"
            for item in colas_defensa:
                mensaje += f"   {item}\n"
            hay_colas = True
        if colas_investigacion:
            mensaje += f"🔬 <b>INVESTIGACIONES EN CURSO:</b>\n"
            for item in colas_investigacion:
                mensaje += f"   {item}\n"
            hay_colas = True
        if not hay_colas:
            mensaje += f"✅ Sin construcciones activas\n"

        mensaje += f"\n🌍 <b>TERRENO:</b> {barra_campos} {campos_usados}/{campos_totales}\n\n"
        mensaje += f"🌀 ──────────────── 🌀"

        # ========== TECLADO (ESTRUCTURA VIEJA) ==========
        keyboard = []

        # Botón de colas (si hay)
        if hay_colas:
            keyboard.append([InlineKeyboardButton("📋 VER TODAS LAS COLAS", callback_data="ver_todas_colas")])

        # Fila 1: EDIFICIOS | FLOTA
        keyboard.append([
            InlineKeyboardButton("🏗️ EDIFICIOS", callback_data="menu_edificios"),
            InlineKeyboardButton("🚀 FLOTA", callback_data="menu_flota")
        ])

        # Fila 2: DEFENSAS | INVESTIGACIONES
        keyboard.append([
            InlineKeyboardButton("🛡️ DEFENSAS", callback_data="menu_defensa"),
            InlineKeyboardButton("🔬 INVESTIGACIONES", callback_data="menu_investigaciones")
        ])

        # Fila 3: MOP | OFICIALES
        keyboard.append([
            InlineKeyboardButton("🏨 MOP", callback_data="menu_mop"),
            InlineKeyboardButton("🗽 OFICIALES", callback_data="menu_oficiales")
        ])

        # Fila 4: MISIONES GALÁCTICAS (sola, gestionable)
        if esta_activo("menu_misiones_diarias", universo_id):
            keyboard.append([InlineKeyboardButton("📚 MISIONES GALÁCTICAS", callback_data="menu_misiones_diarias")])
        else:
            keyboard.append([InlineKeyboardButton("📚 MISIONES GALÁCTICAS 🔒", callback_data="modulo_desactivado")])

        # Fila 5: BASE DE FLOTA (sola, gestionable)
        if esta_activo("menu_misiones", universo_id):
            keyboard.append([InlineKeyboardButton("✈️ BASE DE FLOTA", callback_data="menu_misiones")])
        else:
            keyboard.append([InlineKeyboardButton("✈️ BASE DE FLOTA 🔒", callback_data="modulo_desactivado")])

        # ===== NUEVA FILA: GUERRA AVANZADA | ALIANZA =====
        fila_guerra = []
        if esta_activo("menu_guerra_avanzada", universo_id):
            fila_guerra.append(InlineKeyboardButton("⚔️ GUERRA AVANZADA", callback_data="war_menu"))
        else:
            fila_guerra.append(InlineKeyboardButton("⚔️ GUERRA AVANZADA 🔒", callback_data="modulo_desactivado"))
        fila_guerra.append(InlineKeyboardButton("🎎 ALIANZA", callback_data="menu_alianza"))
        keyboard.append(fila_guerra)

        # Fila 7: RAZAS | FACCIONES (ambos gestionables)
        if esta_activo("menu_razas", universo_id):
            boton_razas = InlineKeyboardButton("☣️ RAZAS", callback_data="menu_razas")
        else:
            boton_razas = InlineKeyboardButton("☣️ RAZAS 🔒", callback_data="modulo_desactivado")

        if esta_activo("menu_facciones", universo_id):
            boton_facciones = InlineKeyboardButton("⚜️ FACCIONES", callback_data="menu_facciones")
        else:
            boton_facciones = InlineKeyboardButton("⚜️ FACCIONES 🔒", callback_data="modulo_desactivado")

        keyboard.append([boton_razas, boton_facciones])

        # Fila 8: RANKING | GALAXIA (GALAXIA gestionable)
        if esta_activo("menu_galaxia", universo_id):
            boton_galaxia = InlineKeyboardButton("🌌 GALAXIA", callback_data="menu_galaxia")
        else:
            boton_galaxia = InlineKeyboardButton("🌌 GALAXIA 🔒", callback_data="modulo_desactivado")

        keyboard.append([
            InlineKeyboardButton("🏆 RANKING", callback_data="menu_puntuacion"),
            boton_galaxia
        ])

        # Fila 9: LUNA (si tiene lunas, gestionable)
        if tiene_lunas:
            if esta_activo("menu_luna", universo_id):
                keyboard.append([InlineKeyboardButton("🌙 IR A LA LUNA", callback_data="menu_luna")])
            else:
                keyboard.append([InlineKeyboardButton("🌙 IR A LA LUNA 🔒", callback_data="modulo_desactivado")])

        # Fila 10: MI CUENTA (sola)
        keyboard.append([InlineKeyboardButton("👤 MI CUENTA", callback_data="cuenta_menu")])

        # Fila 11: ADMINISTRADOR (solo si es admin)
        if es_admin:
            keyboard.append([InlineKeyboardButton("🛠️ ADMINISTRADOR", callback_data="panel_admin")])

        # 🎲 Imagen aleatoria PERMANENTE por usuario (solo menú principal)
        imagen_menu = _obtener_imagen_menu_principal(user_id, universo_id)
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen_menu)

    except Exception as e:
        logger.error(f"Error en menu_principal: {e}", exc_info=True)
        # 🔒 FIX: usar _safe_edit_menus o reply_text según el caso
        try:
            if query:
                await _safe_edit_menus(query, text=f"❌ Error: {str(e)[:200]}")
            else:
                await update.message.reply_text(f"❌ Error: {str(e)[:200]}")
        except Exception:
            pass
    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()

# ================= 🔧 SUBMENÚ MOP (MERCADO NEGRO + BANCO + COMERCIANTE) =================

async def menu_mop(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)
    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
    puede_acceder = await verificar_acceso_por_mantenimiento(update, context, universo_id)
    if not puede_acceder:
        return

    # ===== VERIFICAR ESTADO DE MÓDULOS =====
    banco_activo = esta_activo("menu_banco", universo_id)
    mercado_activo = esta_activo("mercado_principal", universo_id)

    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"🔧 <b>PANEL MOP</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"📋 Acceso al Mercado Negro, Banco Central y Comerciante:\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"💰 <b>Mercado Negro:</b> Compra y vende recursos, naves y defensas.\n"
        f"🏦 <b>Banco:</b> Gestiona tus inversiones y retiros.\n"
        f"💱 <b>Comerciante:</b> Intercambia recursos (Metal/Cristal/Deuterio) con tasas fijas.\n\n"
        f"📌 Comisión del mercado: 10%\n"
        f"📌 Ofertas duran 24h\n"
        f"📌 Coste del comerciante: 50 MO o 50 NXT-20\n\n"
        f"🌀 ──────────────── 🌀"
    )

    keyboard = []

    # BANCO
    if banco_activo:
        keyboard.append([InlineKeyboardButton("🏦 BANCO", callback_data="menu_banco")])
    else:
        keyboard.append([InlineKeyboardButton("🏦 BANCO 🔒", callback_data="modulo_desactivado")])

    # MERCADO NEGRO
    if mercado_activo:
        keyboard.append([InlineKeyboardButton("💰 MERCADO NEGRO", callback_data="mercado_principal")])
    else:
        keyboard.append([InlineKeyboardButton("💰 MERCADO NEGRO 🔒", callback_data="modulo_desactivado")])

    # COMERCIANTE (no gestionable, siempre visible)
    keyboard.append([InlineKeyboardButton("💱 COMERCIANTE", callback_data="comerciante_inicio")])

    # Volver
    keyboard.append([InlineKeyboardButton("◀️ VOLVER AL MENÚ PRINCIPAL", callback_data="menu_principal")])

    # Enviamos con imagen mop.jpg (submenú 2)
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MOP)

async def menu_recursos_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)
    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
    puede_acceder = await verificar_acceso_por_mantenimiento(update, context, universo_id)
    if not puede_acceder:
        return
    recursos = obtener_recursos_usuario(user_id, universo_id)
    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"💰 <b>TUS RECURSOS</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"🔩 Metal: {abreviar_numero(recursos.get('metal', 0))}\n"
        f"💎 Cristal: {abreviar_numero(recursos.get('cristal', 0))}\n"
        f"🧪 Deuterio: {abreviar_numero(recursos.get('deuterio', 0))}\n"
        f"🪙 NXT-20: {abreviar_numero(recursos.get('nxt20', 0))}\n"
        f"⚡ Energía: {abreviar_numero(recursos.get('energia', 0))}\n"
        f"🌑 Materia Oscura: {abreviar_numero(recursos.get('materia_oscura', 0))}\n\n"
        f"🌀 ──────────────── 🌀"
    )
    keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal")]]
    # Enviamos con imagen menuss.jpg (submenú 3)
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MENUSS)

async def menu_edificios_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)
    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
    puede_acceder = await verificar_acceso_por_mantenimiento(update, context, universo_id)
    if not puede_acceder:
        return
    from edificios import menu_edificios_principal
    # Este menú redirige a edificios.py, pero la imagen se aplicará allí
    return await menu_edificios_principal(update, context)

async def ver_todas_colas_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)
    user_id = query.from_user.id
    username = query.from_user.first_name
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
    puede_acceder = await verificar_acceso_por_mantenimiento(update, context, universo_id)
    if not puede_acceder:
        return
    old_universo = get_current_universo()
    set_current_universo(universo_id)
    try:
        colas = obtener_colas_usuario(user_id, universo_id)
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"📋 <b>TODAS LAS COLAS</b> - {username}\n"
            f"🌀 ──────────────── 🌀\n\n"
        )
        tiene_colas = False
        ahora = datetime.now()
        if colas["edificios"]:
            mensaje += f"🏗️ <b>EDIFICIOS:</b>\n"
            for i, item in enumerate(colas["edificios"], 1):
                nombre = item.get("tipo", "Edificio").capitalize()
                nivel = item.get("nivel_objetivo", 0)
                fin = datetime.strptime(item.get("fin", ""), "%Y-%m-%d %H:%M:%S")
                tiempo = formatear_tiempo_corto(max(0, (fin - ahora).total_seconds()))
                mensaje += f"   {i}. {nombre} → N.{nivel} ({tiempo})\n"
            tiene_colas = True
            mensaje += "\n"
        if colas["flota"]:
            mensaje += f"🚀 <b>FLOTA:</b>\n"
            for i, item in enumerate(colas["flota"], 1):
                nombre = item.get("nave", "Nave").replace("_", " ").title()
                cantidad = item.get("cantidad", 0)
                fin = datetime.strptime(item.get("fin", ""), "%Y-%m-%d %H:%M:%S")
                tiempo = formatear_tiempo_corto(max(0, (fin - ahora).total_seconds()))
                mensaje += f"   {i}. {nombre} x{cantidad} ({tiempo})\n"
            tiene_colas = True
            mensaje += "\n"
        if colas["defensa"]:
            mensaje += f"🛡️ <b>DEFENSAS:</b>\n"
            for i, item in enumerate(colas["defensa"], 1):
                nombre = item.get("defensa", "Defensa").replace("_", " ").title()
                cantidad = item.get("cantidad", 0)
                fin = datetime.strptime(item.get("fin", ""), "%Y-%m-%d %H:%M:%S")
                tiempo = formatear_tiempo_corto(max(0, (fin - ahora).total_seconds()))
                mensaje += f"   {i}. {nombre} x{cantidad} ({tiempo})\n"
            tiene_colas = True
            mensaje += "\n"
        if colas["investigacion"]:
            mensaje += f"🔬 <b>INVESTIGACIONES:</b>\n"
            for i, item in enumerate(colas["investigacion"], 1):
                nombre = item.get("tipo", "Tecnología").replace("_", " ").title()
                nivel = item.get("nivel", 0)
                fin = datetime.strptime(item.get("fin", ""), "%Y-%m-%d %H:%M:%S")
                tiempo = formatear_tiempo_corto(max(0, (fin - ahora).total_seconds()))
                mensaje += f"   {i}. {nombre} → N.{nivel} ({tiempo})\n"
            tiene_colas = True
            mensaje += "\n"
        if not tiene_colas:
            mensaje += "📭 No hay construcciones en cola.\n\n"
        mensaje += f"🌀 ──────────────── 🌀"
        keyboard = [
            [InlineKeyboardButton("🔄 ACTUALIZAR", callback_data="ver_todas_colas")],
            [InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal")]
        ]
        # Enviamos con imagen menuss.jpg (submenú 5)
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MENUSS)
    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()

# ================= 🌌 MENÚ GALAXIA (ACTUALIZADO CON LUNAS) =================

# Estados para el ConversationHandler
ESTADO_ESPECTANDO_SISTEMA = 20
ESTADO_ESPECTANDO_BUSQUEDA = 21  # Para búsqueda manual (ya no usamos órbita)

async def menu_galaxia(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🌌 Mapa galáctico - Menú principal del sistema de galaxias (con lunas)."""
    if update.callback_query is not None:
        query = update.callback_query
        await safe_answer(query)
        user_id = query.from_user.id
    else:
        query = None
        user_id = update.effective_user.id

    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

    if query is not None:
        puede_acceder = await verificar_acceso_por_mantenimiento(update, context, universo_id)
        if not puede_acceder:
            return

    old_universo = get_current_universo()
    set_current_universo(universo_id)

    try:
        coords = obtener_coordenadas_usuario(user_id, universo_id)
        galaxia_jugador = coords.get("galaxia", 1)
        sistema_jugador = coords.get("sistema", 1)

        if 'galaxia_actual' not in context.user_data:
            context.user_data['galaxia_actual'] = galaxia_jugador
            context.user_data['sistema_actual'] = sistema_jugador

        galaxia_actual = context.user_data.get('galaxia_actual', galaxia_jugador)
        sistema_actual = context.user_data.get('sistema_actual', sistema_jugador)

        galaxias_activas = obtener_galaxias_activas(universo_id)
        if not galaxias_activas:
            if query:
                await _safe_edit_menus(query, text="❌ No hay galaxias activas. Contacta al administrador.")
            else:
                await update.message.reply_text("❌ No hay galaxias activas. Contacta al administrador.")
            return

        if galaxia_actual not in galaxias_activas:
            galaxia_actual = galaxias_activas[0]
            context.user_data['galaxia_actual'] = galaxia_actual

        texto = (
            f"🌀 ──────────────── 🌀\n"
            f"🌌 <b>MAPA GALÁCTICO</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
        )

        keyboard = [
            [
                InlineKeyboardButton(f"🌌 GALAXIA: {galaxia_actual}", callback_data="galaxia_selector_galaxia"),
                InlineKeyboardButton(f"🪐 SISTEMA: {sistema_actual}", callback_data="galaxia_selector_sistema")
            ],
            [InlineKeyboardButton("📍 BUSCAR MANUAL", callback_data="galaxia_selector_buscar")]
        ]

        texto += " ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        texto += "  Orb.  Planeta  Luna   Escombro  Jugador    Alianza\n"
        texto += " ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"

        for orbita in range(1, ORBITAS_POR_SISTEMA + 1):
            info = obtener_info_orbita(galaxia_actual, sistema_actual, orbita, universo_id)
            fila = []

            fila.append(InlineKeyboardButton(str(orbita), callback_data=f"galaxia_orbita_{galaxia_actual}_{sistema_actual}_{orbita}"))

            if info["ocupado"] and info.get("nombre"):
                fila.append(InlineKeyboardButton(info["emoji"], callback_data=f"galaxia_planeta_{galaxia_actual}_{sistema_actual}_{orbita}"))
            else:
                if orbita == 16:
                    fila.append(InlineKeyboardButton("🚀", callback_data="galaxia_expedicion"))
                else:
                    fila.append(InlineKeyboardButton("⬜", callback_data=f"galaxia_planeta_{galaxia_actual}_{sistema_actual}_{orbita}"))

            luna = info.get("luna")
            if luna:
                fila.append(InlineKeyboardButton("🌙", callback_data=f"luna_selector_{luna.get('id')}"))
            elif info.get("tiene_luna"):
                fila.append(InlineKeyboardButton("🌙", callback_data="noop"))
            else:
                fila.append(InlineKeyboardButton(" ", callback_data="noop"))

            if info.get("escombros", False):
                fila.append(InlineKeyboardButton("💥", callback_data=f"galaxia_escombro_{galaxia_actual}_{sistema_actual}_{orbita}"))
            else:
                fila.append(InlineKeyboardButton(" ", callback_data="noop"))

            if info["ocupado"] and info.get("propietario"):
                from auth_system import obtener_username
                username = obtener_username(info["propietario"])
                fila.append(InlineKeyboardButton(username[:12], callback_data=f"galaxia_jugador_{info['propietario']}"))
            else:
                if orbita == 16:
                    fila.append(InlineKeyboardButton("EXPEDICIÓN", callback_data="galaxia_expedicion"))
                else:
                    fila.append(InlineKeyboardButton("Vacío", callback_data=f"galaxia_planeta_{galaxia_actual}_{sistema_actual}_{orbita}"))

            if info["ocupado"] and info.get("propietario"):
                from alianza import obtener_alianza_usuario
                alianza_id, alianza_data = obtener_alianza_usuario(info["propietario"], universo_id)
                alianza_tag = alianza_data.get("etiqueta", "") if alianza_data else ""
                fila.append(InlineKeyboardButton(alianza_tag[:8], callback_data=f"galaxia_alianza_{info['propietario']}"))
            else:
                if orbita == 16:
                    fila.append(InlineKeyboardButton("🌌", callback_data="galaxia_expedicion"))
                else:
                    fila.append(InlineKeyboardButton(" ", callback_data="noop"))

            keyboard.append(fila)

        keyboard.append([InlineKeyboardButton("◀️ VOLVER AL MENÚ PRINCIPAL", callback_data="menu_principal")])

        # 🔒 FIX: usar enviar_menu_con_foto en ambos casos (callback y mensaje) para mantener la imagen
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", IMAGEN_GALAXIAS)

    except Exception as e:
        logger.error(f"Error en menu_galaxia: {e}", exc_info=True)
        if query:
            await _safe_edit_menus(query, text=f"❌ Error al cargar el mapa galáctico: {str(e)[:200]}")
        else:
            await update.message.reply_text(f"❌ Error al cargar el mapa galáctico: {str(e)[:200]}")
    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()

async def galaxia_selector_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)
    data = query.data
    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

    if data == "galaxia_selector_galaxia":
        from galaxia import obtener_galaxias_activas
        galaxias = obtener_galaxias_activas(universo_id)
        keyboard = []
        for g in galaxias:
            keyboard.append([InlineKeyboardButton(f"🌌 {g}", callback_data=f"galaxia_set_galaxia_{g}")])
        keyboard.append([InlineKeyboardButton("◀️ CANCELAR", callback_data="menu_galaxia")])
        # 🔒 FIX: _safe_edit_menus
        await _safe_edit_menus(query, text="🌌 Selecciona la galaxia:", reply_markup=InlineKeyboardMarkup(keyboard))
        return

    elif data.startswith("galaxia_set_galaxia_"):
        try:
            galaxia = int(data.split("_")[3])
        except (ValueError, IndexError):
            return
        context.user_data['galaxia_actual'] = galaxia
        await menu_galaxia(update, context)
        return

    elif data == "galaxia_selector_sistema":
        # 🔒 FIX: _safe_edit_menus
        await _safe_edit_menus(
            query,
            text=(
                f"🪐 Escribe el número del sistema (1-{SISTEMAS_POR_GALAXIA}):\n\n"
                "Ejemplo: 36\n\n"
                "Escribe /cancelar para volver."
            ),
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("◀️ CANCELAR", callback_data="menu_galaxia")
            ]])
        )
        return ESTADO_ESPECTANDO_SISTEMA

    elif data == "galaxia_selector_buscar":
        # 🔒 FIX: _safe_edit_menus
        await _safe_edit_menus(
            query,
            text=(
                "🔍 Escribe las coordenadas en formato <code>galaxia:sistema</code>\n"
                "Ejemplo: <code>1:36</code>\n\n"
                f"Galaxia: 1-9, Sistema: 1-{SISTEMAS_POR_GALAXIA}\n\n"
                "Escribe /cancelar para volver."
            ),
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("◀️ CANCELAR", callback_data="menu_galaxia")
            ]]),
            parse_mode="HTML"
        )
        return ESTADO_ESPECTANDO_BUSQUEDA

    else:
        await _safe_edit_menus(query, text="🔧 Acción no implementada aún.")
        return ConversationHandler.END

async def recibir_sistema(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        sistema = int(update.message.text.strip())
        if 1 <= sistema <= SISTEMAS_POR_GALAXIA:
            context.user_data['sistema_actual'] = sistema
            await menu_galaxia(update, context)
            return ConversationHandler.END
        else:
            await update.message.reply_text(f"❌ El sistema debe estar entre 1 y {SISTEMAS_POR_GALAXIA}. Intenta de nuevo:")
            return ESTADO_ESPECTANDO_SISTEMA
    except ValueError:
        await update.message.reply_text("❌ Debes escribir un número válido. Intenta de nuevo:")
        return ESTADO_ESPECTANDO_SISTEMA

async def recibir_busqueda_manual(update: Update, context: ContextTypes.DEFAULT_TYPE):
    texto = update.message.text.strip()
    partes = texto.split(':')
    if len(partes) != 2:
        await update.message.reply_text("❌ Formato incorrecto. Usa <code>galaxia:sistema</code> (ej: 1:36)", parse_mode="HTML")
        return ESTADO_ESPECTANDO_BUSQUEDA
    try:
        galaxia = int(partes[0])
        sistema = int(partes[1])
    except ValueError:
        await update.message.reply_text("❌ Galaxia y sistema deben ser números.")
        return ESTADO_ESPECTANDO_BUSQUEDA

    if not (1 <= galaxia <= 9):
        await update.message.reply_text("❌ Galaxia debe estar entre 1 y 9.")
        return ESTADO_ESPECTANDO_BUSQUEDA
    if not (1 <= sistema <= SISTEMAS_POR_GALAXIA):
        await update.message.reply_text(f"❌ Sistema debe estar entre 1 y {SISTEMAS_POR_GALAXIA}.")
        return ESTADO_ESPECTANDO_BUSQUEDA

    # 🔒 FIX: definir universo_id (antes crasheaba con NameError)
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

    from galaxia import obtener_galaxias_activas
    activas = obtener_galaxias_activas(universo_id)
    if galaxia not in activas:
        await update.message.reply_text("❌ Esa galaxia no está activa actualmente.")
        return ESTADO_ESPECTANDO_BUSQUEDA

    context.user_data['galaxia_actual'] = galaxia
    context.user_data['sistema_actual'] = sistema
    await menu_galaxia(update, context)
    return ConversationHandler.END

async def cancelar_galaxia(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # 🔒 FIX: no duplicamos answer() ni edit_message_text().
    # menu_galaxia se encarga de editar el mensaje y usar safe_answer.
    if update.callback_query is None and update.message:
        await update.message.reply_text("❌ Operación cancelada.")
    await menu_galaxia(update, context)
    return ConversationHandler.END

# ================= 🎁 INVENTARIO DE COFRES (SELECTOR INTERACTIVO) =================

async def menu_inventario_cofres(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)
    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

    puede_acceder = await verificar_acceso_por_mantenimiento(update, context, universo_id)
    if not puede_acceder:
        return

    cofres = obtener_inventario_usuario(user_id, universo_id)
    if not cofres:
        texto = "🎁 No tienes cofres en tu inventario."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER A MI CUENTA", callback_data="cuenta_menu")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", IMAGEN_MENUSS)
        return

    if 'inventario_seleccion' not in context.user_data:
        context.user_data['inventario_seleccion'] = {}
    seleccion = context.user_data['inventario_seleccion']

    for tipo in TIPOS_COFRE:
        clave = f"Cofre {tipo}"
        if clave not in seleccion:
            seleccion[clave] = 0
        max_cant = cofres.get(clave, 0)
        if seleccion[clave] > max_cant:
            seleccion[clave] = max_cant

    texto = f"🌀 ──────────────── 🌀\n🎁 <b>INVENTARIO DE COFRES</b>\n🌀 ──────────────── 🌀\n\n📦 Selecciona cuántos cofres quieres abrir de cada tipo:\n\n"
    keyboard = []
    total_seleccionados = 0

    for tipo in ORDEN_RAREZA:
        clave = f"Cofre {tipo}"
        max_cant = cofres.get(clave, 0)
        if max_cant == 0:
            continue

        cant_sel = seleccion.get(clave, 0)
        total_seleccionados += cant_sel

        if tipo in ["V", "VI", "VII"]:
            texto += f"   {EMOJI_COFRE} {clave} 🔥RARO🔥: {cant_sel} / {max_cant}\n"
        else:
            texto += f"   {EMOJI_COFRE} {clave}: {cant_sel} / {max_cant}\n"

        fila = []
        if cant_sel >= 10:
            fila.append(InlineKeyboardButton("-10", callback_data=f"inventario_ajustar:{clave}:-10"))
        if cant_sel >= 50:
            fila.append(InlineKeyboardButton("-50", callback_data=f"inventario_ajustar:{clave}:-50"))
        if cant_sel > 0:
            fila.append(InlineKeyboardButton("-1", callback_data=f"inventario_ajustar:{clave}:-1"))

        restante = max_cant - cant_sel
        if restante > 0:
            if restante >= 10:
                fila.append(InlineKeyboardButton("+10", callback_data=f"inventario_ajustar:{clave}:+10"))
            if restante >= 50:
                fila.append(InlineKeyboardButton("+50", callback_data=f"inventario_ajustar:{clave}:+50"))
            if restante > 0:
                fila.append(InlineKeyboardButton("+1", callback_data=f"inventario_ajustar:{clave}:+1"))
            if restante >= 100:
                fila.append(InlineKeyboardButton("MAX", callback_data=f"inventario_ajustar:{clave}:+{restante}"))

        if fila:
            keyboard.append(fila)

    texto += f"\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n📊 Total cofres a abrir: {total_seleccionados}\n🌀 ──────────────── 🌀"
    keyboard.append([
        InlineKeyboardButton("📦 ABRIR COFRES", callback_data="inventario_confirmar"),
        InlineKeyboardButton("❌ CANCELAR", callback_data="cuenta_menu")
    ])

    await enviar_menu_con_foto(update, texto, keyboard, "HTML", IMAGEN_MENUSS)

async def ajustar_cantidad_cofre(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)
    data = query.data
    partes = data.split(':')
    if len(partes) != 4:
        return
    _, _, clave, cambio_str = partes
    try:
        cambio = int(cambio_str)
    except ValueError:
        return

    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

    cofres = obtener_inventario_usuario(user_id, universo_id)
    seleccion = context.user_data.get('inventario_seleccion', {})
    actual = seleccion.get(clave, 0)
    nuevo = actual + cambio
    if nuevo < 0:
        nuevo = 0
    max_disponible = cofres.get(clave, 0)
    if nuevo > max_disponible:
        nuevo = max_disponible
    seleccion[clave] = nuevo
    context.user_data['inventario_seleccion'] = seleccion

    await menu_inventario_cofres(update, context)

async def confirmar_apertura_cofres(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)
    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

    seleccion = context.user_data.get('inventario_seleccion', {})
    seleccion_filtrada = {k: v for k, v in seleccion.items() if v > 0}
    if not seleccion_filtrada:
        await enviar_menu_con_foto(update, "❌ No has seleccionado ningún cofre para abrir.", [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_inventario")]], "HTML", IMAGEN_MENUSS)
        return

    cofres_actuales = obtener_inventario_usuario(user_id, universo_id)
    for clave, cant in seleccion_filtrada.items():
        if cofres_actuales.get(clave, 0) < cant:
            await enviar_menu_con_foto(update, f"❌ No tienes suficientes {clave}. Disponible: {cofres_actuales.get(clave, 0)}", [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_inventario")]], "HTML", IMAGEN_MENUSS)
            return

    seleccion_para_abrir = {}
    for clave, cant in seleccion_filtrada.items():
        tipo = clave.split()[-1]
        seleccion_para_abrir[tipo] = cant

    recompensas = abrir_multiples_cofres(user_id, seleccion_para_abrir, universo_id)
    context.user_data.pop('inventario_seleccion', None)

    texto = f"🎉 <b>¡COFRES ABIERTOS!</b>\n\nTotal cofres abiertos: {sum(seleccion_filtrada.values())}\n\n"
    if recompensas.get("recursos"):
        texto += "📦 <b>Recursos obtenidos:</b>\n"
        for recurso, cantidad in recompensas["recursos"].items():
            texto += f"   {recurso.capitalize()}: {abreviar_numero(cantidad)}\n"
    if recompensas.get("naves"):
        texto += "\n🚀 <b>Naves obtenidas:</b>\n"
        for nave, cantidad in recompensas["naves"].items():
            try:
                from flota import CONFIG_NAVES
                nombre = CONFIG_NAVES.get(nave, {}).get("nombre", nave.replace('_', ' ').title())
                icono = CONFIG_NAVES.get(nave, {}).get("icono", "🚀")
                texto += f"   {icono} {nombre}: {cantidad}\n"
            except Exception:
                texto += f"   🚀 {nave.replace('_', ' ').title()}: {cantidad}\n"
    if recompensas.get("defensas"):
        texto += "\n🛡️ <b>Defensas obtenidas:</b>\n"
        for def_id, cantidad in recompensas["defensas"].items():
            try:
                from defensa import CONFIG_DEFENSAS
                nombre = CONFIG_DEFENSAS.get(def_id, {}).get("nombre", def_id.replace('_', ' ').title())
                icono = CONFIG_DEFENSAS.get(def_id, {}).get("icono", "🛡️")
                texto += f"   {icono} {nombre}: {cantidad}\n"
            except Exception:
                texto += f"   🛡️ {def_id.replace('_', ' ').title()}: {cantidad}\n"

    keyboard = [[InlineKeyboardButton("◀️ VOLVER A INVENTARIO", callback_data="menu_inventario")]]
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", IMAGEN_MENUSS)

# ================= 👤 MI CUENTA (CON NUEVA ORGANIZACIÓN Y BLOQUEO) =================

async def menu_cuenta_principal(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)

    user_id = query.from_user.id
    from auth_system import obtener_username
    username = obtener_username(user_id) or query.from_user.first_name or "Comandante"
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

    puede_acceder = await verificar_acceso_por_mantenimiento(update, context, universo_id)
    if not puede_acceder:
        return

    old_universo = get_current_universo()
    set_current_universo(universo_id)

    try:
        universo_nombre = obtener_nombre_universo(universo_id)
        stats = obtener_estadisticas_usuario(user_id, universo_id)
        posicion, total_usuarios = obtener_posicion_ranking(user_id, universo_id)

        vip_activo = es_vip_activo(user_id, universo_id)
        nivel_vip = obtener_nivel_vip(user_id, universo_id)
        if vip_activo and nivel_vip > 0:
            vip_texto = f"👑 VIP Nivel {nivel_vip} ✅"
        else:
            vip_texto = "❌ Sin VIP"

        total_batallas = stats.get('batallas_ganadas', 0) + stats.get('batallas_perdidas', 0)
        efectividad = 0
        if total_batallas > 0:
            efectividad = int((stats.get('batallas_ganadas', 0) / total_batallas) * 100)

        barra_len = 10
        llenos = int(efectividad / 10)
        barra_efectividad = "█" * llenos + "░" * (barra_len - llenos)

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"👤 <b>MI CUENTA</b> - {username}\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌍 <b>UNIVERSO:</b> {universo_nombre}\n"
            f"⭐ <b>RANKING:</b> #{posicion} de {total_usuarios}\n"
            f"👑 <b>VIP:</b> {vip_texto}\n\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"📊 <b>ESTADÍSTICAS RÁPIDAS</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"🏆 PUNTUACIÓN: {stats.get('puntuacion', 0):,}\n"
            f"⚔️ BATALLAS: {stats.get('batallas_ganadas', 0)}G / {stats.get('batallas_perdidas', 0)}P\n"
            f"📊 EFECTIVIDAD: {barra_efectividad} {efectividad}%\n"
            f"💀 NAVES PERDIDAS: {stats.get('naves_perdidas', 0):,}\n\n"
            f"🌀 ──────────────── 🌀"
        )

        regalo_activo = esta_activo("menu_recompensa_diaria", universo_id)
        rifa_activo = esta_activo("rifa_actualizar", universo_id)
        inventario_activo = esta_activo("menu_inventario", universo_id)

        keyboard = [
            [
                InlineKeyboardButton("📋 MIS DATOS", callback_data="cuenta_mis_datos"),
                InlineKeyboardButton("📊 ESTADÍSTICAS COMPLETAS", callback_data="cuenta_estadisticas")
            ],
            [
                InlineKeyboardButton("👑 SISTEMA VIP", callback_data="menu_vip"),
                InlineKeyboardButton("👥 REFERIDOS", callback_data="cuenta_referidos")
            ],
            [
                InlineKeyboardButton("🌍 CAMBIAR UNIVERSO", callback_data="cambiar_universo"),
                InlineKeyboardButton("📋 MIS PENDIENTES", callback_data="banco_mis_pendientes")
            ],
            [
                InlineKeyboardButton("🎫 TICKETS", callback_data="menu_tickets"),
                InlineKeyboardButton("🐞 REPORTE DE BUG", callback_data="reporte_menu")
            ],
        ]

        fila_regalos = []
        if regalo_activo:
            fila_regalos.append(InlineKeyboardButton("🎁 REGALO DIARIO", callback_data="menu_recompensa_diaria"))
        else:
            fila_regalos.append(InlineKeyboardButton("🎁 REGALO DIARIO 🔒", callback_data="modulo_desactivado"))

        if rifa_activo:
            fila_regalos.append(InlineKeyboardButton("🎰 RIFA", callback_data="rifa_actualizar"))
        else:
            fila_regalos.append(InlineKeyboardButton("🎰 RIFA 🔒", callback_data="modulo_desactivado"))

        keyboard.append(fila_regalos)

        if inventario_activo:
            keyboard.append([InlineKeyboardButton("🎁 INVENTARIO DE COFRES", callback_data="menu_inventario")])
        else:
            keyboard.append([InlineKeyboardButton("🎁 INVENTARIO DE COFRES 🔒", callback_data="modulo_desactivado")])

        pase_activo = esta_activo("menu_pase_batalla", universo_id)
        if pase_activo:
            keyboard.append([InlineKeyboardButton("⚔️ PASE DE BATALLA", callback_data="menu_pase_batalla")])
        else:
            keyboard.append([InlineKeyboardButton("⚔️ PASE DE BATALLA 🔒", callback_data="modulo_desactivado")])

        keyboard.append([
            InlineKeyboardButton("🔒 CAMBIAR CONTRASEÑA", callback_data="cuenta_cambiar_contrasena")
        ])
        keyboard.append([
            InlineKeyboardButton("✏️ CAMBIAR NOMBRE", callback_data="cuenta_cambiar_nombre")
        ])
        keyboard.append([
            InlineKeyboardButton("🗑️ ELIMINAR CUENTA", callback_data="eliminar_cuenta")
        ])
        keyboard.append([
            InlineKeyboardButton("❌ CERRAR SESIÓN", callback_data="logout")
        ])
        keyboard.append([
            InlineKeyboardButton("◀️ VOLVER AL MENÚ PRINCIPAL", callback_data="menu_principal")
        ])

        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_CUENTA)

    except Exception as e:
        logger.error(f"Error en menu_cuenta_principal: {e}", exc_info=True)
        # 🔒 FIX: _safe_edit_menus para no crashear con foto
        await _safe_edit_menus(query, text=f"❌ Error: {str(e)[:200]}")
    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()

# ================= 🔒 CAMBIAR CONTRASEÑA (CONVERSATION HANDLER) =================

async def menu_cambiar_contrasena(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query:
        return ConversationHandler.END
    await safe_answer(query)

    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"🔒 <b>CAMBIAR CONTRASEÑA</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🔐 <b>PASO 1/3</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"Escribe tu <b>CONTRASEÑA ACTUAL</b>:\n\n"
        f"<i>Escribe /cancelar para volver</i>\n\n"
        f"🌀 ──────────────── 🌀"
    )

    keyboard = [[InlineKeyboardButton("◀️ CANCELAR", callback_data="cancelar_cambio_contrasena")]]
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MENUSS)
    return CAMBIAR_CONTRASENA_ACTUAL

async def recibir_contrasena_actual(update: Update, context: ContextTypes.DEFAULT_TYPE):
    from auth_system import obtener_usuario_global, verify_password

    user_id = update.effective_user.id
    password_actual = update.message.text.strip()

    usuario = obtener_usuario_global(user_id)
    if not usuario:
        await update.message.reply_text("❌ Usuario no encontrado. Usa /start para reiniciar.")
        return ConversationHandler.END

    hashed = usuario.get("password_hash", "")
    if not verify_password(password_actual, hashed):
        await update.message.reply_text(
            "❌ Contraseña actual incorrecta.\n\n"
            "Intenta de nuevo o escribe /cancelar para salir."
        )
        return CAMBIAR_CONTRASENA_ACTUAL

    context.user_data['cambio_contrasena_validado'] = True

    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"🔒 <b>CAMBIAR CONTRASEÑA</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🔐 <b>PASO 2/3</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"✅ Contraseña actual verificada.\n\n"
        f"Escribe tu <b>NUEVA CONTRASEÑA</b> (mínimo 6 caracteres):\n\n"
        f"<i>Escribe /cancelar para salir</i>\n\n"
        f"🌀 ──────────────── 🌀"
    )

    await update.message.reply_text(mensaje, parse_mode="HTML")
    return CAMBIAR_CONTRASENA_NUEVA

async def recibir_contrasena_nueva(update: Update, context: ContextTypes.DEFAULT_TYPE):
    nueva_pass = update.message.text.strip()

    if len(nueva_pass) < 6:
        await update.message.reply_text(
            "❌ La contraseña debe tener al menos 6 caracteres.\n\n"
            "Intenta de nuevo o escribe /cancelar."
        )
        return CAMBIAR_CONTRASENA_NUEVA

    context.user_data['nueva_contrasena'] = nueva_pass

    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"🔒 <b>CAMBIAR CONTRASEÑA</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🔐 <b>PASO 3/3</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"✅ Nueva contraseña recibida.\n\n"
        f"Escribe <b>NUEVAMENTE</b> la nueva contraseña para confirmar:\n\n"
        f"<i>Escribe /cancelar para salir</i>\n\n"
        f"🌀 ──────────────── 🌀"
    )

    await update.message.reply_text(mensaje, parse_mode="HTML")
    return CAMBIAR_CONTRASENA_CONFIRMAR

async def recibir_contrasena_confirmar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    from auth_system import obtener_usuario_global, guardar_usuario_global, hash_password

    user_id = update.effective_user.id
    confirmacion = update.message.text.strip()
    nueva_pass = context.user_data.get('nueva_contrasena')

    if confirmacion != nueva_pass:
        await update.message.reply_text(
            "❌ Las contraseñas no coinciden.\n\n"
            "Intenta de nuevo o escribe /cancelar."
        )
        return CAMBIAR_CONTRASENA_CONFIRMAR

    usuario = obtener_usuario_global(user_id)
    if not usuario:
        await update.message.reply_text("❌ Usuario no encontrado.")
        return ConversationHandler.END

    usuario['password_hash'] = hash_password(nueva_pass)
    guardar_usuario_global(user_id, usuario)

    context.user_data.pop('nueva_contrasena', None)
    context.user_data.pop('cambio_contrasena_validado', None)

    await update.message.reply_text(
        "✅ <b>¡Contraseña actualizada correctamente!</b>\n\n"
        "Usa tu nueva contraseña para futuros inicios de sesión.\n\n"
        "🔄 Volviendo al menú principal...",
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup([[
            InlineKeyboardButton("◀️ VOLVER AL MENÚ PRINCIPAL", callback_data="menu_principal")
        ]])
    )
    return ConversationHandler.END

async def cancelar_cambio_contrasena(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.callback_query:
        await safe_answer(update.callback_query)
        # 🔒 FIX: _safe_edit_menus
        await _safe_edit_menus(
            update.callback_query,
            text=(
                "❌ Operación cancelada.\n\n"
                "Volviendo al menú de cuenta..."
            ),
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("◀️ VOLVER A MI CUENTA", callback_data="cuenta_menu")
            ]])
        )
    elif update.message:
        await update.message.reply_text(
            "❌ Operación cancelada.",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("◀️ VOLVER A MI CUENTA", callback_data="cuenta_menu")
            ]])
        )
    return ConversationHandler.END

def obtener_conversation_handler_cambiar_contrasena():
    conv_handler = ConversationHandler(
        entry_points=[
            CallbackQueryHandler(menu_cambiar_contrasena, pattern="^cuenta_cambiar_contrasena$")
        ],
        states={
            CAMBIAR_CONTRASENA_ACTUAL: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_contrasena_actual),
                CommandHandler("cancelar", cancelar_cambio_contrasena),
                CallbackQueryHandler(cancelar_cambio_contrasena, pattern="^cancelar_cambio_contrasena$")
            ],
            CAMBIAR_CONTRASENA_NUEVA: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_contrasena_nueva),
                CommandHandler("cancelar", cancelar_cambio_contrasena)
            ],
            CAMBIAR_CONTRASENA_CONFIRMAR: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_contrasena_confirmar),
                CommandHandler("cancelar", cancelar_cambio_contrasena)
            ]
        },
        fallbacks=[
            CommandHandler("cancelar", cancelar_cambio_contrasena),
            CallbackQueryHandler(cancelar_cambio_contrasena, pattern="^cancelar_cambio_contrasena$")
        ],
        name="cambiar_contrasena_usuario",
        persistent=False,
        allow_reentry=True,
    )
    return conv_handler

# ================= ✏️ CAMBIAR NOMBRE (CONVERSATION HANDLER) =================

async def menu_cambiar_nombre(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query:
        return ConversationHandler.END
    await safe_answer(query)

    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"✏️ <b>CAMBIAR NOMBRE DE USUARIO</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🔤 <b>PASO 1/2</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"Escribe tu <b>NUEVO NOMBRE</b> (entre 3 y 20 caracteres):\n"
        f"• Solo letras, números, espacios, guiones y guión bajo\n"
        f"• No debe estar en uso por otro jugador\n\n"
        f"<i>Escribe /cancelar para volver</i>\n\n"
        f"🌀 ──────────────── 🌀"
    )

    keyboard = [[InlineKeyboardButton("◀️ CANCELAR", callback_data="cancelar_cambio_nombre")]]
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MENUSS)
    return CAMBIAR_NOMBRE_NUEVO

async def recibir_nuevo_nombre(update: Update, context: ContextTypes.DEFAULT_TYPE):
    from auth_system import existe_username

    user_id = update.effective_user.id
    nuevo_nombre = update.message.text.strip()

    if len(nuevo_nombre) < 3:
        await update.message.reply_text("❌ El nombre debe tener al menos 3 caracteres. Intenta de nuevo:")
        return CAMBIAR_NOMBRE_NUEVO

    if len(nuevo_nombre) > 20:
        await update.message.reply_text("❌ El nombre no puede tener más de 20 caracteres. Intenta de nuevo:")
        return CAMBIAR_NOMBRE_NUEVO

    if not all(c.isalnum() or c in " _-" for c in nuevo_nombre):
        await update.message.reply_text("❌ Solo se permiten letras, números, espacios, guiones y guiones bajos. Intenta de nuevo:")
        return CAMBIAR_NOMBRE_NUEVO

    if existe_username(nuevo_nombre, excluir_user_id=user_id):
        await update.message.reply_text("❌ Ese nombre ya está en uso por otro jugador. Elige otro:")
        return CAMBIAR_NOMBRE_NUEVO

    context.user_data['nuevo_nombre'] = nuevo_nombre

    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"✏️ <b>CAMBIAR NOMBRE</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🔤 <b>PASO 2/2</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"📝 <b>Nuevo nombre:</b> {nuevo_nombre}\n\n"
        f"¿Estás seguro de que quieres cambiarlo?\n"
        f"<i>Esta acción afectará a todos los universos donde tengas cuenta.</i>\n\n"
        f"Escribe <b>CONFIRMAR</b> para aplicar el cambio, o /cancelar para salir.\n\n"
        f"🌀 ──────────────── 🌀"
    )

    await update.message.reply_text(mensaje, parse_mode="HTML")
    return CAMBIAR_NOMBRE_CONFIRMAR

async def confirmar_cambio_nombre(update: Update, context: ContextTypes.DEFAULT_TYPE):
    from auth_system import actualizar_username

    user_id = update.effective_user.id
    respuesta = update.message.text.strip().upper()

    if respuesta != "CONFIRMAR":
        await update.message.reply_text(
            "❌ No has escrito 'CONFIRMAR'. Si deseas cancelar, escribe /cancelar.\n"
            "Intenta de nuevo escribiendo CONFIRMAR:"
        )
        return CAMBIAR_NOMBRE_CONFIRMAR

    nuevo_nombre = context.user_data.get('nuevo_nombre')
    if not nuevo_nombre:
        await update.message.reply_text("❌ No hay nombre pendiente. Usa /start para reiniciar.")
        return ConversationHandler.END

    if actualizar_username(user_id, nuevo_nombre):
        context.user_data.pop('nuevo_nombre', None)
        await update.message.reply_text(
            f"✅ <b>¡Nombre actualizado correctamente!</b>\n\n"
            f"👤 Tu nuevo nombre de usuario es: <b>{nuevo_nombre}</b>\n\n"
            f"El cambio se reflejará en todo el juego.\n\n"
            f"🔄 Volviendo al menú principal...",
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("◀️ VOLVER AL MENÚ PRINCIPAL", callback_data="menu_principal")
            ]])
        )
    else:
        await update.message.reply_text("❌ Error al actualizar el nombre. Intenta más tarde.")

    return ConversationHandler.END

async def cancelar_cambio_nombre(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.callback_query:
        await safe_answer(update.callback_query)
        # 🔒 FIX: _safe_edit_menus
        await _safe_edit_menus(
            update.callback_query,
            text=(
                "❌ Operación cancelada.\n\n"
                "Volviendo al menú de cuenta..."
            ),
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("◀️ VOLVER A MI CUENTA", callback_data="cuenta_menu")
            ]])
        )
    elif update.message:
        await update.message.reply_text(
            "❌ Operación cancelada.",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("◀️ VOLVER A MI CUENTA", callback_data="cuenta_menu")
            ]])
        )
    context.user_data.pop('nuevo_nombre', None)
    return ConversationHandler.END

def obtener_conversation_handler_cambiar_nombre():
    conv_handler = ConversationHandler(
        entry_points=[
            CallbackQueryHandler(menu_cambiar_nombre, pattern="^cuenta_cambiar_nombre$")
        ],
        states={
            CAMBIAR_NOMBRE_NUEVO: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_nuevo_nombre),
                CommandHandler("cancelar", cancelar_cambio_nombre),
                CallbackQueryHandler(cancelar_cambio_nombre, pattern="^cancelar_cambio_nombre$")
            ],
            CAMBIAR_NOMBRE_CONFIRMAR: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, confirmar_cambio_nombre),
                CommandHandler("cancelar", cancelar_cambio_nombre)
            ]
        },
        fallbacks=[
            CommandHandler("cancelar", cancelar_cambio_nombre),
            CallbackQueryHandler(cancelar_cambio_nombre, pattern="^cancelar_cambio_nombre$")
        ],
        name="cambiar_nombre_usuario",
        persistent=False,
        allow_reentry=True,
    )
    return conv_handler

# ================= RESTO DE HANDLERS =================

async def menu_mis_datos(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)

    user_id = query.from_user.id
    from auth_system import obtener_username
    username = obtener_username(user_id) or query.from_user.first_name or "Comandante"
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

    puede_acceder = await verificar_acceso_por_mantenimiento(update, context, universo_id)
    if not puede_acceder:
        return

    old_universo = get_current_universo()
    set_current_universo(universo_id)

    try:
        from auth_system import obtener_usuario_global

        universo_nombre = obtener_nombre_universo(universo_id)
        stats = obtener_estadisticas_usuario(user_id, universo_id)
        user_data = obtener_usuario_global(user_id)

        fecha_registro = user_data.get("fecha_registro", "Desconocida")
        if len(fecha_registro) > 10:
            fecha_registro = fecha_registro[:10]

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"📋 <b>MIS DATOS COMPLETOS</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌍 <b>UNIVERSO:</b> {universo_nombre}\n"
            f"👤 <b>COMANDANTE:</b> {username}\n"
            f"🆔 <b>ID INTERNO:</b> <code>{user_id}</code>\n"
            f"📅 <b>REGISTRO:</b> {fecha_registro}\n\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"🏆 <b>ESTADÍSTICAS DE COMBATE</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"⭐ PUNTUACIÓN TOTAL: {stats.get('puntuacion', 0):,}\n"
            f"⚔️ BATALLAS GANADAS: {stats.get('batallas_ganadas', 0)}\n"
            f"💀 NAVES ENEMIGAS DESTRUIDAS: {stats.get('naves_destruidas', 0):,}\n"
            f"🛡️ DEFENSAS ENEMIGAS DESTRUIDAS: {stats.get('defensas_destruidas', 0):,}\n"
            f"⚰️ NAVES PROPIAS PERDIDAS: {stats.get('naves_perdidas', 0):,}\n\n"
            f"🌀 ──────────────── 🌀"
        )

        keyboard = [[InlineKeyboardButton("◀️ VOLVER A MI CUENTA", callback_data="cuenta_menu")]]

        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MENUSS)

    except Exception as e:
        logger.error(f"Error en menu_mis_datos: {e}", exc_info=True)
        # 🔒 FIX: _safe_edit_menus
        await _safe_edit_menus(query, text=f"❌ Error: {str(e)[:200]}")
    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()

async def menu_estadisticas_completas(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)

    user_id = query.from_user.id
    from auth_system import obtener_username
    username = obtener_username(user_id) or query.from_user.first_name or "Comandante"
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

    puede_acceder = await verificar_acceso_por_mantenimiento(update, context, universo_id)
    if not puede_acceder:
        return

    old_universo = get_current_universo()
    set_current_universo(universo_id)

    try:
        universo_nombre = obtener_nombre_universo(universo_id)
        stats = obtener_estadisticas_usuario(user_id, universo_id)
        posicion, total_usuarios = obtener_posicion_ranking(user_id, universo_id)

        total_batallas = stats.get('batallas_ganadas', 0) + stats.get('batallas_perdidas', 0)
        efectividad = 0
        if total_batallas > 0:
            efectividad = int((stats.get('batallas_ganadas', 0) / total_batallas) * 100)

        barra_len = 10
        llenos = int(efectividad / 10)
        barra_efectividad = "█" * llenos + "░" * (barra_len - llenos)

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"📊 <b>ESTADÍSTICAS COMPLETAS</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"👤 <b>COMANDANTE:</b> {username}\n"
            f"🌍 <b>UNIVERSO:</b> {universo_nombre}\n\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"🏆 <b>RANKING GLOBAL</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"📊 POSICIÓN: #{posicion} de {total_usuarios}\n"
            f"⭐ PUNTUACIÓN: {stats.get('puntuacion', 0):,}\n\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"⚔️ <b>HISTORIAL DE GUERRA</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"🎯 BATALLAS TOTALES: {total_batallas}\n"
            f"✅ VICTORIAS: {stats.get('batallas_ganadas', 0)}\n"
            f"❌ DERROTAS: {stats.get('batallas_perdidas', 0)}\n"
            f"📊 EFECTIVIDAD: {barra_efectividad} {efectividad}%\n\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"💰 <b>ECONOMÍA</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"🔩 METAL PRODUCIDO: {stats.get('metal_producido', 0):,}\n"
            f"💎 CRISTAL PRODUCIDO: {stats.get('cristal_producido', 0):,}\n"
            f"🧪 DEUTERIO PRODUCIDO: {stats.get('deuterio_producido', 0):,}\n"
            f"🪙 NXT-20 GASTADO: {stats.get('nxt20_gastado', 0):,}\n\n"
            f"🌀 ──────────────── 🌀"
        )

        keyboard = [
            [InlineKeyboardButton("🔄 ACTUALIZAR", callback_data="cuenta_estadisticas")],
            [InlineKeyboardButton("◀️ VOLVER A MI CUENTA", callback_data="cuenta_menu")]
        ]

        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MENUSS)

    except Exception as e:
        logger.error(f"Error en menu_estadisticas_completas: {e}", exc_info=True)
        # 🔒 FIX: _safe_edit_menus
        await _safe_edit_menus(query, text=f"❌ Error: {str(e)[:200]}")
    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()

async def cerrar_sesion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)

    user_id = query.from_user.id
    username = query.from_user.first_name

    context.user_data.clear()
    clear_current_universo()

    try:
        from auth_system import cerrar_sesion as auth_cerrar_sesion
        auth_cerrar_sesion(user_id)
        logger.info(f"✅ Sesión cerrada en auth_system para {username}")
    except Exception as e:
        logger.error(f"Error cerrando sesión en auth_system: {e}")

    try:
        from database import _thread_local
        if hasattr(_thread_local, 'universo_id'):
            delattr(_thread_local, 'universo_id')
    except Exception:
        pass

    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"👋 <b>HASTA PRONTO, {username}</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"✅ Has cerrado sesión correctamente.\n\n"
        f"Tus datos han sido guardados.\n\n"
        f"Para volver a jugar, usa /start\n\n"
        f"🌀 ──────────────── 🌀"
    )

    keyboard = [[InlineKeyboardButton("🌍 INICIAR SESIÓN", callback_data="start")]]

    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MENUSS)
    logger.info(f"👋 Usuario {username} ({user_id}) cerró sesión completamente")

async def menu_cambiar_universo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)

    user_id = query.from_user.id

    from auth_system import obtener_usuario_global, obtener_universos

    usuario = obtener_usuario_global(user_id)
    universos_usuario = usuario.get("universos", [])
    todos_universos = obtener_universos()

    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"🌍 <b>SELECCIONAR UNIVERSO</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
    )

    keyboard = []

    if universos_usuario:
        mensaje += f"📋 <b>TUS UNIVERSOS:</b>\n"
        for uid in universos_usuario:
            u = next((x for x in todos_universos if x.get("id") == uid), None)
            if u:
                en_mantenimiento, _ = verificar_mantenimiento_universo(uid)
                if u.get("activo", True) and not en_mantenimiento:
                    mensaje += f"   • {u['nombre']}\n"
                    keyboard.append([InlineKeyboardButton(
                        f"🎮 JUGAR EN {u['nombre']}",
                        callback_data=f"cambiar_universo_{uid}"
                    )])
                elif en_mantenimiento:
                    mensaje += f"   • 🔧 {u['nombre']} (MANTENIMIENTO - Solo admins)\n"
                else:
                    mensaje += f"   • 🔒 {u['nombre']} (CERRADO)\n"
        mensaje += f"\n"

    universos_nuevos = [u for u in todos_universos if u.get("id") not in universos_usuario]
    if universos_nuevos:
        mensaje += f"✨ <b>UNIVERSOS NUEVOS:</b>\n"
        for u in universos_nuevos[:5]:
            en_mantenimiento, _ = verificar_mantenimiento_universo(u.get("id"))
            if u.get("activo", True) and not en_mantenimiento:
                mensaje += f"   • {u['nombre']} (👥 {u.get('poblacion', 0)} usuarios)\n"
                keyboard.append([InlineKeyboardButton(
                    f"➕ CREAR EN {u['nombre']}",
                    callback_data=f"crear_en_universo_{u['id']}"
                )])
            elif en_mantenimiento:
                mensaje += f"   • 🔧 {u['nombre']} (MANTENIMIENTO - Solo admins)\n"
            else:
                mensaje += f"   • 🔒 {u['nombre']} (CERRADO)\n"

    mensaje += f"\n🌀 ──────────────── 🌀"
    keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="cuenta_menu")])

    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MENUSS)

# ================= 🪤 BOTÓN SIMULADOR DE BATALLAS (CORREGIDO CON VERIFICACIÓN) =================

async def menu_simulador(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)

    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

    puede_acceder = await verificar_acceso_por_mantenimiento(update, context, universo_id)
    if not puede_acceder:
        return

    if not esta_activo("simulador_batalla", universo_id):
        nombre = MODULOS_DISPONIBLES.get("simulador_batalla", "SIMULADOR")
        await enviar_menu_con_foto(
            update,
            f"🔒 <b>{nombre} DESACTIVADO</b>\n\n"
            f"El simulador de batallas no está disponible en este universo.\n"
            "Por favor, consulta con la administración.\n\n"
            "🌀 ──────────────── 🌀",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]],
            "HTML",
            IMAGEN_FLOTA
        )
        return

    try:
        from simulador import iniciar_simulador
        return await iniciar_simulador(update, context)
    except ImportError as e:
        logger.error(f"Error importando simulador: {e}")
        await enviar_menu_con_foto(
            update,
            "❌ <b>ERROR: SIMULADOR NO DISPONIBLE</b>\n\n"
            "El módulo de simulación no está instalado correctamente.\n"
            "Contacta al administrador.\n\n"
            "🌀 ──────────────── 🌀",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]],
            "HTML",
            IMAGEN_FLOTA
        )
        return ConversationHandler.END

# ================= 🎯 MENÚ DE MISIONES PRINCIPAL (CON BOTONES ELIMINADOS) =================

async def menu_misiones_principal(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)

    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

    puede_acceder = await verificar_acceso_por_mantenimiento(update, context, universo_id)
    if not puede_acceder:
        return

    try:
        from misiones import menu_misiones_principal
        return await menu_misiones_principal(update, context)
    except ImportError as e:
        logger.error(f"Error importando misiones: {e}")
        await enviar_menu_con_foto(
            update,
            "❌ <b>MISIONES NO DISPONIBLE</b>\n\n"
            "El módulo de misiones no está instalado correctamente.\n"
            "Contacta al administrador.\n\n"
            "🌀 ──────────────── 🌀",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal")]],
            "HTML",
            IMAGEN_FLOTA
        )

# ================= 📚 MENÚ DE MISIONES DIARIAS =================

async def menu_misiones_diarias(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)

    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

    puede_acceder = await verificar_acceso_por_mantenimiento(update, context, universo_id)
    if not puede_acceder:
        return

    try:
        from misiones_diarias import menu_misiones_diarias
        return await menu_misiones_diarias(update, context)
    except ImportError as e:
        logger.error(f"Error importando misiones diarias: {e}")
        await enviar_menu_con_foto(
            update,
            "❌ <b>MISIONES DIARIAS NO DISPONIBLE</b>\n\n"
            "El módulo de misiones diarias no está instalado correctamente.\n"
            "Contacta al administrador.\n\n"
            "🌀 ──────────────── 🌀",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal")]],
            "HTML",
            IMAGEN_MICIONES
        )

# ================= EXPORTAR =================

__all__ = [
    'menu_principal',
    'menu_mop',
    'menu_recursos_handler',
    'menu_edificios_handler',
    'menu_cambiar_universo',
    'menu_cuenta_principal',
    'menu_mis_datos',
    'menu_estadisticas_completas',
    'menu_cambiar_contrasena',
    'menu_inventario_cofres',
    'ajustar_cantidad_cofre',
    'confirmar_apertura_cofres',
    'cerrar_sesion',
    'ver_todas_colas_handler',
    'menu_galaxia',
    'galaxia_selector_handler',
    'recibir_sistema',
    'recibir_busqueda_manual',
    'cancelar_galaxia',
    'menu_simulador',
    'menu_misiones_principal',
    'menu_misiones_diarias',
    'ESTADO_ESPECTANDO_SISTEMA',
    'ESTADO_ESPECTANDO_BUSQUEDA',
    'obtener_conversation_handler_cambiar_contrasena',
    'CAMBIAR_CONTRASENA_ACTUAL',
    'CAMBIAR_CONTRASENA_NUEVA',
    'CAMBIAR_CONTRASENA_CONFIRMAR',
    'CAMBIAR_NOMBRE_NUEVO',
    'CAMBIAR_NOMBRE_CONFIRMAR',
    'obtener_conversation_handler_cambiar_nombre',
    'safe_answer',
    '_safe_edit_menus',
    '_obtener_imagen_menu_principal',
    'IMAGENES_MENU_PRINCIPAL',
    'GUERRA_AVANZADA_DISPONIBLE',
    'war_menu',
]
