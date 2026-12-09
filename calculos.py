#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Cálculos para misiones.
🔒 FIX: protección contra división por cero (factor_velocidad = 0)
🔒 FIX: import de PESOS_NAVES_GUERRA con fallback
🔒 FIX: log de advertencia si flota no está disponible
🔒 FIX: validación de tipos en todas las funciones (dict, int, float)
🔒 FIX: try/except global en funciones públicas
🔒 FIX: logger central (setup_module_logger)
🔒 FIX: añadido __all__
"""

from typing import Dict, Optional

from log_config import setup_module_logger
logger = setup_module_logger(__name__)

# 🔒 FIX: import con fallback
try:
    from .config import PESOS_NAVES_GUERRA
except (ImportError, AttributeError):
    logger.warning("⚠️ [calculos] PESOS_NAVES_GUERRA no disponible, usando dict vacío")
    PESOS_NAVES_GUERRA = {}

# 🔒 FIX: import con log de advertencia si flota no está disponible
try:
    from flota import CONFIG_NAVES
    if not isinstance(CONFIG_NAVES, dict) or not CONFIG_NAVES:
        logger.warning("⚠️ [calculos] CONFIG_NAVES vacío o inválido")
        CONFIG_NAVES = {}
except ImportError as e:
    logger.warning(f"⚠️ [calculos] flota no disponible: {e}")
    CONFIG_NAVES = {}


# ================= HELPERS INTERNOS =================

def _validar_naves(naves) -> bool:
    """🔒 FIX: valida que naves sea dict con valores numéricos positivos."""
    if not isinstance(naves, dict):
        return False
    for _, cantidad in naves.items():
        if not isinstance(cantidad, (int, float)):
            return False
    return True


def _normalizar_naves(naves) -> Dict[str, int]:
    """🔒 FIX: convierte todos los valores a int positivo (0 si inválidos)."""
    if not isinstance(naves, dict):
        return {}
    resultado = {}
    for nave, cant in naves.items():
        try:
            cant_int = int(cant)
        except (ValueError, TypeError):
            continue
        if cant_int > 0:
            resultado[str(nave)] = cant_int
    return resultado


# ================= FUNCIONES PÚBLICAS =================

def calcular_tiempo_vuelo(distancia: int, factor_velocidad: float = 1.0) -> int:
    """
    Calcula el tiempo de vuelo en segundos.

    Args:
        distancia: distancia en unidades (>0)
        factor_velocidad: factor multiplicador (debe ser >0, default 1.0)

    Returns:
        int: tiempo mínimo 30 segundos
    """
    try:
        # 🔒 FIX: validar distancia
        try:
            distancia = int(distancia)
        except (ValueError, TypeError):
            logger.warning(f"⚠️ [calculos] distancia inválida: {distancia}")
            return 30

        if distancia < 0:
            distancia = 0

        # 🔒 FIX: validar factor_velocidad (evita división por cero)
        try:
            factor_velocidad = float(factor_velocidad)
        except (ValueError, TypeError):
            factor_velocidad = 1.0

        if factor_velocidad <= 0:
            logger.warning(f"⚠️ [calculos] factor_velocidad inválido ({factor_velocidad}), usando 1.0")
            factor_velocidad = 1.0

        tiempo_base = int(distancia * 0.1)
        tiempo = int(tiempo_base / factor_velocidad)
        return max(30, tiempo)

    except Exception as e:
        logger.error(f"❌ [calculos] Error en calcular_tiempo_vuelo: {e}", exc_info=True)
        return 30


def calcular_tiempo_vuelta(tiempo_ida: int) -> int:
    """
    Calcula el tiempo de vuelta (70% del tiempo de ida).

    Args:
        tiempo_ida: tiempo de ida en segundos

    Returns:
        int: tiempo mínimo 30 segundos
    """
    try:
        try:
            tiempo_ida = int(tiempo_ida)
        except (ValueError, TypeError):
            logger.warning(f"⚠️ [calculos] tiempo_ida inválido: {tiempo_ida}")
            return 30

        if tiempo_ida < 0:
            tiempo_ida = 0

        return max(30, int(tiempo_ida * 0.7))

    except Exception as e:
        logger.error(f"❌ [calculos] Error en calcular_tiempo_vuelta: {e}", exc_info=True)
        return 30


def calcular_consumo_deuterio(distancia: int, naves: Dict[str, int]) -> int:
    """
    Calcula el consumo de deuterio de una flota.

    Args:
        distancia: distancia en unidades
        naves: dict {nombre_nave: cantidad}

    Returns:
        int: consumo mínimo 1
    """
    try:
        # 🔒 FIX: validar distancia
        try:
            distancia = int(distancia)
        except (ValueError, TypeError):
            distancia = 0
        if distancia < 0:
            distancia = 0

        # 🔒 FIX: normalizar naves
        naves_limpias = _normalizar_naves(naves)
        if not naves_limpias:
            return 1

        if not CONFIG_NAVES:
            logger.warning("⚠️ [calculos] CONFIG_NAVES vacío, consumo = 1")
            return 1

        consumo_total = 0
        for nave, cantidad in naves_limpias.items():
            if nave in CONFIG_NAVES:
                config = CONFIG_NAVES[nave]
                if not isinstance(config, dict):
                    continue
                consumo_base = config.get("consumo", 10)
                try:
                    consumo_base = int(consumo_base)
                except (ValueError, TypeError):
                    consumo_base = 10
                factor_distancia = max(1, distancia / 1000)
                consumo_total += int(consumo_base * cantidad * factor_distancia)

        return max(1, consumo_total)

    except Exception as e:
        logger.error(f"❌ [calculos] Error en calcular_consumo_deuterio: {e}", exc_info=True)
        return 1


def calcular_poder_flota(naves: Dict[str, int]) -> Dict[str, int]:
    """
    Calcula el poder de ataque y escudo de una flota.

    Args:
        naves: dict {nombre_nave: cantidad}

    Returns:
        dict: {"ataque": int, "escudo": int}
    """
    try:
        naves_limpias = _normalizar_naves(naves)
        if not naves_limpias:
            return {"ataque": 0, "escudo": 0}

        if not CONFIG_NAVES:
            logger.warning("⚠️ [calculos] CONFIG_NAVES vacío, poder = 0")
            return {"ataque": 0, "escudo": 0}

        ataque = 0
        escudo = 0
        for nave, cantidad in naves_limpias.items():
            if nave in CONFIG_NAVES:
                config = CONFIG_NAVES[nave]
                if not isinstance(config, dict):
                    continue
                try:
                    ataque_nave = int(config.get("ataque", 0) or 0)
                except (ValueError, TypeError):
                    ataque_nave = 0
                try:
                    escudo_nave = int(config.get("escudo", 0) or 0)
                except (ValueError, TypeError):
                    escudo_nave = 0
                ataque += ataque_nave * cantidad
                escudo += escudo_nave * cantidad

        return {"ataque": ataque, "escudo": escudo}

    except Exception as e:
        logger.error(f"❌ [calculos] Error en calcular_poder_flota: {e}", exc_info=True)
        return {"ataque": 0, "escudo": 0}


def calcular_puntos_guerra(naves: Dict[str, int]) -> int:
    """
    Calcula los puntos de guerra de una flota.

    Args:
        naves: dict {nombre_nave: cantidad}

    Returns:
        int: puntos totales
    """
    try:
        naves_limpias = _normalizar_naves(naves)
        if not naves_limpias:
            return 0

        if not PESOS_NAVES_GUERRA:
            logger.warning("⚠️ [calculos] PESOS_NAVES_GUERRA vacío, puntos = 0")
            return 0

        puntos = 0
        for nave, cantidad in naves_limpias.items():
            peso = PESOS_NAVES_GUERRA.get(nave, 0)
            try:
                peso = int(peso) if peso else 0
            except (ValueError, TypeError):
                peso = 0
            puntos += peso * cantidad

        return puntos

    except Exception as e:
        logger.error(f"❌ [calculos] Error en calcular_puntos_guerra: {e}", exc_info=True)
        return 0


# ================= EXPORTAR =================

__all__ = [
    'calcular_tiempo_vuelo',
    'calcular_tiempo_vuelta',
    'calcular_consumo_deuterio',
    'calcular_poder_flota',
    'calcular_puntos_guerra',
    'CONFIG_NAVES',
    'PESOS_NAVES_GUERRA',
]
