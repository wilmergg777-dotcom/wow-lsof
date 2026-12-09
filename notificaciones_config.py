#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
📢 CONFIGURACIÓN DE NOTIFICACIONES POR TEMAS (TÓPICOS DE TELEGRAM)
- Todos los IDs de grupos y temas están aquí.
- Los demás módulos solo llaman a enviar_notificacion().
- Si un ID cambia, solo se modifica este archivo.
🔒 FIX: uso de setup_module_logger para consistencia con el resto del proyecto
🔒 FIX: retry automático al grupo general si el tópico no existe (Message thread not found)
🔒 FIX: diferenciación de Forbidden / RetryAfter / BadRequest en el except
"""

from typing import Optional
from telegram import Bot, Message
from telegram.error import TelegramError, BadRequest, Forbidden, RetryAfter

from log_config import setup_module_logger
logger = setup_module_logger(__name__)

# =============================================
# 🔹 CONFIGURACIÓN DE GRUPOS Y TÓPICOS
# =============================================

# ⚠️ ID DEL GRUPO (DEBE SER NEGATIVO PARA GRUPOS)
# Obtenido mediante @getidsbot
GRUPO_NOTIFICACIONES_ID = -1003682528970  # <-- ID REAL DEL GRUPO "Proyect XNOVA"

# 📌 IDs DE LOS TÓPICOS (threads) dentro del grupo
# Obtenidos mediante /json en cada tópico
TOPICOS = {
    "mercado_negro": {
        "thread_id": 6,          # <-- ID del tópico de mercado negro
        "nombre": "🛒 Mercado Negro",
        "descripcion": "Nuevas ofertas y transacciones"
    },
    "reportes": {
        "thread_id": 6712,       # <-- ID del tópico de reportes de bugs
        "nombre": "🐛 Reportes de Bugs",
        "descripcion": "Incidencias reportadas por jugadores"
    },
    "anuncios": {
        "thread_id": 66,         # <-- ID del tópico de anuncios oficiales
        "nombre": "📢 Anuncios Oficiales",
        "descripcion": "Comunicados de la administración"
    },
    "noticias": {
        "thread_id": 4,          # <-- ID del tópico "Noticias"
        "nombre": "📰 Noticias del Juego",
        "descripcion": "Actualizaciones y eventos"
    },
    # ========== 🎰 SISTEMA DE RIFAS ==========
    "rifa_nueva": {
        "thread_id": 4,          # Mismo tópico que noticias
        "nombre": "🎰 Nueva Rifa",
        "descripcion": "Anuncio de rifa recién creada"
    },
    "rifa_cancelada": {
        "thread_id": 4,
        "nombre": "❌ Rifa Cancelada",
        "descripcion": "Cancelación de una rifa"
    },
    "rifa_finalizada": {
        "thread_id": 4,
        "nombre": "🏆 Rifa Finalizada",
        "descripcion": "Resultados y ganadores de la rifa"
    }
}


# =============================================
# 🔹 FUNCIONES AUXILIARES
# =============================================

def obtener_thread_id(tipo: str) -> Optional[int]:
    """
    Devuelve el thread_id para un tipo de evento.
    Si el tipo no existe, retorna None.
    """
    topico = TOPICOS.get(tipo)
    return topico.get("thread_id") if topico else None


def obtener_grupo_id() -> int:
    """Devuelve el ID del grupo configurado."""
    return GRUPO_NOTIFICACIONES_ID


# =============================================
# 🔹 FUNCIÓN PRINCIPAL DE ENVÍO
# =============================================

async def enviar_notificacion(
    tipo: str,
    mensaje: str,
    bot: Bot,
    parse_mode: str = "HTML",
    reply_markup=None,
    **kwargs
) -> Optional[Message]:
    """
    Envía un mensaje al tópico correspondiente y devuelve el objeto Message.
    Retorna None si falla.

    🔒 FIX: si el tópico no existe (fue borrado del grupo o el ID es inválido),
    reintenta automáticamente enviando al grupo general (sin thread_id).
    🔒 FIX: diferencia entre Forbidden / RetryAfter / BadRequest.

    Parámetros:
        tipo (str): Clave del tópico (ej: 'mercado_negro', 'reportes', 'anuncios', 'noticias').
        mensaje (str): Texto del mensaje.
        bot (Bot): Instancia del bot de Telegram.
        parse_mode (str): 'HTML' o 'Markdown'.
        reply_markup: Teclado inline opcional.
        **kwargs: Argumentos adicionales para bot.send_message.

    Retorna:
        Optional[Message]: El mensaje enviado, o None si hubo error.
    """
    # 🔒 FIX: validar bot
    if bot is None:
        logger.error("❌ bot es None en enviar_notificacion.")
        return None

    grupo_id = obtener_grupo_id()
    if not grupo_id:
        logger.error("❌ GRUPO_NOTIFICACIONES_ID no está configurado.")
        return None

    thread_id = obtener_thread_id(tipo)
    if thread_id is None:
        logger.warning(f"⚠️ No se encontró thread_id para '{tipo}'. Se enviará al grupo general.")

    # ========== INTENTO 1: con thread_id (si existe) ==========
    try:
        msg = await bot.send_message(
            chat_id=grupo_id,
            text=mensaje,
            parse_mode=parse_mode,
            message_thread_id=thread_id,  # Si es None, va al General topic
            reply_markup=reply_markup,
            **kwargs
        )
        logger.info(f"📨 Notificación enviada: tipo={tipo}, thread={thread_id}, msg_id={msg.message_id}")
        return msg

    except BadRequest as e:
        error_str = str(e).lower()

        # 🔒 FIX: si el thread no existe (fue borrado), reintentar sin thread_id
        if "message thread not found" in error_str or "thread not found" in error_str:
            logger.warning(
                f"⚠️ El thread_id {thread_id} para '{tipo}' no existe. "
                f"Reintentando al grupo general..."
            )
            try:
                msg = await bot.send_message(
                    chat_id=grupo_id,
                    text=mensaje,
                    parse_mode=parse_mode,
                    reply_markup=reply_markup,
                    **kwargs
                )
                logger.info(
                    f"📨 Notificación enviada (sin thread): tipo={tipo}, "
                    f"msg_id={msg.message_id}"
                )
                return msg
            except TelegramError as e2:
                logger.error(f"❌ Error en reintento sin thread: {e2}")
                return None
            except Exception as e2:
                logger.error(f"❌ Error inesperado en reintento sin thread: {e2}")
                return None

        # Otros BadRequest (parse mode inválido, markup inválido, etc.)
        logger.error(f"❌ BadRequest al enviar notificación '{tipo}': {e}")
        return None

    except Forbidden as e:
        # Error permanente: bot bloqueado o sin permisos en el grupo
        logger.error(
            f"❌ Forbidden: el bot no tiene permisos para escribir en {grupo_id}. "
            f"Detalle: {e}"
        )
        return None

    except RetryAfter as e:
        # Rate limit temporal — informamos pero no hacemos retry automático aquí
        # (el llamador decide si reintentar después de esperar)
        logger.warning(
            f"⏱️ RetryAfter: Telegram pidió esperar {e.retry_after}s antes de enviar "
            f"a '{tipo}'. Mensaje no enviado."
        )
        return None

    except TelegramError as e:
        logger.error(f"❌ TelegramError al enviar notificación '{tipo}': {e}")
        return None

    except Exception as e:
        logger.error(f"❌ Error inesperado al enviar notificación '{tipo}': {e}")
        return None


# =============================================
# 🔹 EXPORTAR
# =============================================

__all__ = [
    'GRUPO_NOTIFICACIONES_ID',
    'TOPICOS',
    'obtener_thread_id',
    'obtener_grupo_id',
    'enviar_notificacion',
]
