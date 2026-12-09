# sistema_misiones/ranking.py
# -*- coding: utf-8 -*-
"""
🏆 Sistema de Ranking de Batallas y Salón de la Fama - Ultimate Xnova
📸 TODOS LOS MENÚS CON IMAGEN (ranking.jpg)
🔧 SEPARADORES UNIFICADOS (20 caracteres)
🔒 FIX: naves_destruidas ahora se contabiliza correctamente (atacante ve bajas
        del defensor; defensor ve bajas del atacante) — antes ambos veían las
        bajas del defensor.
🔒 FIX: sac_lanzados solo se suma al atacante (antes sumaba a ambos).
🔒 FIX: registrar_batalla_ranking verifica guardar_ranking.
🔒 FIX: query.answer() con try/except en todos los handlers.
🔒 FIX: ranking_callback_handler con try/except global.
🔒 FIX: ranking_top_batallas añade botones "DETALLE" para cada batalla.
"""

import logging
import random
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from database import load_json, save_json, get_current_universo
from auth_system import obtener_username, enviar_menu_con_foto
from utils import abreviar_numero

logger = logging.getLogger(__name__)

# Archivo de ranking
RANKING_FILE = "ranking_batallas.json"

# ============================================================
# FUNCIONES DE DATOS
# ============================================================

def obtener_ranking(universo_id: int) -> Dict:
    data = load_json(RANKING_FILE, {}, universo_id=universo_id)
    return data

def guardar_ranking(ranking_data: Dict, universo_id: int) -> bool:
    return save_json(RANKING_FILE, ranking_data, universo_id=universo_id)

# ============================================================
# SALÓN DE LA FAMA
# ============================================================

