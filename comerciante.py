#!/usr/bin/env python3
# -*- coding: utf-8 -*-

# comerciante.py - SISTEMA DE INTERCAMBIO DE RECURSOS (COMERCIANTE)
# ✅ Tasas fijas basadas en OGame/Xnova
# ✅ Coste de 50 MO por operación
# ✅ Interfaz interactiva con pasos guiados
# 📸 MODIFICADO: Menús con imagen comerciante.jpg
# 🔧 CORREGIDO: Separadores ajustados a 20 caracteres
# 🔒 FIX: [] en vez de None para keyboards vacíos
# 🔒 FIX: query.answer() con try/except en todos los handlers
# 🔒 FIX: @requiere_login en todos los handlers
# 🔒 FIX: math.ceil(1/tasa) en vez de int(1/tasa) para calcular mínimo
# 🔒 FIX: if/else idénticos eliminados en comerciante_inicio y cancelar
# 🔒 FIX: eliminado import no usado (datetime)
# ⚠️ IMPORTANTE: el ConversationHandler DEBE registrarse ANTES que
#                comerciante_callback_handler en UltimateXnova.py.
#                Recomendación: usar SOLO el ConversationHandler.

import os
import math
import logging
from pathlib import Path
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ContextTypes, ConversationHandler, CommandHandler,
    MessageHandler, filters, CallbackQueryHandler
)

logger = logging.getLogger(__name__)

from login import requiere_login
from database import get_current_universo, set_current_universo, clear_current_universo
from utils import abreviar_numero
from recursos import obtener_recursos_usuario, guardar_recursos_usuario
from auth_system import enviar_menu_con_foto

# ========== RUTA DE LA IMAGEN ==========
BASE_DIR = Path(__file__).resolve().parent
IMAGEN_COMERCIANTE = os.path.join(BASE_DIR, "themas", "comerciante.jpg")

# ================= CONSTANTES =================
COSTE_MO = 50  # Materia Oscura por intercambio

# Estados del ConversationHandler
SELECCION_DAR = 0
SELECCION_RECIBIR = 1
INGRESAR_CANTIDAD = 2
CONFIRMAR = 3

# Tasas de cambio (dar → recibir)
TASAS = {
    ('metal', 'cristal'): 0.5,
    ('metal', 'deuterio'): 0.333,
    ('cristal', 'metal'): 2.0,
    ('cristal', 'deuterio'): 0.666,
    ('deuterio', 'metal'): 3.0,
    ('deuterio', 'cristal'): 1.5,
}

NOMBRES = {
    'metal': '🔩 Metal',
    'cristal': '💎 Cristal',
    'deuterio': '🧪 Deuterio'
}

ICONOS = {
    'metal': '🔩',
    'cristal': '💎',
    'deuterio': '🧪'
}

# ================= FUNCIONES AUXILIARES =================
def obtener_tasa(dar: str, recibir: str) -> float:
    """Devuelve la tasa de cambio entre dos recursos."""
    return TASAS.get((dar, recibir), 0.0)

def calcular_recibir(cantidad_dar: int, tasa: float) -> int:
    """Calcula la cantidad a recibir redondeando hacia abajo."""
    return int(cantidad_dar * tasa)

def formatear_recursos(recursos: dict) -> str:
    """Devuelve un string formateado con los recursos del usuario."""
    return (
        f"🔩 Metal: {abreviar_numero(recursos.get('metal', 0))}\n"
        f"💎 Cristal: {abreviar_numero(recursos.get('cristal', 0))}\n"
        f"🧪 Deuterio: {abreviar_numero(recursos.get('deuterio', 0))}\n"
        f"🌑 MO: {abreviar_numero(recursos.get('materia_oscura', 0))}"
    )

def _limpiar_sesion(context: ContextTypes.DEFAULT_TYPE):
    """🔒 Limpia todas las claves de sesión del comerciante."""
    for key in ['comerciante_dar', 'comerciante_recibir', 'comerciante_tasa',
                'comerciante_cantidad_dar', 'comerciante_cantidad_recibir']:
        context.user_data.pop(key, None)

