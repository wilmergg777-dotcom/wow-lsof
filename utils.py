#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
🛠️ FUNCIONES DE UTILIDAD - ULTIMATE XNOVA
- Formateo de numeros
- Barras de progreso
- Formateo de tiempo
- Funciones auxiliares
🔒 FIX: formatear_fecha maneja None sin crashear
🔒 FIX: barra_progreso* clampan actual a [0, total]
🔒 FIX: tiempo_restante_texto maneja None explicitamente
"""

import re
from datetime import datetime, timedelta


def abreviar_numero(num: int) -> str:
    """
    Abrevia numeros grandes (ej: 1500 → 1.5K)
    """
    if num is None:
        return "0"
    
    try:
        num = int(num)
    except (ValueError, TypeError):
        return str(num)
    
    if num >= 1_000_000_000_000:
        return f"{num/1_000_000_000_000:.1f}T"
    elif num >= 1_000_000_000:
        return f"{num/1_000_000_000:.1f}B"
    elif num >= 1_000_000:
        return f"{num/1_000_000:.1f}M"
    elif num >= 1_000:
        return f"{num/1_000:.1f}K"
    return str(num)


def formatear_numero(num: int, separador: str = ".") -> str:
    """
    Formatea numeros con separadores de miles
    Ejemplo: 1234567 → "1.234.567"
    """
    if num is None:
        return "0"
    
    try:
        num = int(num)
    except (ValueError, TypeError):
        return str(num)
    
    return f"{num:,}".replace(",", separador)


def barra_progreso(actual: int, total: int, longitud: int = 10, 
                   caracter_lleno: str = "█", caracter_vacio: str = "░") -> str:
    """
    Crea una barra de progreso visual
    Ejemplo: barra_progreso(7, 10, 10) → "███████░░░"
    🔒 FIX: clamp de actual a [0, total] para evitar barras de longitud incorrecta
    """
    if total <= 0:
        return caracter_vacio * longitud
    
    # 🔒 FIX: max(0.0, ...) evita que valores negativos generen barras más largas
    porcentaje = max(0.0, min(1.0, actual / total))
    llenos = int(porcentaje * longitud)
    vacios = longitud - llenos
    
    return caracter_lleno * llenos + caracter_vacio * vacios


def barra_progreso_3c(actual: int, total: int) -> str:
    """
    Barra de progreso de SOLO 3 caracteres [██░]
    🔒 FIX: clamp de actual a [0, total]
    """
    if total <= 0:
        return "[░░░]"
    # 🔒 FIX: max(0.0, ...) evita que valores negativos generen barras incorrectas
    porcentaje = max(0.0, min(1.0, actual / total))
    llenos = int(porcentaje * 3)
    return "[" + "█" * llenos + "░" * (3 - llenos) + "]"


def barra_progreso_larga(actual: int, total: int, longitud: int = 10) -> str:
    """
    Barra de progreso larga [██████░░░░]
    🔒 FIX: clamp de actual a [0, total]
    """
    if total <= 0:
        return "[" + "░" * longitud + "]"
    # 🔒 FIX: max(0.0, ...) evita que valores negativos generen barras incorrectas
    porcentaje = max(0.0, min(1.0, actual / total))
    llenos = int(porcentaje * longitud)
    return "[" + "█" * llenos + "░" * (longitud - llenos) + "]"


def formatear_tiempo(segundos: int) -> str:
    """
    Formatea segundos en formato legible (ej: 2h 30m 15s)
    """
    if segundos < 0:
        segundos = 0
    
    horas = segundos // 3600
    minutos = (segundos % 3600) // 60
    segs = segundos % 60
    
    partes = []
    if horas > 0:
        partes.append(f"{horas}h")
    if minutos > 0:
        partes.append(f"{minutos}m")
    if segs > 0 or not partes:
        partes.append(f"{segs}s")
    
    return " ".join(partes)


def formatear_tiempo_corto(segundos: int) -> str:
    """
    Formatea tiempo en formato corto (ej: 2h 30m)
    """
    if segundos < 0:
        segundos = 0
    
    horas = segundos // 3600
    minutos = (segundos % 3600) // 60
    
    if horas > 0:
        if minutos > 0:
            return f"{horas}h {minutos}m"
        return f"{horas}h"
    elif minutos > 0:
        return f"{minutos}m"
    else:
        return f"{segundos}s"


def calcular_porcentaje(actual: int, total: int) -> int:
    """
    Calcula porcentaje seguro (evita division por cero)
    """
    if total <= 0:
        return 0
    return int((actual / total) * 100)


def validar_nombre_usuario(nombre: str) -> tuple:
    """
    Valida nombre de usuario
    Returns: (bool, str) - valido, mensaje de error
    """
    if len(nombre) < 3:
        return False, "El nombre debe tener al menos 3 caracteres"
    if len(nombre) > 20:
        return False, "El nombre no puede tener mas de 20 caracteres"
    if not re.match(r'^[a-zA-Z0-9_]+$', nombre):
        return False, "Solo letras, numeros y guion bajo"
    return True, ""


def validar_contrasena(contrasena: str) -> tuple:
    """
    Valida contrasena
    Returns: (bool, str) - valida, mensaje de error
    """
    if len(contrasena) < 4:
        return False, "La contrasena debe tener al menos 4 caracteres"
    if len(contrasena) > 50:
        return False, "La contrasena no puede tener mas de 50 caracteres"
    return True, ""


def formatear_fecha(fecha_str: str, formato: str = "%Y-%m-%d %H:%M:%S") -> str:
    """
    Formatea una fecha string a formato legible
    🔒 FIX: maneja None/empty sin crashear con TypeError
    """
    # 🔒 FIX: check explícito de None/vacío antes de intentar strptime
    if not fecha_str:
        return "Desconocida"
    
    try:
        fecha = datetime.strptime(fecha_str, formato)
        return fecha.strftime("%d/%m/%Y %H:%M")
    except Exception:
        return fecha_str[:16] if len(fecha_str) >= 16 else fecha_str


def tiempo_restante_texto(fecha_fin_str: str, formato: str = "%Y-%m-%d %H:%M:%S") -> str:
    """
    Calcula tiempo restante desde ahora hasta fecha_fin
    🔒 FIX: maneja None/empty explícitamente (antes caía al except pero era lento)
    """
    # 🔒 FIX: check rápido de None/vacío
    if not fecha_fin_str:
        return "❓ Desconocido"
    
    try:
        fin = datetime.strptime(fecha_fin_str, formato)
        ahora = datetime.now()
        
        if ahora >= fin:
            return "✅ Completado"
        
        delta = fin - ahora
        segundos = int(delta.total_seconds())
        
        return formatear_tiempo_corto(segundos)
    except Exception:
        return "❓ Desconocido"


def numero_romano(num: int) -> str:
    """
    Convierte numero a numero romano (1-50)
    """
    if num <= 0:
        return "0"
    if num > 50:
        return str(num)
    
    romanos = {
        1: 'I', 2: 'II', 3: 'III', 4: 'IV', 5: 'V',
        6: 'VI', 7: 'VII', 8: 'VIII', 9: 'IX', 10: 'X',
        11: 'XI', 12: 'XII', 13: 'XIII', 14: 'XIV', 15: 'XV',
        16: 'XVI', 17: 'XVII', 18: 'XVIII', 19: 'XIX', 20: 'XX',
        21: 'XXI', 22: 'XXII', 23: 'XXIII', 24: 'XXIV', 25: 'XXV',
        26: 'XXVI', 27: 'XXVII', 28: 'XXVIII', 29: 'XXIX', 30: 'XXX',
        31: 'XXXI', 32: 'XXXII', 33: 'XXXIII', 34: 'XXXIV', 35: 'XXXV',
        36: 'XXXVI', 37: 'XXXVII', 38: 'XXXVIII', 39: 'XXXIX', 40: 'XL',
        41: 'XLI', 42: 'XLII', 43: 'XLIII', 44: 'XLIV', 45: 'XLV',
        46: 'XLVI', 47: 'XLVII', 48: 'XLVIII', 49: 'XLIX', 50: 'L'
    }
    
    return romanos.get(num, str(num))


def formatear_recurso(nombre: str, cantidad: int) -> str:
    """
    Formatea un recurso con su icono y cantidad abreviada
    Ejemplo: formatear_recurso("metal", 1500) → "🔩 Metal: 1.5K"
    """
    iconos = {
        "metal": "🔩",
        "cristal": "💎",
        "deuterio": "🧪",
        "nxt20": "🪙",
        "energia": "⚡",
        "materia_oscura": "🌑"
    }
    
    icono = iconos.get(nombre.lower(), "💰")
    nombre_capitalizado = nombre.capitalize()
    
    return f"{icono} {nombre_capitalizado}: {abreviar_numero(cantidad)}"


def formatear_lista_recursos(recursos: dict) -> str:
    """
    Formatea un diccionario de recursos en una cadena multilinea
    """
    lineas = []
    for nombre, cantidad in recursos.items():
        if cantidad > 0:
            lineas.append(formatear_recurso(nombre, cantidad))
    return "\n".join(lineas) if lineas else "💰 Sin recursos"


# ================= EXPORTAR =================

__all__ = [
    'abreviar_numero',
    'formatear_numero',
    'barra_progreso',
    'barra_progreso_3c',
    'barra_progreso_larga',
    'formatear_tiempo',
    'formatear_tiempo_corto',
    'calcular_porcentaje',
    'validar_nombre_usuario',
    'validar_contrasena',
    'formatear_fecha',
    'tiempo_restante_texto',
    'numero_romano',
    'formatear_recurso',
    'formatear_lista_recursos'
]
