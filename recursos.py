#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
💰 SISTEMA DE RECURSOS Y PRODUCCION CON ACTUALIZACION AUTOMATICA CADA MINUTO
✅ PRODUCCION BALANCEADA: Metal 120/h, Cristal 80/h, Deuterio 60/h base, factor 1.25
✅ Actualizacion en segundo plano (job_queue)
✅ Multi‑universo
✅ Bonificaciones de oficiales (Geologo, Ingeniero, Almacenista)
✅ Balance energetico (penalizacion si energia negativa)
✅ VIP: Aumento de produccion segun nivel VIP
✅ MISIONES DIARIAS: actualiza progreso de recursos producidos
✅ RAZAS Y FACCIONES: aplica bonificacion de produccion (usando obtener_factor_produccion)
🔥 CORREGIDO: Añadida bonificación del Almacenista (capacidad de almacenamiento)
🔥 CORREGIDO: Importación de UNIVERSOS_DIR y uso correcto de load_json
🔥 CORREGIDO: Umbral de minutos reducido a 0.001 para evitar producción cero
🔥 CORREGIDO: Forzado de mínimo 1 unidad por minuto si la producción por hora > 0
🔥 CORREGIDO: obtener_capacidad_almacen ahora usa oficiales correctamente
🔥 NUEVO: Moneda "Cristales Kyber" para sistema VIP (conversión desde NTX-20)
🔥 NUEVO: Funciones simétricas para manejar NXT-20 (obtener/sumar/restar)
📸 TODOS LOS MENÚS CON IMAGEN (recursos.jpg)
🔧 SEPARADORES UNIFICADOS (20 caracteres)
🔒 FIX: safe_answer envuelve query.answer() para evitar crash por "Query is too old"
🔒 FIX: edit_message_text sobre mensajes con foto → enviar_menu_con_foto
🔒 FIX: normalizar nivel de mina/edificio (soporta int o dict {"nivel": X})
🔒 FIX: validar que data de JSON sea dict antes de subscript
🔒 FIX: obtener_bonificaciones_produccion con try/except
🔒 FIX: guardar_ultima_actualizacion hace merge en vez de sobreescribir
"""

import os
from datetime import datetime, timedelta
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from telegram.error import BadRequest

from log_config import setup_module_logger
logger = setup_module_logger(__name__)

from auth_system import requiere_login, obtener_username, enviar_menu_con_foto
from database import load_json, save_json, set_current_universo, get_current_universo, clear_current_universo, UNIVERSOS_DIR
from utils import abreviar_numero
from config import RECURSOS_INICIALES

# ========== IMPORTAR VIP ==========
from vip import aplicar_bonificacion_produccion

# ========== 📋 IMPORTAR MISIONES DIARIAS ==========
try:
    from misiones_diarias import actualizar_progreso_por_accion
    MISIONES_DIARIAS_DISPONIBLE = True
except ImportError:
    MISIONES_DIARIAS_DISPONIBLE = False
    def actualizar_progreso_por_accion(*args, **kwargs):
        pass

# ========== 🌍 IMPORTAR RAZAS Y FACCIONES ==========
try:
    from razas_facciones import obtener_factor_produccion
    RAZAS_FACCIONES_DISPONIBLE = True
except ImportError:
    RAZAS_FACCIONES_DISPONIBLE = False
    def obtener_factor_produccion(*args, **kwargs):
        return 1.0

# ========== 👑 IMPORTAR OFICIALES ==========
from oficiales import (
    obtener_oficiales_usuario,
    calcular_bonificaciones_totales
)

# ================= CONSTANTES =================
MAX_MINUTOS_ACUMULABLES = 30 * 24 * 60  # 43200 minutos (30 dias)
CAPACIDAD_BASE_POR_RECURSO = 1000000  # 1 millón por recurso (ajustable)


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
            logger.warning("⚠️ [recursos] Query expirado, ignorando answer()")
            return False
        elif "already answered" in s.lower() or "query is already" in s.lower():
            logger.debug("ℹ️ [recursos] Query ya respondido, ignorando answer()")
            return False
        else:
            logger.error(f"❌ [recursos] Error al responder query: {e}")
            return False
    except Exception as e:
        logger.error(f"❌ [recursos] Error inesperado al responder query: {e}")
        return False


def _normalizar_nivel(nivel) -> int:
    """🔒 FIX: Normaliza un nivel que puede venir como:
    - int: 5
    - float: 5.0
    - dict: {"nivel": 5}
    - None / str / inválido: 0
    """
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


# ================= FUNCIONES DE LECTURA DE NIVELES =================
def obtener_nivel_mina(user_id: int, tipo: str, universo_id: int = None) -> int:
    """🔒 FIX: garantiza que el retorno sea siempre int (no dict)."""
    from edificios import obtener_nivel
    try:
        nivel = obtener_nivel(user_id, tipo, universo_id)
        return _normalizar_nivel(nivel)
    except Exception as e:
        logger.warning(f"⚠️ Error obteniendo nivel de mina {tipo} para {user_id}: {e}")
        return 0


def obtener_nivel_energia(user_id: int, universo_id: int = None) -> int:
    """🔒 FIX: garantiza que el retorno sea siempre int (no dict)."""
    from edificios import obtener_nivel
    try:
        nivel = obtener_nivel(user_id, "energia", universo_id)
        return _normalizar_nivel(nivel)
    except Exception as e:
        logger.warning(f"⚠️ Error obteniendo nivel de energía para {user_id}: {e}")
        return 0


def obtener_nivel_edificio(user_id: int, edificio: str, universo_id: int = None) -> int:
    """🔒 FIX: garantiza que el retorno sea siempre int (no dict)."""
    from edificios import obtener_nivel
    try:
        nivel = obtener_nivel(user_id, edificio, universo_id)
        return _normalizar_nivel(nivel)
    except Exception as e:
        logger.warning(f"⚠️ Error obteniendo nivel de edificio {edificio} para {user_id}: {e}")
        return 0


# ================= FUNCIONES DE RECURSOS (CON CRISTALES KYBER) =================
def obtener_recursos_usuario(user_id: int, universo_id: int = None) -> dict:
    if universo_id is None:
        universo_id = get_current_universo()
    uid = str(user_id)
    data = load_json("recursos.json", {}, universo_id=universo_id)

    # 🔒 FIX: validar que data sea dict (por si el JSON está corrupto o es una lista)
    if not isinstance(data, dict):
        logger.error(f"⚠️ recursos.json corrupto (no es dict) en universo {universo_id}, reseteando")
        data = {}

    if uid not in data or not isinstance(data[uid], dict):
        # 🔒 FIX: validar RECURSOS_INICIALES sea dict
        base = RECURSOS_INICIALES.copy() if isinstance(RECURSOS_INICIALES, dict) else {}
        base["materia_oscura"] = 0
        base["cristales_kyber"] = 0
        data[uid] = base
        save_json("recursos.json", data, universo_id=universo_id)
        logger.info(f"💰 Recursos iniciales asignados a {obtener_username(user_id)} (Univ:{universo_id})")

    # Asegurar que el campo cristales_kyber exista (para usuarios antiguos)
    if "cristales_kyber" not in data[uid]:
        data[uid]["cristales_kyber"] = 0
        save_json("recursos.json", data, universo_id=universo_id)
    return data[uid]


def guardar_recursos_usuario(user_id: int, recursos: dict, universo_id: int = None) -> bool:
    if universo_id is None:
        universo_id = get_current_universo()
    uid = str(user_id)
    data = load_json("recursos.json", {}, universo_id=universo_id)

    # 🔒 FIX: validar dict
    if not isinstance(data, dict):
        data = {}

    data[uid] = recursos
    result = save_json("recursos.json", data, universo_id=universo_id)
    if result:
        logger.debug(f"💾 Recursos guardados para user {user_id} en universo {universo_id}: metal={recursos.get('metal',0)}")
    else:
        logger.error(f"❌ Error guardando recursos para user {user_id} en universo {universo_id}")
    return result


# ================= FUNCIONES ESPECÍFICAS PARA NXT-20 =================
def obtener_nxt20(user_id: int, universo_id: int = None) -> int:
    """Devuelve la cantidad de NXT-20 del usuario."""
    recursos = obtener_recursos_usuario(user_id, universo_id)
    return recursos.get('nxt20', 0)


def sumar_nxt20(user_id: int, cantidad: int, universo_id: int = None) -> bool:
    """Añade NXT-20 al usuario. Retorna True si se guardó correctamente."""
    if cantidad <= 0:
        return True
    recursos = obtener_recursos_usuario(user_id, universo_id)
    recursos['nxt20'] = recursos.get('nxt20', 0) + cantidad
    return guardar_recursos_usuario(user_id, recursos, universo_id)


def restar_nxt20(user_id: int, cantidad: int, universo_id: int = None) -> bool:
    """Resta NXT-20 al usuario si tiene suficiente. Retorna True si se pudo restar."""
    if cantidad <= 0:
        return True
    recursos = obtener_recursos_usuario(user_id, universo_id)
    actual = recursos.get('nxt20', 0)
    if actual < cantidad:
        return False
    recursos['nxt20'] = actual - cantidad
    return guardar_recursos_usuario(user_id, recursos, universo_id)


def tiene_suficientes_nxt20(user_id: int, cantidad: int, universo_id: int = None) -> bool:
    """Verifica si el usuario tiene al menos la cantidad especificada de NXT-20."""
    return obtener_nxt20(user_id, universo_id) >= cantidad


# ================= FUNCIONES ESPECÍFICAS PARA CRISTALES KYBER =================
def obtener_cristales_kyber(user_id: int, universo_id: int = None) -> int:
    """Devuelve la cantidad de Cristales Kyber del usuario."""
    recursos = obtener_recursos_usuario(user_id, universo_id)
    return recursos.get("cristales_kyber", 0)


def sumar_cristales_kyber(user_id: int, cantidad: int, universo_id: int = None) -> bool:
    """Añade Cristales Kyber al usuario. Retorna True si se guardó correctamente."""
    if cantidad <= 0:
        return True
    recursos = obtener_recursos_usuario(user_id, universo_id)
    recursos["cristales_kyber"] = recursos.get("cristales_kyber", 0) + cantidad
    return guardar_recursos_usuario(user_id, recursos, universo_id)


def restar_cristales_kyber(user_id: int, cantidad: int, universo_id: int = None) -> bool:
    """Resta Cristales Kyber al usuario si tiene suficiente. Retorna True si se pudo restar."""
    if cantidad <= 0:
        return True
    recursos = obtener_recursos_usuario(user_id, universo_id)
    actual = recursos.get("cristales_kyber", 0)
    if actual < cantidad:
        return False
    recursos["cristales_kyber"] = actual - cantidad
    return guardar_recursos_usuario(user_id, recursos, universo_id)


def tiene_suficientes_cristales_kyber(user_id: int, cantidad: int, universo_id: int = None) -> bool:
    """Verifica si el usuario tiene al menos la cantidad especificada de Cristales Kyber."""
    return obtener_cristales_kyber(user_id, universo_id) >= cantidad


def obtener_consumo_energia(user_id: int, universo_id: int = None) -> int:
    if universo_id is None:
        universo_id = get_current_universo()
    consumo = 0
    consumo += obtener_nivel_mina(user_id, "metal", universo_id) * 5
    consumo += obtener_nivel_mina(user_id, "cristal", universo_id) * 5
    consumo += obtener_nivel_mina(user_id, "deuterio", universo_id) * 10
    consumo += obtener_nivel_edificio(user_id, "laboratorio", universo_id) * 20
    consumo += obtener_nivel_edificio(user_id, "hangar", universo_id) * 30
    consumo += obtener_nivel_edificio(user_id, "terraformer", universo_id) * 50
    return consumo


# ================= BONIFICACIONES DE OFICIALES =================
def obtener_bonificaciones_produccion(user_id: int, universo_id: int = None) -> dict:
    """🔒 FIX: envuelto en try/except por si oficiales.py falla."""
    try:
        of = obtener_oficiales_usuario(user_id, universo_id)
        bonos = calcular_bonificaciones_totales(of)
        factor_minas = 1.0 + (bonos.get("produccion_minas", 0) / 100)   # Geologo
        factor_energia = 1.0 + (bonos.get("energia", 0) / 100)          # Ingeniero
        return {"factor_minas": factor_minas, "factor_energia": factor_energia}
    except Exception as e:
        logger.warning(f"⚠️ Error obteniendo bonificaciones de oficiales para {user_id}: {e}")
        return {"factor_minas": 1.0, "factor_energia": 1.0}


# ========== 🆕 FUNCIÓN PARA CAPACIDAD DE ALMACENAMIENTO (ALMACENISTA) ==========
def obtener_capacidad_almacen(user_id: int, universo_id: int = None) -> int:
    """
    📦 Calcula la capacidad máxima de almacenamiento por recurso.
    Base: 1,000,000 por recurso.
    Bonificación del Almacenista: +10% por nivel.
    """
    if universo_id is None:
        universo_id = get_current_universo()

    try:
        oficiales = obtener_oficiales_usuario(user_id, universo_id)
        bonos = calcular_bonificaciones_totales(oficiales)
        bonus_capacidad = bonos.get("capacidad_almacen", 0)  # en porcentaje
        factor = 1 + (bonus_capacidad / 100)
        return int(CAPACIDAD_BASE_POR_RECURSO * factor)
    except Exception as e:
        logger.warning(f"⚠️ Error calculando capacidad de almacén para {user_id}: {e}")
        return CAPACIDAD_BASE_POR_RECURSO


# ========== 🌍 FUNCION DE FACTOR DE PRODUCCION DE RAZA ==========
def obtener_factor_produccion_raza(user_id: int, universo_id: int = None) -> float:
    """
    🌍 Obtiene el factor de produccion de la raza/faccion (si existe)
    Retorna 1.0 si no hay bonus.
    Usa obtener_factor_produccion directamente desde razas_facciones.
    """
    if not RAZAS_FACCIONES_DISPONIBLE:
        return 1.0
    if universo_id is None:
        universo_id = get_current_universo()
    try:
        factor = obtener_factor_produccion(user_id, universo_id)
        return float(factor) if factor else 1.0
    except Exception as e:
        logger.warning(f"⚠️ Error obteniendo factor de producción de raza para {user_id}: {e}")
        return 1.0


# ========== 🌍 FUNCION PARA MOSTRAR BONUS DE RAZA EN PANEL DE RECURSOS ==========
def obtener_texto_bonus_raza_recursos(user_id: int, universo_id: int = None) -> str:
    """
    🌍 Obtiene un texto con los bonus de produccion de la raza/faccion
    para mostrar en el panel de recursos.
    """
    if not RAZAS_FACCIONES_DISPONIBLE or not user_id:
        return ""
    if universo_id is None:
        universo_id = get_current_universo()

    try:
        factor = obtener_factor_produccion_raza(user_id, universo_id)
        if factor != 1.0:
            pct = int((factor - 1) * 100)
            if pct > 0:
                return f"\n🌍 Raza/Faccion: +{pct}% produccion"
            else:
                return f"\n🌍 Raza/Faccion: {pct}% produccion (malus)"
        return ""
    except Exception as e:
        logger.warning(f"Error obteniendo bonus de raza: {e}")
        return ""


# ================= CALCULOS DE PRODUCCION (BALANCEADOS) CON VIP Y RAZA =================
def calcular_produccion_mina(tipo: str, nivel: int, bonus_minas: float = 1.0, user_id: int = None, universo_id: int = None) -> int:
    """
    Produccion por hora con base ajustada:
    Metal: 120/h, Cristal: 80/h, Deuterio: 60/h, factor crecimiento 1.25
    Aplica:
    - Geologo (bonus_minas)
    - VIP (aplicar_bonificacion_produccion)
    - Raza/Faccion (factor de produccion)
    🔒 FIX: nivel normalizado con _normalizar_nivel (soporta int o dict).
    """
    # 🔒 FIX: normalizar nivel
    nivel = _normalizar_nivel(nivel)
    if nivel <= 0:
        return 0

    if tipo == "metal":
        base = 120
    elif tipo == "cristal":
        base = 80
    elif tipo == "deuterio":
        base = 60
    else:
        return 0

    prod_base = int(base * (1.25 ** (nivel - 1)))
    prod_final = int(prod_base * bonus_minas)

    # Aplicar bonificacion VIP (solo si se proporciona user_id)
    if user_id:
        try:
            prod_final = aplicar_bonificacion_produccion(user_id, prod_final)
        except Exception as e:
            logger.warning(f"⚠️ Error aplicando bonus VIP: {e}")

    # 🌍 Aplicar bonificacion de produccion de RAZA Y FACCION
    if user_id:
        if universo_id is None:
            universo_id = get_current_universo()
        factor_produccion_raza = obtener_factor_produccion_raza(user_id, universo_id)
        prod_final = int(prod_final * factor_produccion_raza)

    return prod_final


def calcular_produccion_energia(tipo: str, nivel: int, bonus_energia: float = 1.0) -> int:
    """
    Produccion de energia por hora:
    Planta de Energia: base 100/h, factor 1.25
    Planta de Fusion: base 150/h, factor 1.25
    🔒 FIX: nivel normalizado.
    """
    nivel = _normalizar_nivel(nivel)
    if nivel <= 0:
        return 0

    if tipo == "energia":
        base = 100
    elif tipo == "fusion":
        base = 150
    else:
        return 0

    prod_base = int(base * (1.25 ** (nivel - 1)))
    return int(prod_base * bonus_energia)


def obtener_produccion(user_id: int, universo_id: int = None) -> dict:
    bonos = obtener_bonificaciones_produccion(user_id, universo_id)
    factor_minas = bonos["factor_minas"]
    factor_energia = bonos["factor_energia"]

    # Pasar user_id y universo_id para aplicar VIP y RAZA
    metal_h = calcular_produccion_mina("metal", obtener_nivel_mina(user_id, "metal", universo_id), factor_minas, user_id, universo_id)
    cristal_h = calcular_produccion_mina("cristal", obtener_nivel_mina(user_id, "cristal", universo_id), factor_minas, user_id, universo_id)
    deuterio_h = calcular_produccion_mina("deuterio", obtener_nivel_mina(user_id, "deuterio", universo_id), factor_minas, user_id, universo_id)
    energia_h = calcular_produccion_energia("energia", obtener_nivel_energia(user_id, universo_id), factor_energia)
    fusion_h = calcular_produccion_energia("fusion", obtener_nivel_edificio(user_id, "fusion", universo_id), factor_energia)

    total_energia_h = energia_h + fusion_h
    return {
        "por_hora": {"metal": metal_h, "cristal": cristal_h, "deuterio": deuterio_h, "energia": total_energia_h},
        "por_minuto": {"metal": metal_h/60, "cristal": cristal_h/60, "deuterio": deuterio_h/60, "energia": total_energia_h/60}
    }


# ================= GESTION DE TIMESTAMP =================
def obtener_ultima_actualizacion(user_id: int, universo_id: int = None) -> datetime:
    if universo_id is None:
        universo_id = get_current_universo()
    # Usar usuarios_global.json para almacenar el timestamp por universo
    data = load_json("usuarios_global.json", {}, universo_id=None)

    # 🔒 FIX: validar tipos en cada nivel de anidación
    if not isinstance(data, dict):
        return datetime.now() - timedelta(minutes=5)

    usuario = data.get(str(user_id), {})
    if not isinstance(usuario, dict):
        return datetime.now() - timedelta(minutes=5)

    universos_data = usuario.get("universos_data", {})
    if not isinstance(universos_data, dict):
        return datetime.now() - timedelta(minutes=5)

    universo_data = universos_data.get(str(universo_id), {})
    if not isinstance(universo_data, dict):
        return datetime.now() - timedelta(minutes=5)

    ts = universo_data.get("ultima_actualizacion_recursos")
    if ts:
        try:
            return datetime.strptime(ts, "%Y-%m-%d %H:%M:%S")
        except (ValueError, TypeError):
            pass
    return datetime.now() - timedelta(minutes=5)


def guardar_ultima_actualizacion(user_id: int, universo_id: int = None) -> bool:
    """🔒 FIX: hace merge en vez de sobreescribir todo el dict del universo."""
    if universo_id is None:
        universo_id = get_current_universo()
    data = load_json("usuarios_global.json", {}, universo_id=None)

    if not isinstance(data, dict):
        data = {}

    uid = str(user_id)
    if uid not in data or not isinstance(data[uid], dict):
        data[uid] = {}
    if "universos_data" not in data[uid] or not isinstance(data[uid]["universos_data"], dict):
        data[uid]["universos_data"] = {}
    if str(universo_id) not in data[uid]["universos_data"] or not isinstance(data[uid]["universos_data"][str(universo_id)], dict):
        data[uid]["universos_data"][str(universo_id)] = {}

    # 🔒 FIX: merge — no sobreescribe otras claves que existan
    data[uid]["universos_data"][str(universo_id)]["ultima_actualizacion_recursos"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    result = save_json("usuarios_global.json", data, universo_id=None)
    if result:
        logger.debug(f"✅ Timestamp guardado para user {user_id} en universo {universo_id}")
    else:
        logger.error(f"❌ Error guardando timestamp para user {user_id} en universo {universo_id}")
    return result


# ================= ACTUALIZACION EN TIEMPO REAL (CORREGIDA) =================
def actualizar_recursos_tiempo(user_id: int, universo_id: int = None) -> dict:
    if universo_id is None:
        universo_id = get_current_universo()
    recursos = obtener_recursos_usuario(user_id, universo_id)
    ultima = obtener_ultima_actualizacion(user_id, universo_id)
    ahora = datetime.now()
    minutos = max(0, (ahora - ultima).total_seconds() / 60)

    # Si ha pasado menos de 1 segundo, saltar (para evitar ejecuciones muy seguidas)
    if (ahora - ultima).total_seconds() < 0.5:
        logger.debug(f"⏱️ Menos de 1 segundo desde la última actualización para user {user_id}, saltando")
        return {"recursos": recursos, "minutos": 0, "producido": {"metal":0, "cristal":0, "deuterio":0}, "energia_disponible": recursos.get("energia", 0), "estado": "⏳"}

    if minutos > MAX_MINUTOS_ACUMULABLES:
        minutos = MAX_MINUTOS_ACUMULABLES

    # Si minutos es menor a 0.001 pero hay al menos 1 segundo, forzar 0.001 para que se produzca algo
    if minutos < 0.001 and (ahora - ultima).total_seconds() >= 1:
        minutos = 0.001

    prod = obtener_produccion(user_id, universo_id)
    metal_min = prod["por_minuto"]["metal"]
    cristal_min = prod["por_minuto"]["cristal"]
    deuterio_min = prod["por_minuto"]["deuterio"]
    energia_prod = prod["por_hora"]["energia"]
    consumo = obtener_consumo_energia(user_id, universo_id)
    energia_disponible = energia_prod - consumo

    # ===== LOG PARA DEPURAR =====
    logger.info(f"⚡ Energía: Producción={energia_prod}, Consumo={consumo}, Disponible={energia_disponible} (user {user_id})")

    if energia_disponible >= 0:
        factor_metal = factor_cristal = factor_deuterio = 1.0
        estado = "✅"
    else:
        if consumo > 0:
            factor = 1 + (energia_disponible / consumo)
            factor = max(0.1, min(1.0, factor))
        else:
            factor = 0.1
        factor_metal = factor_cristal = factor_deuterio = factor
        estado = "⚠️"

    metal_prod = metal_min * minutos * factor_metal
    cristal_prod = cristal_min * minutos * factor_cristal
    deuterio_prod = deuterio_min * minutos * factor_deuterio

    metal_int = int(metal_prod)
    cristal_int = int(cristal_prod)
    deuterio_int = int(deuterio_prod)

    # 🔥 FORZAR MÍNIMO DE 1 UNIDAD SI HA PASADO AL MENOS 1 MINUTO
    if minutos >= 1.0:
        if metal_min > 0 and metal_int == 0:
            metal_int = 1
        if cristal_min > 0 and cristal_int == 0:
            cristal_int = 1
        if deuterio_min > 0 and deuterio_int == 0:
            deuterio_int = 1

    # 🔥 LOG de producción calculada
    logger.info(f"🔍 [PRODUCCIÓN] user {user_id}: minutos={minutos:.3f}, metal_min={metal_min:.2f}, cristal_min={cristal_min:.2f}, deuterio_min={deuterio_min:.2f}, factor={factor_metal:.2f} -> +{metal_int}M +{cristal_int}C +{deuterio_int}D")

    recursos["metal"] = recursos.get("metal", 0) + metal_int
    recursos["cristal"] = recursos.get("cristal", 0) + cristal_int
    recursos["deuterio"] = recursos.get("deuterio", 0) + deuterio_int
    # 🔥 Guardar energía como número (puede ser negativo)
    recursos["energia"] = energia_disponible

    guardar_recursos_usuario(user_id, recursos, universo_id)
    guardar_ultima_actualizacion(user_id, universo_id)

    # ========== ACTUALIZAR PROGRESO DE MISIONES DIARIAS ==========
    if MISIONES_DIARIAS_DISPONIBLE:
        try:
            if metal_int > 0:
                actualizar_progreso_por_accion(user_id, "metal_producido", metal_int, universo_id)
            if cristal_int > 0:
                actualizar_progreso_por_accion(user_id, "cristal_producido", cristal_int, universo_id)
            if deuterio_int > 0:
                actualizar_progreso_por_accion(user_id, "deuterio_producido", deuterio_int, universo_id)
        except Exception as e:
            logger.warning(f"⚠️ Error actualizando misiones diarias para {user_id}: {e}")

    logger.info(f"⏰ {obtener_username(user_id)} (Univ:{universo_id}): +{metal_int}M +{cristal_int}C +{deuterio_int}D en {minutos:.1f}min | Energia: {estado} {energia_disponible:.0f}/h")
    return {
        "recursos": recursos,
        "minutos": minutos,
        "producido": {"metal": metal_int, "cristal": cristal_int, "deuterio": deuterio_int},
        "energia_disponible": energia_disponible,
        "estado": estado
    }


# ================= NUEVA FUNCIÓN: RECALCULAR ENERGÍA INMEDIATAMENTE =================
def recalcular_energia_usuario(user_id: int, universo_id: int = None) -> None:
    """
    Recalcula la energía disponible en este instante y la guarda en recursos.
    Útil para forzar la actualización después de construir/mejorar edificios.
    """
    if universo_id is None:
        universo_id = get_current_universo()
    prod = obtener_produccion(user_id, universo_id)
    consumo = obtener_consumo_energia(user_id, universo_id)
    energia_disponible = prod["por_hora"]["energia"] - consumo

    recursos = obtener_recursos_usuario(user_id, universo_id)
    recursos["energia"] = energia_disponible
    guardar_recursos_usuario(user_id, recursos, universo_id)

    logger.info(f"⚡ Energía recalculada para user {user_id}: {energia_disponible:.2f}")


# ================= ACTUALIZACION AUTOMATICA PARA TODOS (CORREGIDO CON RUTAS) =================
async def actualizar_todos_recursos(context: ContextTypes.DEFAULT_TYPE):
    """Tarea programada: actualiza recursos de todos los usuarios en todos los universos cada minuto.
    ✅ Esta función ES async def → apta para job_queue.run_repeating() sin wrappers."""
    logger.info("🔄 Iniciando actualizacion de recursos (JobQueue)...")
    try:
        from auth_system import obtener_universos
        universos = obtener_universos()
        if not universos:
            logger.warning("⚠️ No hay universos para actualizar recursos.")
            return
        logger.info(f"🌍 Universos encontrados: {len(universos)}")
        total_usuarios = 0
        for u in universos:
            uid = u.get("id")
            if not uid or not u.get("activo", True):
                continue
            try:
                # 🔥 USAMOS load_json con universo_id para obtener la lista de usuarios
                usuarios_data = load_json("usuarios.json", {}, universo_id=uid)
                if not isinstance(usuarios_data, dict):
                    logger.warning(f"⚠️ usuarios.json no es dict en universo {uid}, saltando")
                    continue
                usuarios_count = len(usuarios_data)
                total_usuarios += usuarios_count
                logger.info(f"🔍 Universo {uid}: {usuarios_count} usuarios")
                for user_id_str in list(usuarios_data.keys()):
                    try:
                        user_id = int(user_id_str)
                        actualizar_recursos_tiempo(user_id, uid)
                    except Exception as e:
                        logger.error(f"❌ Error usuario {user_id_str} (Univ {uid}): {e}")
            except Exception as e:
                logger.error(f"❌ Error procesando universo {uid}: {e}")
        logger.info(f"✅ Actualizacion completada. {total_usuarios} usuarios procesados.")
    except Exception as e:
        logger.error(f"❌ Error fatal en actualizar_todos_recursos: {e}")


# ================= HANDLERS PARA JUGADORES =================
@requiere_login
async def mostrar_recursos(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler para el comando /recursos o similar (entrada desde mensaje)."""
    user_id = update.effective_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id')
    if not universo_id:
        if update.message:
            await update.message.reply_text("❌ No se pudo determinar el universo.")
        return
    old = get_current_universo()
    set_current_universo(universo_id)
    try:
        res = actualizar_recursos_tiempo(user_id, universo_id)
        recursos = res["recursos"]
        prod = obtener_produccion(user_id, universo_id)

        # Obtener bonus de raza
        texto_bonus_raza = obtener_texto_bonus_raza_recursos(user_id, universo_id)

        # Obtener capacidad de almacenamiento (Almacenista)
        capacidad = obtener_capacidad_almacen(user_id, universo_id)
        capacidad_texto = f"\n📦 Capacidad por recurso: {abreviar_numero(capacidad)}"

        texto = (
            f"🌀 ──────────────── 🌀\n"
            f"💰 <b>RECURSOS</b> - {obtener_username(user_id)}\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🔩 Metal: {abreviar_numero(recursos.get('metal', 0))}\n"
            f"💎 Cristal: {abreviar_numero(recursos.get('cristal', 0))}\n"
            f"🧪 Deuterio: {abreviar_numero(recursos.get('deuterio', 0))}\n"
            f"⚡ Energia: {abreviar_numero(recursos.get('energia', 0))} {res['estado']}\n"
            f"💎 Cristales Kyber: {abreviar_numero(recursos.get('cristales_kyber', 0))}\n"
            f"💰 NXT-20: {abreviar_numero(recursos.get('nxt20', 0))}\n\n"
            f"📊 <b>PRODUCCION POR HORA:</b>\n"
            f"🔩 +{abreviar_numero(prod['por_hora']['metal'])}/h\n"
            f"💎 +{abreviar_numero(prod['por_hora']['cristal'])}/h\n"
            f"🧪 +{abreviar_numero(prod['por_hora']['deuterio'])}/h\n"
            f"⚡ Balance energetico: {abreviar_numero(res['energia_disponible'])}/h"
        )
        if texto_bonus_raza:
            texto += texto_bonus_raza
        texto += capacidad_texto
        texto += f"\n🌀 ──────────────── 🌀"

        keyboard = [
            [InlineKeyboardButton("🔄 ACTUALIZAR", callback_data="menu_recursos")],
            [InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal")]
        ]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/recursos.jpg")
    finally:
        if old is not None:
            set_current_universo(old)
        else:
            clear_current_universo()


@requiere_login
async def menu_recursos_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler para el callback menu_recursos."""
    query = update.callback_query
    # 🔒 FIX: usar safe_answer
    await safe_answer(query)
    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id')
    if not universo_id:
        # 🔒 FIX: usar enviar_menu_con_foto (el mensaje actual tiene foto)
        await enviar_menu_con_foto(
            update,
            "❌ No se pudo determinar el universo.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal")]],
            "HTML",
            imagen="themas/recursos.jpg"
        )
        return
    old = get_current_universo()
    set_current_universo(universo_id)
    try:
        res = actualizar_recursos_tiempo(user_id, universo_id)
        recursos = res["recursos"]
        prod = obtener_produccion(user_id, universo_id)

        # Obtener bonus de raza
        texto_bonus_raza = obtener_texto_bonus_raza_recursos(user_id, universo_id)

        # Obtener capacidad de almacenamiento (Almacenista)
        capacidad = obtener_capacidad_almacen(user_id, universo_id)
        capacidad_texto = f"\n📦 Capacidad por recurso: {abreviar_numero(capacidad)}"

        texto = (
            f"🌀 ──────────────── 🌀\n"
            f"💰 <b>PANEL DE RECURSOS</b> - {obtener_username(user_id)}\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🔩 Metal: {abreviar_numero(recursos.get('metal', 0))}\n"
            f"💎 Cristal: {abreviar_numero(recursos.get('cristal', 0))}\n"
            f"🧪 Deuterio: {abreviar_numero(recursos.get('deuterio', 0))}\n"
            f"⚡ Energia: {abreviar_numero(recursos.get('energia', 0))} {res['estado']}\n"
            f"💎 Cristales Kyber: {abreviar_numero(recursos.get('cristales_kyber', 0))}\n"
            f"💰 NXT-20: {abreviar_numero(recursos.get('nxt20', 0))}\n\n"
            f"📊 <b>PRODUCCION POR HORA:</b>\n"
            f"🔩 +{abreviar_numero(prod['por_hora']['metal'])}/h\n"
            f"💎 +{abreviar_numero(prod['por_hora']['cristal'])}/h\n"
            f"🧪 +{abreviar_numero(prod['por_hora']['deuterio'])}/h\n"
            f"⚡ +{abreviar_numero(prod['por_hora']['energia'])}/h"
        )
        if texto_bonus_raza:
            texto += texto_bonus_raza
        texto += capacidad_texto
        texto += f"\n🌀 ──────────────── 🌀"

        keyboard = [
            [InlineKeyboardButton("🏗️ MEJORAR MINAS", callback_data="menu_edificios")],
            [InlineKeyboardButton("🔄 ACTUALIZAR", callback_data="menu_recursos")],
            [InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal")]
        ]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/recursos.jpg")
    finally:
        if old is not None:
            set_current_universo(old)
        else:
            clear_current_universo()


# ================= EXPORTAR =================
__all__ = [
    'mostrar_recursos',
    'menu_recursos_handler',
    'obtener_recursos_usuario',
    'guardar_recursos_usuario',
    'actualizar_recursos_tiempo',
    'actualizar_todos_recursos',
    'obtener_produccion',
    'obtener_consumo_energia',
    'recalcular_energia_usuario',
    'obtener_factor_produccion_raza',
    'obtener_capacidad_almacen',
    # NXT-20
    'obtener_nxt20',
    'sumar_nxt20',
    'restar_nxt20',
    'tiene_suficientes_nxt20',
    # Cristales Kyber
    'obtener_cristales_kyber',
    'sumar_cristales_kyber',
    'restar_cristales_kyber',
    'tiene_suficientes_cristales_kyber',
    # Nuevo
    'safe_answer',
]
