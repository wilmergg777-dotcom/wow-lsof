#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
🏦 BANCO CONVERSIÓN - Conversión de NXT-20 a Cristales Kyber
==========================================
✅ Tasa dinámica basada en precio promedio de NXT-20 en mercado
✅ Piso mínimo de 1 NXT-20 = 10 Cristales Kyber
✅ Factor máximo limitado a 3x
✅ Conversión con confirmación del usuario
✅ Actualización de recursos.json (nxt20 y cristales_kyber)
✅ Registro en historial de movimientos
✅ GRÁFICO DE TENDENCIA (últimos 7 días)
📸 MODIFICADO: Menús con imagen bancoconvertir.jpg
🔧 CORREGIDO: Separadores ajustados a 20 caracteres
🔒 FIX: safe_answer() para evitar crashes por query expirado
🔒 FIX: cancelar_y_volver_banco con try/except (evita BadRequest con foto)
🔒 FIX: _safe_edit_conversion helper robusto (maneja Message is not modified + query too old)
🔒 FIX: dibujar_grafico importado de graficos.py (eliminada copia con bugs)
🔒 FIX: obtener_grafico_tendencia usa <pre> en vez de backticks Markdown
🔒 FIX: _abreviar_numero usa "B" para miles de millones (antes "M")
🔒 FIX: @requiere_login añadido a todos los handlers
🔒 FIX: keyboards con [] en vez de None
🔒 FIX: _get_historial_path ya NO crea directorio en cada llamada
🔒 FIX: SQLite se cierra en finally (evita resource leak)
🔒 FIX: _redondear_a_5 sin banker's rounding
🔒 FIX: validación de dicts en guardar/obtener (JSON corrupto no crashea)
🔒 FIX: limpieza garantizada de contexto con try/finally
"""

import os
import json
import sqlite3
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional, List, Tuple
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.error import BadRequest
from telegram.ext import ContextTypes, ConversationHandler, CallbackQueryHandler, MessageHandler, filters, CommandHandler

from log_config import setup_module_logger
logger = setup_module_logger(__name__)

# ================= IMPORTACIÓN SEGURA =================
from recursos import (
    obtener_recursos_usuario,
    guardar_recursos_usuario,
)
from auth_system import enviar_menu_con_foto, requiere_login
from utils import abreviar_numero as _abreviar_numero

# 🔒 FIX: importar dibujar_grafico corregida de graficos.py
from graficos import (
    dibujar_grafico,
    DIAS_HISTORIAL,
    ALTURA_GRAFICO,
    ANCHO_GRAFICO,
)

# ========== RUTA DE LA IMAGEN ==========
BASE_DIR = Path(__file__).resolve().parent
IMAGEN_BANCOCONVERTIR = os.path.join(BASE_DIR, "themas", "bancoconvertir.jpg")

# ================= ESTADOS =================
CONV_INGRESAR_NXT = 1
CONV_CONFIRMAR = 2

# ================= CONSTANTES =================
HISTORIAL_FILE = "precios_historial.json"


# ================= 🔒 HELPER: safe_answer =================
async def safe_answer(query, text=None, show_alert=False):
    """Responde el callback_query de forma segura."""
    if not query:
        return False
    try:
        if text is not None:
            await query.answer(text=text, show_alert=show_alert)
        else:
            await query.answer()
        return True
    except BadRequest as e:
        s = str(e)
        if "Query is too old" in s or "query id is invalid" in s or "query is too old" in s.lower():
            logger.warning("⚠️ [banco_conversion] Query expirado, ignorando answer()")
            return False
        elif "already answered" in s.lower() or "query is already" in s.lower():
            logger.debug("ℹ️ [banco_conversion] Query ya respondido, ignorando answer()")
            return False
        logger.error(f"❌ [banco_conversion] Error al responder query: {e}")
        return False
    except Exception as e:
        logger.error(f"❌ [banco_conversion] Error inesperado al responder query: {e}")
        return False


# ================= 🔒 HELPER: edición segura (foto O texto) =================
async def _safe_edit_conversion(query, text=None, **kwargs):
    """
    🔒 FIX: edita mensaje sin fallar si tiene foto. Cae a edit_message_caption.
    Reemplaza el hack `type(query).edit_message_text(query, ...)`.
    """
    if not query:
        return None
    try:
        return await query.edit_message_text(text=text, **kwargs)
    except BadRequest as e:
        s = str(e).lower()
        if "no text in the message to edit" in s:
            cap_kwargs = {}
            for k in ("parse_mode", "reply_markup", "disable_notification"):
                if k in kwargs and kwargs[k] is not None:
                    cap_kwargs[k] = kwargs[k]
            try:
                return await query.edit_message_caption(caption=text, **cap_kwargs)
            except BadRequest as e2:
                s2 = str(e2).lower()
                if "message is not modified" in s2:
                    return None
                elif "query is too old" in s2 or "query id is invalid" in s2:
                    return None
                logger.error(f"❌ [banco_conversion] Error editando caption: {e2}")
                return None
        elif "message is not modified" in s:
            return None
        elif "query is too old" in s or "query id is invalid" in s:
            return None
        logger.error(f"❌ [banco_conversion] Error editando mensaje: {e}")
        return None
    except Exception as e:
        logger.error(f"❌ [banco_conversion] Error inesperado al editar: {e}")
        return None


# ================= HISTORIAL =================

def _get_historial_path(universo_id: int) -> str:
    """🔒 FIX: NO crea directorios (side effect removido)."""
    from database import UNIVERSOS_DIR
    universo_path = os.path.join(UNIVERSOS_DIR, f"universo_{universo_id}", "data")
    return os.path.join(universo_path, HISTORIAL_FILE)


def _asegurar_directorio(universo_id: int) -> bool:
    """🔒 FIX: crea el directorio del universo si no existe (llamado solo antes de escribir)."""
    try:
        from database import UNIVERSOS_DIR
        universo_path = os.path.join(UNIVERSOS_DIR, f"universo_{universo_id}", "data")
        os.makedirs(universo_path, exist_ok=True)
        return True
    except Exception as e:
        logger.error(f"❌ [banco_conversion] Error creando directorio: {e}")
        return False


def guardar_precio_historico(universo_id: int, precio: int) -> bool:
    """🔒 FIX: valida tipos + try/except global + directorio asegurado."""
    try:
        if not _asegurar_directorio(universo_id):
            return False

        # Validar precio
        try:
            precio = int(precio)
        except (ValueError, TypeError):
            logger.error(f"❌ [banco_conversion] precio inválido: {precio}")
            return False

        path = _get_historial_path(universo_id)
        hoy = datetime.now().strftime("%Y-%m-%d")
        data = {}

        if os.path.exists(path):
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
            except (json.JSONDecodeError, OSError) as e:
                logger.warning(f"⚠️ [banco_conversion] JSON corrupto, reiniciando: {e}")
                data = {}

        # Validar dict
        if not isinstance(data, dict):
            data = {}

        data[hoy] = precio

        # Borrar entradas antiguas
        fecha_limite = (datetime.now() - timedelta(days=DIAS_HISTORIAL + 1)).strftime("%Y-%m-%d")
        for fecha in list(data.keys()):
            if isinstance(fecha, str) and fecha < fecha_limite:
                del data[fecha]

        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        logger.error(f"❌ [banco_conversion] Error guardando precio histórico: {e}", exc_info=True)
        return False


def obtener_historial(universo_id: int, dias: int = DIAS_HISTORIAL) -> List[Tuple[str, int]]:
    """🔒 FIX: valida que data sea dict + filtro de entradas válidas."""
    try:
        path = _get_historial_path(universo_id)
        if not os.path.exists(path):
            return []

        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except (json.JSONDecodeError, OSError) as e:
            logger.error(f"❌ [banco_conversion] Error leyendo JSON: {e}")
            return []

        if not isinstance(data, dict):
            return []

        entradas_validas = []
        for fecha, valor in data.items():
            if not isinstance(fecha, str):
                continue
            try:
                entradas_validas.append((fecha, int(valor)))
            except (ValueError, TypeError):
                continue

        entradas_ordenadas = sorted(entradas_validas, key=lambda x: x[0])[-dias:]
        return entradas_ordenadas
    except Exception as e:
        logger.error(f"❌ [banco_conversion] Error obteniendo historial: {e}", exc_info=True)
        return []


# 🔒 FIX: _redondear_a_5 sin banker's rounding (igual que graficos.py)
def _redondear_a_5(valor: float) -> int:
    import math
    try:
        return int(math.floor(valor / 5 + 0.5)) * 5 if valor >= 0 else int(math.ceil(valor / 5 - 0.5)) * 5
    except Exception:
        return 0


# 🔥 NOTA: dibujar_grafico ahora se importa desde graficos.py (versión corregida).
# No redefinir aquí para evitar duplicar bugs.


def obtener_grafico_tendencia(universo_id: int) -> str:
    """🔒 FIX: try/except global + usar dibujar_grafico corregida de graficos.py."""
    try:
        historial = obtener_historial(universo_id, DIAS_HISTORIAL)
        if not historial or len(historial) < 2:
            return "📊 No hay suficientes datos de precios para mostrar la tendencia.\n(La tasa se actualizará con el tiempo)"

        grafico = dibujar_grafico(historial, ANCHO_GRAFICO, ALTURA_GRAFICO)
        return f"📈 TENDENCIA DE PRECIOS (últimos {len(historial)} días)\n<pre>{grafico}</pre>"
    except Exception as e:
        logger.error(f"❌ [banco_conversion] Error generando gráfico: {e}", exc_info=True)
        return "📊 Error al generar la tendencia."


# ================= TASA DE CONVERSIÓN =================

def _obtener_precio_promedio_nxt(universo_id: int) -> Optional[float]:
    """
    🔒 FIX: helper que consulta SQLite y garantiza cierre de conexión.
    Retorna el precio promedio o None si no hay datos.
    """
    conn = None
    try:
        from mercado import get_db_path
        db_path = get_db_path(universo_id)
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT AVG(precio_base) FROM user_offers
            WHERE item_name = 'nxt20' AND item_type = 'recurso' AND offer_type = 'sell' AND estado = 'activo'
        """)
        resultado = cursor.fetchone()
        if resultado and resultado[0] is not None:
            return float(resultado[0])
        return None
    except Exception as e:
        logger.error(f"❌ [banco_conversion] Error consultando precio promedio: {e}")
        return None
    finally:
        # 🔒 FIX: cierre garantizado
        if conn is not None:
            try:
                conn.close()
            except Exception:
                pass