def actualizar_salon_fama(batalla_data: Dict, universo_id: int) -> bool:
    """
    Evalúa si una batalla merece entrar en el Salón de la Fama.
    Criterio: suma de naves destruidas (atacante + defensor) + defensas destruidas.
    Máximo 10 posiciones.
    """
    try:
        data = obtener_ranking(universo_id)
        if "salon_fama" not in data:
            data["salon_fama"] = []

        # Calcular puntuación de la batalla
        naves_atacante = sum(batalla_data.get("bajas_atacante", {}).values())
        naves_defensor = sum(batalla_data.get("bajas_defensor", {}).values())
        defensas_destruidas = 0
        if "defensas_destruidas" in batalla_data:
            defensas_destruidas = sum(batalla_data["defensas_destruidas"].values())

        puntuacion = naves_atacante + naves_defensor + defensas_destruidas

        # Si la puntuación es 0, no se considera
        if puntuacion == 0:
            return False

        # Preparar entrada para el salón
        entrada = {
            "mision_id": batalla_data.get("mision_id", ""),
            "fecha": batalla_data.get("fecha", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
            "atacante_nombre": batalla_data.get("atacante_nombre", "Desconocido"),
            "defensor_nombre": batalla_data.get("defensor_nombre", "Desconocido"),
            "coords": batalla_data.get("coords", {}),
            "naves_destruidas": naves_atacante + naves_defensor,
            "defensas_destruidas": defensas_destruidas,
            "puntuacion": puntuacion,
            "es_sac": batalla_data.get("es_sac", False),
            "participantes_sac": batalla_data.get("participantes_sac", [])
        }

        # Obtener el salón actual
        salon = data["salon_fama"]

        # Verificar si ya existe esta batalla (por mision_id)
        for i, item in enumerate(salon):
            if item.get("mision_id") == entrada["mision_id"]:
                # Si ya está, actualizar si la puntuación es mayor
                if entrada["puntuacion"] > item["puntuacion"]:
                    salon[i] = entrada
                    salon.sort(key=lambda x: x["puntuacion"], reverse=True)
                    guardar_ranking(data, universo_id)
                    return True
                return False  # ya existe con misma o mayor puntuación

        # Agregar nueva entrada
        salon.append(entrada)
        # Ordenar por puntuación descendente
        salon.sort(key=lambda x: x["puntuacion"], reverse=True)
        # Mantener solo los 10 mejores
        if len(salon) > 10:
            salon = salon[:10]

        data["salon_fama"] = salon
        guardar_ranking(data, universo_id)
        return True

    except Exception as e:
        logger.error(f"Error actualizando Salón de la Fama: {e}", exc_info=True)
        return False

def obtener_salon_fama(universo_id: int) -> List[Dict]:
    """Obtiene el top 10 del Salón de la Fama."""
    data = obtener_ranking(universo_id)
    return data.get("salon_fama", [])

# ============================================================
# REGISTRO DE BATALLAS
# ============================================================

def registrar_batalla_ranking(
    mision_id: str,
    atacante_id: int,
    defensor_id: int,
    coords: Dict,
    resultado: Dict,
    universo_id: int,
    es_sac: bool = False,
    participantes_sac: List[int] = None
) -> bool:
    """
    Registra una batalla en el ranking y evalúa si entra al Salón de la Fama.
    """
    try:
        data = obtener_ranking(universo_id)

        # Crear registro de batalla
        batalla = {
            "mision_id": mision_id,
            "atacante_id": atacante_id,
            "atacante_nombre": obtener_username(atacante_id),
            "defensor_id": defensor_id,
            "defensor_nombre": obtener_username(defensor_id),
            "coords": coords,
            "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "resultado": resultado.get("resultado", "desconocido"),
            "bajas_atacante": resultado.get("bajas_atacante", {}),
            "bajas_defensor": resultado.get("bajas_defensor", {}),
            "botin": resultado.get("botin", {}),
            "escombros_acumulados": resultado.get("escombros_acumulados", {}),
            "probabilidad_luna": resultado.get("probabilidad_luna", 0),
            "luna_creada": resultado.get("luna_creada", False),
            "puntos_batalla": resultado.get("puntos_batalla", 0),
            "es_sac": es_sac,
            "participantes_sac": participantes_sac or [],
            "defensas_destruidas": resultado.get("defensas_destruidas", {})
        }

        # Agregar a la lista de batallas
        if "batallas" not in data:
            data["batallas"] = []
        data["batallas"].append(batalla)

        # Limitar a 1000 batallas
        if len(data["batallas"]) > 1000:
            data["batallas"] = data["batallas"][-1000:]

        # 🔒 FIX: actualizar ranking con flag es_atacante para contabilizar
        # correctamente las naves destruidas y los SAC lanzados.
        _actualizar_ranking_usuario(data, atacante_id, batalla, es_atacante=True)
        _actualizar_ranking_usuario(data, defensor_id, batalla, es_atacante=False)

        # 🔒 FIX: verificar retorno del guardado
        if not guardar_ranking(data, universo_id):
            logger.error(f"❌ No se pudo guardar el ranking para universo {universo_id}")
            return False

        # Evaluar para el Salón de la Fama
        actualizar_salon_fama(batalla, universo_id)

        return True

    except Exception as e:
        logger.error(f"Error registrando batalla en ranking: {e}", exc_info=True)
        return False

def _actualizar_ranking_usuario(data: Dict, user_id: int, batalla: Dict, es_atacante: bool = True):
    """
    🔒 FIX: contabiliza correctamente las naves destruidas según el rol.
       - Atacante: suma bajas_del_defensor (naves enemigas que destruyó).
       - Defensor: suma bajas_del_atacante (naves enemigas que destruyó).
    🔒 FIX: sac_lanzados solo se suma si es_atacante y es_sac.
    """
    uid = str(user_id)
    if "usuarios" not in data:
        data["usuarios"] = {}
    if uid not in data["usuarios"]:
        data["usuarios"][uid] = {
            "nombre": obtener_username(user_id),
            "puntos_total": 0,
            "victorias": 0,
            "derrotas": 0,
            "batallas": 0,
            "naves_destruidas": 0,
            "botin_total": 0,
            "sac_lanzados": 0,
            "victorias_sac": 0
        }
    usuario = data["usuarios"][uid]
    usuario["batallas"] += 1
    usuario["puntos_total"] += batalla.get("puntos_batalla", 0)

    # 🔒 FIX: cada rol cuenta las naves del rival, no las propias
    if es_atacante:
        naves_destruidas = sum(batalla.get("bajas_defensor", {}).values())
    else:
        naves_destruidas = sum(batalla.get("bajas_atacante", {}).values())
    usuario["naves_destruidas"] += naves_destruidas

    botin_total = sum(batalla.get("botin", {}).values())
    usuario["botin_total"] += botin_total

    resultado = batalla.get("resultado", "")
    if "victoria" in resultado:
        usuario["victorias"] += 1
    elif "derrota" in resultado:
        usuario["derrotas"] += 1

    # 🔒 FIX: solo el atacante puede lanzar SAC
    if es_atacante and batalla.get("es_sac", False):
        usuario["sac_lanzados"] += 1
        if "victoria" in resultado:
            usuario["victorias_sac"] += 1

# ============================================================
# HANDLERS DE TELEGRAM
# ============================================================

async def menu_ranking(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🏆 Menú principal de ranking."""
    query = update.callback_query
    try:
        await query.answer()
    except Exception:
        pass

    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"🏆 <b>RANKING DE BATALLAS</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"📊 Universo: {universo_id}\n\n"
        f"Selecciona una opción:\n"
        f"🌀 ──────────────── 🌀"
    )

    keyboard = [
        [InlineKeyboardButton("🏆 TOP 10 USUARIOS", callback_data="ranking_top_usuarios")],
        [InlineKeyboardButton("⚔️ TOP 10 BATALLAS", callback_data="ranking_top_batallas")],
        [InlineKeyboardButton("📊 MIS ESTADÍSTICAS", callback_data="ranking_mis_estadisticas")],
        [InlineKeyboardButton("🏅 SALÓN DE LA FAMA", callback_data="ranking_salon_fama")],
        [InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]
    ]

    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/ranking.jpg")

async def ranking_salon_fama(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Muestra el Salón de la Fama (top 10 batallas por naves+defensas destruidas)."""
    query = update.callback_query
    try:
        await query.answer()
    except Exception:
        pass

    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

    salon = obtener_salon_fama(universo_id)

    if not salon:
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"🏅 <b>SALÓN DE LA FAMA</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"📭 No hay batallas registradas en el Salón de la Fama.\n\n"
            f"<i>Las batallas con más naves y defensas destruidas entrarán aquí.</i>\n\n"
            f"🌀 ──────────────── 🌀"
        )
    else:
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"🏅 <b>SALÓN DE LA FAMA</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"<i>Top 10 batallas con más naves y defensas destruidas</i>\n\n"
        )

        for i, entry in enumerate(salon, 1):
            emoji = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else f"{i}."
            coords = entry.get("coords", {})
            coord_str = f"{coords.get('galaxia', 1)}:{coords.get('sistema', 1)}:{coords.get('orbita', 1)}"
            fecha = entry.get("fecha", "")[:16]
            naves = entry.get("naves_destruidas", 0)
            defensas = entry.get("defensas_destruidas", 0)
            puntuacion = entry.get("puntuacion", 0)
            es_sac = entry.get("es_sac", False)
            sac_tag = "🤝 SAC" if es_sac else ""

            mensaje += (
                f"{emoji} <b>@{entry.get('atacante_nombre', 'Desconocido')}</b>\n"
                f"   🎯 vs @{entry.get('defensor_nombre', 'Desconocido')}\n"
                f"   📍 {coord_str}\n"
                f"   📅 {fecha}\n"
                f"   💥 Naves destruidas: {naves}\n"
                f"   🛡️ Defensas destruidas: {defensas}\n"
                f"   ⭐ Puntuación: {puntuacion}\n"
                f"   {sac_tag}\n\n"
            )

        mensaje += f"🌀 ──────────────── 🌀"

    keyboard = [
        [InlineKeyboardButton("🔄 ACTUALIZAR", callback_data="ranking_salon_fama")],
        [InlineKeyboardButton("◀️ VOLVER", callback_data="ranking_menu")]
    ]

    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/ranking.jpg")

