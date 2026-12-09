#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
💰 PRODUCCION Y RECUPERACION OFFLINE
- Calcula produccion de minas por minuto
- Recupera recursos cuando el bot estuvo offline
- Guarda y lee timestamp de ultima ejecucion
- ✅ VIP: Aumento de produccion segun nivel VIP
- ✅ RAZAS Y FACCIONES: Aplica factor de produccion
- ✅ MISIONES DIARIAS: Actualiza progreso de recursos producidos
🔒 FIX: importar get_current_universo desde database (antes NameError)
🔒 FIX: soportar minas en formato int o dict {"nivel": X}
🔒 FIX: int(user_id_str) con try/except (evita crash por claves corruptas)
🔒 FIX: u.get("id") con check de None en procesar_recuperacion_offline
🔒 FIX: usar setup_module_logger para consistencia con el resto del proyecto
"""

import os
import json
import logging
from datetime import datetime, timedelta

from log_config import setup_module_logger
logger = setup_module_logger(__name__)

# 🔒 FIX: importar get_current_universo (antes faltaba y causaba NameError)
from database import load_json, save_json, get_current_universo
from utils import abreviar_numero

# ========== IMPORTAR VIP ==========
try:
    from vip import aplicar_bonificacion_produccion
except ImportError:
    # Fallback si VIP no esta disponible
    def aplicar_bonificacion_produccion(user_id, produccion):
        return produccion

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
    from razas_facciones import obtener_bonificaciones_completas
    RAZAS_FACCIONES_DISPONIBLE = True
except ImportError:
    RAZAS_FACCIONES_DISPONIBLE = False
    def obtener_bonificaciones_completas(*args, **kwargs):
        return {}


# ================= FUNCIONES BASE =================

def calcular_produccion_mina_por_minuto(nivel: int, base: int = 30, factor: float = 1.1) -> int:
    """Calcula la producción de una mina por minuto.
    🔒 FIX: validar que nivel sea numérico antes de operar."""
    try:
        nivel = int(nivel)
    except (ValueError, TypeError):
        return 0
    if nivel <= 0:
        return 0
    prod_hora = int(base * (factor ** (nivel - 1)))
    return max(1, prod_hora // 60)


def obtener_nivel_mina(minas: dict, tipo: str) -> int:
    """🔒 FIX: Extrae el nivel de una mina soportando AMBOS formatos:
    - {"metal": 5}                  → 5
    - {"metal": {"nivel": 5}}       → 5
    Retorna 0 si no existe o es inválido."""
    if not isinstance(minas, dict):
        return 0
    valor = minas.get(tipo, 0)
    if isinstance(valor, dict):
        try:
            return int(valor.get("nivel", 0))
        except (ValueError, TypeError):
            return 0
    if isinstance(valor, (int, float)):
        try:
            return int(valor)
        except (ValueError, TypeError):
            return 0
    return 0


def obtener_factor_produccion_raza(user_id: int, universo_id: int = None) -> float:
    """
    🌍 Obtiene el factor de produccion de la raza/faccion (si existe)
    Retorna 1.0 si no hay bonus.
    """
    if not RAZAS_FACCIONES_DISPONIBLE:
        return 1.0
    if universo_id is None:
        universo_id = get_current_universo()
    try:
        bonus_raza = obtener_bonificaciones_completas(user_id, universo_id)
        return bonus_raza.get("produccion", 1.0)
    except Exception as e:
        logger.error(f"❌ Error obteniendo factor de raza para {user_id}: {e}")
        return 1.0


# ================= FUNCIONES DE TIMESTAMP =================

TIMESTAMP_FILE = "log/ultimo_inicio.json"

def obtener_ultimo_timestamp() -> datetime:
    """Devuelve la fecha del ultimo inicio registrado, o hace 1 minuto si no existe."""
    try:
        os.makedirs("log", exist_ok=True)
        if os.path.exists(TIMESTAMP_FILE):
            with open(TIMESTAMP_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return datetime.fromisoformat(data.get('fecha', datetime.now().isoformat()))
    except Exception as e:
        logger.error(f"Error leyendo timestamp: {e}")
    return datetime.now() - timedelta(minutes=1)


def guardar_timestamp_actual():
    """Guarda la fecha y hora actual en el archivo de timestamp."""
    try:
        os.makedirs("log", exist_ok=True)
        with open(TIMESTAMP_FILE, 'w', encoding='utf-8') as f:
            json.dump({"fecha": datetime.now().isoformat()}, f, indent=2)
        logger.info("✅ Timestamp de inicio guardado")
    except Exception as e:
        logger.error(f"Error guardando timestamp: {e}")


# ================= RECUPERACION DE PRODUCCION OFFLINE CON VIP Y RAZA =================

def actualizar_recursos_offline_universo(universo_id: int, desde: datetime, hasta: datetime) -> dict:
    """Actualiza recursos de todos los usuarios de un universo durante el tiempo offline."""
    minutos = max(0, int((hasta - desde).total_seconds() // 60))
    if minutos <= 0:
        return {"usuarios": 0, "metal": 0, "cristal": 0, "deuterio": 0, "minutos": 0}

    minas_data = load_json("minas.json", {}, universo_id=universo_id)
    recursos_data = load_json("recursos.json", {}, universo_id=universo_id)

    # 🔒 FIX: validar que las estructuras sean dicts
    if not isinstance(minas_data, dict):
        minas_data = {}
    if not isinstance(recursos_data, dict):
        recursos_data = {}

    total_metal = total_cristal = total_deuterio = 0
    usuarios_procesados = 0

    for user_id_str, minas in minas_data.items():
        # 🔒 FIX: int(user_id_str) con try/except (antes crasheaba con claves no numéricas)
        try:
            user_id = int(user_id_str)
        except (ValueError, TypeError):
            logger.warning(f"⚠️ Clave no numérica en minas.json: {user_id_str}, saltando")
            continue

        # 🔒 FIX: usar obtener_nivel_mina() que soporta int o dict {"nivel": X}
        metal_nivel = obtener_nivel_mina(minas, "metal")
        cristal_nivel = obtener_nivel_mina(minas, "cristal")
        deuterio_nivel = obtener_nivel_mina(minas, "deuterio")

        # Produccion base por minuto
        metal_min = calcular_produccion_mina_por_minuto(metal_nivel, 30, 1.1)
        cristal_min = calcular_produccion_mina_por_minuto(cristal_nivel, 20, 1.1)
        deuterio_min = calcular_produccion_mina_por_minuto(deuterio_nivel, 15, 1.1)

        # Bonificacion de Geologo (si existe)
        try:
            from oficiales import obtener_oficiales_usuario, calcular_bonificaciones_totales
            oficiales = obtener_oficiales_usuario(user_id, universo_id)
            bonos = calcular_bonificaciones_totales(oficiales)
            bonus = 1 + (bonos.get("produccion_minas", 0) / 100)
            metal_min = int(metal_min * bonus)
            cristal_min = int(cristal_min * bonus)
            deuterio_min = int(deuterio_min * bonus)
        except Exception:
            pass

        # 🌍 Aplicar bonificacion de produccion de RAZA Y FACCION
        factor_produccion_raza = obtener_factor_produccion_raza(user_id, universo_id)
        metal_min = int(metal_min * factor_produccion_raza)
        cristal_min = int(cristal_min * factor_produccion_raza)
        deuterio_min = int(deuterio_min * factor_produccion_raza)

        # ========== APLICAR VIP ==========
        metal_min = aplicar_bonificacion_produccion(user_id, metal_min)
        cristal_min = aplicar_bonificacion_produccion(user_id, cristal_min)
        deuterio_min = aplicar_bonificacion_produccion(user_id, deuterio_min)

        metal_acum = metal_min * minutos
        cristal_acum = cristal_min * minutos
        deuterio_acum = deuterio_min * minutos

        if metal_acum > 0 or cristal_acum > 0 or deuterio_acum > 0:
            recursos = recursos_data.get(user_id_str, {})
            # 🔒 FIX: validar que recursos sea dict (por si el JSON está corrupto)
            if not isinstance(recursos, dict):
                recursos = {}

            metal_int = int(metal_acum)
            cristal_int = int(cristal_acum)
            deuterio_int = int(deuterio_acum)

            recursos["metal"] = recursos.get("metal", 0) + metal_int
            recursos["cristal"] = recursos.get("cristal", 0) + cristal_int
            recursos["deuterio"] = recursos.get("deuterio", 0) + deuterio_int
            recursos_data[user_id_str] = recursos
            usuarios_procesados += 1
            total_metal += metal_int
            total_cristal += cristal_int
            total_deuterio += deuterio_int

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

    if usuarios_procesados > 0:
        try:
            save_json("recursos.json", recursos_data, universo_id=universo_id)
            logger.info(
                f"🌌 Universo {universo_id}: "
                f"+{abreviar_numero(total_metal)}🔩, "
                f"+{abreviar_numero(total_cristal)}💎, "
                f"+{abreviar_numero(total_deuterio)}🧪 "
                f"en {minutos} min offline (con VIP y RAZA)"
            )
        except Exception as e:
            logger.error(f"❌ Error guardando recursos del universo {universo_id}: {e}")

    return {
        "usuarios": usuarios_procesados,
        "metal": total_metal,
        "cristal": total_cristal,
        "deuterio": total_deuterio,
        "minutos": minutos
    }


def procesar_recuperacion_offline(desde: datetime, hasta: datetime = None) -> dict:
    """Procesa la recuperacion offline para todos los universos activos."""
    if hasta is None:
        hasta = datetime.now()
    from auth_system import obtener_universos
    try:
        universos = obtener_universos()
    except Exception as e:
        logger.error(f"❌ Error obteniendo universos: {e}")
        return {"usuarios": 0, "metal": 0, "cristal": 0, "deuterio": 0, "minutos": 0}

    total = {"usuarios": 0, "metal": 0, "cristal": 0, "deuterio": 0, "minutos": 0}
    for u in universos:
        # 🔒 FIX: validar que u tenga "id" antes de pasarlo
        universo_id = u.get("id")
        if not universo_id:
            logger.warning(f"⚠️ Universo sin 'id': {u}, saltando")
            continue
        if not u.get("activo", True):
            continue
        try:
            res = actualizar_recursos_offline_universo(universo_id, desde, hasta)
            for k in total:
                total[k] += res.get(k, 0)
        except Exception as e:
            logger.error(f"❌ Error procesando recuperación offline del universo {universo_id}: {e}")
    return total


# ================= EXPORTAR =================

__all__ = [
    'calcular_produccion_mina_por_minuto',
    'obtener_nivel_mina',
    'obtener_factor_produccion_raza',
    'obtener_ultimo_timestamp',
    'guardar_timestamp_actual',
    'actualizar_recursos_offline_universo',
    'procesar_recuperacion_offline',
]
