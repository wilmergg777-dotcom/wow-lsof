# sistema_misiones/sac.py
# -*- coding: utf-8 -*-
"""
⚔️ Sistema de Ataque Coordinado (SAC) - Versión extendida
- Creación desde misión en vuelo
- Invitaciones a aliados
- Dos modos de ataque: Grupo y Solitario
- Integración con Salón de la Fama
📸 TODOS LOS MENÚS CON IMAGEN (sac.jpg)
🔧 SEPARADORES UNIFICADOS (20 caracteres)

🔒 FIX CRÍTICO: _ejecutar_sac_grupo y _ejecutar_sac_solitario ahora validan
                 TODOS los recursos/naves antes de descontar nada. Antes, si el
                 3er participante fallaba, los 2 primeros ya habían perdido sus
                 recursos sin que se creara la misión.
🔒 FIX CRÍTICO: rollback de recursos y flota si falla guardar_mision.
🔒 FIX CRÍTICO: _ejecutar_sac_grupo y _ejecutar_sac_solitario ahora usan
                 enviar_menu_con_foto (o _safe_edit) para no romper si el
                 mensaje tiene foto.
🔒 FIX: sac_ejecutar_modo verifica save_json y usa setdefault en data[sac_id].
🔒 FIX: botón sac_invitar_menu:{sac_id} ahora tiene handler implementado.
🔒 FIX: query.answer() con try/except en todos los handlers.
🔒 FIX: sac_callback_handler con try/except global y guard de query None.
🔒 FIX: imports duplicados eliminados (random, time, guardar_mision).
"""

import logging
import random
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, ConversationHandler
from telegram.error import BadRequest

from database import load_json, save_json, get_current_universo
from auth_system import obtener_username, enviar_menu_con_foto
from utils import abreviar_numero
from .config import INVITACIONES_SAC_FILE, SAC_ACTIVOS_FILE
from .calculos import calcular_tiempo_vuelo, calcular_tiempo_vuelta, calcular_consumo_deuterio
from .modelos import Mision, TipoMision, EstadoMision, FaseMision, Coordenadas, Flota
from .base_datos import guardar_mision, obtener_misiones_usuario

logger = logging.getLogger(__name__)

# Estados para SAC
ESTADO_SAC_PEDIR_COORDS = 10
ESTADO_SAC_SELECCIONAR_ALIADO = 11
ESTADO_SAC_GESTION = 12
ESTADO_SAC_UNIRSE_SELECCION = 13
ESTADO_SAC_SELECCION_NAVES = 14
ESTADO_SAC_SELECCION_MODO = 15

# ============================================================
# HELPER: edición segura de mensajes con foto
# ============================================================

async def _safe_edit_sac(query, text=None, **kwargs):
    """Edita un mensaje que puede tener foto. Cae a edit_message_caption si falla."""
    try:
        return await query.edit_message_text(text=text, **kwargs)
    except BadRequest as e:
        if "no text in the message to edit" in str(e).lower():
            cap_kwargs = {}
            for k in ("parse_mode", "reply_markup", "disable_notification"):
                if k in kwargs and kwargs[k] is not None:
                    cap_kwargs[k] = kwargs[k]
            return await query.edit_message_caption(caption=text, **cap_kwargs)
        raise
    except Exception:
        raise

# ============================================================
# FUNCIONES AUXILIARES
# ============================================================

def _redondear_a_5(valor: int) -> int:
    return round(valor / 5) * 5

def _obtener_miembros_alianza(user_id: int, universo_id: int) -> List[int]:
    """Obtiene los IDs de los miembros de la alianza del usuario."""
    try:
        from alianza import obtener_miembros_alianza
        return obtener_miembros_alianza(user_id, universo_id)
    except Exception:
        return []

def _obtener_info_orbita(galaxia, sistema, orbita, universo_id):
    """Obtiene información de una órbita."""
    from galaxia import obtener_info_orbita
    return obtener_info_orbita(galaxia, sistema, orbita, universo_id)

# ============================================================
# CREACIÓN DE SAC DESDE MISIÓN EN VUELO
# ============================================================