async def ranking_top_usuarios(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🏆 Top 10 usuarios por puntos de batalla."""
    query = update.callback_query
    try:
        await query.answer()
    except Exception:
        pass

    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

    data = obtener_ranking(universo_id)
    usuarios = data.get("usuarios", {})

    usuarios_ordenados = sorted(
        usuarios.items(),
        key=lambda x: x[1].get("puntos_total", 0),
        reverse=True
    )[:10]

    if not usuarios_ordenados:
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"🏆 <b>TOP 10 USUARIOS</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"📭 No hay usuarios registrados en el ranking.\n\n"
            f"🌀 ──────────────── 🌀"
        )
    else:
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"🏆 <b>TOP 10 USUARIOS POR PUNTOS</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
        )

        for i, (uid, info) in enumerate(usuarios_ordenados, 1):
            emoji = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else f"{i}."
            nombre = info.get("nombre", f"Usuario_{uid}")
            puntos = info.get("puntos_total", 0)
            victorias = info.get("victorias", 0)
            derrotas = info.get("derrotas", 0)
            batallas = info.get("batallas", 0)
            naves = info.get("naves_destruidas", 0)

            mensaje += (
                f"{emoji} <b>@{nombre}</b>\n"
                f"   ⭐ Puntos: {puntos}\n"
                f"   ⚔️ Batallas: {batallas} (V:{victorias} D:{derrotas})\n"
                f"   💥 Naves destruidas: {naves}\n\n"
            )

        mensaje += f"🌀 ──────────────── 🌀"

    keyboard = [
        [InlineKeyboardButton("🔄 ACTUALIZAR", callback_data="ranking_top_usuarios")],
        [InlineKeyboardButton("◀️ VOLVER", callback_data="ranking_menu")]
    ]

    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/ranking.jpg")

async def ranking_top_batallas(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """⚔️ Top 10 batallas por puntuación."""
    query = update.callback_query
    try:
        await query.answer()
    except Exception:
        pass

    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

    data = obtener_ranking(universo_id)
    batallas = data.get("batallas", [])

    batallas_ordenadas = sorted(
        batallas,
        key=lambda x: x.get("puntos_batalla", 0),
        reverse=True
    )[:10]

    if not batallas_ordenadas:
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"⚔️ <b>TOP 10 BATALLAS</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"📭 No hay batallas registradas.\n\n"
            f"🌀 ──────────────── 🌀"
        )
        keyboard = [
            [InlineKeyboardButton("🔄 ACTUALIZAR", callback_data="ranking_top_batallas")],
            [InlineKeyboardButton("◀️ VOLVER", callback_data="ranking_menu")]
        ]
    else:
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"⚔️ <b>TOP 10 BATALLAS POR PUNTOS</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
        )

        keyboard = []
        # 🔒 FIX: añadir botón "DETALLE" por batalla para poder abrir ranking_detalle_batalla
        for i, batalla in enumerate(batallas_ordenadas, 1):
            emoji = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else f"{i}."
            atacante = batalla.get("atacante_nombre", "Desconocido")
            defensor = batalla.get("defensor_nombre", "Desconocido")
            coords = batalla.get("coords", {})
            coord_str = f"{coords.get('galaxia', 1)}:{coords.get('sistema', 1)}:{coords.get('orbita', 1)}"
            puntos = batalla.get("puntos_batalla", 0)
            resultado = batalla.get("resultado", "desconocido")
            fecha = batalla.get("fecha", "")[:16]
            mision_id = batalla.get("mision_id", "")

            mensaje += (
                f"{emoji} <b>@{atacante}</b> vs <b>@{defensor}</b>\n"
                f"   📍 {coord_str}\n"
                f"   📅 {fecha}\n"
                f"   ⭐ Puntos: {puntos}\n"
                f"   📊 Resultado: {resultado.upper().replace('_', ' ')}\n\n"
            )

            if mision_id:
                keyboard.append([
                    InlineKeyboardButton(
                        f"🔍 DETALLE #{i}",
                        callback_data=f"ranking_batalla:{mision_id}"
                    )
                ])

        mensaje += f"🌀 ──────────────── 🌀"

        keyboard.append([InlineKeyboardButton("🔄 ACTUALIZAR", callback_data="ranking_top_batallas")])
        keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="ranking_menu")])

    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/ranking.jpg")

async def ranking_mis_estadisticas(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📊 Estadísticas del usuario en el ranking."""
    query = update.callback_query
    try:
        await query.answer()
    except Exception:
        pass

    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

    data = obtener_ranking(universo_id)
    uid = str(user_id)
    usuario = data.get("usuarios", {}).get(uid, {})

    if not usuario:
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"📊 <b>MIS ESTADÍSTICAS</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"📭 No tienes batallas registradas.\n\n"
            f"<i>Participa en batallas para aparecer en el ranking.</i>\n\n"
            f"🌀 ──────────────── 🌀"
        )
    else:
        nombre = usuario.get("nombre", f"Usuario_{user_id}")
        puntos = usuario.get("puntos_total", 0)
        victorias = usuario.get("victorias", 0)
        derrotas = usuario.get("derrotas", 0)
        batallas = usuario.get("batallas", 0)
        naves = usuario.get("naves_destruidas", 0)
        botin = usuario.get("botin_total", 0)
        sac_lanzados = usuario.get("sac_lanzados", 0)
        victorias_sac = usuario.get("victorias_sac", 0)

        # Calcular posición en el ranking
        usuarios = data.get("usuarios", {})
        usuarios_ordenados = sorted(
            usuarios.items(),
            key=lambda x: x[1].get("puntos_total", 0),
            reverse=True
        )
        posicion = 1
        for i, (uid2, info) in enumerate(usuarios_ordenados, 1):
            if int(uid2) == user_id:
                posicion = i
                break

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"📊 <b>MIS ESTADÍSTICAS</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"👤 <b>{nombre}</b>\n"
            f"🏆 Posición: #{posicion} de {len(usuarios)}\n\n"
            f"⭐ <b>PUNTOS TOTALES:</b> {puntos}\n"
            f"⚔️ <b>BATALLAS:</b> {batallas}\n"
            f"   🏆 Victorias: {victorias}\n"
            f"   💀 Derrotas: {derrotas}\n"
            f"💥 <b>NAVES DESTRUIDAS:</b> {naves}\n"
            f"💰 <b>BOTÍN TOTAL:</b> {abreviar_numero(botin)}\n"
        )

        if sac_lanzados > 0:
            mensaje += (
                f"\n🤝 <b>SAC:</b>\n"
                f"   Lanzados: {sac_lanzados}\n"
                f"   Victorias: {victorias_sac}\n"
            )

        mensaje += f"\n🌀 ──────────────── 🌀"

    keyboard = [
        [InlineKeyboardButton("🔄 ACTUALIZAR", callback_data="ranking_mis_estadisticas")],
        [InlineKeyboardButton("◀️ VOLVER", callback_data="ranking_menu")]
    ]

    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/ranking.jpg")

