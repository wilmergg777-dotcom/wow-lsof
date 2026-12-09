# sistema_misiones/recolector.py
# -*- coding: utf-8 -*-
"""
💰 RECOLECTOR DE ESCOMBROS - Sistema de Misiones
Reestructurado para usar el sistema central de misiones con ida/vuelta,
capacidad neta, notificaciones al dueño de la órbita y escombros residuales.
📸 TODOS LOS MENÚS CON IMAGEN (recolector.jpg)
🔧 SEPARADORES UNIFICADOS (20 caracteres)
🔒 FIX CRÍTICO: recolector_confirmar_envio valida origen y coordenadas ANTES
                 de descontar nave y deuterio (antes los perdía si no había
                 planeta principal).
🔒 FIX CRÍTICO: verificación de guardar_mision (rollback si falla).
🔒 FIX: query.answer() con try/except en todos los handlers.
🔒 FIX: recolector_callback_handler con try/except global y guard de query None.
🔒 FIX: mision_id más único (time + random).
🔒 FIX: procesar_recoleccion con getattr seguro y resultado como dict.
"""

import logging
import random
import time
import uuid
from datetime import datetime, timedelta
from typing import Dict, Optional, List, Tuple
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, ConversationHandler

from database import load_json, save_json, get_current_universo
from auth_system import obtener_username, enviar_menu_con_foto
from utils import abreviar_numero

from config import ESCOMBROS_FILE
from modelos import Mision, TipoMision, EstadoMision, FaseMision, Coordenadas, Flota
from base_datos import guardar_mision, obtener_misiones_usuario
from animaciones import formatear_tiempo_corto

logger = logging.getLogger(__name__)

# Estados para ConversationHandler
ESTADO_RECOLECTOR_SELECCIONAR_ORBITA = 30
ESTADO_RECOLECTOR_SELECCIONAR_NAVE = 31
ESTADO_RECOLECTOR_CONFIRMAR = 32

# Constantes fijas para reciclaje
TIEMPO_IDA_RECICLAJE = 1500   # 25 minutos
TIEMPO_VUELTA_RECICLAJE = 1500
FACTOR_CONSUMO_RECICLAJE = 1.0  # multiplicador para consumo de deuterio

# ============================================================
# FUNCIONES AUXILIARES PARA ESCOMBROS
# ============================================================

def obtener_todos_escombros(universo_id: int) -> List[Dict]:
    """
    Obtiene todas las órbitas con escombros en el universo.
    Retorna lista de dicts con coordenadas, metal, cristal, y dueño de la órbita.
    """
    data = load_json(ESCOMBROS_FILE, {}, universo_id=universo_id)
    resultado = []
    from galaxia import obtener_info_orbita

    for key, escombros in data.items():
        if escombros.get("metal", 0) <= 0 and escombros.get("cristal", 0) <= 0:
            continue
        partes = key.split(":")
        if len(partes) != 3:
            continue
        try:
            galaxia, sistema, orbita = map(int, partes)
        except (ValueError, TypeError):
            continue
        coords = {"galaxia": galaxia, "sistema": sistema, "orbita": orbita}
        info = obtener_info_orbita(galaxia, sistema, orbita, universo_id)
        resultado.append({
            "coordenadas": coords,
            "metal": escombros.get("metal", 0),
            "cristal": escombros.get("cristal", 0),
            "total": escombros.get("metal", 0) + escombros.get("cristal", 0),
            "propietario": info.get("propietario") if info.get("ocupado") else None
        })
    # Ordenar por cantidad total descendente
    resultado.sort(key=lambda x: x["total"], reverse=True)
    return resultado

def obtener_escombros_orbita(coords: dict, universo_id: int) -> Dict:
    """Obtiene los escombros en una órbita específica."""
    data = load_json(ESCOMBROS_FILE, {}, universo_id=universo_id)
    key = f"{coords['galaxia']}:{coords['sistema']}:{coords['orbita']}"
    return data.get(key, {"metal": 0, "cristal": 0})