# ================= HANDLERS =================
@requiere_login
async def comerciante_inicio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Muestra el menú principal del comerciante."""
    query = update.callback_query
    if query:
        try:
            await query.answer()
        except Exception:
            pass
        user_id = query.from_user.id
    else:
        user_id = update.effective_user.id

    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
    recursos = obtener_recursos_usuario(user_id, universo_id)

    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"          💱 COMERCIANTE\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"Intercambia recursos con una tasa fija.\n"
        f"Cada operación cuesta {COSTE_MO} de Materia Oscura (MO).\n\n"
        f"📊 TUS RECURSOS:\n{formatear_recursos(recursos)}\n\n"
        f"Selecciona el recurso que QUIERES DAR (el que te sobra):\n\n"
        f"🌀 ──────────────── 🌀"
    )

    keyboard = [
        [InlineKeyboardButton("🔩 Metal", callback_data="comerciante_dar_metal"),
         InlineKeyboardButton("💎 Cristal", callback_data="comerciante_dar_cristal"),
         InlineKeyboardButton("🧪 Deuterio", callback_data="comerciante_dar_deuterio")],
        [InlineKeyboardButton("❌ CANCELAR", callback_data="cancelar_comerciante")]
    ]

    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_COMERCIANTE)

    return SELECCION_DAR

@requiere_login
async def seleccionar_dar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Guarda el recurso a dar y pide el recurso a recibir."""
    query = update.callback_query
    try:
        await query.answer()
    except Exception:
        pass
    data = query.data
    dar = data.replace("comerciante_dar_", "")

    # 🔒 FIX: validar que el recurso es conocido antes de usar NOMBRES[dar]
    if dar not in NOMBRES:
        await enviar_menu_con_foto(
            update,
            "❌ Recurso no válido.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="comerciante_inicio")]],
            "HTML",
            IMAGEN_COMERCIANTE
        )
        return ConversationHandler.END

    context.user_data['comerciante_dar'] = dar

    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
    recursos = obtener_recursos_usuario(query.from_user.id, universo_id)
    cantidad_disponible = recursos.get(dar, 0)

    if cantidad_disponible == 0:
        await enviar_menu_con_foto(
            update,
            f"❌ No tienes {NOMBRES[dar]} para intercambiar.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="comerciante_inicio")]],
            "HTML",
            IMAGEN_COMERCIANTE
        )
        return ConversationHandler.END

    # Mostrar opciones de recepción (todos los recursos excepto el que da)
    opciones = [r for r in ['metal', 'cristal', 'deuterio'] if r != dar]
    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"          💱 COMERCIANTE\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"Vas a DAR: {NOMBRES[dar]}\n"
        f"Disponible: {abreviar_numero(cantidad_disponible)}\n\n"
        f"Elige el recurso que QUIERES RECIBIR:\n\n"
        f"🌀 ──────────────── 🌀"
    )
    keyboard = []
    for r in opciones:
        tasa = obtener_tasa(dar, r)
        if tasa == 0:
            continue
        keyboard.append([InlineKeyboardButton(
            f"{NOMBRES[r]} (1 → {tasa:.2f})",
            callback_data=f"comerciante_recibir_{r}"
        )])
    keyboard.append([InlineKeyboardButton("◀️ ATRÁS", callback_data="comerciante_inicio")])
    keyboard.append([InlineKeyboardButton("❌ CANCELAR", callback_data="cancelar_comerciante")])

    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_COMERCIANTE)
    return SELECCION_RECIBIR