async def ranking_detalle_batalla(update: Update, context: ContextTypes.DEFAULT_TYPE, mision_id: str):
    """📋 Detalle de una batalla específica."""
    query = update.callback_query
    try:
        await query.answer()
    except Exception:
        pass

    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

    data = obtener_ranking(universo_id)
    batallas = data.get("batallas", [])

    batalla = None
    for b in batallas:
        if b.get("mision_id") == mision_id:
            batalla = b
            break

    if not batalla:
        mensaje = "❌ Batalla no encontrada."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="ranking_menu")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/ranking.jpg")
        return

    atacante = batalla.get("atacante_nombre", "Desconocido")
    defensor = batalla.get("defensor_nombre", "Desconocido")
    coords = batalla.get("coords", {})
    coord_str = f"{coords.get('galaxia', 1)}:{coords.get('sistema', 1)}:{coords.get('orbita', 1)}"
    resultado = batalla.get("resultado", "desconocido")
    fecha = batalla.get("fecha", "")[:16]
    puntos = batalla.get("puntos_batalla", 0)
    bajas_atacante = batalla.get("bajas_atacante", {})
    bajas_defensor = batalla.get("bajas_defensor", {})
    botin = batalla.get("botin", {})
    prob_luna = batalla.get("probabilidad_luna", 0)
    luna_creada = batalla.get("luna_creada", False)
    es_sac = batalla.get("es_sac", False)
    participantes_sac = batalla.get("participantes_sac", [])

    total_bajas_atacante = sum(bajas_atacante.values())
    total_bajas_defensor = sum(bajas_defensor.values())
    total_botin = sum(botin.values())

    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"📋 <b>DETALLE DE BATALLA</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"👤 <b>ATACANTE:</b> @{atacante}\n"
        f"👤 <b>DEFENSOR:</b> @{defensor}\n"
        f"📍 <b>COORDENADAS:</b> {coord_str}\n"
        f"📅 <b>FECHA:</b> {fecha}\n"
        f"📊 <b>RESULTADO:</b> {resultado.upper().replace('_', ' ')}\n"
        f"⭐ <b>PUNTOS:</b> {puntos}\n\n"
        f"💀 <b>BAJAS</b>\n"
        f"   Atacante: {total_bajas_atacante} naves\n"
        f"   Defensor: {total_bajas_defensor} naves\n"
    )

    if total_botin > 0:
        mensaje += f"\n💰 <b>BOTÍN</b>\n"
        for recurso, cant in botin.items():
            if cant > 0:
                icono = "🔩" if recurso == "metal" else "💎" if recurso == "cristal" else "🧪"
                mensaje += f"   {icono} {recurso.capitalize()}: {abreviar_numero(cant)}\n"

    mensaje += f"\n🌙 <b>LUNA</b>\n"
    mensaje += f"   Probabilidad: {prob_luna*100:.1f}%\n"
    mensaje += f"   {'✅ CREADA' if luna_creada else '❌ No'}\n"

    if es_sac and participantes_sac:
        mensaje += f"\n🤝 <b>SAC</b>\n"
        mensaje += f"   Participantes: {len(participantes_sac)}\n"

    mensaje += f"\n🌀 ──────────────── 🌀"

    keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="ranking_top_batallas")]]
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/ranking.jpg")

