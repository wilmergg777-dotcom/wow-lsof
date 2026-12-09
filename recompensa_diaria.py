#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
🎁 SISTEMA DE RECOMPENSA DIARIA ALEATORIA
- Recompensa basada en la producción horaria real del jugador (30% de la producción total)
- Materia Oscura con 10% de probabilidad
- Solo se puede reclamar cada 24 horas
- Muestra tiempo restante y lista de últimos reclamantes con paginación
- Integrado en MI CUENTA
📸 TODOS LOS MENÚS CON IMAGEN (recompensa_diaria.jpg)
🔧 SEPARADORES UNIFICADOS (20 caracteres)
🔒 FIX: safe_answer envuelve query.answer() para evitar crash por "Query is too old"
🔒 FIX: edit_message_text sobre mensajes con foto → enviar_menu_con_foto
🔒 FIX: normalizar nivel de mina (soporta int o dict {"nivel": X})
🔒 FIX: int(data.split("_")[2]) con try/except
🔒 FIX: validar callback_query + getattr(from_user, 'first_name') con fallback
"""

import os
import json
import random
import logging
from datetime import datetime, timedelta
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from telegram.error import BadRequest

from database import load_json, save_json, get_current_universo, set_current_universo, clear_current_universo
from auth_system import requiere_login, obtener_username, es_admin_global, enviar_menu_con_foto
from utils import abreviar_numero

logger = logging.getLogger(__name__)

# ================= CONSTANTES =================
DATA_DIR = "data"
RECOMPENSA_FILE = os.path.join(DATA_DIR, "recompensa_diaria.json")
os.makedirs(DATA_DIR, exist_ok=True)

MAX_RECLAMANTES_POR_PAGINA = 10
TIEMPO_ESPERA_HORAS = 24


# ================= HELPER SEGURO PARA ANSWER =================

async def safe_answer(query, text=None, show_alert=False):
    """Responde el callback_query de forma segura (evita crash por 'Query is too old').
    🔒 FIX: envuelve query.answer() en try/except para capturar BadRequest."""
    if not query:
        return False
    try:
        await query.answer(text, show_alert=show_alert)
        return True
    except BadRequest as e:
        s = str(e)
        if "Query is too old" in s or "query id is invalid" in s or "query is too old" in s.lower():
            logger.warning("⚠️ [recompensa] Query expirado, ignorando answer()")
            return False
        elif "already answered" in s.lower() or "query is already" in s.lower():
            logger.debug("ℹ️ [recompensa] Query ya respondido, ignorando answer()")
            return False
        else:
            logger.error(f"❌ [recompensa] Error al responder query: {e}")
            return False
    except Exception as e:
        logger.error(f"❌ [recompensa] Error inesperado al responder query: {e}")
        return False


def _normalizar_nivel(nivel) -> int:
    """🔒 FIX: normaliza un nivel que puede venir como int, float, dict {"nivel": X} o None."""
    if nivel is None:
        return 0
    if isinstance(nivel, dict):
        try:
            return int(nivel.get("nivel", 0))
        except (ValueError, TypeError):
            return 0
    if isinstance(nivel, (int, float)):
        try:
            return int(nivel)
        except (ValueError, TypeError):
            return 0
    return 0


# ================= FUNCIONES DE DATOS =================

def obtener_datos_recompensa(universo_id: int) -> dict:
    """Carga los datos de recompensa para el universo especificado."""
    data = load_json(RECOMPENSA_FILE, {}, universo_id=None)
    if not isinstance(data, dict):
        data = {}
    if "universos" not in data or not isinstance(data["universos"], dict):
        data["universos"] = {}
    if str(universo_id) not in data["universos"] or not isinstance(data["universos"][str(universo_id)], dict):
        data["universos"][str(universo_id)] = {
            "ultimos_reclamantes": [],
            "reclamaciones": {}
        }
    return data


def guardar_datos_recompensa(universo_id: int, data: dict) -> bool:
    """Guarda los datos de recompensa."""
    return save_json(RECOMPENSA_FILE, data, universo_id=None)


# ================= FUNCIONES DE VERIFICACIÓN =================

def puede_reclamar(user_id: int, universo_id: int) -> tuple:
    """
    Verifica si el usuario puede reclamar.
    Retorna (bool, tiempo_restante_segundos, mensaje)
    """
    data = obtener_datos_recompensa(universo_id)
    universo_data = data["universos"][str(universo_id)]
    reclamaciones = universo_data.get("reclamaciones", {})
    if not isinstance(reclamaciones, dict):
        reclamaciones = {}
    ultima_fecha_str = reclamaciones.get(str(user_id))

    if not ultima_fecha_str:
        return True, 0, "✅ Puedes reclamar tu recompensa diaria."

    try:
        ultima_fecha = datetime.fromisoformat(ultima_fecha_str)
    except (ValueError, TypeError):
        ultima_fecha = datetime.now() - timedelta(days=1)

    ahora = datetime.now()
    diferencia = ahora - ultima_fecha
    if diferencia.total_seconds() >= TIEMPO_ESPERA_HORAS * 3600:
        return True, 0, "✅ Puedes reclamar tu recompensa diaria."

    segundos_restantes = int((TIEMPO_ESPERA_HORAS * 3600) - diferencia.total_seconds())
    return False, segundos_restantes, f"⏳ Tiempo restante: {formatear_tiempo(segundos_restantes)}"


def formatear_tiempo(segundos: int) -> str:
    """Convierte segundos a formato legible (días, horas, minutos)."""
    if segundos <= 0:
        return "0 segundos"
    dias = segundos // 86400
    segundos %= 86400
    horas = segundos // 3600
    segundos %= 3600
    minutos = segundos // 60
    segundos %= 60
    partes = []
    if dias > 0:
        partes.append(f"{dias} día{'s' if dias > 1 else ''}")
    if horas > 0:
        partes.append(f"{horas} hora{'s' if horas > 1 else ''}")
    if minutos > 0:
        partes.append(f"{minutos} minuto{'s' if minutos > 1 else ''}")
    if segundos > 0 and dias == 0 and horas == 0:
        partes.append(f"{segundos} segundo{'s' if segundos > 1 else ''}")
    return " ".join(partes) if partes else "0 segundos"


# ================= CÁLCULO DE RECOMPENSA (BALANCEADA CON PRODUCCIÓN REAL) =================

def obtener_nivel_mina(user_id: int, tipo: str, universo_id: int) -> int:
    """Obtiene el nivel de una mina o edificio.
    🔒 FIX: normalizar el nivel (soporta int o dict {"nivel": X})."""
    try:
        from edificios import obtener_nivel
        nivel = obtener_nivel(user_id, tipo, universo_id)
        return _normalizar_nivel(nivel)
    except Exception as e:
        logger.warning(f"⚠️ Error obteniendo nivel de {tipo} para {user_id}: {e}")
        return 0


def calcular_poder_jugador(user_id: int, universo_id: int) -> int:
    """Calcula un puntaje de poder basado en los niveles de edificios (para Materia Oscura).
    🔒 FIX: niveles son int garantizados por obtener_nivel_mina()."""
    niveles = []
    for tipo in ["metal", "cristal", "deuterio", "energia", "fusion", "laboratorio", "hangar", "terraformer"]:
        nivel = obtener_nivel_mina(user_id, tipo, universo_id)
        niveles.append(nivel)
    # Sumamos con pesos: minas y energía tienen más peso
    poder = sum(niveles[:3]) * 2  # minas
    poder += niveles[3] * 1.5     # energía
    poder += niveles[4] * 1.2     # fusión
    poder += niveles[5] * 1       # laboratorio
    poder += niveles[6] * 0.8     # hangar
    poder += niveles[7] * 1.5     # terraformer
    return int(poder)


def generar_recompensa(user_id: int, universo_id: int) -> dict:
    """
    Genera una recompensa diaria basada en la producción horaria real del jugador.
    La recompensa equivale aproximadamente al 30% de la producción horaria total,
    con una variación aleatoria del ±20%.
    """
    # Obtener producción horaria del jugador
    try:
        from recursos import obtener_produccion
        prod = obtener_produccion(user_id, universo_id)
        prod_hora = prod.get("por_hora", {})
    except Exception as e:
        logger.error(f"❌ Error obteniendo producción para recompensa: {e}")
        prod_hora = {"metal": 0, "cristal": 0, "deuterio": 0}

    metal_h = prod_hora.get("metal", 0)
    cristal_h = prod_hora.get("cristal", 0)
    deuterio_h = prod_hora.get("deuterio", 0)
    total_h = metal_h + cristal_h + deuterio_h

    # Base: 30% de la producción horaria total, con un mínimo de 10 y máximo de 10000
    base = int(total_h * 0.30)
    if base < 10:
        base = 10
    elif base > 10000:
        base = 10000

    # Factor aleatorio ±20%
    factor = random.uniform(0.8, 1.2)
    base = int(base * factor)

    # Distribución porcentual (40% metal, 30% cristal, 20% deuterio, el resto se reparte)
    metal = int(base * 0.40)
    cristal = int(base * 0.30)
    deuterio = int(base * 0.20)
    resto = base - (metal + cristal + deuterio)
    metal += int(resto * 0.5)
    cristal += int(resto * 0.3)
    deuterio += resto - int(resto * 0.8)

    # Asegurar mínimos
    metal = max(1, metal)
    cristal = max(1, cristal)
    deuterio = max(1, deuterio)

    # ========== MATERIA OSCURA (PROBABILIDAD 10%) ==========
    materia_oscura = 0
    if random.random() <= 0.10:
        poder = calcular_poder_jugador(user_id, universo_id)
        mo_max = max(1, int(poder / 10))
        mo_max = min(mo_max, 8)          # tope 8
        mo_variacion = random.uniform(0.7, 1.3)
        materia_oscura = int(mo_max * mo_variacion)
        materia_oscura = max(1, materia_oscura)

    recompensa = {
        "metal": metal,
        "cristal": cristal,
        "deuterio": deuterio,
        "materia_oscura": materia_oscura
    }
    return recompensa


# ================= PROCESO DE RECLAMO =================

def reclamar_recompensa(user_id: int, username: str, universo_id: int) -> tuple:
    """
    Procesa el reclamo de recompensa.
    Retorna (exito, mensaje, recompensa_dict)
    """
    # Verificar si puede reclamar
    puede, _, _ = puede_reclamar(user_id, universo_id)
    if not puede:
        return False, "❌ Aún no puedes reclamar. Espera el tiempo de espera.", {}

    # Generar recompensa
    recompensa = generar_recompensa(user_id, universo_id)

    # Actualizar recursos del jugador
    try:
        from recursos import obtener_recursos_usuario, guardar_recursos_usuario
        recursos = obtener_recursos_usuario(user_id, universo_id)
        if not isinstance(recursos, dict):
            recursos = {}
        recursos["metal"] = recursos.get("metal", 0) + recompensa["metal"]
        recursos["cristal"] = recursos.get("cristal", 0) + recompensa["cristal"]
        recursos["deuterio"] = recursos.get("deuterio", 0) + recompensa["deuterio"]
        if recompensa["materia_oscura"] > 0:
            recursos["materia_oscura"] = recursos.get("materia_oscura", 0) + recompensa["materia_oscura"]
        guardar_recursos_usuario(user_id, recursos, universo_id)
    except Exception as e:
        logger.error(f"❌ Error actualizando recursos para recompensa: {e}")
        return False, "❌ Error al guardar los recursos. Intenta de nuevo.", {}

    # Guardar en historial de reclamaciones
    data = obtener_datos_recompensa(universo_id)
    universo_data = data["universos"][str(universo_id)]

    # Registrar reclamación
    ahora = datetime.now().isoformat()
    if "reclamaciones" not in universo_data or not isinstance(universo_data["reclamaciones"], dict):
        universo_data["reclamaciones"] = {}
    universo_data["reclamaciones"][str(user_id)] = ahora

    # Actualizar lista de últimos reclamantes
    ultimos = universo_data.get("ultimos_reclamantes", [])
    if not isinstance(ultimos, list):
        ultimos = []
    # Remover si el usuario ya estaba (para evitar duplicados)
    ultimos = [r for r in ultimos if isinstance(r, dict) and r.get("user_id") != user_id]
    # Agregar al principio
    ultimos.insert(0, {
        "user_id": user_id,
        "username": username,
        "recompensa": recompensa,
        "fecha": ahora
    })
    # Mantener solo los últimos MAX_RECLAMANTES_POR_PAGINA * 5
    max_guardar = MAX_RECLAMANTES_POR_PAGINA * 5
    universo_data["ultimos_reclamantes"] = ultimos[:max_guardar]

    guardar_datos_recompensa(universo_id, data)

    # Construir mensaje de éxito
    mensaje = (
        f"🎁 <b>¡RECOMPENSA RECLAMADA!</b>\n\n"
        f"📦 Has recibido:\n"
        f"🔩 Metal: {abreviar_numero(recompensa['metal'])}\n"
        f"💎 Cristal: {abreviar_numero(recompensa['cristal'])}\n"
        f"🧪 Deuterio: {abreviar_numero(recompensa['deuterio'])}\n"
    )
    if recompensa["materia_oscura"] > 0:
        mensaje += f"🌑 Materia Oscura: {recompensa['materia_oscura']} ✨\n"
    mensaje += f"\n🕐 Próxima recompensa en 24 horas."

    return True, mensaje, recompensa


# ================= OBTENER ÚLTIMOS RECLAMANTES =================

def obtener_ultimos_reclamantes(universo_id: int) -> list:
    """Devuelve lista de últimos reclamantes (orden descendente por fecha)."""
    data = obtener_datos_recompensa(universo_id)
    universo_data = data["universos"][str(universo_id)]
    ultimos = universo_data.get("ultimos_reclamantes", [])
    return ultimos if isinstance(ultimos, list) else []


# ================= HANDLER DE TELEGRAM =================

@requiere_login
async def menu_recompensa_diaria(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🎁 Menú principal de recompensa diaria con paginación."""
    query = update.callback_query
    await safe_answer(query)

    user_id = query.from_user.id
    # 🔒 FIX: getattr con fallback por si from_user no tiene first_name
    username = getattr(query.from_user, 'first_name', None) or "Comandante"
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

    if not universo_id:
        # 🔒 FIX: usar enviar_menu_con_foto (el mensaje tiene foto)
        await enviar_menu_con_foto(
            update,
            "❌ No se pudo determinar el universo.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="cuenta_menu")]],
            "HTML",
            imagen="themas/recompensa_diaria.jpg"
        )
        return

    old_universo = get_current_universo()
    set_current_universo(universo_id)

    try:
        # Obtener página actual del contexto (si no existe, 0)
        pagina = context.user_data.get('recompensa_pagina', 0)

        # Verificar si puede reclamar
        puede, segundos_restantes, estado_msg = puede_reclamar(user_id, universo_id)

        # Obtener últimos reclamantes
        ultimos = obtener_ultimos_reclamantes(universo_id)
        total = len(ultimos)
        max_por_pagina = MAX_RECLAMANTES_POR_PAGINA
        total_paginas = max(1, (total + max_por_pagina - 1) // max_por_pagina)
        pagina = max(0, min(pagina, total_paginas - 1))

        # Calcular inicio y fin para la página actual
        inicio = pagina * max_por_pagina
        fin = min(inicio + max_por_pagina, total)
        reclamantes_pagina = ultimos[inicio:fin] if ultimos else []

        # Guardar página actual en contexto para que los botones la usen
        context.user_data['recompensa_pagina'] = pagina

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"🎁 <b>RECOMPENSA DIARIA</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"👤 {username}\n"
            f"🌌 Universo: {universo_id}\n\n"
            f"📊 <b>ESTADO:</b>\n"
            f"{estado_msg}\n\n"
        )

        if puede:
            mensaje += f"✅ <b>¡Puedes reclamar ahora!</b>\n\n"
        else:
            mensaje += f"⏳ <b>Espera:</b> {formatear_tiempo(segundos_restantes)}\n\n"

        # Mostrar últimos reclamantes (página actual)
        if reclamantes_pagina:
            mensaje += f"🏆 <b>ÚLTIMOS RECLAMANTES</b> (pág {pagina+1}/{total_paginas})\n"
            mensaje += "───────────────────────────────\n"
            for idx, r in enumerate(reclamantes_pagina, 1):
                nombre = r.get("username", f"Usuario {r['user_id']}")
                recomp = r.get("recompensa", {})
                fecha = r.get("fecha", "")[:16]
                total_rec = (
                    recomp.get("metal", 0) +
                    recomp.get("cristal", 0) +
                    recomp.get("deuterio", 0) +
                    recomp.get("materia_oscura", 0)
                )
                mensaje += f"{inicio + idx}. {nombre} → {abreviar_numero(total_rec)} recursos ({fecha})\n"
        else:
            mensaje += "📭 No hay reclamantes aún. ¡Sé el primero!\n"

        mensaje += f"\n🌀 ──────────────── 🌀"

        # Teclado
        keyboard = []
        if puede:
            keyboard.append([InlineKeyboardButton("🎁 RECLAMAR AHORA", callback_data="recompensa_reclamar")])

        # Botones de paginación
        botones_pag = []
        if pagina > 0:
            botones_pag.append(InlineKeyboardButton("⬅️ ANTERIOR", callback_data=f"recompensa_pagina_{pagina-1}"))
        if pagina < total_paginas - 1:
            botones_pag.append(InlineKeyboardButton("➡️ SIGUIENTE", callback_data=f"recompensa_pagina_{pagina+1}"))
        if botones_pag:
            keyboard.append(botones_pag)

        keyboard.append([InlineKeyboardButton("🔄 ACTUALIZAR", callback_data="menu_recompensa_diaria")])
        keyboard.append([InlineKeyboardButton("◀️ VOLVER A MI CUENTA", callback_data="cuenta_menu")])

        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/recompensa_diaria.jpg")
    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()


