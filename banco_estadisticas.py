#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
📊 ESTADÍSTICAS BANCARIAS - Guarda y obtiene tendencia del saldo neto del banco
🔒 FIX: dibujar_grafico_barras importada de graficos.py (eliminada copia con bugs)
🔒 FIX: obtener_grafico_tendencia_bancaria usa <pre> en vez de backticks Markdown
🔒 FIX: promedio formateado con abreviar_numero (punto, no coma)
🔒 FIX: docstring indica que el retorno contiene HTML (usar parse_mode="HTML")
🔒 FIX: validación de dicts en guardar/obtener (JSON corrupto no crashea)
🔒 FIX: try/except global en todas las funciones públicas
🔒 FIX: get_estadisticas_path ya NO crea directorio (side effect removido)
🔒 FIX: promedio con round() en vez de // (correcto con negativos)
"""

import os
import json
from datetime import datetime, timedelta
from typing import List, Tuple

from log_config import setup_module_logger
logger = setup_module_logger(__name__)

from database import UNIVERSOS_DIR

# 🔒 FIX: importar la función CORREGIDA de graficos.py (evita duplicar bugs)
from graficos import (
    DIAS_HISTORIAL,
    ALTURA_GRAFICO,
    ANCHO_GRAFICO,
    dibujar_grafico_barras,
)
from utils import abreviar_numero

ARCHIVO_ESTADISTICAS = "estadisticas_bancarias.json"


# ================= FUNCIONES DE PATH =================

def get_estadisticas_path(universo_id: int) -> str:
    """
    🔒 FIX: obtiene la ruta del archivo de estadísticas bancarias.
    NO crea directorios aquí (el side effect se movió a _asegurar_directorio).
    """
    universo_path = os.path.join(UNIVERSOS_DIR, f"universo_{universo_id}", "data")
    return os.path.join(universo_path, ARCHIVO_ESTADISTICAS)


def _asegurar_directorio(universo_id: int) -> bool:
    """
    🔒 FIX: crea el directorio del universo si no existe.
    Se llama SOLO antes de escribir, no al leer.
    """
    try:
        universo_path = os.path.join(UNIVERSOS_DIR, f"universo_{universo_id}", "data")
        os.makedirs(universo_path, exist_ok=True)
        return True
    except Exception as e:
        logger.error(f"❌ [banco_estadisticas] Error creando directorio para universo {universo_id}: {e}")
        return False


# ================= GUARDAR =================

def guardar_estadistica_diaria(universo_id: int, monto_neto: int) -> bool:
    """
    Guarda el saldo neto del día (inversiones - retiros).
    Acumula si ya existe un registro para hoy.
    Mantiene solo los últimos DIAS_HISTORIAL días.
    🔒 FIX: valida tipos + try/except global + directorio asegurado aquí (no en get_path)
    """
    try:
        if not _asegurar_directorio(universo_id):
            return False

        path = get_estadisticas_path(universo_id)
        hoy = datetime.now().strftime("%Y-%m-%d")
        data = {}

        if os.path.exists(path):
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
            except (json.JSONDecodeError, OSError) as e:
                logger.warning(f"⚠️ [banco_estadisticas] JSON corrupto, reiniciando: {e}")
                data = {}

        # 🔒 FIX: validar que sea dict
        if not isinstance(data, dict):
            logger.warning(f"⚠️ [banco_estadisticas] Data no es dict ({type(data).__name__}), reiniciando")
            data = {}

        # Validar monto
        try:
            monto_neto = int(monto_neto)
        except (ValueError, TypeError):
            logger.error(f"❌ [banco_estadisticas] monto_neto inválido: {monto_neto}")
            return False

        # Acumular o crear registro de hoy
        valor_anterior = data.get(hoy, 0)
        try:
            valor_anterior = int(valor_anterior)
        except (ValueError, TypeError):
            valor_anterior = 0

        data[hoy] = valor_anterior + monto_neto

        # Borrar fechas más antiguas que DIAS_HISTORIAL
        fecha_limite = (datetime.now() - timedelta(days=DIAS_HISTORIAL)).strftime("%Y-%m-%d")
        for fecha in list(data.keys()):
            if isinstance(fecha, str) and fecha < fecha_limite:
                del data[fecha]

        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        logger.info(f"📊 [banco_estadisticas] Saldo neto guardado: {hoy} = {monto_neto} (universo {universo_id})")
        return True
    except Exception as e:
        logger.error(f"❌ [banco_estadisticas] Error guardando estadística bancaria: {e}", exc_info=True)
        return False


# ================= OBTENER =================

def obtener_estadisticas_bancarias(universo_id: int, dias: int = DIAS_HISTORIAL) -> List[Tuple[str, int]]:
    """
    Devuelve lista de (fecha, saldo_neto) de los últimos N días.
    🔒 FIX: valida que data sea dict + que cada valor sea numérico
    """
    try:
        path = get_estadisticas_path(universo_id)
        if not os.path.exists(path):
            return []

        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except (json.JSONDecodeError, OSError) as e:
            logger.error(f"❌ [banco_estadisticas] Error leyendo JSON: {e}")
            return []

        # 🔒 FIX: validar que sea dict
        if not isinstance(data, dict):
            logger.warning(f"⚠️ [banco_estadisticas] Data no es dict ({type(data).__name__})")
            return []

        # Filtrar entradas válidas (fecha str, valor numérico)
        entradas_validas = []
        for fecha, valor in data.items():
            if not isinstance(fecha, str):
                continue
            try:
                entradas_validas.append((fecha, int(valor)))
            except (ValueError, TypeError):
                logger.debug(f"⚠️ [banco_estadisticas] Valor inválido para {fecha}: {valor}")
                continue

        fechas_ordenadas = sorted(entradas_validas, key=lambda x: x[0])[-dias:]
        return fechas_ordenadas
    except Exception as e:
        logger.error(f"❌ [banco_estadisticas] Error obteniendo estadísticas: {e}", exc_info=True)
        return []


# ================= GRÁFICO DE TENDENCIA =================

def obtener_grafico_tendencia_bancaria(universo_id: int) -> str:
    """
    Genera un gráfico de tendencia del saldo neto del banco (estilo barras █).
    Siempre muestra el gráfico, aunque solo haya 1 día de datos.

    ⚠️ El string devuelto contiene HTML (<b>, <pre>). Usar parse_mode="HTML" al enviar.

    🔒 FIX: usa `dibujar_grafico_barras` corregida de graficos.py (sin duplicar bugs)
    🔒 FIX: try/except global (nunca crashea)
    🔒 FIX: promedio con round() (correcto con negativos)
    """
    try:
        historial = obtener_estadisticas_bancarias(universo_id, DIAS_HISTORIAL)

        if not historial:
            return "📊 No hay actividad bancaria registrada aún."

        # 🔒 FIX: validar items del historial
        historial_limpio = []
        for item in historial:
            if isinstance(item, (list, tuple)) and len(item) == 2:
                try:
                    historial_limpio.append((str(item[0]), int(item[1])))
                except (ValueError, TypeError):
                    continue

        if not historial_limpio:
            return "📊 No hay actividad bancaria registrada aún."

        # 🔒 FIX: si hay 1 día, duplicamos para que la barra se vea (y lo marcamos con sufijo)
        if len(historial_limpio) == 1:
            fecha, valor = historial_limpio[0]
            historial_para_grafico = [(fecha, valor), (fecha, valor)]
        else:
            historial_para_grafico = historial_limpio

        # Usar la función corregida de graficos.py
        grafico = dibujar_grafico_barras(
            historial_para_grafico,
            ANCHO_GRAFICO,
            ALTURA_GRAFICO,
        )

        # Calcular estadísticas
        saldo_actual = historial_limpio[-1][1]
        saldo_inicial = historial_limpio[0][1]

        valores = [v for _, v in historial_limpio]
        # 🔒 FIX: round() en vez de // (correcto con negativos)
        promedio = int(round(sum(valores) / len(valores))) if valores else 0

        if saldo_actual > saldo_inicial:
            tendencia = "📈 Subiendo"
        elif saldo_actual < saldo_inicial:
            tendencia = "📉 Bajando"
        else:
            tendencia = "➡️ Estable"

        texto = (
            f"📊 <b>TENDENCIA DEL BANCO (saldo neto)</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"<pre>{grafico}</pre>\n"
            f"📊 <b>RESUMEN:</b>\n"
            f"   📊 Promedio diario: <b>{abreviar_numero(promedio)}</b> NXT-20\n"
            f"   {tendencia}"
        )
        return texto

    except Exception as e:
        logger.error(f"❌ [banco_estadisticas] Error generando gráfico: {e}", exc_info=True)
        return "📊 Error al generar la tendencia bancaria."


# ================= EXPORTAR =================

__all__ = [
    'guardar_estadistica_diaria',
    'obtener_estadisticas_bancarias',
    'obtener_grafico_tendencia_bancaria',
    'get_estadisticas_path',
    'ARCHIVO_ESTADISTICAS',
]