async def ranking_callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Manejador de callbacks del ranking."""
    query = update.callback_query
    if not query:
        return

    data = query.data

    try:
        if data == "ranking_menu":
            await menu_ranking(update, context)
        elif data == "ranking_top_usuarios":
            await ranking_top_usuarios(update, context)
        elif data == "ranking_top_batallas":
            await ranking_top_batallas(update, context)
        elif data == "ranking_mis_estadisticas":
            await ranking_mis_estadisticas(update, context)
        elif data == "ranking_salon_fama":
            await ranking_salon_fama(update, context)
        elif data.startswith("ranking_batalla:"):
            mision_id = data.replace("ranking_batalla:", "")
            await ranking_detalle_batalla(update, context, mision_id)
        else:
            # 🔒 FIX: try/except para no romper si el query ya fue respondido
            try:
                await query.answer("Opción no válida", show_alert=True)
            except Exception:
                pass
    except Exception as e:
        logger.error(f"❌ Error en ranking_callback_handler para '{data}': {e}", exc_info=True)
        try:
            await query.answer("❌ Error procesando la solicitud.", show_alert=True)
        except Exception:
            pass

# ============================================================
# EXPORTAR
# ============================================================

__all__ = [
    'obtener_ranking',
    'guardar_ranking',
    'actualizar_salon_fama',
    'obtener_salon_fama',
    'registrar_batalla_ranking',
    'menu_ranking',
    'ranking_salon_fama',
    'ranking_top_usuarios',
    'ranking_top_batallas',
    'ranking_mis_estadisticas',
    'ranking_detalle_batalla',
    'ranking_callback_handler',
]