async def crear_sac_desde_mision(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Callback llamado desde el botón "Crear SAC" en el listado de misiones activas.
    Espera el parámetro mision_id en el callback: mision_sac_crear:{mision_id}
    """
    query = update.callback_query
    try:
        await query.answer()
    except Exception:
        pass

    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

    # Extraer mision_id del callback
    data = query.data
    mision_id = data.replace("mision_sac_crear:", "")

    # Obtener la misión completa
    try:
        from .base_datos import MisionRepository
        repo = MisionRepository(universo_id)
        mision = repo.get(mision_id)
    except Exception as e:
        logger.error(f"❌ Error obteniendo misión {mision_id}: {e}")
        mision = None

    if not mision:
        mensaje = "❌ Misión no encontrada."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="mision_ver")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/sac.jpg")
        return

    # Verificar que la misión sea de tipo ataque
    if mision.tipo.value not in ["ataque", "ataque_sac"]:
        mensaje = "❌ Solo puedes crear un SAC desde una misión de ataque."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="mision_ver")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/sac.jpg")
        return

    # Guardar coordenadas del destino y defensor
    coords = {
        "galaxia": mision.destino_coords.galaxia,
        "sistema": mision.destino_coords.sistema,
        "orbita": mision.destino_coords.orbita
    }
    context.user_data['sac_coords'] = coords
    context.user_data['sac_objetivo'] = mision.defensor
    context.user_data['sac_mision_origen'] = mision_id

    # Obtener aliados
    aliados = _obtener_miembros_alianza(user_id, universo_id)
    if not aliados:
        mensaje = (
            "❌ No tienes aliados para invitar.\n"
            "Necesitas estar en una alianza con al menos 2 miembros."
        )
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="mision_ver")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/sac.jpg")
        return

    # Mostrar aliados para invitar
    coord_str = f"{coords['galaxia']}:{coords['sistema']}:{coords['orbita']}"
    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"⚔️ <b>CREAR SAC DESDE MISIÓN</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"🎯 Objetivo: {coord_str}\n"
        f"👤 Defensor: {obtener_username(mision.defensor)}\n"
        f"📋 Misión origen: {mision_id[-12:]}\n\n"
        f"Selecciona los aliados para invitar:\n"
        f"🌀 ──────────────── 🌀"
    )

    keyboard = []
    for aliado_id in aliados[:10]:
        nombre = obtener_username(aliado_id)
        keyboard.append([
            InlineKeyboardButton(f"👤 {nombre}", callback_data=f"sac_invitar_aliado_{aliado_id}")
        ])

    keyboard.append([InlineKeyboardButton("🚀 LANZAR SAC", callback_data="sac_lanzar_directo")])
    keyboard.append([InlineKeyboardButton("◀️ CANCELAR", callback_data="mision_ver")])

    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/sac.jpg")
    return ESTADO_SAC_SELECCIONAR_ALIADO

# ============================================================
# INVITACIONES
# ============================================================

async def sac_invitar_aliado(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Invita a un aliado al SAC."""
    query = update.callback_query
    try:
        await query.answer()
    except Exception:
        pass

    try:
        aliado_id = int(query.data.split("_")[3])
    except (ValueError, IndexError):
        return

    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
    coords = context.user_data.get('sac_coords', {})

    if not coords:
        mensaje = "❌ No hay SAC en curso. Vuelve a intentarlo."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="sac_menu")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/sac.jpg")
        return

    # Crear invitación
    invitacion = {
        "invitador": user_id,
        "invitador_username": obtener_username(user_id),
        "coords": coords,
        "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "estado": "pendiente",
        "mision_origen": context.user_data.get('sac_mision_origen', '')
    }

    data = load_json(INVITACIONES_SAC_FILE, {}, universo_id=universo_id)
    uid = str(aliado_id)
    if uid not in data:
        data[uid] = []
    data[uid].append(invitacion)
    save_json(INVITACIONES_SAC_FILE, data, universo_id=universo_id)

    # Notificar al aliado
    try:
        await context.bot.send_message(
            chat_id=aliado_id,
            text=(
                f"🌀 ──────────────── 🌀\n"
                f"🤝 <b>INVITACIÓN A SAC</b>\n"
                f"🌀 ──────────────── 🌀\n\n"
                f"👤 {obtener_username(user_id)} te ha invitado a un ataque coordinado.\n"
                f"🎯 Objetivo: {coords.get('galaxia')}:{coords.get('sistema')}:{coords.get('orbita')}\n\n"
                f"Selecciona tus naves y únete al ataque.\n"
                f"🌀 ──────────────── 🌀"
            ),
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("🤝 UNIRME AL SAC", callback_data="sac_unirse_menu")
            ]]),
            parse_mode="HTML"
        )
    except Exception as e:
        logger.error(f"Error notificando a {aliado_id}: {e}")

    mensaje = f"✅ Invitación enviada a {obtener_username(aliado_id)}.\nEspera a que confirme su participación."
    keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="sac_menu")]]
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/sac.jpg")

async def sac_invitar_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🔒 NUEVO: menú para invitar más aliados a un SAC ya existente."""
    query = update.callback_query
    try:
        await query.answer()
    except Exception:
        pass

    try:
        sac_id = query.data.split(":")[1]
    except (IndexError, ValueError):
        return

    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

    sac_data = load_json(SAC_ACTIVOS_FILE, {}, universo_id=universo_id).get(sac_id)
    if not sac_data:
        mensaje = "❌ SAC no encontrado."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="sac_menu")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/sac.jpg")
        return

    if sac_data.get("iniciador") != user_id:
        mensaje = "❌ Solo el iniciador puede invitar a más aliados."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="sac_menu")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/sac.jpg")
        return

    coords = sac_data.get("coords", {})
    context.user_data['sac_coords'] = coords
    context.user_data['sac_actual'] = sac_id
    participantes = sac_data.get("participantes", [])

    # Aliados que aún no están en el SAC
    aliados = _obtener_miembros_alianza(user_id, universo_id)
    candidatos = [a for a in aliados if a not in participantes and a != user_id]

    coord_str = f"{coords.get('galaxia', 1)}:{coords.get('sistema', 1)}:{coords.get('orbita', 1)}"

    if not candidatos:
        mensaje = (
            f"📭 No hay más aliados disponibles para invitar.\n\n"
            f"🎯 Objetivo: {coord_str}"
        )
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data=f"sac_gestionar:{sac_id}")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/sac.jpg")
        return

    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"📩 <b>INVITAR ALIADOS AL SAC</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"🎯 Objetivo: {coord_str}\n\n"
        f"Selecciona a quién invitar:\n"
    )

    keyboard = []
    for aliado_id in candidatos[:10]:
        nombre = obtener_username(aliado_id)
        keyboard.append([
            InlineKeyboardButton(f"👤 {nombre}", callback_data=f"sac_invitar_aliado_{aliado_id}")
        ])

    keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data=f"sac_gestionar:{sac_id}")])

    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/sac.jpg")

# ============================================================
# UNIRSE A SAC
# ============================================================

async def sac_unirse_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Muestra las invitaciones pendientes y permite unirse."""
    query = update.callback_query
    try:
        await query.answer()
    except Exception:
        pass

    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

    invitaciones = obtener_invitaciones_usuario(user_id, universo_id)

    if not invitaciones:
        mensaje = "📭 No tienes invitaciones SAC pendientes."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/sac.jpg")
        return

    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"🤝 <b>INVITACIONES SAC PENDIENTES</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
    )

    keyboard = []
    for idx, inv in enumerate(invitaciones):
        invitador = inv.get("invitador_username", f"Usuario {inv.get('invitador')}")
        coords = inv.get("coords", {})
        coord_str = f"{coords.get('galaxia', 1)}:{coords.get('sistema', 1)}:{coords.get('orbita', 1)}"
        fecha = inv.get("fecha", "")[:16]

        mensaje += f"{idx+1}. 👤 {invitador} - 🎯 {coord_str}\n"
        mensaje += f"   📅 {fecha}\n\n"

        keyboard.append([
            InlineKeyboardButton(
                f"✅ UNIRME A {invitador}",
                callback_data=f"sac_unirse_sel_{idx}"
            )
        ])

    mensaje += f"🌀 ──────────────── 🌀"
    keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")])

    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/sac.jpg")
    return ESTADO_SAC_UNIRSE_SELECCION