@requiere_login
async def reclamar_recompensa_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Maneja la acción de reclamar recompensa."""
    query = update.callback_query
    await safe_answer(query)

    user_id = query.from_user.id
    # 🔒 FIX: getattr con fallback
    username = getattr(query.from_user, 'first_name', None) or "Comandante"
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

    if not universo_id:
        # 🔒 FIX: usar enviar_menu_con_foto
        await enviar_menu_con_foto(
            update,
            "❌ No se pudo determinar el universo.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="cuenta_menu")]],
            "HTML",
            imagen="themas/recompensa_diaria.jpg"
        )
        return

    old_universo = get_current_universo()
    set_current_universo(universo_id)

    try:
        exito, mensaje, recompensa = reclamar_recompensa(user_id, username, universo_id)
        if exito:
            mensaje_final = (
                f"🌀 ──────────────── 🌀\n"
                f"🎉 <b>¡RECOMPENSA RECLAMADA!</b>\n"
                f"🌀 ──────────────── 🌀\n\n"
                f"{mensaje}\n\n"
                f"🌀 ──────────────── 🌀"
            )
            keyboard = [
                [InlineKeyboardButton("📊 VER RECOMPENSA DIARIA", callback_data="menu_recompensa_diaria")],
                [InlineKeyboardButton("🏠 MENÚ PRINCIPAL", callback_data="menu_principal")]
            ]
            await enviar_menu_con_foto(update, mensaje_final, keyboard, "HTML", imagen="themas/recompensa_diaria.jpg")
        else:
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_recompensa_diaria")]]
            await enviar_menu_con_foto(update, f"❌ {mensaje}", keyboard, "HTML", imagen="themas/recompensa_diaria.jpg")
    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()


@requiere_login
async def cambiar_pagina_recompensa(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Cambia la página de la lista de reclamantes."""
    query = update.callback_query
    await safe_answer(query)

    data = query.data
    # 🔒 FIX: int(...) con try/except (antes crasheaba con callback malformado)
    try:
        pagina = int(data.split("_")[2])  # formato: recompensa_pagina_X
    except (IndexError, ValueError):
        logger.warning(f"⚠️ Callback de paginación malformado: {data}")
        pagina = 0

    # Guardar la nueva página en el contexto
    context.user_data['recompensa_pagina'] = pagina

    # Redirigir al menú de recompensa para que se refresque con la nueva página
    await menu_recompensa_diaria(update, context)


# ================= CALLBACK HANDLER (para registrar en callback_handler.py) =================

async def recompensa_callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Redirige los callbacks relacionados con recompensa diaria."""
    # 🔒 FIX: validar callback_query antes de acceder a .data
    if not update.callback_query:
        return ConversationHandler.END if 'ConversationHandler' in globals() else None

    query = update.callback_query
    data = query.data

    if data == "menu_recompensa_diaria":
        await menu_recompensa_diaria(update, context)
    elif data == "recompensa_reclamar":
        await reclamar_recompensa_handler(update, context)
    elif data.startswith("recompensa_pagina_"):
        await cambiar_pagina_recompensa(update, context)
    else:
        await safe_answer(query, "Opción no válida", show_alert=True)


# ================= EXPORTAR =================

__all__ = [
    'menu_recompensa_diaria',
    'reclamar_recompensa_handler',
    'recompensa_callback_handler',
    'safe_answer',
]