def obtener_factor_conversion(universo_id: int) -> float:
    """🔒 FIX: usa helper con conexión SQLite cerrada garantizadamente."""
    try:
        precio_promedio = _obtener_precio_promedio_nxt(universo_id)
        if precio_promedio is not None:
            factor = 1 + (precio_promedio / 10000)
            return max(1.0, min(factor, 3.0))
    except Exception as e:
        logger.error(f"❌ [banco_conversion] Error calculando factor: {e}")
    return 1.0


def obtener_tasa_conversion(universo_id: int) -> int:
    piso = 10
    factor = obtener_factor_conversion(universo_id)
    tasa = int(piso * factor)
    return max(piso, tasa)


# ================= ABREVIAR NÚMERO =================
# 🔥 FIX: ya no duplicamos la función aquí. Se importa de utils al inicio:
# from utils import abreviar_numero as _abreviar_numero
# La de utils ya maneja correctamente B/M/K.


# ================= HANDLERS =================

@requiere_login
async def iniciar_conversion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """💎 Inicia el proceso de conversión NXT-20 → Cristales Kyber"""
    try:
        query = update.callback_query
        if not query:
            return ConversationHandler.END
        await safe_answer(query)

        user_id = query.from_user.id

        # Limpiar cualquier conversación anterior
        for key in list(context.user_data.keys()):
            if key.startswith('conv_') or key.startswith('inv_') or key.startswith('ret_'):
                context.user_data.pop(key, None)

        # Obtener universo
        from database import get_current_universo
        universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

        tasa = obtener_tasa_conversion(universo_id)

        # Guardar en historial el precio promedio actual
        try:
            precio_promedio = _obtener_precio_promedio_nxt(universo_id)
            if precio_promedio is not None:
                guardar_precio_historico(universo_id, int(precio_promedio))
        except Exception as e:
            logger.warning(f"⚠️ [banco_conversion] No se pudo guardar precio histórico: {e}")

        recursos = obtener_recursos_usuario(user_id, universo_id)
        nxt20 = recursos.get('nxt20', 0)
        cristales = recursos.get('cristales_kyber', 0)

        if nxt20 <= 0:
            await enviar_menu_con_foto(
                update,
                "❌ No tienes NXT-20 para convertir.\nObtén NXT-20 mediante inversiones o misiones.",
                [[InlineKeyboardButton("◀️ VOLVER AL BANCO", callback_data="menu_banco")]],
                "HTML",
                IMAGEN_BANCOCONVERTIR
            )
            return ConversationHandler.END

        grafico = obtener_grafico_tendencia(universo_id)
        context.user_data['conv_universo'] = universo_id
        context.user_data['conv_tasa'] = tasa
        context.user_data['conv_max_nxt'] = nxt20

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"💎 <b>CONVERTIR NXT-20 → CRISTALES KYBER</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 Universo: {universo_id}\n"
            f"💎 Tasa actual: <b>1 NXT-20 = {tasa} Cristales Kyber</b>\n\n"
            f"{grafico}\n"
            f"📊 <b>TU SALDO:</b>\n"
            f"   💰 NXT-20: {_abreviar_numero(nxt20)}\n"
            f"   💎 Cristales Kyber: {_abreviar_numero(cristales)}\n\n"
            f"📝 Escribe la cantidad de NXT-20 a convertir:\n"
            f"└─ <i>Máximo: {_abreviar_numero(nxt20)}</i>\n\n"
            f"🌀 ──────────────── 🌀"
        )
        keyboard = [[InlineKeyboardButton("◀️ CANCELAR", callback_data="menu_banco")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_BANCOCONVERTIR)
        return CONV_INGRESAR_NXT
    except Exception as e:
        logger.error(f"❌ Error en iniciar_conversion: {e}", exc_info=True)
        if update.callback_query:
            await enviar_menu_con_foto(
                update,
                f"❌ Error interno: {str(e)[:200]}",
                [],
                "HTML",
                IMAGEN_BANCOCONVERTIR
            )
        return ConversationHandler.END


@requiere_login
async def recibir_cantidad_nxt(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📝 Recibe la cantidad de NXT-20 a convertir"""
    try:
        if not update.message or not update.message.text:
            return CONV_INGRESAR_NXT

        logger.info(f"📥 recibir_cantidad_nxt: {update.message.text}")
        try:
            cantidad = int(update.message.text.strip())
        except ValueError:
            await update.message.reply_text("❌ Por favor, ingresa un número válido.")
            return CONV_INGRESAR_NXT

        max_nxt = context.user_data.get('conv_max_nxt', 0)
        if cantidad <= 0 or cantidad > max_nxt:
            await update.message.reply_text(f"❌ La cantidad debe ser entre 1 y {_abreviar_numero(max_nxt)}.")
            return CONV_INGRESAR_NXT

        tasa = context.user_data.get('conv_tasa', 10)
        cristales_obtenidos = cantidad * tasa
        context.user_data['conv_cantidad_nxt'] = cantidad
        context.user_data['conv_cristales'] = cristales_obtenidos

        user_id = update.effective_user.id
        universo_id = context.user_data.get('conv_universo')
        recursos = obtener_recursos_usuario(user_id, universo_id)
        nxt20_restante = recursos.get('nxt20', 0) - cantidad
        cristales_nuevo = recursos.get('cristales_kyber', 0) + cristales_obtenidos

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"⚠️ <b>CONFIRMAR CONVERSIÓN</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 Universo: {universo_id}\n"
            f"💎 Tasa: 1 NXT-20 = {tasa} Cristales Kyber\n\n"
            f"💰 NXT-20 a convertir: {_abreviar_numero(cantidad)}\n"
            f"💎 Cristales Kyber a recibir: {_abreviar_numero(cristales_obtenidos)}\n\n"
            f"📊 <b>DESPUÉS DE LA CONVERSIÓN:</b>\n"
            f"   💰 NXT-20 restante: {_abreviar_numero(nxt20_restante)}\n"
            f"   💎 Cristales Kyber: {_abreviar_numero(cristales_nuevo)}\n\n"
            f"¿Confirmas la conversión?\n\n"
            f"🌀 ──────────────── 🌀"
        )
        keyboard = [
            [InlineKeyboardButton("✅ CONFIRMAR", callback_data="banco_conv_confirmar"),
             InlineKeyboardButton("❌ CANCELAR", callback_data="menu_banco")]
        ]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_BANCOCONVERTIR)
        return CONV_CONFIRMAR
    except Exception as e:
        logger.error(f"❌ Error en recibir_cantidad_nxt: {e}", exc_info=True)
        if update.message:
            await update.message.reply_text(f"❌ Error interno: {str(e)[:200]}")
        return ConversationHandler.END


@requiere_login
async def confirmar_conversion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """✅ Ejecuta la conversión NXT-20 → Cristales Kyber"""
    try:
        query = update.callback_query
        if not query:
            return ConversationHandler.END
        await safe_answer(query)

        user_id = query.from_user.id
        universo_id = context.user_data.get('conv_universo')
        cantidad_nxt = context.user_data.get('conv_cantidad_nxt')
        cristales_obtenidos = context.user_data.get('conv_cristales')
        tasa = context.user_data.get('conv_tasa', 10)

        if not universo_id or not cantidad_nxt:
            await enviar_menu_con_foto(
                update,
                "❌ Datos de conversión incompletos.",
                [],
                "HTML",
                IMAGEN_BANCOCONVERTIR
            )
            return ConversationHandler.END

        # Verificar saldo actual
        recursos = obtener_recursos_usuario(user_id, universo_id)
        if recursos.get('nxt20', 0) < cantidad_nxt:
            await enviar_menu_con_foto(
                update,
                "❌ No tienes suficiente NXT-20 para esta conversión.\nEl saldo cambió mientras realizabas la solicitud.",
                [[InlineKeyboardButton("◀️ VOLVER AL BANCO", callback_data="menu_banco")]],
                "HTML",
                IMAGEN_BANCOCONVERTIR
            )
            return ConversationHandler.END

        # Descontar NXT-20 y añadir Cristales Kyber
        recursos['nxt20'] = recursos.get('nxt20', 0) - cantidad_nxt
        recursos['cristales_kyber'] = recursos.get('cristales_kyber', 0) + cristales_obtenidos
        guardar_recursos_usuario(user_id, recursos, universo_id)

        # Registrar en historial bancario
        try:
            from banco_principal import obtener_usuario_banco, guardar_usuario_banco
            usuario_banco = obtener_usuario_banco(user_id, universo_id)
            if not isinstance(usuario_banco, dict):
                usuario_banco = {}
            if "conversiones" not in usuario_banco or not isinstance(usuario_banco["conversiones"], list):
                usuario_banco["conversiones"] = []
            usuario_banco["conversiones"].append({
                "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "nxt_convertido": cantidad_nxt,
                "cristales_recibidos": cristales_obtenidos,
                "tasa": tasa,
                "saldo_nxt_restante": recursos['nxt20'],
                "saldo_cristales": recursos['cristales_kyber']
            })
            guardar_usuario_banco(user_id, usuario_banco, universo_id)
        except Exception as e:
            logger.error(f"⚠️ [banco_conversion] No se pudo registrar en historial bancario: {e}")

        logger.info(f"💎 Conversión: usuario {user_id} convirtió {cantidad_nxt} NXT-20 → {cristales_obtenidos} Cristales Kyber (tasa {tasa})")

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"✅ <b>CONVERSIÓN COMPLETADA</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 Universo: {universo_id}\n"
            f"💎 Tasa usada: 1 NXT-20 = {tasa} Cristales Kyber\n\n"
            f"💰 NXT-20 convertidos: {_abreviar_numero(cantidad_nxt)}\n"
            f"💎 Cristales Kyber recibidos: {_abreviar_numero(cristales_obtenidos)}\n\n"
            f"📊 <b>NUEVO SALDO:</b>\n"
            f"   💰 NXT-20: {_abreviar_numero(recursos['nxt20'])}\n"
            f"   💎 Cristales Kyber: {_abreviar_numero(recursos['cristales_kyber'])}\n\n"
            f"💡 Puedes usar tus Cristales Kyber para comprar VIP.\n\n"
            f"🌀 ──────────────── 🌀"
        )
        keyboard = [
            [InlineKeyboardButton("👑 COMPRAR VIP", callback_data="menu_vip")],
            [InlineKeyboardButton("🏦 IR AL BANCO", callback_data="menu_banco")]
        ]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_BANCOCONVERTIR)

        return ConversationHandler.END
    except Exception as e:
        logger.error(f"❌ Error en confirmar_conversion: {e}", exc_info=True)
        if update.callback_query:
            await enviar_menu_con_foto(
                update,
                f"❌ Error interno: {str(e)[:200]}",
                [],
                "HTML",
                IMAGEN_BANCOCONVERTIR
            )
        return ConversationHandler.END
    finally:
        # 🔒 FIX: limpieza garantizada del contexto
        for key in ['conv_universo', 'conv_tasa', 'conv_max_nxt', 'conv_cantidad_nxt', 'conv_cristales']:
            context.user_data.pop(key, None)


# ================= FUNCIÓN PARA CANCELAR Y VOLVER AL BANCO =================

async def cancelar_y_volver_banco(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Cancela la conversación y redirige al menú principal del banco."""
    # Limpiar claves de conversión
    for key in list(context.user_data.keys()):
        if key.startswith('conv_'):
            context.user_data.pop(key, None)

    if update.callback_query:
        await safe_answer(update.callback_query)
        # menu_banco_principal edita el mensaje (que tiene foto) y puede fallar.
        try:
            from banco_principal import menu_banco_principal
            await menu_banco_principal(update, context)
        except Exception as e:
            logger.error(f"❌ [banco_conversion] Error redirigiendo al banco: {e}")
            await enviar_menu_con_foto(
                update,
                "❌ Operación cancelada. Usa el menú del banco para continuar.",
                [[InlineKeyboardButton("🏦 IR AL BANCO", callback_data="menu_banco")]],
                "HTML",
                IMAGEN_BANCOCONVERTIR
            )
    else:
        # Caso de comando /cancelar
        await enviar_menu_con_foto(
            update,
            "❌ Operación cancelada. Volviendo al banco...",
            [[InlineKeyboardButton("🏦 IR AL BANCO", callback_data="menu_banco")]],
            "HTML",
            IMAGEN_BANCOCONVERTIR
        )
    return ConversationHandler.END


# ================= CONVERSATION HANDLER =================

conversion_handler = ConversationHandler(
    entry_points=[CallbackQueryHandler(iniciar_conversion, pattern="^banco_conv_iniciar$")],
    states={
        CONV_INGRESAR_NXT: [
            MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_cantidad_nxt)
        ],
        CONV_CONFIRMAR: [
            CallbackQueryHandler(confirmar_conversion, pattern="^banco_conv_confirmar$"),
            CallbackQueryHandler(cancelar_y_volver_banco, pattern="^menu_banco$")
        ],
    },
    fallbacks=[
        CommandHandler("cancelar", cancelar_y_volver_banco),
        CallbackQueryHandler(cancelar_y_volver_banco, pattern="^menu_banco$")
    ],
    name="banco_conversion",
    persistent=False,
    allow_reentry=True,
)


# ================= EXPORTAR =================

__all__ = [
    'iniciar_conversion',
    'recibir_cantidad_nxt',
    'confirmar_conversion',
    'conversion_handler',
    'obtener_tasa_conversion',
    'obtener_factor_conversion',
    # Helpers
    'safe_answer',
    '_safe_edit_conversion',
]