async def sac_unirse_seleccionar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Selecciona una invitación y comienza el flujo de selección de naves."""
    query = update.callback_query
    try:
        await query.answer()
    except Exception:
        pass

    try:
        idx = int(query.data.split("_")[3])
    except (ValueError, IndexError):
        return

    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

    invitaciones = obtener_invitaciones_usuario(user_id, universo_id)
    if idx >= len(invitaciones):
        mensaje = "❌ Invitación no encontrada."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="sac_unirse_menu")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/sac.jpg")
        return

    invitacion = invitaciones[idx]
    context.user_data['sac_invitacion'] = invitacion
    context.user_data['sac_coords'] = invitacion.get("coords", {})
    context.user_data['sac_objetivo'] = invitacion.get("invitador")

    # Inicializar selección
    context.user_data['sac_naves_seleccion'] = {}

    await _mostrar_menu_seleccion_naves_sac(update, context, query.message)

# ============================================================
# SELECCIÓN DE NAVES
# ============================================================

async def _mostrar_menu_seleccion_naves_sac(update: Update, context: ContextTypes.DEFAULT_TYPE, message):
    """Muestra el menú de selección de naves con botones +/- y MAX."""
    # user_id robusto (soporta callback y mensaje)
    if update.callback_query:
        user_id = update.callback_query.from_user.id
    elif update.effective_user:
        user_id = update.effective_user.id
    else:
        return

    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

    from flota import obtener_flota, CONFIG_NAVES
    flota = obtener_flota(user_id, universo_id)
    seleccion = context.user_data.get('sac_naves_seleccion', {})
    coords = context.user_data.get('sac_coords', {})

    # Solo naves de combate
    naves_disponibles = {}
    for nave, cantidad in flota.items():
        if cantidad > 0 and nave in CONFIG_NAVES and CONFIG_NAVES[nave].get("ataque", 0) > 0:
            naves_disponibles[nave] = cantidad

    if not naves_disponibles:
        mensaje = (
            "❌ No tienes naves de combate disponibles.\n"
            "Construye naves en el hangar primero."
        )
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/sac.jpg")
        return

    # Inicializar claves para las naves del usuario
    for nave in naves_disponibles:
        if nave not in seleccion:
            seleccion[nave] = 0
    context.user_data['sac_naves_seleccion'] = seleccion

    coord_str = f"{coords.get('galaxia', 1)}:{coords.get('sistema', 1)}:{coords.get('orbita', 1)}"

    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"⚔️ <b>SAC - SELECCIONAR NAVES</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"🎯 Objetivo: {coord_str}\n\n"
        f"Selecciona las naves para el ataque coordinado.\n\n"
    )

    keyboard = []
    for nave, max_cant in naves_disponibles.items():
        config = CONFIG_NAVES.get(nave, {})
        icono = config.get("icono", "🚀")
        nombre = config.get("nombre", nave)
        cant_sel = seleccion.get(nave, 0)
        restante = max_cant - cant_sel

        mensaje += f"{icono} <b>{nombre}</b> | Seleccionadas: <b>{cant_sel}</b> / {max_cant}\n"

        fila = [InlineKeyboardButton(icono, callback_data="sac_noop")]

        if cant_sel == 0:
            p50 = _redondear_a_5(max_cant * 0.5)
            p80 = _redondear_a_5(max_cant * 0.8)
            if p50 > 0:
                fila.append(InlineKeyboardButton(f"+{p50}", callback_data=f"sac_sel2:{nave}:+{p50}"))
            if p80 > 0 and p80 != p50:
                fila.append(InlineKeyboardButton(f"+{p80}", callback_data=f"sac_sel2:{nave}:+{p80}"))
            if restante > 0:
                fila.append(InlineKeyboardButton("MAX", callback_data=f"sac_sel2:{nave}:+{restante}"))
        else:
            p10 = _redondear_a_5(max_cant * 0.1)
            p50 = _redondear_a_5(max_cant * 0.5)
            p80 = _redondear_a_5(max_cant * 0.8)

            resta10 = min(cant_sel, p10)
            resta50 = min(cant_sel, p50)
            if resta10 > 0:
                fila.append(InlineKeyboardButton(f"-{resta10}", callback_data=f"sac_sel2:{nave}:-{resta10}"))
            if resta50 > 0 and resta50 != resta10:
                fila.append(InlineKeyboardButton(f"-{resta50}", callback_data=f"sac_sel2:{nave}:-{resta50}"))

            suma50 = min(restante, p50)
            suma80 = min(restante, p80)
            if suma50 > 0:
                fila.append(InlineKeyboardButton(f"+{suma50}", callback_data=f"sac_sel2:{nave}:+{suma50}"))
            if suma80 > 0 and suma80 != suma50:
                fila.append(InlineKeyboardButton(f"+{suma80}", callback_data=f"sac_sel2:{nave}:+{suma80}"))
            if restante > 0:
                fila.append(InlineKeyboardButton("MAX", callback_data=f"sac_sel2:{nave}:+{restante}"))

        keyboard.append(fila)

    total_naves_sel = sum(seleccion.values())
    mensaje += f"\n📊 <b>Total naves seleccionadas:</b> {total_naves_sel}"
    mensaje += f"\n\n🌀 ──────────────── 🌀"

    keyboard.append([
        InlineKeyboardButton("✅ CONFIRMAR NAVES", callback_data="sac_confirmar_naves"),
        InlineKeyboardButton("❌ CANCELAR", callback_data="sac_menu")
    ])

    reply_markup = InlineKeyboardMarkup(keyboard)

    if update.callback_query:
        await _safe_edit_sac(update.callback_query, text=mensaje, reply_markup=reply_markup, parse_mode="HTML")
    else:
        await message.reply_text(text=mensaje, reply_markup=reply_markup, parse_mode="HTML")

    return ESTADO_SAC_SELECCION_NAVES

async def sac_ajustar_naves(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Maneja los ajustes de naves (botones +/- y MAX)."""
    query = update.callback_query
    try:
        await query.answer()
    except Exception:
        pass

    data = query.data
    partes = data.split(':')
    if len(partes) != 3:
        return

    nave = partes[1]
    try:
        cambio = int(partes[2])
    except ValueError:
        return

    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

    from flota import obtener_flota
    flota = obtener_flota(user_id, universo_id)

    if nave not in flota or flota[nave] <= 0:
        try:
            await query.answer("❌ No tienes esta nave disponible.", show_alert=True)
        except Exception:
            pass
        return

    seleccion = context.user_data.get('sac_naves_seleccion', {})
    actual = seleccion.get(nave, 0)
    max_cant = flota[nave]

    nuevo = actual + cambio
    if nuevo < 0:
        nuevo = 0
    if nuevo > max_cant:
        nuevo = max_cant

    seleccion[nave] = nuevo
    context.user_data['sac_naves_seleccion'] = seleccion

    await _mostrar_menu_seleccion_naves_sac(update, context, query.message)