def guardar_escombros_orbita(coords: dict, escombros: dict, universo_id: int) -> bool:
    """Guarda los escombros en una órbita (elimina si ambos son 0)."""
    data = load_json(ESCOMBROS_FILE, {}, universo_id=universo_id)
    key = f"{coords['galaxia']}:{coords['sistema']}:{coords['orbita']}"
    if escombros.get("metal", 0) == 0 and escombros.get("cristal", 0) == 0:
        data.pop(key, None)
    else:
        data[key] = {
            "metal": escombros.get("metal", 0),
            "cristal": escombros.get("cristal", 0),
            "ultima_actualizacion": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
    return save_json(ESCOMBROS_FILE, data, universo_id=universo_id)

# ============================================================
# FUNCIONES DE CÁLCULO DE CAPACIDAD NETA
# ============================================================

def calcular_capacidad_neta_reciclaje(nave: str, distancia: int, universo_id: int) -> Tuple[int, int]:
    """
    Calcula la capacidad neta para una misión de reciclaje.
    Retorna: (capacidad_neta, consumo_deuterio)
    """
    from flota import CONFIG_NAVES
    from calculos import calcular_consumo_deuterio

    config = CONFIG_NAVES.get(nave, {})
    capacidad_total = config.get("capacidad", 0)
    # El consumo se calcula para una nave (la que se envía)
    naves_dict = {nave: 1}
    consumo = int(calcular_consumo_deuterio(distancia, naves_dict) * FACTOR_CONSUMO_RECICLAJE)
    capacidad_neta = max(0, capacidad_total - consumo)
    return capacidad_neta, consumo

# ============================================================
# MENÚ PRINCIPAL
# ============================================================

async def menu_recolector_escombros(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """💰 Menú principal del recolector de escombros (muestra TODOS los escombros)."""
    query = update.callback_query
    if query:
        try:
            await query.answer()
        except Exception:
            pass
        user_id = query.from_user.id
        message = query.message
    else:
        user_id = update.effective_user.id
        message = update.message

    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
    username_tag = obtener_username(user_id)

    escombros = obtener_todos_escombros(universo_id)

    # Obtener recicladores del usuario
    from flota import obtener_flota
    flota = obtener_flota(user_id, universo_id)
    recicladores = flota.get('reciclador', 0)
    mega_recicladores = flota.get('mega_reciclador', 0)

    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"💰 <b>RECOLECTOR DE ESCOMBROS</b> - {username_tag}\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"📊 <b>ÓRBITAS CON ESCOMBROS:</b> {len(escombros)}\n"
        f"♻️ Recicladores: {recicladores}\n"
        f"🚀 Mega Recicladores: {mega_recicladores}\n"
        f"⏱️ Tiempo de viaje: 25 min (ida) + 25 min (vuelta)\n\n"
    )

    if escombros:
        mensaje += "📦 <b>Escombros disponibles:</b>\n"
        for i, e in enumerate(escombros[:8], 1):
            coords = e["coordenadas"]
            coord_str = f"{coords['galaxia']}:{coords['sistema']}:{coords['orbita']}"
            total = e["total"]
            prop = e.get("propietario")
            prop_nombre = obtener_username(prop) if prop else "Vacío"
            mensaje += f"   {i}. {coord_str} - {abreviar_numero(total)} recursos (dueño: @{prop_nombre[:8]})\n"
        if len(escombros) > 8:
            mensaje += f"   ... y {len(escombros)-8} más\n"
    else:
        mensaje += "📭 No hay escombros en el universo.\n"

    mensaje += f"\n🌀 ──────────────── 🌀"

    keyboard = []
    if escombros and (recicladores > 0 or mega_recicladores > 0):
        keyboard.append([InlineKeyboardButton("🚀 RECOLECTAR ESCOMBROS", callback_data="recolector_seleccionar")])
    else:
        if not escombros:
            keyboard.append([InlineKeyboardButton("❌ Sin escombros", callback_data="noop")])
        elif recicladores == 0 and mega_recicladores == 0:
            keyboard.append([InlineKeyboardButton("❌ Sin recicladores", callback_data="noop")])

    keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")])

    if query:
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/recolector.jpg")
    else:
        await message.reply_text(mensaje, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")

# ============================================================
# SELECCIÓN DE ÓRBITA Y NAVE
# ============================================================

async def recolector_seleccionar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Muestra todas las órbitas con escombros para seleccionar."""
    query = update.callback_query
    try:
        await query.answer()
    except Exception:
        pass

    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

    escombros = obtener_todos_escombros(universo_id)

    if not escombros:
        mensaje = "📭 No hay escombros disponibles en el universo."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="recolector_menu")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/recolector.jpg")
        return

    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"💰 <b>SELECCIONAR ÓRBITA</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"Selecciona una órbita para recolectar escombros:\n\n"
    )

    keyboard = []
    for i, e in enumerate(escombros[:10], 1):
        coords = e["coordenadas"]
        coord_str = f"{coords['galaxia']}:{coords['sistema']}:{coords['orbita']}"
        total = e["total"]
        prop = e.get("propietario")
        prop_nombre = obtener_username(prop) if prop else "Vacío"
        keyboard.append([
            InlineKeyboardButton(
                f"{i}. {coord_str} - {abreviar_numero(total)} (dueño: @{prop_nombre[:8]})",
                callback_data=f"recolector_orbita:{coord_str}"
            )
        ])

    keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="recolector_menu")])

    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/recolector.jpg")
    return ESTADO_RECOLECTOR_SELECCIONAR_ORBITA

async def recolector_seleccionar_orbita(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Selecciona una órbita y muestra las naves recolectoras disponibles."""
    query = update.callback_query
    try:
        await query.answer()
    except Exception:
        pass

    data = query.data
    coord_str = data.replace("recolector_orbita:", "")

    partes = coord_str.split(":")
    if len(partes) != 3:
        mensaje = "❌ Coordenadas inválidas."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="recolector_seleccionar")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/recolector.jpg")
        return

    try:
        galaxia, sistema, orbita = map(int, partes)
    except (ValueError, TypeError):
        mensaje = "❌ Coordenadas inválidas."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="recolector_seleccionar")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/recolector.jpg")
        return

    coords = {"galaxia": galaxia, "sistema": sistema, "orbita": orbita}

    context.user_data['recolector_coords'] = coords
    context.user_data['recolector_coords_str'] = coord_str

    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

    escombros = obtener_escombros_orbita(coords, universo_id)
    if escombros.get("metal", 0) == 0 and escombros.get("cristal", 0) == 0:
        mensaje = "❌ Ya no hay escombros en esta órbita."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="recolector_seleccionar")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/recolector.jpg")
        return

    # Obtener información del dueño de la órbita
    from galaxia import obtener_info_orbita
    info = obtener_info_orbita(galaxia, sistema, orbita, universo_id)
    propietario = info.get("propietario") if info.get("ocupado") else None
    prop_nombre = obtener_username(propietario) if propietario else "Vacío"
    context.user_data['recolector_propietario'] = propietario

    # Obtener recicladores del usuario
    from flota import obtener_flota
    flota = obtener_flota(user_id, universo_id)
    recicladores = flota.get('reciclador', 0)
    mega_recicladores = flota.get('mega_reciclador', 0)

    # Calcular distancia para mostrar consumo aproximado (aunque se calculará después)
    from galaxia import obtener_planeta_principal, calcular_distancia
    origen = obtener_planeta_principal(user_id, universo_id)
    distancia = 0
    if origen:
        coords_origen = origen.get("coordenadas")
        if coords_origen:
            distancia = calcular_distancia(coords_origen, coords)

    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"💰 <b>RECOLECTAR ESCOMBROS</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"📍 Órbita: {coord_str}\n"
        f"👤 Dueño: @{prop_nombre}\n"
        f"📦 Escombros: 🔩 {abreviar_numero(escombros.get('metal', 0))} | 💎 {abreviar_numero(escombros.get('cristal', 0))}\n"
        f"📏 Distancia: {distancia} unidades\n\n"
        f"📊 <b>Naves disponibles:</b>\n"
        f"   ♻️ Recicladores: {recicladores} (capacidad: 20.000)\n"
        f"   🚀 Mega Recicladores: {mega_recicladores} (capacidad: 100.000)\n\n"
        f"Selecciona una nave para enviar:\n"
        f"<i>La capacidad neta = capacidad - consumo de deuterio.</i>\n"
        f"🌀 ──────────────── 🌀"
    )

    keyboard = []
    if recicladores > 0:
        keyboard.append([
            InlineKeyboardButton("♻️ Reciclador", callback_data="recolector_nave:reciclador")
        ])
    if mega_recicladores > 0:
        keyboard.append([
            InlineKeyboardButton("🚀 Mega Reciclador", callback_data="recolector_nave:mega_reciclador")
        ])

    if not keyboard:
        keyboard.append([InlineKeyboardButton("❌ Sin naves recolectoras", callback_data="noop")])

    keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="recolector_seleccionar")])

    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/recolector.jpg")
    return ESTADO_RECOLECTOR_SELECCIONAR_NAVE

