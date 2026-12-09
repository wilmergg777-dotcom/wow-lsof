#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Funciones de animación para misiones.
🔒 FIX: import de ANCHO_ANIMACION con fallback (evita crash si .config no existe)
🔒 FIX: ANCHO_ANIMACION ahora se usa realmente (con fallback a 10)
🔒 FIX: validación de tipos en progreso (float/int)
🔒 FIX: generar_barra_progreso valida ancho <= 0
🔒 FIX: añadido __all__
"""

from typing import Optional

# 🔒 FIX: import con fallback para evitar fallo si .config no existe o no tiene ANCHO_ANIMACION
try:
    from .config import ANCHO_ANIMACION
except (ImportError, AttributeError):
    ANCHO_ANIMACION = 10


def formatear_tiempo_corto(segundos: int) -> str:
    """
    Formatea tiempo en formato corto: 45s, 23m, 2h, 1h 30m.
    🔒 NOTA: si ya usas `utils.formatear_tiempo_corto`, importa de ahí para evitar duplicar.
    """
    try:
        segundos = int(segundos)
    except (ValueError, TypeError):
        return "0s"

    if segundos < 0:
        segundos = 0

    if segundos < 60:
        return f"{segundos}s"
    elif segundos < 3600:
        minutos = segundos // 60
        return f"{minutos}m"
    else:
        horas = segundos // 3600
        minutos = (segundos % 3600) // 60
        if minutos == 0:
            return f"{horas}h"
        return f"{horas}h {minutos}m"


def generar_animacion_vuelo(progreso: float, ida: bool = True) -> str:
    """
    Genera una animación de vuelo corta y estable para evitar distorsión en Telegram.

    Args:
        progreso: 0.0 a 1.0 (posición de la nave)
        ida: True si es viaje de ida, False si es vuelta

    Returns:
        str: Línea de animación con origen, nave y destino.
    """
    # 🔒 FIX: validar tipo de progreso
    try:
        progreso = float(progreso)
    except (ValueError, TypeError):
        progreso = 0.0

    if progreso < 0.0:
        progreso = 0.0
    elif progreso > 1.0:
        progreso = 1.0

    # 🔒 FIX: usar ANCHO_ANIMACION si es válido, si no, 10 (valor original)
    ancho = ANCHO_ANIMACION if isinstance(ANCHO_ANIMACION, int) and ANCHO_ANIMACION > 0 else 10

    origen = "🌍"
    destino = "🌍"
    nave = "🚀"
    camino = "─"

    # Calcular posición de la nave (0 a ancho)
    pos = int(progreso * ancho)
    pos = max(0, min(pos, ancho))

    # Para la vuelta, invertir la posición (la nave regresa)
    if not ida:
        pos = ancho - pos

    # Construir la línea: origen + espacio + guiones + nave + guiones + espacio + destino
    izquierda = camino * pos
    derecha = camino * (ancho - pos)

    return f"{origen} {izquierda}{nave}{derecha} {destino}"


def generar_barra_progreso(progreso: float, ancho: int = 10) -> str:
    """
    Genera una barra de progreso: [████░░░░░░]

    Args:
        progreso: 0.0 a 1.0
        ancho: número de caracteres de la barra (mínimo 1)

    Returns:
        str: barra formateada
    """
    # 🔒 FIX: validar progreso
    try:
        progreso = float(progreso)
    except (ValueError, TypeError):
        progreso = 0.0

    if progreso < 0.0:
        progreso = 0.0
    elif progreso > 1.0:
        progreso = 1.0

    # 🔒 FIX: validar ancho
    try:
        ancho = int(ancho)
    except (ValueError, TypeError):
        ancho = 10
    if ancho <= 0:
        ancho = 1

    lleno = int(progreso * ancho)
    vacio = ancho - lleno
    return "[" + "█" * lleno + "░" * vacio + "]"


# ================= EXPORTAR =================

__all__ = [
    'formatear_tiempo_corto',
    'generar_animacion_vuelo',
    'generar_barra_progreso',
    'ANCHO_ANIMACION',
]