@requiere_login
async def seleccionar_recibir(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Guarda el recurso a recibir y pide la cantidad a dar."""
    query = update.callback_query
    try:
        await query.answer()
    except Exception:
        pass
    data = query.data
    recibir = data.replace("comerciante_recibir_", "")

    # 🔒 FIX: validar que el recurso es conocido
    if recibir not in NOMBRES:
        await enviar_menu_con_foto(
            update,
            "❌ Recurso no válido.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="comerciante_inicio")]],
            "HTML",
            IMAGEN_COMERCIANTE
        )
        return ConversationHandler.END

    dar = context.user_data.get('comerciante_dar')
    if not dar:
        await enviar_menu_con_foto(
            update,
            "❌ Error: no se seleccionó el recurso a dar.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="comerciante_inicio")]],
            "HTML",
            IMAGEN_COMERCIANTE
        )
        return ConversationHandler.END

    context.user_data['comerciante_recibir'] = recibir
    tasa = obtener_tasa(dar, recibir)
    context.user_data['comerciante_tasa'] = tasa

    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
    recursos = obtener_recursos_usuario(query.from_user.id, universo_id)
    cantidad_disponible = recursos.get(dar, 0)

    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"          💱 COMERCIANTE\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"Vas a DAR: {NOMBRES[dar]}\n"
        f"Vas a RECIBIR: {NOMBRES[recibir]}\n\n"
        f"Tasa: 1 {NOMBRES[dar]} → {tasa:.2f} {NOMBRES[recibir]}\n"
        f"Disponible para dar: {abreviar_numero(cantidad_disponible)}\n\n"
        f"Escribe la cantidad de {NOMBRES[dar]} que deseas entregar:\n\n"
        f"🌀 ──────────────── 🌀"
    )
    keyboard = [[InlineKeyboardButton("❌ CANCELAR", callback_data="cancelar_comerciante")]]
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_COMERCIANTE)
    return INGRESAR_CANTIDAD

@requiere_login
async def recibir_cantidad(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Recibe la cantidad a dar y muestra confirmación."""
    try:
        cantidad_dar = int(update.message.text.strip())
    except ValueError:
        await update.message.reply_text("❌ Debes escribir un número entero válido.")
        return INGRESAR_CANTIDAD

    if cantidad_dar <= 0:
        await update.message.reply_text("❌ La cantidad debe ser mayor a 0.")
        return INGRESAR_CANTIDAD

    dar = context.user_data.get('comerciante_dar')
    recibir = context.user_data.get('comerciante_recibir')
    tasa = context.user_data.get('comerciante_tasa')

    if not dar or not recibir or tasa is None:
        await update.message.reply_text("❌ Error: datos de sesión incompletos.")
        return ConversationHandler.END

    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
    recursos = obtener_recursos_usuario(update.effective_user.id, universo_id)
    disponible = recursos.get(dar, 0)

    if cantidad_dar > disponible:
        await update.message.reply_text(
            f"❌ No tienes suficientes {NOMBRES[dar]}. Disponible: {abreviar_numero(disponible)}",
            parse_mode="HTML"
        )
        return INGRESAR_CANTIDAD

    # Verificar MO
    mo_disponible = recursos.get('materia_oscura', 0)
    if mo_disponible < COSTE_MO:
        await update.message.reply_text(
            f"❌ No tienes suficiente Materia Oscura.\n"
            f"Necesitas: {COSTE_MO} MO\n"
            f"Tienes: {abreviar_numero(mo_disponible)} MO\n\n"
            f"Consigue más MO mediante expediciones o eventos.",
            parse_mode="HTML"
        )
        return ConversationHandler.END

    cantidad_recibir = calcular_recibir(cantidad_dar, tasa)
    if cantidad_recibir == 0:
        # 🔒 FIX: usar math.ceil en vez de int(1/tasa)
        minimo_necesario = math.ceil(1 / tasa) if tasa > 0 else 1
        await update.message.reply_text(
            f"❌ La cantidad a recibir sería 0. Intenta con una cantidad mayor.\n"
            f"(Necesitas al menos {minimo_necesario} unidades para obtener 1 de {NOMBRES[recibir]})",
            parse_mode="HTML"
        )
        return INGRESAR_CANTIDAD

    context.user_data['comerciante_cantidad_dar'] = cantidad_dar
    context.user_data['comerciante_cantidad_recibir'] = cantidad_recibir

    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"          💱 CONFIRMAR INTERCAMBIO\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"Vas a DAR: {NOMBRES[dar]} x{abreviar_numero(cantidad_dar)}\n"
        f"Vas a RECIBIR: {NOMBRES[recibir]} x{abreviar_numero(cantidad_recibir)}\n\n"
        f"💰 Coste de la operación: {COSTE_MO} MO\n"
        f"🌑 Tu MO actual: {abreviar_numero(mo_disponible)}\n\n"
        f"¿Confirmas el intercambio?\n\n"
        f"🌀 ──────────────── 🌀"
    )
    keyboard = [
        [InlineKeyboardButton("✅ CONFIRMAR", callback_data="comerciante_confirmar")],
        [InlineKeyboardButton("❌ CANCELAR", callback_data="cancelar_comerciante")]
    ]
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_COMERCIANTE)
    return CONFIRMAR

