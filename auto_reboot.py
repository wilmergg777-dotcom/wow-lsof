#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
🔄 REINICIO AUTOMÁTICO DEL BOT - ULTIMATE XNOVA
- Reinicia el bot cada 24 horas y 30 minutos
- Conteo regresivo de 60 segundos con mensajes consistentes
- Activa mantenimiento temporal durante el conteo
- Avisos a usuarios y señal de reinicio
- ✅ INTERVALO CORREGIDO: 88200 segundos (24h 30m)
- ✅ CONTADOR REINICIADO AL INICIO DEL BOT
- ✅ FUNCIÓN PARA OBTENER TIEMPO RESTANTE (para panel admin)
- 🐛 CORREGIDO: Error en variable 'texto' no definida al enviar broadcast
"""

import os
import sys
import asyncio
import logging
import signal
import time
from datetime import datetime, timedelta
from telegram.ext import ContextTypes

from auth_system import USUARIOS_GLOBAL_FILE
from database import load_json
from mantenimiento import activar_mantenimiento_temporal, desactivar_mantenimiento_temporal

logger = logging.getLogger(__name__)

# ================= CONSTANTES =================
REBOOT_SIGNAL_FILE = "/tmp/ultimate_xnova_reboot.signal"

# 🔥 CONFIGURACIÓN - 24 HORAS Y 30 MINUTOS (CORREGIDO)
INTERVALO_REINICIO_SEGUNDOS = 31536000   # 🔴 CAMBIADO A 1 AÑO PARA PRUEBAS (365 días)
TIEMPO_TOTAL_REINICIO = 60           # 60 segundos de conteo
AVISOS = {30, 10, 5, 3, 2, 1}        # 🔥 CORREGIDO: quitamos 60 (ya se envía al inicio)

# ================= VARIABLE GLOBAL PARA EL CONTADOR =================
# Se guarda la hora exacta en que se programa el reinicio
INICIO_REINICIO = None

# ================= FUNCIONES PARA EL CONTADOR =================

def obtener_tiempo_restante() -> int:
    """
    Retorna el tiempo restante en segundos para el próximo reinicio.
    Si no se ha iniciado el contador, retorna 0.
    """
    if INICIO_REINICIO is None:
        return 0
    transcurrido = (datetime.now() - INICIO_REINICIO).total_seconds()
    restante = INTERVALO_REINICIO_SEGUNDOS - transcurrido
    return max(0, int(restante))

def obtener_fecha_proximo_reinicio() -> str:
    """
    Retorna la fecha del próximo reinicio en formato legible.
    Si no hay contador, retorna "No programado".
    """
    if INICIO_REINICIO is None:
        return "No programado"
    proximo = INICIO_REINICIO + timedelta(seconds=INTERVALO_REINICIO_SEGUNDOS)
    return proximo.strftime("%d/%m/%Y %H:%M:%S")

# ================= FUNCIONES PRINCIPALES =================

def crear_senal_reinicio():
    """📌 Crea un archivo de señal para indicar que el bot debe reiniciarse."""
    try:
        os.makedirs(os.path.dirname(REBOOT_SIGNAL_FILE), exist_ok=True)
        with open(REBOOT_SIGNAL_FILE, 'w') as f:
            f.write("auto_reboot\n")
            f.flush()
            os.fsync(f.fileno())
        logger.info("✅ Señal de reinicio automático creada en: " + REBOOT_SIGNAL_FILE)
        return True
    except Exception as e:
        logger.error(f"❌ Error creando señal: {e}")
        return False

def detener_bot():
    """🛑 Detiene el bot usando SIGTERM."""
    logger.info("🛑 Deteniendo el bot...")
    crear_senal_reinicio()
    time.sleep(1)
    try:
        os.kill(os.getpid(), signal.SIGTERM)
    except Exception as e:
        logger.error(f"❌ Error enviando SIGTERM: {e}")
        sys.exit(42)

async def enviar_broadcast(context: ContextTypes.DEFAULT_TYPE, mensaje: str):
    """Envía un mensaje a TODOS los usuarios registrados."""
    try:
        data = load_json(USUARIOS_GLOBAL_FILE, {})
        usuarios = list(data.keys())
        exito = 0
        for uid_str in usuarios:
            try:
                uid = int(uid_str)
                await context.bot.send_message(chat_id=uid, text=mensaje, parse_mode="HTML")
                exito += 1
                await asyncio.sleep(0.05)
            except Exception as e:
                logger.warning(f"No se pudo enviar a {uid_str}: {e}")
        logger.info(f"Broadcast enviado a {exito} usuarios de {len(usuarios)}")
        return exito
    except Exception as e:
        logger.error(f"❌ Error en broadcast: {e}")
        return 0

async def auto_reboot_task(context: ContextTypes.DEFAULT_TYPE):
    """
    🔄 Tarea programada: reinicio automático cada 24h 30min.
    - Activa mantenimiento temporal durante el conteo.
    - Envía avisos en momentos clave (60, 30, 10, 5, 3, 2, 1 segundos).
    - Crea señal de reinicio y detiene el bot.
    """
    logger.info("🔄 INICIANDO REINICIO AUTOMÁTICO (24h 30min)...")
    logger.warning("⚠️ EL BOT SE REINICIARÁ EN 60 SEGUNDOS")
    
    # Activar mantenimiento temporal
    activar_mantenimiento_temporal()
    logger.info("🔧 Mantenimiento temporal activado para el reinicio")
    
    try:
        tiempo_total = TIEMPO_TOTAL_REINICIO  # 60 segundos
        
        # Mensaje de inicio (igual que en bajar_codigo pero adaptado)
        texto_inicio = (
            f"🔄 <b>REINICIO PROGRAMADO DEL SERVIDOR</b>\n\n"
            f"⏳ El servidor se reiniciará automáticamente en <b>{tiempo_total} segundos</b>.\n"
            f"🔄 Se reiniciará automáticamente cuando termine.\n\n"
            f"📌 Serás desconectado en breve. Vuelve a iniciar sesión después del reinicio.\n"
            f"🔒 No se perderán datos."
        )
        await enviar_broadcast(context, texto_inicio)
        logger.info("📨 Aviso de inicio (60 segundos) enviado")

        for i in range(tiempo_total - 1, -1, -1):  # 🔥 CORREGIDO: empieza en 59 para no repetir 60
            if i in AVISOS:
                if i == 30:
                    texto = (
                        f"🌀 ━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 🌀\n"
                        f"⏱️ <b>30 segundos</b> para el reinicio.\n"
                        f"🌀 ━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 🌀"
                    )
                elif i == 10:
                    texto = (
                        f"🌀 ━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 🌀\n"
                        f"⏱️ <b>10 segundos</b> para el reinicio.\n"
                        f"🌀 ━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 🌀"
                    )
                elif i == 5:
                    texto = (
                        f"🌀 ━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 🌀\n"
                        f"⏱️ <b>5 segundos</b> para el reinicio.\n"
                        f"🌀 ━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 🌀"
                    )
                elif i in (3, 2, 1):
                    texto = (
                        f"🌀 ━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 🌀\n"
                        f"⚠️ <b>¡{i} segundo{'s' if i>1 else ''}!</b>\n"
                        f"🌀 ━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 🌀"
                    )
                else:
                    # 🔥 CORREGIDO: si no coincide, saltar sin enviar mensaje
                    continue

                await enviar_broadcast(context, texto)
                logger.info(f"📨 Aviso enviado: {i} segundos restantes")

            await asyncio.sleep(1)

        # Mensaje final justo antes de reiniciar (igual que en bajar_codigo)
        mensaje_final = (
            f"🌀 ━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 🌀\n"
            f"🔄 <b>REINICIANDO EL SERVIDOR</b>\n"
            f"🌀 ━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 🌀\n\n"
            f"✅ El servidor se está reiniciando ahora.\n"
            f"⏳ Estaremos de vuelta en unos segundos.\n"
            f"🔄 Vuelve a iniciar sesión cuando termine.\n\n"
            f"🔒 Todos los datos están a salvo.\n\n"
            f"🌀 ━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 🌀"
        )
        await enviar_broadcast(context, mensaje_final)
        logger.info("📨 Mensaje final de reinicio enviado")

        # Crear señal y salir
        logger.info("🔄 Creando señal de reinicio...")
        crear_senal_reinicio()
        await asyncio.sleep(2)
        detener_bot()

    except Exception as e:
        logger.error(f"❌ Error en auto_reboot_task: {e}")
        crear_senal_reinicio()
        time.sleep(1)
        sys.exit(42)

async def programar_auto_reboot(application):
    """
    📅 Programa el reinicio cada 24h 30min.
    ✅ Guarda la hora de inicio para que el contador se reinicie al iniciar el bot.
    """
    global INICIO_REINICIO
    
    try:
        job_queue = application.job_queue
        if job_queue is None:
            logger.error("❌ JobQueue no disponible.")
            return

        # ✅ REINICIAR EL CONTADOR CADA VEZ QUE EL BOT SE INICIA
        INICIO_REINICIO = datetime.now()

        job_queue.run_repeating(
            auto_reboot_task,
            interval=INTERVALO_REINICIO_SEGUNDOS,
            first=INTERVALO_REINICIO_SEGUNDOS,
            name="auto_reboot"
        )

        proxima = INICIO_REINICIO + timedelta(seconds=INTERVALO_REINICIO_SEGUNDOS)
        logger.info(f"✅ REINICIO AUTOMÁTICO PROGRAMADO CADA {INTERVALO_REINICIO_SEGUNDOS} SEGUNDOS (24h 30min)")
        logger.info(f"📅 Próximo reinicio: {proxima.strftime('%Y-%m-%d %H:%M:%S')}")
        logger.info(f"⏱️ Conteo regresivo de {TIEMPO_TOTAL_REINICIO} segundos")
        logger.warning(f"⚠️ REINICIO CADA {INTERVALO_REINICIO_SEGUNDOS}s (24h 30min)")

    except Exception as e:
        logger.error(f"❌ Error programando auto-reboot: {e}")

# ================= FUNCIONES AUXILIARES =================

async def auto_reboot_test(context: ContextTypes.DEFAULT_TYPE):
    """🧪 Prueba inmediata (para depuración)."""
    logger.info("🧪 EJECUTANDO REINICIO DE PRUEBA")
    await auto_reboot_task(context)

def verificar_senal():
    """🔍 Verifica si existe la señal de reinicio."""
    if os.path.exists(REBOOT_SIGNAL_FILE):
        try:
            with open(REBOOT_SIGNAL_FILE, 'r') as f:
                contenido = f.read().strip()
            logger.info(f"📌 Señal encontrada: {contenido}")
            return True
        except:
            return False
    else:
        logger.info("📌 No hay señal de reinicio")
        return False