async def recolector_seleccionar_nave(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Selecciona la nave y muestra confirmación."""
    query = update.callback_query
    try:
        await query.answer()
    except Exception:
        pass

    data = query.data
    nave = data.replace("recolector_nave:", "")
    context.user_data['recolector_nave'] = nave

    return await recolector_mostrar_confirmacion(update, context)

async def recolector_mostrar_confirmacion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Muestra confirmación con capacidad neta y recursos a obtener."""
    query = update.callback_query
    try:
        await query.answer()
    except Exception:
        pass

    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

    coords = context.user_data.get('recolector_coords')
    coord_str = context.user_data.get('recolector_coords_str')
    nave = context.user_data.get('recolector_nave')
    propietario = context.user_data.get('recolector_propietario')

    if not coords or not nave:
        mensaje = "❌ Datos incompletos."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="recolector_menu")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/recolector.jpg")
        return

    escombros = obtener_escombros_orbita(coords, universo_id)

    # Calcular distancia y capacidad neta
    from galaxia import obtener_planeta_principal, calcular_distancia
    origen = obtener_planeta_principal(user_id, universo_id)
    if not origen:
        mensaje = "❌ No tienes planeta principal."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="recolector_menu")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/recolector.jpg")
        return
    coords_origen = origen.get("coordenadas")
    if not coords_origen:
        mensaje = "❌ Tu planeta principal no tiene coordenadas válidas."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="recolector_menu")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/recolector.jpg")
        return
    distancia = calcular_distancia(coords_origen, coords)

    capacidad_neta, consumo = calcular_capacidad_neta_reciclaje(nave, distancia, universo_id)
    if capacidad_neta <= 0:
        mensaje = (
            f"❌ Capacidad neta insuficiente para el viaje.\n"
            f"Consumo de deuterio: {abreviar_numero(consumo)}\n"
            f"Capacidad neta: {abreviar_numero(capacidad_neta)}\n\n"
            f"Necesitas una nave con mayor capacidad."
        )
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="recolector_seleccionar")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/recolector.jpg")
        return

    # Calcular recursos que caben (proporcionalmente)
    total_escombros = escombros.get("metal", 0) + escombros.get("cristal", 0)
    if total_escombros == 0:
        mensaje = "❌ No hay escombros en esta órbita."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="recolector_seleccionar")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/recolector.jpg")
        return

    # Capacidad neta se reparte entre metal y cristal proporcionalmente
    proporcion_metal = escombros.get("metal", 0) / total_escombros if total_escombros > 0 else 0.5
    proporcion_cristal = escombros.get("cristal", 0) / total_escombros if total_escombros > 0 else 0.5

    metal_a_recoger = min(escombros.get("metal", 0), int(capacidad_neta * proporcion_metal))
    cristal_a_recoger = min(escombros.get("cristal", 0), int(capacidad_neta * proporcion_cristal))

    # Ajustar si aún sobra capacidad, repartir el excedente
    capacidad_usada = metal_a_recoger + cristal_a_recoger
    if capacidad_usada < capacidad_neta and (escombros.get("metal", 0) > metal_a_recoger or escombros.get("cristal", 0) > cristal_a_recoger):
        sobrante = capacidad_neta - capacidad_usada
        metal_restante = escombros.get("metal", 0) - metal_a_recoger
        cristal_restante = escombros.get("cristal", 0) - cristal_a_recoger
        if metal_restante > 0 and cristal_restante > 0:
            extra_metal = min(metal_restante, int(sobrante * 0.5))
            extra_cristal = min(cristal_restante, sobrante - extra_metal)
            metal_a_recoger += extra_metal
            cristal_a_recoger += extra_cristal
        elif metal_restante > 0:
            extra_metal = min(metal_restante, sobrante)
            metal_a_recoger += extra_metal
        elif cristal_restante > 0:
            extra_cristal = min(cristal_restante, sobrante)
            cristal_a_recoger += extra_cristal

    deuterio_generado = int((metal_a_recoger + cristal_a_recoger) * 0.1)

    # Guardar en contexto para la confirmación final
    context.user_data['recolector_metal'] = metal_a_recoger
    context.user_data['recolector_cristal'] = cristal_a_recoger
    context.user_data['recolector_deuterio'] = deuterio_generado
    context.user_data['recolector_consumo'] = consumo
    context.user_data['recolector_capacidad_neta'] = capacidad_neta
    context.user_data['recolector_distancia'] = distancia

    from flota import CONFIG_NAVES
    config = CONFIG_NAVES.get(nave, {})
    icono = config.get("icono", "♻️")
    nombre = config.get("nombre", nave)
    capacidad_total = config.get("capacidad", 0)

    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"💰 <b>CONFIRMAR RECOLECCIÓN</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"📍 Órbita: {coord_str}\n"
        f"🚀 Nave: {icono} {nombre}\n"
        f"📦 Capacidad total: {abreviar_numero(capacidad_total)}\n"
        f"🧪 Consumo deuterio: {abreviar_numero(consumo)}\n"
        f"📦 Capacidad neta: {abreviar_numero(capacidad_neta)}\n\n"
        f"📊 <b>Recursos a obtener:</b>\n"
        f"   🔩 Metal: {abreviar_numero(metal_a_recoger)}\n"
        f"   💎 Cristal: {abreviar_numero(cristal_a_recoger)}\n"
        f"   🧪 Deuterio (10%): {abreviar_numero(deuterio_generado)}\n\n"
        f"⏱️ Tiempo de viaje: 25 min (ida) + 25 min (vuelta)\n"
        f"⚠️ <i>Los recursos se entregarán al regreso.</i>\n\n"
        f"🌀 ──────────────── 🌀"
    )

    keyboard = [
        [InlineKeyboardButton("✅ CONFIRMAR ENVÍO", callback_data="recolector_confirmar")],
        [InlineKeyboardButton("❌ CANCELAR", callback_data="recolector_menu")]
    ]

    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/recolector.jpg")
    return ESTADO_RECOLECTOR_CONFIRMAR