@requiere_login
async def recordar_confirmar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🔒 NUEVO: recuerda al usuario usar los botones durante la confirmación."""
    await update.message.reply_text(
        "⚠️ Por favor, usa los botones <b>✅ CONFIRMAR</b> o <b>❌ CANCELAR</b> "
        "del mensaje anterior para continuar.",
        parse_mode="HTML"
    )
    return CONFIRMAR

@requiere_login
async def confirmar_intercambio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Ejecuta el intercambio y actualiza los recursos."""
    query = update.callback_query
    try:
        await query.answer()
    except Exception:
        pass

    user_id = query.from_user.id
    dar = context.user_data.get('comerciante_dar')
    recibir = context.user_data.get('comerciante_recibir')
    cantidad_dar = context.user_data.get('comerciante_cantidad_dar')
    cantidad_recibir = context.user_data.get('comerciante_cantidad_recibir')

    if not all([dar, recibir, cantidad_dar, cantidad_recibir]):
        await enviar_menu_con_foto(
            update,
            "❌ Error: datos de sesión incompletos.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="comerciante_inicio")]],
            "HTML",
            IMAGEN_COMERCIANTE
        )
        return ConversationHandler.END

    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
    recursos = obtener_recursos_usuario(user_id, universo_id)

    # Verificar nuevamente
    if recursos.get(dar, 0) < cantidad_dar:
        await enviar_menu_con_foto(
            update,
            "❌ Ya no tienes suficiente cantidad de ese recurso.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="comerciante_inicio")]],
            "HTML",
            IMAGEN_COMERCIANTE
        )
        return ConversationHandler.END
    if recursos.get('materia_oscura', 0) < COSTE_MO:
        await enviar_menu_con_foto(
            update,
            "❌ No tienes suficiente Materia Oscura.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="comerciante_inicio")]],
            "HTML",
            IMAGEN_COMERCIANTE
        )
        return ConversationHandler.END

    # 🔒 FIX: usar .get() también para 'materia_oscura' (robusto ante ausencia de clave)
    recursos[dar] = recursos.get(dar, 0) - cantidad_dar
    recursos[recibir] = recursos.get(recibir, 0) + cantidad_recibir
    recursos['materia_oscura'] = recursos.get('materia_oscura', 0) - COSTE_MO

    # 🔒 FIX: verificar resultado del guardado
    guardado_ok = guardar_recursos_usuario(user_id, recursos, universo_id)
    if not guardado_ok:
        logger.error(f"❌ Falló guardar_recursos_usuario para user={user_id} universo={universo_id}")
        await enviar_menu_con_foto(
            update,
            "❌ Error al guardar los recursos. El intercambio NO se completó.\n"
            "Inténtalo de nuevo más tarde.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="comerciante_inicio")]],
            "HTML",
            IMAGEN_COMERCIANTE
        )
        _limpiar_sesion(context)
        return ConversationHandler.END

    # Limpiar datos de sesión
    _limpiar_sesion(context)

    mensaje = (
        f"✅ INTERCAMBIO REALIZADO\n\n"
        f"Has entregado: {NOMBRES[dar]} x{abreviar_numero(cantidad_dar)}\n"
        f"Has recibido: {NOMBRES[recibir]} x{abreviar_numero(cantidad_recibir)}\n\n"
        f"Se han descontado {COSTE_MO} MO de tu cuenta.\n"
        f"🌑 MO restante: {abreviar_numero(recursos.get('materia_oscura', 0))}\n\n"
        f"💰 <b>NUEVOS RECURSOS:</b>\n{formatear_recursos(recursos)}\n\n"
        f"🌀 ──────────────── 🌀"
    )
    keyboard = [
        [InlineKeyboardButton("🔄 NUEVO INTERCAMBIO", callback_data="comerciante_inicio")],
        [InlineKeyboardButton("🏠 MENÚ PRINCIPAL", callback_data="menu_principal")]
    ]
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_COMERCIANTE)
    return ConversationHandler.END