async def sac_confirmar_naves(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Confirma las naves seleccionadas y pasa a la selección de modo."""
    query = update.callback_query
    try:
        await query.answer()
    except Exception:
        pass

    seleccion = context.user_data.get('sac_naves_seleccion', {})
    naves_enviadas = {nave: cant for nave, cant in seleccion.items() if cant > 0}

    if not naves_enviadas:
        mensaje = "❌ No has seleccionado ninguna nave."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="sac_menu")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/sac.jpg")
        return

    context.user_data['sac_naves'] = naves_enviadas

    # Mostrar selección de modo
    await _mostrar_seleccion_modo(update, context, query.message)

async def _mostrar_seleccion_modo(update: Update, context: ContextTypes.DEFAULT_TYPE, message):
    """Muestra los botones para elegir entre ataque en grupo o solitario."""
    coords = context.user_data.get('sac_coords', {})
    coord_str = f"{coords.get('galaxia', 1)}:{coords.get('sistema', 1)}:{coords.get('orbita', 1)}"
    naves = context.user_data.get('sac_naves', {})
    total_naves = sum(naves.values())

    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"⚔️ <b>SAC - SELECCIONAR MODO DE ATAQUE</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"🎯 Objetivo: {coord_str}\n"
        f"🚀 Naves seleccionadas: {total_naves}\n\n"
        f"Selecciona el modo de ataque:\n\n"
        f"🔹 <b>ATAQUE EN GRUPO</b>\n"
        f"   - Se recalcula el tiempo de vuelo para todos los participantes\n"
        f"   - Las naves de todos se suman en una sola batalla\n"
        f"   - Mayor poder de fuego, pero más riesgo\n\n"
        f"🔸 <b>ATAQUE SOLITARIO</b>\n"
        f"   - Cada participante mantiene su propio tiempo de vuelo\n"
        f"   - Cada uno libra su propia batalla individual\n"
        f"   - Menos coordinación, pero más autonomía\n\n"
        f"🌀 ──────────────── 🌀"
    )

    keyboard = [
        [InlineKeyboardButton("⚔️ ATAQUE EN GRUPO", callback_data="sac_modo_grupo")],
        [InlineKeyboardButton("⚔️ ATAQUE SOLITARIO", callback_data="sac_modo_solitario")],
        [InlineKeyboardButton("◀️ VOLVER", callback_data="sac_menu")]
    ]

    if update.callback_query:
        await _safe_edit_sac(update.callback_query, text=mensaje, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")
    else:
        await message.reply_text(text=mensaje, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")

    return ESTADO_SAC_SELECCION_MODO

# ============================================================
# EJECUCIÓN DEL SAC
# ============================================================

async def sac_ejecutar_modo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Ejecuta el SAC según el modo seleccionado."""
    query = update.callback_query
    try:
        await query.answer()
    except Exception:
        pass

    modo = query.data.replace("sac_modo_", "")
    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

    coords = context.user_data.get('sac_coords', {})
    naves = context.user_data.get('sac_naves', {})
    objetivo_id = context.user_data.get('sac_objetivo')
    mision_origen = context.user_data.get('sac_mision_origen', '')

    if not coords or not naves:
        mensaje = "❌ Datos del SAC incompletos."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="sac_menu")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/sac.jpg")
        return

    # Obtener información del defensor
    from galaxia import obtener_info_orbita
    info = obtener_info_orbita(coords['galaxia'], coords['sistema'], coords['orbita'], universo_id)
    if not info.get("ocupado"):
        mensaje = "❌ El objetivo ya no está ocupado."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="sac_menu")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/sac.jpg")
        return

    # Verificar si el SAC ya existe o hay que crearlo
    sac_id = context.user_data.get('sac_actual')
    data = load_json(SAC_ACTIVOS_FILE, {}, universo_id=universo_id)

    if not sac_id:
        # Crear nuevo SAC
        sac_id = f"sac_{int(time.time())}_{random.randint(1000, 9999)}"
        data[sac_id] = {
            "iniciador": user_id,
            "coords": coords,
            "participantes": [user_id],
            "flotas": {str(user_id): naves},
            "estado": "formando",
            "creado": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "lanzado": None,
            "fase": "formando",
            "modo": modo,
            "mision_origen": mision_origen
        }
    else:
        # Unirse al SAC existente
        if sac_id not in data:
            mensaje = "❌ El SAC ya no existe."
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="sac_menu")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/sac.jpg")
            return
        # 🔒 FIX: setdefault en vez de asumir estructura
        data[sac_id].setdefault("participantes", [])
        data[sac_id].setdefault("flotas", {})
        if user_id not in data[sac_id]["participantes"]:
            data[sac_id]["participantes"].append(user_id)
        data[sac_id]["flotas"][str(user_id)] = naves
        if "modo" not in data[sac_id]:
            data[sac_id]["modo"] = modo

    context.user_data['sac_actual'] = sac_id

    # 🔒 FIX: verificar guardado del SAC
    if not save_json(SAC_ACTIVOS_FILE, data, universo_id=universo_id):
        mensaje = "❌ Error al registrar el SAC. Inténtalo de nuevo."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="sac_menu")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/sac.jpg")
        return

    # Notificar al iniciador si no es él mismo
    iniciador_id = data[sac_id].get("iniciador")
    if iniciador_id and iniciador_id != user_id:
        try:
            await context.bot.send_message(
                chat_id=iniciador_id,
                text=(
                    f"🤝 <b>Nuevo participante en tu SAC</b>\n\n"
                    f"👤 {obtener_username(user_id)} se ha unido al SAC.\n"
                    f"🎯 Objetivo: {coords['galaxia']}:{coords['sistema']}:{coords['orbita']}\n"
                    f"🚀 Naves enviadas: {sum(naves.values())}\n\n"
                    f"Usa 'Gestionar SAC' para lanzar el ataque."
                ),
                parse_mode="HTML"
            )
        except Exception as e:
            logger.error(f"Error notificando al iniciador: {e}")

    # Mensaje de confirmación
    mensaje = (
        f"✅ ¡Te has unido al SAC!\n\n"
        f"🎯 Objetivo: {coords['galaxia']}:{coords['sistema']}:{coords['orbita']}\n"
        f"🚀 Naves enviadas: {sum(naves.values())}\n"
        f"⚔️ Modo: {modo.upper()}\n\n"
        f"Espera a que el iniciador lance el ataque.\n"
        f"Recibirás una notificación cuando comience."
    )
    keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/sac.jpg")