# ============================================================
# EJECUCIÓN DE LA MISIÓN
# ============================================================

async def recolector_confirmar_envio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Confirma el envío del recolector creando una misión en el sistema central."""
    query = update.callback_query
    try:
        await query.answer()
    except Exception:
        pass

    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

    coords = context.user_data.get('recolector_coords')
    coord_str = context.user_data.get('recolector_coords_str')
    nave = context.user_data.get('recolector_nave')
    propietario = context.user_data.get('recolector_propietario')
    metal = context.user_data.get('recolector_metal', 0)
    cristal = context.user_data.get('recolector_cristal', 0)
    deuterio_gen = context.user_data.get('recolector_deuterio', 0)
    consumo = context.user_data.get('recolector_consumo', 0)
    capacidad_neta = context.user_data.get('recolector_capacidad_neta', 0)
    distancia = context.user_data.get('recolector_distancia', 0)

    if not coords or not nave or (metal == 0 and cristal == 0):
        mensaje = "❌ Datos incompletos o sin recursos para recolectar."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="recolector_menu")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/recolector.jpg")
        return

    # 🔒 FIX CRÍTICO: validar origen ANTES de descontar nave/deuterio
    from galaxia import obtener_planeta_principal
    origen = obtener_planeta_principal(user_id, universo_id)
    if not origen:
        mensaje = "❌ No tienes planeta principal."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="recolector_menu")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/recolector.jpg")
        return

    coords_origen = origen.get("coordenadas")
    if not coords_origen:
        mensaje = "❌ Tu planeta principal no tiene coordenadas válidas."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="recolector_menu")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/recolector.jpg")
        return

    # Verificar que el usuario tenga la nave
    from flota import obtener_flota, guardar_flota
    flota = obtener_flota(user_id, universo_id)
    if flota.get(nave, 0) <= 0:
        mensaje = f"❌ No tienes {nave} disponible."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="recolector_menu")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/recolector.jpg")
        return

    # Verificar deuterio suficiente para el viaje
    from recursos import obtener_recursos_usuario, guardar_recursos_usuario
    recursos = obtener_recursos_usuario(user_id, universo_id)
    if recursos.get("deuterio", 0) < consumo:
        mensaje = (
            f"❌ No tienes suficiente deuterio.\n"
            f"Necesitas: {abreviar_numero(consumo)}\n"
            f"Tienes: {abreviar_numero(recursos.get('deuterio', 0))}"
        )
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="recolector_menu")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/recolector.jpg")
        return

    # 🔒 Ahora sí: descontar nave y deuterio (ya validado todo)
    flota[nave] = flota.get(nave, 0) - 1
    flota_ok = guardar_flota(user_id, flota, universo_id)

    recursos["deuterio"] = recursos.get("deuterio", 0) - consumo
    recursos_ok = guardar_recursos_usuario(user_id, recursos, universo_id)

    if not flota_ok or not recursos_ok:
        # 🔒 FIX: rollback si algo falló al guardar
        if flota_ok and not recursos_ok:
            flota[nave] = flota.get(nave, 0) + 1
            guardar_flota(user_id, flota, universo_id)
        logger.error(f"❌ Error guardando flota/recursos para misión de recolección de user {user_id}")
        mensaje = "❌ Error al procesar tu solicitud. Intenta de nuevo."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="recolector_menu")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/recolector.jpg")
        return

    # 🔒 FIX: ID más único (evita colisión en el mismo segundo)
    mision_id = f"mision_{int(time.time())}_{random.randint(1000, 9999)}_{uuid.uuid4().hex[:6]}"

    ahora = datetime.now()
    fin_ida = ahora + timedelta(seconds=TIEMPO_IDA_RECICLAJE)
    fin_vuelta = fin_ida + timedelta(seconds=TIEMPO_VUELTA_RECICLAJE)

    origen_coords_obj = Coordenadas.from_dict(coords_origen)
    destino_coords_obj = Coordenadas.from_dict(coords)

    naves_dict = {nave: 1}
    flota_obj = Flota.from_dict(naves_dict)

    mision = Mision(
        id=mision_id,
        tipo=TipoMision.RECOLECTOR,
        atacante=user_id,
        defensor=propietario,  # Dueño de la órbita
        origen_coords=origen_coords_obj,
        destino_coords=destino_coords_obj,
        naves=flota_obj,
        distancia=distancia,
        tiempo_ida=TIEMPO_IDA_RECICLAJE,
        tiempo_vuelta=TIEMPO_VUELTA_RECICLAJE,
        inicio=ahora,
        fin_ida=fin_ida,
        fin_vuelta=fin_vuelta,
        fase=FaseMision.IDA,
        estado=EstadoMision.EN_VUELO,
        deuterio_consumido=consumo,
        es_retirada=False,
        metal_a_recoger=metal,
        cristal_a_recoger=cristal,
        deuterio_generado=deuterio_gen,
        capacidad_neta_usada=capacidad_neta
    )

    # 🔒 FIX CRÍTICO: verificar guardado de misión (rollback si falla)
    mision_ok = guardar_mision(mision_id, mision.to_dict(), universo_id)
    if not mision_ok:
        logger.error(f"❌ No se pudo guardar la misión de recolección {mision_id}")
        # Rollback nave y deuterio
        flota[nave] = flota.get(nave, 0) + 1
        guardar_flota(user_id, flota, universo_id)
        recursos["deuterio"] = recursos.get("deuterio", 0) + consumo
        guardar_recursos_usuario(user_id, recursos, universo_id)

        mensaje = "❌ Error al guardar la misión. Se han devuelto tus recursos."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="recolector_menu")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/recolector.jpg")
        return

    # NOTIFICAR AL DUEÑO DE LA ÓRBITA (si existe y no es el mismo)
    if propietario and propietario != user_id:
        try:
            await context.bot.send_message(
                chat_id=propietario,
                text=(
                    f"💰 <b>¡RECOLECCIÓN DE ESCOMBROS DETECTADA!</b>\n\n"
                    f"👤 Recolector: @{obtener_username(user_id)}\n"
                    f"📍 Órbita: {coord_str}\n"
                    f"🚀 Nave: {nave}\n"
                    f"⏱️ Llegada estimada: {fin_ida.strftime('%H:%M')}\n\n"
                    f"<i>Se están recolectando escombros de tu órbita.</i>"
                ),
                parse_mode="HTML"
            )
        except Exception as e:
            logger.error(f"Error notificando al dueño de la órbita sobre reciclaje: {e}")

    # Limpiar contexto
    for key in ['recolector_coords', 'recolector_coords_str', 'recolector_nave', 'recolector_propietario',
                'recolector_metal', 'recolector_cristal', 'recolector_deuterio', 'recolector_consumo',
                'recolector_capacidad_neta', 'recolector_distancia']:
        context.user_data.pop(key, None)

    # Mensaje de confirmación
    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"💰 <b>RECOLECCIÓN ENVIADA</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"📍 Órbita: {coord_str}\n"
        f"🚀 Nave: {nave}\n"
        f"⏱️ Tiempo de ida: 25 min\n"
        f"📅 Llegada estimada: {fin_ida.strftime('%H:%M:%S')}\n"
        f"📅 Regreso estimado: {fin_vuelta.strftime('%H:%M:%S')}\n\n"
        f"📊 <b>Recursos a recolectar:</b>\n"
        f"   🔩 Metal: {abreviar_numero(metal)}\n"
        f"   💎 Cristal: {abreviar_numero(cristal)}\n"
        f"   🧪 Deuterio (10%): {abreviar_numero(deuterio_gen)}\n\n"
        f"Recibirás los recursos cuando la nave regrese.\n\n"
        f"🌀 ──────────────── 🌀"
    )

    keyboard = [
        [InlineKeyboardButton("📋 VER MIS FLOTAS EN VUELO", callback_data="mision_ver")],
        [InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]
    ]

    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/recolector.jpg")
    return ConversationHandler.END

# ============================================================
# PROCESAMIENTO DE LA MISIÓN (LLAMADO DESDE procesador.py)
# ============================================================

def procesar_recoleccion(mision: Mision, universo_id: int) -> Dict:
    """
    Procesa el evento de llegada al destino de una misión de reciclaje.
    Se ejecuta en la fase de ida. Calcula los recursos a recoger,
    los resta de los escombros, y guarda el resultado para la vuelta.
    """
    logger.info(f"💰 Procesando reciclaje en destino: {mision.id}")

    coords = {
        "galaxia": mision.destino_coords.galaxia,
        "sistema": mision.destino_coords.sistema,
        "orbita": mision.destino_coords.orbita
    }
    coord_str = f"{coords['galaxia']}:{coords['sistema']}:{coords['orbita']}"

    # Obtener escombros actuales
    escombros = obtener_escombros_orbita(coords, universo_id)
    metal_disponible = escombros.get("metal", 0)
    cristal_disponible = escombros.get("cristal", 0)

    # Datos de la misión (getattr defensivo por si el atributo no existe)
    metal_a_recoger = getattr(mision, 'metal_a_recoger', 0) or 0
    cristal_a_recoger = getattr(mision, 'cristal_a_recoger', 0) or 0
    deuterio_gen = getattr(mision, 'deuterio_generado', 0) or 0

    # Asegurar que no se recoja más de lo disponible
    metal_real = min(metal_a_recoger, metal_disponible)
    cristal_real = min(cristal_a_recoger, cristal_disponible)

    # Actualizar escombros (restar lo recogido)
    nuevos_escombros = {
        "metal": max(0, metal_disponible - metal_real),
        "cristal": max(0, cristal_disponible - cristal_real)
    }
    guardar_escombros_orbita(coords, nuevos_escombros, universo_id)

    # 🔒 FIX: guardar como dict (no asignar objeto por si es read-only)
    try:
        mision.resultado = {
            "metal_recogido": metal_real,
            "cristal_recogido": cristal_real,
            "deuterio_generado": deuterio_gen,
            "escombros_restantes": nuevos_escombros,
            "defensor_id": mision.defensor,
            "atacante_id": mision.atacante,
            "coord_str": coord_str
        }
    except Exception as e:
        logger.warning(f"⚠️ No se pudo asignar mision.resultado: {e}")

    # Guardar supervivientes (la nave regresa)
    try:
        mision.supervivientes_atacante = mision.naves.to_dict()
    except Exception as e:
        logger.warning(f"⚠️ No se pudo asignar mision.supervivientes_atacante: {e}")

    return {
        "metal_recogido": metal_real,
        "cristal_recogido": cristal_real,
        "deuterio_generado": deuterio_gen,
        "escombros_restantes": nuevos_escombros,
        "defensor_id": mision.defensor,
        "atacante_id": mision.atacante,
        "coord_str": coord_str
    }

# ============================================================
# CALLBACK HANDLER
# ============================================================

async def recolector_callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Manejador de callbacks del recolector."""
    query = update.callback_query
    if not query:
        return

    data = query.data

    try:
        if data == "recolector_menu":
            await menu_recolector_escombros(update, context)
        elif data == "recolector_seleccionar":
            await recolector_seleccionar(update, context)
        elif data.startswith("recolector_orbita:"):
            await recolector_seleccionar_orbita(update, context)
        elif data.startswith("recolector_nave:"):
            await recolector_seleccionar_nave(update, context)
        elif data == "recolector_confirmar":
            await recolector_confirmar_envio(update, context)
        else:
            try:
                await query.answer("Opción no válida", show_alert=True)
            except Exception:
                pass
    except Exception as e:
        logger.error(f"❌ Error en recolector_callback_handler para '{data}': {e}", exc_info=True)
        try:
            await query.answer("❌ Error procesando la solicitud.", show_alert=True)
        except Exception:
            pass

