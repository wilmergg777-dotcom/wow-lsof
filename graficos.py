#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
📊 GRÁFICOS - Módulo reutilizable para dibujar gráficos de tendencia en ASCII
🔒 FIX: eliminado `[::-1]` que invertía el gráfico (eje Y estaba al revés)
🔒 FIX: `except:` → `except Exception` (PEP 8)
🔒 FIX: `redondear_a_5` ya no usa banker's rounding
🔒 FIX: protección contra altura=0 (división por cero)
🔒 FIX: validación de `historial` (items de 2 elementos)
🔒 FIX: try/except global en cada función pública
🔒 FIX: espaciado de etiquetas X mejorado para evitar superposición
"""

import math
from datetime import datetime
from typing import List, Tuple

from log_config import setup_module_logger
logger = setup_module_logger(__name__)

# ================= CONSTANTES =================
DIAS_HISTORIAL = 7
ANCHO_GRAFICO = 20
ALTURA_GRAFICO = 5


# ================= FUNCIONES AUXILIARES =================

def redondear_a_5(valor: float) -> int:
    """
    Redondea al múltiplo de 5 más cercano.
    🔒 FIX: usa round() explícito con int() para evitar banker's rounding inconsistente.
    """
    try:
        return int(math.floor(valor / 5 + 0.5)) * 5 if valor >= 0 else int(math.ceil(valor / 5 - 0.5)) * 5
    except Exception:
        return 0


def _validar_historial(historial) -> bool:
    """🔒 FIX: valida que historial sea una lista de tuplas de 2 elementos."""
    if not historial or not isinstance(historial, (list, tuple)):
        return False
    if len(historial) < 2:
        return False
    for item in historial:
        if not isinstance(item, (list, tuple)) or len(item) != 2:
            return False
    return True


def _formatear_fechas(fechas: List[str]) -> List[str]:
    """Convierte fechas ISO YYYY-MM-DD a MM-DD con fallback a los últimos 5 chars."""
    etiquetas = []
    for fecha in fechas:
        try:
            dt = datetime.strptime(fecha, "%Y-%m-%d")
            etiquetas.append(dt.strftime("%m-%d"))
        except Exception:
            etiquetas.append(str(fecha)[-5:])
    return etiquetas


def _construir_linea_labels(etiquetas_fechas: List[str], ancho_etiqueta: int, ancho: int) -> str:
    """
    🔒 FIX: coloca las etiquetas X distribuidas uniformemente sin superposición.
    Calcula el espaciado dinámicamente para que quepan todas.
    """
    n = len(etiquetas_fechas)
    if n == 0:
        return " " * (ancho_etiqueta + 2 + ancho + 1)

    # Longitud máxima de etiqueta para determinar si caben todas
    max_label_len = max(len(label) for label in etiquetas_fechas)
    # Espacio mínimo necesario entre inicios de etiquetas
    min_espaciado = max_label_len + 1

    if n * min_espaciado <= ancho:
        # Caben todas
        espaciado = max(min_espaciado, ancho // n)
    else:
        # No caben todas: mostrar solo las que quepan
        max_visibles = max(1, ancho // min_espaciado)
        paso = max(1, n // max_visibles)
        etiquetas_fechas = etiquetas_fechas[::paso][:max_visibles]
        n = len(etiquetas_fechas)
        espaciado = min_espaciado if n > 1 else 0

    labels = []
    for i, label in enumerate(etiquetas_fechas):
        pos = min(i * espaciado, max(0, ancho - len(label)))
        labels.append((pos, label))

    linea_labels = [" "] * (ancho_etiqueta + 2 + ancho + 1)
    for pos, label in labels:
        for j, ch in enumerate(label):
            idx = ancho_etiqueta + 2 + pos + j
            if 0 <= idx < len(linea_labels):
                linea_labels[idx] = ch
    return "".join(linea_labels)


# ================= FUNCIONES DE DIBUJO =================

def dibujar_grafico(historial: List[Tuple[str, int]], ancho: int = ANCHO_GRAFICO, altura: int = ALTURA_GRAFICO) -> str:
    """
    Dibuja un gráfico de tendencia en ASCII (estilo líneas con *).
    historial: lista de tuplas (fecha_str, valor)
    Retorna un string con el gráfico listo para mostrar en Telegram.
    """
    # 🔒 FIX: try/except global
    try:
        # 🔒 FIX: validación de entrada
        if not _validar_historial(historial):
            return "📊 Datos insuficientes para mostrar tendencia."

        # 🔒 FIX: protección contra altura=0
        if altura <= 0:
            altura = ALTURA_GRAFICO
        if ancho <= 0:
            ancho = ANCHO_GRAFICO

        fechas = [f[0] for f in historial]
        valores = [f[1] for f in historial]
        min_valor = min(valores)
        max_valor = max(valores)
        rango = max_valor - min_valor

        if rango == 0:
            min_valor = int(min_valor * 0.9)
            max_valor = int(max_valor * 1.1)
            if max_valor == min_valor:
                max_valor = min_valor + 1
            rango = max_valor - min_valor

        min_eje = redondear_a_5(min_valor - rango * 0.1)
        max_eje = redondear_a_5(max_valor + rango * 0.1)
        if max_eje == min_eje:
            max_eje = min_eje + 5
        rango_eje = max_eje - min_eje

        puntos = []
        for valor in valores:
            if rango_eje == 0:
                y = altura // 2
            else:
                y = int((valor - min_eje) / rango_eje * altura)
            y = max(0, min(altura, y))
            puntos.append(y)

        # 🔒 FIX: construcción de filas en orden TOP→BOTTOM (altura → 0)
        lineas = []
        for y in range(altura, -1, -1):
            fila = []
            for i, py in enumerate(puntos):
                if py == y:
                    fila.append('*')
                else:
                    if 0 < i < len(puntos) - 1:
                        prev = puntos[i - 1]
                        nxt = puntos[i + 1]
                        if (prev >= y and nxt >= y) or (prev <= y and nxt <= y):
                            fila.append('─')
                        else:
                            fila.append(' ')
                    else:
                        fila.append(' ')
            lineas.append(''.join(fila).rstrip())

        # 🔒 FIX: SE ELIMINÓ `lineas = lineas[::-1]` (invertía el gráfico).
        # Ahora `lineas[0]` = y=altura (top) y `etiquetas_y[0]` = max_eje (top). Correcto.

        etiquetas_y = []
        for i in range(altura + 1):
            y_val = max_eje - (i / altura) * rango_eje
            etiquetas_y.append(f"{int(y_val):,}".replace(',', '.'))
        ancho_etiqueta = max(len(e) for e in etiquetas_y)

        lineas_finales = []
        for i, linea in enumerate(lineas):
            etiqueta = etiquetas_y[i].rjust(ancho_etiqueta)
            lineas_finales.append(f"{etiqueta} ┤ {linea}")

        eje_x = " " * (ancho_etiqueta + 2) + "└" + "─" * (ancho) + "┘"
        lineas_finales.append(eje_x)

        # 🔒 FIX: helper para etiquetas X sin superposición
        etiquetas_fechas = _formatear_fechas(fechas)
        lineas_finales.append(_construir_linea_labels(etiquetas_fechas, ancho_etiqueta, ancho))

        return "\n".join(lineas_finales)

    except Exception as e:
        logger.error(f"❌ [graficos] Error en dibujar_grafico: {e}", exc_info=True)
        return "📊 Error al generar el gráfico."


def dibujar_grafico_barras(historial: List[Tuple[str, int]], ancho: int = ANCHO_GRAFICO, altura: int = ALTURA_GRAFICO) -> str:
    """
    Dibuja un gráfico de BARRAS VERTICALES con █.
    Los valores positivos van hacia arriba, los negativos hacia abajo.
    """
    # 🔒 FIX: try/except global
    try:
        # 🔒 FIX: validación de entrada
        if not _validar_historial(historial):
            return "📊 Datos insuficientes para mostrar tendencia."

        # 🔒 FIX: protección contra altura=0 (división por cero en `escala`)
        if altura <= 0:
            altura = ALTURA_GRAFICO
        if ancho <= 0:
            ancho = ANCHO_GRAFICO

        fechas = [f[0] for f in historial]
        valores = [f[1] for f in historial]

        min_val = min(0, min(valores))
        max_val = max(0, max(valores))
        rango = max_val - min_val
        if rango == 0:
            rango = 1
            max_val = max(1, max_val)
            min_val = min(-1, min_val)

        escala = altura / rango if rango > 0 else 1

        base_y = int((0 - min_val) * escala) if min_val < 0 else 0
        if base_y > altura:
            base_y = altura
        if base_y < 0:
            base_y = 0

        alturas = []
        for v in valores:
            if v >= 0:
                h = int(v * escala)
                if h > altura - base_y:
                    h = altura - base_y
                alturas.append((h, 'arriba'))
            else:
                h = int(abs(v) * escala)
                if h > base_y:
                    h = base_y
                alturas.append((h, 'abajo'))

        # 🔒 FIX: construcción TOP→BOTTOM (altura → 0)
        lineas = []
        for y in range(altura, -1, -1):
            fila = []
            for i, (h, direccion) in enumerate(alturas):
                if direccion == 'arriba':
                    if base_y < y <= base_y + h:
                        fila.append('█')
                    else:
                        fila.append(' ')
                else:  # abajo
                    if base_y - h <= y < base_y:
                        fila.append('█')
                    else:
                        fila.append(' ')
            lineas.append(''.join(fila).rstrip())

        # 🔒 FIX: SE ELIMINÓ `lineas = lineas[::-1]` (invertía el gráfico).
        # Ahora `lineas[0]` = y=altura (top) y `etiquetas_y[0]` = max_val (top). Correcto.

        etiquetas_y = []
        for i in range(altura + 1):
            y_val = max_val - (i / altura) * rango
            etiquetas_y.append(f"{int(y_val):,}".replace(',', '.'))
        ancho_etiqueta = max(len(e) for e in etiquetas_y)

        lineas_finales = []
        for i, linea in enumerate(lineas):
            etiqueta = etiquetas_y[i].rjust(ancho_etiqueta)
            lineas_finales.append(f"{etiqueta} ┤ {linea}")

        eje_x = " " * (ancho_etiqueta + 2) + "└" + "─" * (ancho) + "┘"
        lineas_finales.append(eje_x)

        # 🔒 FIX: helper para etiquetas X sin superposición
        etiquetas_fechas = _formatear_fechas(fechas)
        lineas_finales.append(_construir_linea_labels(etiquetas_fechas, ancho_etiqueta, ancho))

        return "\n".join(lineas_finales)

    except Exception as e:
        logger.error(f"❌ [graficos] Error en dibujar_grafico_barras: {e}", exc_info=True)
        return "📊 Error al generar el gráfico."


# ================= EXPORTAR =================

__all__ = [
    'dibujar_grafico',
    'dibujar_grafico_barras',
    'redondear_a_5',
    'DIAS_HISTORIAL',
    'ANCHO_GRAFICO',
    'ALTURA_GRAFICO',
]