async def sac_lanzar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Lanza el SAC (solo el iniciador)."""
    query = update.callback_query
    try:
        await query.answer()
    except Exception:
        pass

    data = query.data
    try:
        sac_id = data.split(":")[1]
    except IndexError:
        return

    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

    sac_data = load_json(SAC_ACTIVOS_FILE, {}, universo_id=universo_id).get(sac_id)
    if not sac_data:
        mensaje = "❌ SAC no encontrado."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="sac_menu")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/sac.jpg")
        return

    if sac_data.get("iniciador") != user_id:
        mensaje = "❌ Solo el iniciador puede lanzar el SAC."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="sac_menu")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/sac.jpg")
        return

    if sac_data.get("estado") != "formando":
        mensaje = "❌ El SAC ya fue lanzado."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="sac_menu")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/sac.jpg")
        return

    participantes = sac_data.get("participantes", [])
    flotas = sac_data.get("flotas", {})
    modo = sac_data.get("modo", "solitario")
    coords = sac_data.get("coords", {})

    # Verificar que todos los participantes tengan flota
    participantes_sin_flota = []
    for uid in participantes:
        if str(uid) not in flotas or not flotas[str(uid)]:
            participantes_sin_flota.append(obtener_username(uid))

    if participantes_sin_flota:
        mensaje = (
            f"❌ Los siguientes participantes no han seleccionado naves:\n"
            f"{', '.join(participantes_sin_flota)}\n\n"
            f"Espera a que todos seleccionen sus naves."
        )
        keyboard = [[InlineKeyboardButton("🔄 ACTUALIZAR", callback_data=f"sac_gestionar:{sac_id}")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/sac.jpg")
        return

    # Obtener defensor
    from galaxia import obtener_info_orbita
    info = obtener_info_orbita(coords['galaxia'], coords['sistema'], coords['orbita'], universo_id)
    if not info.get("ocupado"):
        mensaje = "❌ El objetivo ya no está ocupado."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="sac_menu")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/sac.jpg")
        return
    defensor_id = info.get("propietario")

    # Ejecutar según modo
    if modo == "grupo":
        exito = await _ejecutar_sac_grupo(update, context, sac_id, participantes, flotas, coords, defensor_id, universo_id)
    else:
        exito = await _ejecutar_sac_solitario(update, context, sac_id, participantes, flotas, coords, defensor_id, universo_id)

    if not exito:
        mensaje = (
            "❌ <b>Error al lanzar el SAC</b>\n\n"
            "No se pudieron crear las misiones. Tus recursos y naves han sido devueltos.\n"
            "Intenta de nuevo más tarde."
        )
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="sac_menu")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/sac.jpg")
        return

    # Marcar SAC como lanzado
    data_actual = load_json(SAC_ACTIVOS_FILE, {}, universo_id=universo_id)
    data_actual[sac_id]["estado"] = "en_vuelo"
    data_actual[sac_id]["lanzado"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    data_actual[sac_id]["fase"] = "ida"
    save_json(SAC_ACTIVOS_FILE, data_actual, universo_id=universo_id)

    # Notificar a todos
    coord_str = f"{coords['galaxia']}:{coords['sistema']}:{coords['orbita']}"
    for uid in participantes:
        if uid != user_id:
            try:
                await context.bot.send_message(
                    chat_id=uid,
                    text=(
                        f"🚀 <b>¡EL SAC HA SIDO LANZADO!</b>\n\n"
                        f"🎯 Objetivo: {coord_str}\n"
                        f"👤 Iniciador: @{obtener_username(user_id)}\n"
                        f"⚔️ Modo: {modo.upper()}\n\n"
                        f"Recibirás el resultado cuando la batalla termine."
                    ),
                    parse_mode="HTML"
                )
            except Exception as e:
                logger.error(f"Error notificando a {uid}: {e}")

    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"🚀 <b>SAC LANZADO</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"🎯 Objetivo: {coord_str}\n"
        f"👥 Participantes: {len(participantes)}\n"
        f"⚔️ Modo: {modo.upper()}\n\n"
        f"✅ Todas las misiones han sido enviadas.\n\n"
        f"Recibirás el resultado cuando las flotas lleguen a destino.\n\n"
        f"🌀 ──────────────── 🌀"
    )
    keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="sac_menu")]]
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/sac.jpg")

async def _ejecutar_sac_grupo(update, context, sac_id, participantes, flotas, coords_destino, defensor_id, universo_id) -> bool:
    """
    Ejecuta el modo GRUPO con validación previa.
    🔒 FIX CRÍTICO: valida TODO antes de descontar nada. Rollback si falla guardar_mision.
    """
    from flota import obtener_flota, guardar_flota
    from recursos import obtener_recursos_usuario, guardar_recursos_usuario
    from galaxia import obtener_planeta_principal, calcular_distancia
    from razas_facciones import obtener_factor_velocidad

    # Obtener origen del iniciador
    iniciador_id = participantes[0]
    origen = obtener_planeta_principal(iniciador_id, universo_id)
    if not origen:
        logger.error(f"❌ El iniciador {iniciador_id} no tiene planeta principal.")
        return False
    coords_origen = origen.get("coordenadas")
    if not coords_origen:
        logger.error(f"❌ El iniciador {iniciador_id} no tiene coordenadas válidas.")
        return False

    # Calcular distancia y tiempo base
    distancia = calcular_distancia(coords_origen, coords_destino)
    factor_velocidad = obtener_factor_velocidad(iniciador_id, universo_id)
    tiempo_ida = calcular_tiempo_vuelo(distancia, factor_velocidad)
    tiempo_vuelta = calcular_tiempo_vuelta(tiempo_ida)

    # Combinar todas las flotas
    naves_combinadas = {}
    for uid, flota in flotas.items():
        for nave, cant in flota.items():
            naves_combinadas[nave] = naves_combinadas.get(nave, 0) + cant

    if not naves_combinadas:
        logger.error("❌ No hay naves para el SAC en grupo.")
        return False

    # 🔒 FIX CRÍTICO: VALIDAR TODO ANTES DE DESCONTAR
    consumo_total = calcular_consumo_deuterio(distancia, naves_combinadas)
    total_naves = sum(naves_combinadas.values())

    # Precalcular consumo por usuario y validar todo
    consumos_por_usuario = {}
    for uid_str, flota in flotas.items():
        uid = int(uid_str)
        naves_uid = sum(flota.values())
        consumo_uid = int(consumo_total * (naves_uid / total_naves)) if total_naves > 0 else 0
        consumos_por_usuario[uid] = consumo_uid

        recursos = obtener_recursos_usuario(uid, universo_id)
        if recursos.get("deuterio", 0) < consumo_uid:
            logger.warning(f"⚠️ Usuario {uid} sin deuterio suficiente para SAC grupo.")
            return False

        flota_base = obtener_flota(uid, universo_id)
        for nave, cant in flota.items():
            if flota_base.get(nave, 0) < cant:
                logger.warning(f"⚠️ Usuario {uid} sin naves suficientes de {nave} para SAC grupo.")
                return False

    # 🔒 Ahora sí: descontar todo (sin miedo, ya validamos)
    for uid_str, flota in flotas.items():
        uid = int(uid_str)
        recursos = obtener_recursos_usuario(uid, universo_id)
        recursos["deuterio"] = recursos.get("deuterio", 0) - consumos_por_usuario[uid]
        guardar_recursos_usuario(uid, recursos, universo_id)

        flota_base = obtener_flota(uid, universo_id)
        for nave, cant in flota.items():
            flota_base[nave] = flota_base.get(nave, 0) - cant
        guardar_flota(uid, flota_base, universo_id)

    # Crear misión combinada
    mision_id = f"sac_{sac_id}_{int(time.time())}_{random.randint(1000, 9999)}"
    ahora = datetime.now()
    fin_ida = ahora + timedelta(seconds=tiempo_ida)
    fin_vuelta = fin_ida + timedelta(seconds=tiempo_vuelta)

    origen_coords_obj = Coordenadas.from_dict(coords_origen)
    destino_coords_obj = Coordenadas.from_dict(coords_destino)
    flota_obj = Flota.from_dict(naves_combinadas)

    mision = Mision(
        id=mision_id,
        tipo=TipoMision.ATAQUE_SAC,
        atacante=iniciador_id,
        defensor=defensor_id,
        origen_coords=origen_coords_obj,
        destino_coords=destino_coords_obj,
        naves=flota_obj,
        distancia=distancia,
        tiempo_ida=tiempo_ida,
        tiempo_vuelta=tiempo_vuelta,
        inicio=ahora,
        fin_ida=fin_ida,
        fin_vuelta=fin_vuelta,
        fase=FaseMision.IDA,
        estado=EstadoMision.EN_VUELO,
        deuterio_consumido=consumo_total,
        es_retirada=False,
        participantes_sac=participantes,
        sac_id=sac_id,
        es_sac=True,
        modo="grupo"
    )

    # 🔒 FIX CRÍTICO: rollback si falla guardar_mision
    if not guardar_mision(mision_id, mision.to_dict(), universo_id):
        logger.error(f"❌ No se pudo guardar la misión del SAC grupo {mision_id}. Rollback...")
        for uid_str, flota in flotas.items():
            uid = int(uid_str)
            recursos = obtener_recursos_usuario(uid, universo_id)
            recursos["deuterio"] = recursos.get("deuterio", 0) + consumos_por_usuario[uid]
            guardar_recursos_usuario(uid, recursos, universo_id)

            flota_base = obtener_flota(uid, universo_id)
            for nave, cant in flota.items():
                flota_base[nave] = flota_base.get(nave, 0) + cant
            guardar_flota(uid, flota_base, universo_id)
        return False

    logger.info(f"✅ SAC en modo GRUPO lanzado: {mision_id} con {len(participantes)} participantes")
    return True

async def _ejecutar_sac_solitario(update, context, sac_id, participantes, flotas, coords_destino, defensor_id, universo_id) -> bool:
    """
    Ejecuta el modo SOLITARIO con validación previa.
    🔒 FIX CRÍTICO: valida TODO antes de descontar nada. Rollback si falla guardar_mision.
    """
    from flota import obtener_flota, guardar_flota
    from recursos import obtener_recursos_usuario, guardar_recursos_usuario
    from galaxia import obtener_planeta_principal, calcular_distancia
    from razas_facciones import obtener_factor_velocidad

    # 🔒 FIX CRÍTICO: PRIMERO validar todo
    datos_por_usuario = {}
    for uid_str, flota in flotas.items():
        uid = int(uid_str)
        origen = obtener_planeta_principal(uid, universo_id)
        if not origen:
            logger.error(f"❌ Usuario {uid} no tiene planeta principal.")
            return False
        coords_origen = origen.get("coordenadas")
        if not coords_origen:
            logger.error(f"❌ Usuario {uid} sin coordenadas válidas.")
            return False

        distancia = calcular_distancia(coords_origen, coords_destino)
        factor_velocidad = obtener_factor_velocidad(uid, universo_id)
        tiempo_ida = calcular_tiempo_vuelo(distancia, factor_velocidad)
        tiempo_vuelta = calcular_tiempo_vuelta(tiempo_ida)
        consumo_deuterio = calcular_consumo_deuterio(distancia, flota)

        recursos = obtener_recursos_usuario(uid, universo_id)
        if recursos.get("deuterio", 0) < consumo_deuterio:
            logger.warning(f"⚠️ Usuario {uid} sin deuterio suficiente para SAC solitario.")
            return False

        flota_base = obtener_flota(uid, universo_id)
        for nave, cant in flota.items():
            if flota_base.get(nave, 0) < cant:
                logger.warning(f"⚠️ Usuario {uid} sin naves suficientes de {nave}.")
                return False

        datos_por_usuario[uid] = {
            "coords_origen": coords_origen,
            "distancia": distancia,
            "tiempo_ida": tiempo_ida,
            "tiempo_vuelta": tiempo_vuelta,
            "consumo_deuterio": consumo_deuterio,
            "flota": flota
        }

    # 🔒 Ahora sí: descontar y crear misiones
    misiones_creadas = []
    for uid, info in datos_por_usuario.items():
        # Descontar
        recursos = obtener_recursos_usuario(uid, universo_id)
        recursos["deuterio"] = recursos.get("deuterio", 0) - info["consumo_deuterio"]
        guardar_recursos_usuario(uid, recursos, universo_id)

        flota_base = obtener_flota(uid, universo_id)
        for nave, cant in info["flota"].items():
            flota_base[nave] = flota_base.get(nave, 0) - cant
        guardar_flota(uid, flota_base, universo_id)

        # Crear misión
        mision_id = f"sac_{sac_id}_{uid}_{int(time.time())}_{random.randint(1000, 9999)}"
        ahora = datetime.now()
        fin_ida = ahora + timedelta(seconds=info["tiempo_ida"])
        fin_vuelta = fin_ida + timedelta(seconds=info["tiempo_vuelta"])

        origen_coords_obj = Coordenadas.from_dict(info["coords_origen"])
        destino_coords_obj = Coordenadas.from_dict(coords_destino)
        flota_obj = Flota.from_dict(info["flota"])

        mision = Mision(
            id=mision_id,
            tipo=TipoMision.ATAQUE_SAC,
            atacante=uid,
            defensor=defensor_id,
            origen_coords=origen_coords_obj,
            destino_coords=destino_coords_obj,
            naves=flota_obj,
            distancia=info["distancia"],
            tiempo_ida=info["tiempo_ida"],
            tiempo_vuelta=info["tiempo_vuelta"],
            inicio=ahora,
            fin_ida=fin_ida,
            fin_vuelta=fin_vuelta,
            fase=FaseMision.IDA,
            estado=EstadoMision.EN_VUELO,
            deuterio_consumido=info["consumo_deuterio"],
            es_retirada=False,
            participantes_sac=[uid],
            sac_id=sac_id,
            es_sac=True,
            modo="solitario"
        )

        if not guardar_mision(mision_id, mision.to_dict(), universo_id):
            logger.error(f"❌ Falló guardar_mision para {uid}. Rollback parcial...")
            # Rollback de lo creado hasta ahora
            for m_uid, m_info in datos_por_usuario.items():
                r = obtener_recursos_usuario(m_uid, universo_id)
                r["deuterio"] = r.get("deuterio", 0) + m_info["consumo_deuterio"]
                guardar_recursos_usuario(m_uid, r, universo_id)

                f = obtener_flota(m_uid, universo_id)
                for nave, cant in m_info["flota"].items():
                    f[nave] = f.get(nave, 0) + cant
                guardar_flota(m_uid, f, universo_id)
            return False

        misiones_creadas.append(mision_id)
        logger.info(f"✅ Misión SAC solitaria creada para {uid}: {mision_id}")

    return True

# ============================================================
# GESTIÓN DE SAC EXISTENTES
# ============================================================

async def sac_gestionar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Muestra la gestión de un SAC existente."""
    query = update.callback_query
    try:
        await query.answer()
    except Exception:
        pass

    data = query.data
    try:
        sac_id = data.split(":")[1]
    except IndexError:
        return

    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

    sac_data = load_json(SAC_ACTIVOS_FILE, {}, universo_id=universo_id).get(sac_id)
    if not sac_data:
        mensaje = "❌ SAC no encontrado."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="sac_menu")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/sac.jpg")
        return

    coords = sac_data.get("coords", {})
    participantes = sac_data.get("participantes", [])
    flotas = sac_data.get("flotas", {})
    modo = sac_data.get("modo", "solitario")

    coord_str = f"{coords.get('galaxia', 1)}:{coords.get('sistema', 1)}:{coords.get('orbita', 1)}"

    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"⚔️ <b>GESTIÓN DE SAC</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"🎯 Objetivo: {coord_str}\n"
        f"👥 Participantes: {len(participantes)}\n"
        f"⚔️ Modo: {modo.upper()}\n\n"
        f"📊 <b>Flotas registradas:</b>\n"
    )

    for uid in participantes:
        username = obtener_username(uid)
        flota = flotas.get(str(uid), {})
        total = sum(flota.values())
        estado = "✅" if total > 0 else "⏳"
        mensaje += f"   {estado} {username}: {total} naves\n"

    mensaje += f"\n🌀 ──────────────── 🌀"

    keyboard = []
    if user_id == sac_data.get("iniciador"):
        keyboard.append([InlineKeyboardButton("🚀 LANZAR SAC", callback_data=f"sac_lanzar:{sac_id}")])
        keyboard.append([InlineKeyboardButton("📩 INVITAR ALIADOS", callback_data=f"sac_invitar_menu:{sac_id}")])

    keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="sac_menu")])

    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/sac.jpg")