# ============================================================
# FUNCIONES DE COMPATIBILIDAD
# ============================================================

def obtener_escombros_disponibles(user_id: int, universo_id: int) -> List[Dict]:
    """Compatibilidad: ahora devuelve todos los escombros."""
    return obtener_todos_escombros(universo_id)

def puede_recolectar(user_id: int, universo_id: int) -> Tuple[bool, int]:
    """Compatibilidad: ahora siempre se puede (sin cooldown)."""
    return True, 0

def guardar_cooldown_recolector(user_id: int, universo_id: int) -> bool:
    """Compatibilidad: no hace nada."""
    return True

# ============================================================
# EXPORTAR
# ============================================================

__all__ = [
    'obtener_todos_escombros',
    'obtener_escombros_orbita',
    'guardar_escombros_orbita',
    'calcular_capacidad_neta_reciclaje',
    'menu_recolector_escombros',
    'recolector_seleccionar',
    'recolector_seleccionar_orbita',
    'recolector_seleccionar_nave',
    'recolector_mostrar_confirmacion',
    'recolector_confirmar_envio',
    'procesar_recoleccion',
    'recolector_callback_handler',
    'obtener_escombros_disponibles',
    'puede_recolectar',
    'guardar_cooldown_recolector',
    'ESTADO_RECOLECTOR_SELECCIONAR_ORBITA',
    'ESTADO_RECOLECTOR_SELECCIONAR_NAVE',
    'ESTADO_RECOLECTOR_CONFIRMAR',
]