@requiere_login
async def cancelar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Cancela la operación y limpia la sesión."""
    query = update.callback_query
    if query:
        try:
            await query.answer()
        except Exception:
            pass

    await enviar_menu_con_foto(
        update,
        "❌ Operación cancelada.",
        [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal")]],
        "HTML",
        IMAGEN_COMERCIANTE
    )

    # Limpiar datos de sesión
    _limpiar_sesion(context)
    return ConversationHandler.END

# ================= CALLBACK ROUTER =================
@requiere_login
async def comerciante_callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Router de callbacks del comerciante (compatibilidad legacy).

    ⚠️ IMPORTANTE: este handler NO debe registrarse junto con el
    ConversationHandler en UltimateXnova.py, o el ConversationHandler
    nunca se activará y los estados no funcionarán correctamente.

    Se mantiene por compatibilidad, pero **no está pensado para usarse**
    si ya tienes el ConversationHandler registrado.
    """
    query = update.callback_query
    data = query.data
    logger.info(f"📥 Comerciante callback (legacy): {data}")

    try:
        await query.answer(
            "⚠️ Usa el comando /comerciante o el botón del menú.",
            show_alert=True
        )
    except Exception:
        pass
    return ConversationHandler.END

# ================= CONVERSATION HANDLER =================
def obtener_conversation_handlers_comerciante():
    """
    Devuelve el ConversationHandler para el comerciante.

    ⚠️ Este handler DEBE registrarse en UltimateXnova.py. Es la forma
    correcta de manejar el flujo del comerciante.
    """
    return [
        ConversationHandler(
            entry_points=[
                CallbackQueryHandler(comerciante_inicio, pattern="^comerciante_inicio$"),
                CommandHandler("comerciante", comerciante_inicio),
            ],
            states={
                SELECCION_DAR: [
                    CallbackQueryHandler(seleccionar_dar, pattern="^comerciante_dar_")
                ],
                SELECCION_RECIBIR: [
                    CallbackQueryHandler(seleccionar_recibir, pattern="^comerciante_recibir_")
                ],
                INGRESAR_CANTIDAD: [
                    MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_cantidad)
                ],
                CONFIRMAR: [
                    CallbackQueryHandler(confirmar_intercambio, pattern="^comerciante_confirmar$"),
                    # 🔒 FIX: avisar al usuario si escribe texto en este estado
                    MessageHandler(filters.TEXT & ~filters.COMMAND, recordar_confirmar),
                ]
            },
            fallbacks=[
                CommandHandler("cancelar", cancelar),
                CallbackQueryHandler(cancelar, pattern="^cancelar_comerciante$")
            ],
            name="comerciante",
            persistent=False,
            allow_reentry=True,
        )
    ]

# ================= EXPORTAR =================
__all__ = [
    'comerciante_callback_handler',
    'obtener_conversation_handlers_comerciante',
    'comerciante_inicio',
    'seleccionar_dar',
    'seleccionar_recibir',
    'recibir_cantidad',
    'recordar_confirmar',
    'confirmar_intercambio',
    'cancelar',
    # Constantes útiles para otros módulos
    'COSTE_MO',
    'TASAS',
    'NOMBRES',
    'ICONOS',
    'obtener_tasa',
    'calcular_recibir',
    'formatear_recursos',
]