async def sac_gestionar_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Muestra el menú de gestión de SACs activos."""
    query = update.callback_query
    try:
        await query.answer()
    except Exception:
        pass

    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

    sacs = obtener_sacs_usuario(user_id, universo_id)

    if not sacs:
        mensaje = "📭 No tienes SACs activos."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="sac_menu")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/sac.jpg")
        return

    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"⚔️ <b>TUS SAC ACTIVOS</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
    )

    keyboard = []
    for sid, sac in sacs.items():
        coords = sac.get("coords", {})
        coord_str = f"{coords.get('galaxia', 1)}:{coords.get('sistema', 1)}:{coords.get('orbita', 1)}"
        participantes = len(sac.get("participantes", []))
        mensaje += f"🎯 {coord_str} - {participantes} participantes\n"
        keyboard.append([InlineKeyboardButton(f"⚔️ Gestionar {coord_str}", callback_data=f"sac_gestionar:{sid}")])

    mensaje += f"\n🌀 ──────────────── 🌀"
    keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="sac_menu")])

    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/sac.jpg")

# ============================================================
# FUNCIONES DE OBTENCIÓN DE DATOS
# ============================================================

def obtener_invitaciones_usuario(user_id: int, universo_id: int) -> List[Dict]:
    data = load_json(INVITACIONES_SAC_FILE, {}, universo_id=universo_id)
    return data.get(str(user_id), [])

def obtener_sacs_usuario(user_id: int, universo_id: int) -> Dict:
    data = load_json(SAC_ACTIVOS_FILE, {}, universo_id=universo_id)
    return {
        sid: s for sid, s in data.items()
        if user_id in s.get("participantes", []) and s.get("estado") == "formando"
    }

# ============================================================
# CALLBACK HANDLER PRINCIPAL
# ============================================================

async def sac_callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Manejador principal de callbacks para SAC."""
    query = update.callback_query
    if not query:
        return

    data = query.data

    try:
        if data == "sac_menu":
            # Importación local para evitar dependencias circulares
            try:
                from .sac import sac_menu
                await sac_menu(update, context)
            except ImportError:
                try:
                    await query.answer("Menú no disponible", show_alert=True)
                except Exception:
                    pass
        elif data == "sac_crear":
            try:
                from .sac import sac_crear_pedir_coords
                await sac_crear_pedir_coords(update, context)
            except ImportError:
                try:
                    await query.answer("Función no disponible", show_alert=True)
                except Exception:
                    pass
        elif data.startswith("mision_sac_crear:"):
            await crear_sac_desde_mision(update, context)
        elif data.startswith("sac_invitar_aliado_"):
            await sac_invitar_aliado(update, context)
        elif data.startswith("sac_invitar_menu:"):
            await sac_invitar_menu(update, context)
        elif data == "sac_unirse_menu":
            await sac_unirse_menu(update, context)
        elif data.startswith("sac_unirse_sel_"):
            await sac_unirse_seleccionar(update, context)
        elif data.startswith("sac_sel2:"):
            await sac_ajustar_naves(update, context)
        elif data == "sac_confirmar_naves":
            await sac_confirmar_naves(update, context)
        elif data.startswith("sac_modo_"):
            await sac_ejecutar_modo(update, context)
        elif data.startswith("sac_lanzar:"):
            await sac_lanzar(update, context)
        elif data.startswith("sac_gestionar:"):
            await sac_gestionar(update, context)
        elif data == "sac_gestionar_menu":
            await sac_gestionar_menu(update, context)
        elif data == "sac_noop":
            try:
                await query.answer()
            except Exception:
                pass
        else:
            try:
                await query.answer("Opción no válida", show_alert=True)
            except Exception:
                pass
    except Exception as e:
        logger.error(f"❌ Error en sac_callback_handler para '{data}': {e}", exc_info=True)
        try:
            await query.answer("❌ Error procesando la solicitud.", show_alert=True)
        except Exception:
            pass

# ============================================================
# EXPORTAR
# ============================================================

__all__ = [
    'crear_sac_desde_mision',
    'sac_invitar_aliado',
    'sac_invitar_menu',
    'sac_unirse_menu',
    'sac_unirse_seleccionar',
    'sac_ajustar_naves',
    'sac_confirmar_naves',
    'sac_ejecutar_modo',
    'sac_lanzar',
    'sac_gestionar',
    'sac_gestionar_menu',
    'sac_callback_handler',
    'obtener_invitaciones_usuario',
    'obtener_sacs_usuario',
    'ESTADO_SAC_PEDIR_COORDS',
    'ESTADO_SAC_SELECCIONAR_ALIADO',
    'ESTADO_SAC_GESTION',
    'ESTADO_SAC_UNIRSE_SELECCION',
    'ESTADO_SAC_SELECCION_NAVES',
    'ESTADO_SAC_SELECCION_MODO',
]