# ═══════════════════════════════════════════════════════════════════
# v7.33 — ALIASES que espera UltimateXnova.py (estaban ausentes y el
# recolector quedaba desactivado con fallbacks vacíos)
# ═══════════════════════════════════════════════════════════════════
def obtener_conversation_handlers_recolector():
    """El flujo del recolector funciona por callback_handler; sin ConversationHandlers."""
    return []


def obtener_coordenadas_con_escombros(user_id: int, universo_id: int = None):
    """Lista de coordenadas (dict galaxia/sistema/planeta) con escombros."""
    try:
        orbitas = obtener_todos_escombros(universo_id)
        coords = []
        for orbita in orbitas or []:
            if not isinstance(orbita, dict):
                continue
            gal = orbita.get("galaxia", orbita.get("g"))
            sis = orbita.get("sistema", orbita.get("s"))
            pla = orbita.get("planeta", orbita.get("p"))
            if gal is None or sis is None or pla is None:
                continue
            if (orbita.get("metal", 0) or 0) <= 0 and (orbita.get("cristal", 0) or 0) <= 0:
                continue
            coords.append({"galaxia": int(gal), "sistema": int(sis), "planeta": int(pla)})
        return coords
    except Exception as e:
        import logging
        logging.getLogger(__name__).warning(f"obtener_coordenadas_con_escombros: {e}")
        return []


def recolectar_escombros(user_id: int, coords: dict, nave, universo_id: int = None):
    """Recolecta los escombros de unas coordenadas a los recursos del usuario.
    Devuelve (ok: bool, mensaje: str). Real: suma metal+cristal de la órbita."""
    try:
        import recursos as _rec
        orbita = obtener_escombros_orbita(coords, universo_id) or {}
        metal = int(orbita.get("metal", 0) or 0)
        cristal = int(orbita.get("cristal", 0) or 0)
        if metal <= 0 and cristal <= 0:
            return False, "No hay escombros en esas coordenadas."
        recs = _rec.obtener_recursos_usuario(user_id, universo_id)
        recs["metal"] = recs.get("metal", 0) + metal
        recs["cristal"] = recs.get("cristal", 0) + cristal
        _rec.guardar_recursos_usuario(user_id, recs, universo_id)
        guardar_escombros_orbita(coords, {"metal": 0, "cristal": 0}, universo_id)
        return True, f"Recogidos {metal} metal y {cristal} cristal."
    except Exception as e:
        import logging
        logging.getLogger(__name__).error(f"recolectar_escombros: {e}")
        return False, "Error al recolectar escombros."
