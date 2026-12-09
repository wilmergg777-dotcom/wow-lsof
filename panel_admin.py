#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
🛠️ PANEL DE ADMINISTRADOR
- Solo visible para administradores globales
- Gestion de universos, usuarios, mantenimiento, etc.
- Sistema completo de regalos: Naves, Defensas, Investigaciones, Edificios, Monedas
- 🟦 2 botones por columna en panel principal (excepto reinicio y volver)
- 🔧 Mantenimiento dentro de GESTIONAR UNIVERSOS
- 📰 Gestion de noticias integrada
- 👥 Roles: DESARROLLADOR y SOPORTE
- 🎫 Gestion de tickets integrada
- 🔨 Gestion de baneos integrada
- 🏦 Gestion del banco central integrada
- 📢 Envio de anuncios multi-universo integrada
- 🔄 REINICIO REMOTO DEL SERVIDOR (solo desarrollador)
- 🐞 GESTION DE REPORTES DE BUGS
- 📊 RESUMENES RAPIDOS (tickets, retiros, inversiones, reportes) en parte superior
- ⏱️ TIEMPO RESTANTE PARA AUTO-REINICIO (24h 30m)
- 🔙 Boton VOLVER al final, solo
- 🔄 Boton REINICIAR SERVIDOR solo, antes de VOLVER
- 💰 Nuevo boton "💰 Estado del banco" para emparejar con Administrar banco
- ─── Lineas de separacion con exactamente 21 guiones
- 🌌 ADMINISTRACION DE GALAXIAS (activar/desactivar, reiniciar)
- ⚙️ Menú de sistema (información del servidor)
- 🎰 ADMINISTRACION DE RIFAS (crear, cancelar, historial) - visible para todos los admins
- 🛠️ GESTION DE MODULOS (activar/desactivar botones por universo) - solo desarrolladores
- ⚔️ MÓDULOS DE BATALLA (activar/desactivar misiones y simulador) - solo desarrolladores
- 🔑 RESETEO DE CONTRASEÑAS (usuarios y propia) - visible para todos los admins (movido al panel principal)
- 📤 SUBIR CÓDIGO A GITHUB - solo desarrolladores
- 📥 BAJAR CÓDIGO DE GITHUB - solo desarrolladores
- 💾 RESPALDAR BD AHORA - solo desarrolladores
- 🐛 CORREGIDO: contador de retiros ahora filtra por estado "pendiente"
- 🐛 CORREGIDO: agregado contador de inversiones pendientes en el resumen
- 🐛 CORREGIDO: al activar módulo de batalla, el botón VOLVER redirige a módulos de batalla
📸 TODOS LOS MENÚS CON IMAGEN (panel_admin.jpg)
🔧 SEPARADORES UNIFICADOS (20 caracteres)
🔒 FIX: admin_resetear_contrasena_ejecutar usa split("_")[3] (antes [2] rompía el reset)
🔒 FIX: admin_enviar_anuncio usa enviar_menu_con_foto (antes edit_message_text crasheaba con foto)
🔒 FIX: admin_editar_universo_pedir_nombre usa enviar_menu_con_foto (mismo bug)
🔒 FIX: admin_resetear_contrasena_pagina ya no duplica safe_answer
"""

import logging
import random
import string
import secrets
import os
import json
import sys
import time
import asyncio
from typing import Optional
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, ConversationHandler, CommandHandler, MessageHandler, filters, CallbackQueryHandler
from telegram.error import BadRequest

# Importaciones de admin_usuarios
from admin_usuarios import (
    admin_gestionar_admins_menu,
    admin_lista_usuarios,
    admin_pendientes_handler,
    obtener_rol_usuario,
    es_desarrollador
)

# ========== IMPORTAR SISTEMA DE GALAXIAS ==========
from galaxia import (
    obtener_estado_galaxia,
    activar_galaxia,
    desactivar_galaxia,
    reiniciar_galaxia
)

# ========== IMPORTAR GESTIÓN DE MÓDULOS ==========
from modulos_config import cargar_config, toggle_modulo, MODULOS_DISPONIBLES

# ========== IMPORTAR DATABASE Y CONFIG ==========
from database import get_current_universo
from config import VERSION, UNIVERSOS_DIR

# ========== IMPORTAR SISTEMA DE AUTENTICACIÓN ==========
from auth_system import (
    obtener_usuario_global,
    guardar_usuario_global,
    es_admin_global,
    hash_password,
    obtener_universos,
    guardar_universo,
    inicializar_universo_si_no_existe,
    obtener_universo,
    USUARIOS_GLOBAL_FILE,
    enviar_menu_con_foto   # 🔥 NUEVA IMPORTACIÓN
)

# ========== IMPORTAR SISTEMA DE SINCRONIZACIÓN CON GITHUB ==========
from sync_manager import (
    admin_push_code,
    admin_pull_code,
    admin_recibir_mensaje_pull,
    admin_backup_db
)

# ========== IMPORTAR MANTENIMIENTO ==========
from mantenimiento import (
    activar_mantenimiento_temporal,
    desactivar_mantenimiento_temporal
)

# ========== IMPORTAR BANCO (NUEVA ESTRUCTURA) ==========
from banco_principal import (
    obtener_fondo_global,
    obtener_pendientes,
    menu_banco_principal
)

# ===== FUNCIÓN PARA OBTENER TODOS LOS USUARIOS =====
def obtener_todos_usuarios(universo_id=None):
    """
    Obtiene todos los usuarios registrados en el sistema global.
    Si se pasa universo_id, filtra los usuarios que tienen cuenta en ese universo.
    """
    from database import load_json
    data = load_json("usuarios_global.json", {})
    usuarios = []
    for uid_str, info in data.items():
        try:
            uid = int(uid_str)
        except:
            continue
        username = info.get("username", f"Usuario_{uid}")
        if universo_id is not None:
            universos = info.get("universos", [])
            if universo_id not in universos:
                continue
        usuarios.append({"id": uid, "username": username, "telegram_id": uid})
    return usuarios

logger = logging.getLogger(__name__)

# Estados para ConversationHandler
ESTADO_RESETEAR_MI_CONTRASENA = 50
ESTADO_BUSCAR_USUARIO = 51
ESTADO_EDITAR_UNIVERSO = 70

# ===== LISTA DE MÓDULOS DE BATALLA (para redirección) =====
MODULOS_BATALLA = [
    "mision_ataque",
    "mision_transporte",
    "mision_expedicion",
    "mision_espionaje",
    "mision_recoleccion",
    "mision_extracion_mo",
    "simulador_batalla"
]

# ===== FUNCIONES AUXILIARES =====
async def fallback_volver_panel_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    return ConversationHandler.END

async def fallback_cancelar_conversacion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if query:
        await safe_answer(query)
        texto = "❌ Operación cancelada."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER AL PANEL ADMIN", callback_data="panel_admin")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")
    return ConversationHandler.END

async def safe_answer(query, text=None, show_alert=False):
    if not query:
        return False
    try:
        await query.answer(text, show_alert=show_alert)
        return True
    except BadRequest as e:
        error_str = str(e)
        if "Query is too old" in error_str or "query id is invalid" in error_str:
            logger.warning(f"⚠️ Query expirado, ignorando...")
            return False
        else:
            logger.error(f"❌ Error al responder query: {e}")
            return False
    except Exception as e:
        logger.error(f"❌ Error inesperado al responder query: {e}")
        return False

# ===== BROADCAST A TODOS LOS USUARIOS =====
async def enviar_broadcast(context: ContextTypes.DEFAULT_TYPE, mensaje: str):
    """
    Envía un mensaje a TODOS los usuarios registrados en usuarios_global.json.
    """
    try:
        from database import load_json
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

# ===== CONTADORES (CORREGIDO) =====
async def obtener_contadores():
    tickets_pendientes = 0
    retiros_pendientes = 0
    inversiones_pendientes = 0
    reportes_pendientes = 0

    try:
        from tickets import obtener_tickets_pendientes
        tickets_pendientes = len(obtener_tickets_pendientes())
    except (ImportError, AttributeError) as e:
        logger.debug(f"No se pudo obtener tickets: {e}")

    try:
        universo_id = get_current_universo()
        pendientes = obtener_pendientes(universo_id)
        # 🔥 CORREGIDO: Filtrar retiros por estado "pendiente"
        retiros_pendientes = len([r for r in pendientes.get("retiros", []) if r.get("estado") == "pendiente"])
        # 🔥 NUEVO: Contar inversiones pendientes (estados relevantes)
        inversiones_pendientes = len([
            r for r in pendientes.get("registros", [])
            if r.get("estado") in ["pendiente", "en_proceso", "esperando_foto", "foto_enviada"]
        ])
    except (ImportError, AttributeError) as e:
        logger.debug(f"No se pudo obtener pendientes: {e}")

    try:
        from reportes_bugs import listar_reportes
        reportes_pendientes = len(listar_reportes(estado="pendiente"))
    except (ImportError, AttributeError) as e:
        logger.debug(f"No se pudo obtener reportes: {e}")

    return tickets_pendientes, retiros_pendientes, inversiones_pendientes, reportes_pendientes

# ===== ESTADO DEL BANCO =====
async def mostrar_estado_banco(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    try:
        universo_id = get_current_universo()
        fondo = obtener_fondo_global(universo_id)
        tasa = fondo.get("tasa_conversion_war", 10)
        visible = fondo.get("fondo_visible", 0)
        reserva = fondo.get("fondo_reserva", 0)
        texto = (
            f"🌀 ──────────────── 🌀\n"
            f"💰 <b>ESTADO DEL BANCO</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 Universo: {universo_id}\n\n"
            f"💎 Fondo visible: {visible:,} NXT-20\n"
            f"🔒 Fondo reserva: {reserva:,} NXT-20\n"
            f"💎 Fondo total: {visible + reserva:,} NXT-20\n"
            f"⚙️ Tasa conversion: 1 WAR = {tasa} NXT-20\n\n"
            f"📈 Comisiones acumuladas: {fondo.get('estadisticas', {}).get('comisiones_acumuladas', 0):,} NXT-20\n"
            f"🌀 ──────────────── 🌀"
        )
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")
    except Exception as e:
        logger.error(f"Error mostrando estado del banco: {e}")
        texto = "❌ Error al obtener estado del banco."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")

# ================= 🛠️ PANEL DE ADMINISTRADOR PRINCIPAL =================
async def panel_admin_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    
    user_id = query.from_user.id
    
    if not es_admin_global(user_id):
        texto = "⛔ No tienes permisos de administrador."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")
        return
    
    rol = obtener_rol_usuario(user_id)
    es_dev = (rol == "desarrollador" or user_id == 7470037078)
    
    if es_dev:
        rol_texto = "👨‍💻 DESARROLLADOR"
    else:
        rol_texto = "🛠️ SOPORTE"
    
    tickets_pend, retiros_pend, inversiones_pend, reportes_pend = await obtener_contadores()
    
    if tickets_pend > 0 or retiros_pend > 0 or inversiones_pend > 0 or reportes_pend > 0:
        resumen_texto = (
            f"\n📊 <b>RESUMENES RAPIDOS</b>\n"
            f"───────────────────────────────\n"
            f"🎫 <b>TICKETS PENDIENTES:</b> {tickets_pend}\n"
            f"📥 <b>RETIROS BANCO PENDIENTES:</b> {retiros_pend}\n"
            f"📥 <b>INVERSIONES PENDIENTES:</b> {inversiones_pend}\n"
            f"🐞 <b>REPORTES BUG PENDIENTES:</b> {reportes_pend}\n"
            f"───────────────────────────────\n"
        )
    else:
        resumen_texto = (
            f"\n✅ <b>TODO AL DIA</b>\n"
            f"───────────────────────────────\n"
            f"No hay pendientes.\n"
            f"───────────────────────────────\n"
        )
    
    tiempo_texto = ""
    try:
        from auto_reboot import obtener_tiempo_restante, obtener_fecha_proximo_reinicio
        segundos = obtener_tiempo_restante()
        if segundos > 0:
            horas = segundos // 3600
            minutos = (segundos % 3600) // 60
            seg = segundos % 60
            fecha = obtener_fecha_proximo_reinicio()
            tiempo_texto = (
                f"───────────────────────────────\n"
                f"📅 <b>Próximo reinicio:</b> {fecha}\n"
                f"⏳ <b>Faltan:</b> {horas}h {minutos}m {seg}s\n"
                f"───────────────────────────────\n"
            )
        else:
            tiempo_texto = (
                f"───────────────────────────────\n"
                f"🔄 <b>El bot se reiniciará en cualquier momento.</b>\n"
                f"───────────────────────────────\n"
            )
    except Exception as e:
        logger.warning(f"⚠️ No se pudo obtener tiempo de reinicio: {e}")
        tiempo_texto = (
            f"───────────────────────────────\n"
            f"⏱️ <b>Tiempo de reinicio no disponible.</b>\n"
            f"───────────────────────────────\n"
        )
    
    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"🛠️ <b>PANEL DE ADMINISTRADOR</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"👤 <b>{rol_texto}</b>\n"
        f"{resumen_texto}"
        f"{tiempo_texto}"
        f"📋 <b>OPCIONES DISPONIBLES:</b>\n"
        f"───────────────────────────────\n\n"
        f"🌀 ──────────────── 🌀"
    )
    
    keyboard = []
    
    if es_dev:
        keyboard.append([
            InlineKeyboardButton("👥 LISTA DE USUARIOS", callback_data="admin_lista_usuarios"),
            InlineKeyboardButton("👑 GESTIONAR ADMINS", callback_data="admin_gestionar_admins")
        ])
    else:
        keyboard.append([
            InlineKeyboardButton("👥 LISTA DE USUARIOS", callback_data="admin_lista_usuarios")
        ])
    
    keyboard.append([
        InlineKeyboardButton("📊 ESTADISTICAS GLOBALES", callback_data="admin_estadisticas")
    ])
    
    keyboard.append([
        InlineKeyboardButton("🎁 REGALOS", callback_data="admin_regalos_menu")
    ])
    
    keyboard.append([
        InlineKeyboardButton("📢 ENVIAR ANUNCIO GLOBAL", callback_data="admin_enviar_anuncio")
    ])
    
    keyboard.append([
        InlineKeyboardButton("📰 GESTIONAR NOTICIAS", callback_data="admin_noticias")
    ])
    
    keyboard.append([
        InlineKeyboardButton("🐞 GESTIONAR REPORTES", callback_data="reporte_admin_panel"),
        InlineKeyboardButton("🎫 GESTIONAR TICKETS", callback_data="admin_tickets")
    ])
    
    keyboard.append([
        InlineKeyboardButton("🏦 ADMINISTRAR BANCO", callback_data="menu_banco"),
        InlineKeyboardButton("💰 ESTADO DEL BANCO", callback_data="banco_estado")
    ])
    
    keyboard.append([
        InlineKeyboardButton("🎰 ADMIN RIFA", callback_data="admin_rifa_panel")
    ])
    
    # ===== 🆕 NUEVO: ADMINISTRACIÓN DE GUERRA =====
    keyboard.append([
        InlineKeyboardButton("⚔️ GESTIÓN DE GUERRA", callback_data="admin_guerra_panel")
    ])
    
    if es_dev:
        keyboard.append([
            InlineKeyboardButton("🔨 GESTIONAR BANEOS", callback_data="admin_baneos"),
            InlineKeyboardButton("⚙️ SISTEMA", callback_data="admin_sistema_menu")
        ])
    else:
        keyboard.append([
            InlineKeyboardButton("🔨 GESTIONAR BANEOS", callback_data="admin_baneos")
        ])
    
    keyboard.append([
        InlineKeyboardButton("🔑 RESETEAR CONTRASEÑA DE USUARIO", callback_data="admin_resetear_contrasena")
    ])
    
    keyboard.append([
        InlineKeyboardButton("🔑 RESETEAR MI CONTRASEÑA", callback_data="admin_resetear_mi_contrasena")
    ])
    
    keyboard.append([
        InlineKeyboardButton("◀️ VOLVER AL MENU PRINCIPAL", callback_data="menu_principal")
    ])
    
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/panel_admin.jpg")

# ================= 🎁 SUBMENU DE REGALOS =================
async def admin_regalos_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    
    user_id = query.from_user.id
    
    if not es_admin_global(user_id):
        texto = "❌ No tienes permisos."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")
        return
    
    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"🎁 <b>PANEL DE REGALOS Y MEJORAS</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"📋 <b>¿Que deseas administrar?</b>\n"
        f"───────────────────────────────\n\n"
        f"🏗️ <b>EDIFICIOS Y MINAS</b>\n"
        f"   • Modificar niveles de edificios\n"
        f"   • Afecta produccion y requisitos\n\n"
        f"🚀 <b>FLOTA</b>\n"
        f"   • Regalar naves a usuarios\n"
        f"   • Naves de combate y civiles\n\n"
        f"🛡️ <b>DEFENSAS</b>\n"
        f"   • Regalar defensas a usuarios\n"
        f"   • Escudos, cañones y misiles\n\n"
        f"🔬 <b>INVESTIGACIONES</b>\n"
        f"   • Mejorar niveles de tecnologia\n"
        f"   • Bonificaciones permanentes\n\n"
        f"⏳ <b>RECURSOS</b>\n"
        f"   • Metal, Cristal, Deuterio\n"
        f"   • NXT-20 y Energia\n\n"
        f"🪙 <b>MONEDAS ESPECIALES</b>\n"
        f"   • NXT-20 (afecta al banco o no)\n"
        f"   • Materia Oscura (recurso sin fondo)\n"
        f"───────────────────────────────\n\n"
        f"🌀 ──────────────── 🌀"
    )
    
    keyboard = [
        [
            InlineKeyboardButton("🏗️ MODIFICAR NIVELES", callback_data="admin_regalar_edificio"),
            InlineKeyboardButton("🚀 REGALAR NAVES", callback_data="admin_regalar_flota")
        ],
        [
            InlineKeyboardButton("🛡️ REGALAR DEFENSAS", callback_data="admin_regalar_defensa"),
            InlineKeyboardButton("🔬 MEJORAR INVESTIGACION", callback_data="admin_regalar_investigacion")
        ],
        [
            InlineKeyboardButton("⏳ REGALAR RECURSOS", callback_data="admin_regalar_recursos"),
            InlineKeyboardButton("🪙 REGALAR MONEDAS", callback_data="admin_regalar_monedas")
        ],
        [
            InlineKeyboardButton("◀️ VOLVER AL PANEL", callback_data="panel_admin")
        ]
    ]
    
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/panel_admin.jpg")

# ================= 🔧 GESTIÓN DE MÓDULOS (GENERAL) =================
async def admin_modulos_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    
    user_id = query.from_user.id
    if not es_desarrollador(user_id):
        texto = "❌ No tienes permisos."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")
        return
    
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
    config = cargar_config(universo_id)
    
    texto = (
        f"🌀 ──────────────── 🌀\n"
        f"🛠️ <b>GESTIÓN DE MÓDULOS (GENERALES)</b>\n"
        f"🌀 ──────────────── 🌀\n"
        f"🌌 Universo: {universo_id}\n\n"
        f"Selecciona un módulo para activar/desactivar:\n\n"
        f"<i>Los módulos de batalla están en la sección '⚔️ MÓDULOS DE BATALLA'</i>\n\n"
    )
    
    keyboard = []
    for callback, nombre in MODULOS_DISPONIBLES.items():
        if callback in MODULOS_BATALLA:
            continue
        estado = "✅ ACTIVADO" if config.get(callback, False) else "❌ DESACTIVADO"
        keyboard.append([
            InlineKeyboardButton(
                f"{nombre} - {estado}",
                callback_data=f"admin_modulo_toggle_{callback}"
            )
        ])
    
    keyboard.append([InlineKeyboardButton("◀️ VOLVER AL SISTEMA", callback_data="admin_sistema_menu")])
    
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")

# ================= ⚔️ MÓDULOS DE BATALLA =================
async def admin_modulos_batalla(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    
    user_id = query.from_user.id
    if not es_desarrollador(user_id):
        texto = "❌ No tienes permisos."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")
        return
    
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
    config = cargar_config(universo_id)
    
    modulos_batalla = {
        "mision_ataque": "⚔️ ATAQUE",
        "mision_transporte": "📦 TRANSPORTE",
        "mision_expedicion": "🚀 EXPEDICIÓN",
        "mision_espionaje": "🔍 ESPIONAJE",
        "mision_recoleccion": "🗑️ RECOLECCIÓN",
        "mision_extracion_mo": "🌑 EXTRACCIÓN MO",
        "simulador_batalla": "🪤 SIMULADOR DE BATALLA",
    }
    
    texto = (
        f"🌀 ──────────────── 🌀\n"
        f"⚔️ <b>MÓDULOS DE BATALLA</b>\n"
        f"🌀 ──────────────── 🌀\n"
        f"🌌 Universo: {universo_id}\n\n"
        f"Selecciona un módulo para activar/desactivar:\n\n"
        f"📌 <i>Cuando un módulo está desactivado,\n"
        f"los jugadores verán el botón con candado 🔒</i>\n\n"
    )
    
    keyboard = []
    for callback, nombre in modulos_batalla.items():
        estado = "✅ ACTIVADO" if config.get(callback, False) else "❌ DESACTIVADO"
        keyboard.append([
            InlineKeyboardButton(
                f"{nombre} - {estado}",
                callback_data=f"admin_modulo_toggle_{callback}"
            )
        ])
    
    keyboard.append([InlineKeyboardButton("◀️ VOLVER AL SISTEMA", callback_data="admin_sistema_menu")])
    
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")

# ================= 🔄 TOGGLE DE MÓDULO (CORREGIDO CON REDIRECCIÓN) =================
async def admin_modulo_toggle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    
    user_id = query.from_user.id
    if not es_desarrollador(user_id):
        texto = "❌ No tienes permisos."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")
        return
    
    data = query.data
    callback = data.replace("admin_modulo_toggle_", "")
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
    
    nuevo_estado = toggle_modulo(callback, universo_id)
    estado_texto = "✅ ACTIVADO" if nuevo_estado else "❌ DESACTIVADO"
    
    # 🔥 DETECTAR SI ES MÓDULO DE BATALLA PARA REDIRIGIR AL MENÚ CORRECTO
    if callback in MODULOS_BATALLA:
        destino = "admin_modulos_batalla"
    else:
        destino = "admin_modulos_panel"
    
    texto = f"✅ Módulo '{MODULOS_DISPONIBLES.get(callback, callback)}' ahora está {estado_texto}"
    keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data=destino)]]
    
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")

# ===== FUNCIÓN AUXILIAR PARA OBTENER UN UNIVERSO DIRECTAMENTE =====
def obtener_universo_directo(universo_id: int) -> Optional[dict]:
    universo_path = os.path.join(UNIVERSOS_DIR, f"universo_{universo_id}")
    config_file = os.path.join(universo_path, "config_universo.json")
    
    if not os.path.exists(config_file):
        logger.warning(f"⚠️ Archivo {config_file} no encontrado. Creando con valores por defecto.")
        try:
            os.makedirs(universo_path, exist_ok=True)
            config = {
                "id": universo_id,
                "nombre": f"Universo {universo_id}",
                "activo": True,
                "estado": "activo",
                "fecha_creacion": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            logger.info(f"✅ Archivo config_universo.json creado para universo {universo_id}")
        except Exception as e:
            logger.error(f"❌ Error creando config_universo.json: {e}")
            return None
    
    try:
        with open(config_file, 'r', encoding='utf-8') as f:
            config = json.load(f)
        return {
            "id": universo_id,
            "nombre": config.get("nombre", f"Universo {universo_id}"),
            "activo": config.get("activo", True),
            "estado": config.get("estado", "activo"),
        }
    except Exception as e:
        logger.error(f"❌ Error leyendo config_universo.json: {e}")
        return None

# ================= 🌍 GESTIONAR UNIVERSOS =================
async def admin_universos_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    
    user_id = query.from_user.id
    if not es_admin_global(user_id):
        texto = "❌ No tienes permisos."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")
        return
    
    universos = obtener_universos()
    if not universos:
        logger.info("🌍 No hay universos. Creando/recuperando el universo 1.")
        try:
            inicializar_universo_si_no_existe(1, "Universo Primigenio")
            universos = obtener_universos()
            if not universos:
                universo_directo = obtener_universo_directo(1)
                if universo_directo:
                    universos = [universo_directo]
        except Exception as e:
            logger.error(f"❌ Error creando universo por defecto: {e}")
    
    if not universos:
        texto = "❌ No se pudo obtener ningún universo."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")
        return
    
    texto = (
        f"🌀 ──────────────── 🌀\n"
        f"🌍 <b>GESTIÓN DE UNIVERSOS</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"📋 <b>Opciones disponibles:</b>\n\n"
        f"🌀 ──────────────── 🌀"
    )
    
    keyboard = [
        [
            InlineKeyboardButton("➕ CREAR UNIVERSO", callback_data="admin_crear_universo"),
            InlineKeyboardButton("✏️ EDITAR NOMBRE", callback_data="admin_editar_universo")
        ],
        [
            InlineKeyboardButton("🔄 ACTIVAR/DESACTIVAR", callback_data="admin_toggle_universo"),
            InlineKeyboardButton("🌍 MANTENIMIENTO POR UNIVERSO", callback_data="admin_mantenimiento")
        ],
        [
            InlineKeyboardButton("◀️ VOLVER AL SISTEMA", callback_data="admin_sistema_menu")
        ]
    ]
    
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")

# ================= 🔧 MANTENIMIENTO GLOBAL =================
async def admin_mantenimiento_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    
    user_id = query.from_user.id
    if not es_admin_global(user_id):
        texto = "❌ No tienes permisos."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")
        return
    
    from mantenimiento import menu_mantenimiento_admin
    return await menu_mantenimiento_admin(update, context)

# ================= 👥 GESTION DE USUARIOS =================
async def admin_usuarios_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    from admin_usuarios import admin_lista_usuarios
    return await admin_lista_usuarios(update, context)

# ================= 👑 GESTION DE ADMINS =================
async def admin_gestionar_admins_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    user_id = query.from_user.id
    if not es_desarrollador(user_id):
        texto = (
            f"⛔ <b>ACCESO DENEGADO</b>\n\nSolo los <b>DESARROLLADORES</b> pueden gestionar administradores."
        )
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")
        return
    return await admin_gestionar_admins_menu(update, context)

# ================= 📊 ESTADISTICAS GLOBALES =================
async def admin_estadisticas_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    user_id = query.from_user.id
    if not es_admin_global(user_id):
        texto = "❌ No tienes permisos."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")
        return
    
    from auth_system import obtener_universos
    universos = obtener_universos()
    total_usuarios = sum(u.get("poblacion", 0) for u in universos)
    
    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"📊 <b>ESTADISTICAS GLOBALES</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"🌍 Universos: {len(universos)}\n"
        f"👥 Usuarios totales: {total_usuarios}\n\n"
        f"🌀 ──────────────── 🌀"
    )
    keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")]]
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/panel_admin.jpg")

# ================= 🌌 ADMINISTRACION DE GALAXIAS =================
async def admin_galaxias_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    user_id = query.from_user.id
    if not es_admin_global(user_id):
        texto = "❌ No tienes permisos."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")
        return
    
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
    
    texto = (
        f"🌀 ──────────────── 🌀\n"
        f"🌌 ADMINISTRACION DE GALAXIAS\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"🌌 Universo: {universo_id}\n"
        f"📋 Estado actual de las galaxias:\n\n"
    )
    keyboard = []
    
    for g in range(1, 10):
        estado = obtener_estado_galaxia(g, universo_id)
        activo = estado["activa"]
        nombre = estado["nombre"]
        ocupados = estado["sistemas_ocupados"]
        icono = "✅" if activo else "❌"
        texto += f"{icono} <b>{nombre}</b> (ID: {g}) - Sistemas ocupados: {ocupados}\n"
        boton_texto = "🔴 DESACTIVAR" if activo else "🟢 ACTIVAR"
        keyboard.append([InlineKeyboardButton(f"{boton_texto} GALAXIA {g}", callback_data=f"admin_galaxia_toggle_{g}")])
    
    keyboard.append([InlineKeyboardButton("🔄 REINICIAR GALAXIA (borrar todo)", callback_data="admin_galaxia_reiniciar")])
    keyboard.append([InlineKeyboardButton("◀️ VOLVER AL SISTEMA", callback_data="admin_sistema_menu")])
    
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")

async def admin_galaxia_toggle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    user_id = query.from_user.id
    if not es_admin_global(user_id):
        texto = "❌ No tienes permisos."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")
        return
    
    galaxia_id = int(query.data.split("_")[3])
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
    
    estado = obtener_estado_galaxia(galaxia_id, universo_id)
    if estado["activa"]:
        desactivar_galaxia(galaxia_id, universo_id)
        mensaje = f"✅ Galaxia {galaxia_id} desactivada correctamente."
    else:
        activar_galaxia(galaxia_id, universo_id)
        mensaje = f"✅ Galaxia {galaxia_id} activada correctamente."
    
    keyboard = [[InlineKeyboardButton("◀️ VOLVER A GALAXIAS", callback_data="admin_galaxias")]]
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/panel_admin.jpg")

async def admin_galaxia_reiniciar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    user_id = query.from_user.id
    if not es_admin_global(user_id):
        texto = "❌ No tienes permisos."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")
        return
    
    texto = (
        "⚠️ <b>¿Estas seguro de reiniciar todas las galaxias?</b>\n\n"
        "Esta accion eliminara TODOS los planetas y ocupaciones.\n"
        "Solo la Galaxia 1 quedara activa.\n"
        "Esta operacion no se puede deshacer.\n\n"
        "¿Continuar?"
    )
    keyboard = [
        [InlineKeyboardButton("✅ SI, REINICIAR", callback_data="admin_galaxia_reiniciar_confirmar")],
        [InlineKeyboardButton("❌ CANCELAR", callback_data="admin_galaxias")]
    ]
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")

async def admin_galaxia_reiniciar_confirmar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    user_id = query.from_user.id
    if not es_admin_global(user_id):
        texto = "❌ No tienes permisos."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")
        return
    
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
    reiniciar_galaxia(universo_id)
    
    texto = (
        "✅ Todas las galaxias han sido reiniciadas correctamente.\n"
        "Solo la Galaxia 1 esta activa y sin ocupacion."
    )
    keyboard = [[InlineKeyboardButton("◀️ VOLVER A GALAXIAS", callback_data="admin_galaxias")]]
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")

# ================= 🆕 CREAR NUEVO UNIVERSO =================
async def admin_crear_universo_inicio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    user_id = query.from_user.id
    
    if not es_admin_global(user_id):
        texto = "❌ No tienes permisos."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")
        return ConversationHandler.END
    
    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"➕ <b>CREAR NUEVO UNIVERSO</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"Escribe el <b>nombre</b> del nuevo universo.\n\n"
        f"Ejemplo: <i>Universo Alfa</i>\n\n"
        f"<i>Escribe /cancelar para cancelar.</i>\n\n"
        f"🌀 ──────────────── 🌀"
    )
    keyboard = [[InlineKeyboardButton("◀️ CANCELAR", callback_data="admin_cancelar_crear_universo")]]
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/panel_admin.jpg")
    return 60

async def admin_crear_universo_recibir_nombre(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    nombre = update.message.text.strip()
    
    if not nombre:
        await update.message.reply_text("❌ El nombre no puede estar vacío.")
        return 60
    
    if not es_admin_global(user_id):
        await update.message.reply_text("❌ No tienes permisos.")
        return ConversationHandler.END
    
    try:
        universos = obtener_universos()
        if universos:
            max_id = max(u.get("id", 0) for u in universos)
            nuevo_id = max_id + 1
        else:
            nuevo_id = 1
        
        exito = inicializar_universo_si_no_existe(nuevo_id, nombre)
        if not exito:
            await update.message.reply_text("❌ Error al crear el universo.")
            return ConversationHandler.END
        
        from galaxia import inicializar_galaxias_universo
        inicializar_galaxias_universo(nuevo_id)
        logger.info(f"🌌 Galaxias inicializadas para universo {nuevo_id}")
        
        mensaje_exito = (
            f"🌀 ──────────────── 🌀\n"
            f"✅ <b>UNIVERSO CREADO EXITOSAMENTE</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 <b>Nombre:</b> {nombre}\n"
            f"🆔 <b>ID:</b> {nuevo_id}\n"
            f"🌀 ──────────────── 🌀"
        )
        keyboard = [[InlineKeyboardButton("◀️ VOLVER AL SISTEMA", callback_data="admin_sistema_menu")]]
        await update.message.reply_text(
            text=mensaje_exito,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="HTML"
        )
        return ConversationHandler.END
        
    except Exception as e:
        logger.error(f"❌ Error creando universo: {e}")
        await update.message.reply_text(f"❌ Error: {str(e)}")
        return ConversationHandler.END

async def admin_crear_universo_cancelar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if query:
        await safe_answer(query)
        texto = "❌ Creación cancelada."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_sistema_menu")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")
    else:
        await update.message.reply_text("❌ Creación cancelada.")
    return ConversationHandler.END

# ================= 🔄 ACTIVAR/DESACTIVAR UNIVERSO =================
async def admin_toggle_universo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    user_id = query.from_user.id
    if not es_admin_global(user_id):
        texto = "❌ No tienes permisos."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")
        return
    
    universos = obtener_universos()
    if not universos:
        texto = "❌ No hay universos."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")
        return
    
    texto = (
        f"🌀 ──────────────── 🌀\n"
        f"🔄 <b>ACTIVAR / DESACTIVAR UNIVERSO</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"Selecciona un universo para cambiar su estado:\n\n"
    )
    keyboard = []
    for u in universos:
        uid = u.get("id")
        nombre = u.get("nombre", f"Universo {uid}")
        activo = u.get("activo", True)
        estado = u.get("estado", "activo")
        if not activo:
            estado_icono = "❌ DESACTIVADO"
        elif estado == "mantenimiento":
            estado_icono = "🔧 MANTENIMIENTO"
        else:
            estado_icono = "✅ ACTIVO"
        keyboard.append([
            InlineKeyboardButton(
                f"{nombre} (ID:{uid}) - {estado_icono}",
                callback_data=f"admin_toggle_universo_ejecutar_{uid}"
            )
        ])
    keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="admin_sistema_menu")])
    
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")

async def admin_toggle_universo_ejecutar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    user_id = query.from_user.id
    if not es_admin_global(user_id):
        texto = "❌ No tienes permisos."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")
        return
    
    try:
        # 🔧 CORRECCIÓN: El callback es "admin_toggle_universo_ejecutar_1", usamos índice [4]
        universo_id = int(query.data.split("_")[4])
    except (IndexError, ValueError) as e:
        logger.error(f"❌ Error parseando universo_id: {e} - data: {query.data}")
        texto = "❌ Error al identificar el universo."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_toggle_universo")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")
        return
    
    universos = obtener_universos()
    universo = next((u for u in universos if u.get("id") == universo_id), None)
    if not universo:
        texto = "❌ Universo no encontrado."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_toggle_universo")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")
        return
    
    activo = universo.get("activo", True)
    nuevo_activo = not activo
    nuevo_estado = "activo" if nuevo_activo else "inactivo"
    mensaje_cambio = "✅ Activado" if nuevo_activo else "❌ Desactivado"
    
    try:
        exito = guardar_universo(universo_id, {
            "activo": nuevo_activo,
            "estado": nuevo_estado
        })
        
        if not exito:
            texto = f"❌ Error al guardar el cambio para el universo {universo_id}. Verifica permisos."
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_toggle_universo")]]
            await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")
            return
        
        logger.info(f"🔄 Estado del universo {universo_id} cambiado a activo={nuevo_activo}")
        
        texto = (
            f"✅ <b>Cambio de estado realizado</b>\n\n"
            f"🌌 {universo.get('nombre', f'ID {universo_id}')}\n"
            f"📌 {mensaje_cambio}\n"
            f"🔹 Nuevo estado: {'✅ Activo' if nuevo_activo else '❌ Inactivo'}"
        )
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_toggle_universo")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")
    except Exception as e:
        logger.error(f"❌ Error guardando estado: {e}")
        texto = f"❌ Error inesperado: {str(e)}"
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_toggle_universo")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")

# ================= 🌍 MANTENIMIENTO POR UNIVERSO (USANDO mantenimiento.py) =================
async def admin_universo_mantenimiento(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Muestra lista de universos para poner en mantenimiento usando el sistema de mantenimiento.py"""
    query = update.callback_query
    await safe_answer(query)
    user_id = query.from_user.id
    if not es_admin_global(user_id):
        texto = "❌ No tienes permisos."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")
        return
    
    from mantenimiento import obtener_universos_en_mantenimiento
    
    universos = obtener_universos()
    if not universos:
        texto = "❌ No hay universos."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")
        return
    
    universos_mantenimiento = obtener_universos_en_mantenimiento()
    
    texto = (
        f"🌀 ──────────────── 🌀\n"
        f"🔧 <b>MANTENIMIENTO POR UNIVERSO</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"Selecciona el universo que deseas poner en mantenimiento:\n"
        f"(Solo universos <b>activos</b> pueden ser puestos en mantenimiento)\n\n"
    )
    keyboard = []
    hay_universos_activos = False
    
    for u in universos:
        uid = u.get("id")
        nombre = u.get("nombre", f"Universo {uid}")
        activo = u.get("activo", True)
        
        if not activo:
            continue
        hay_universos_activos = True
        
        if uid in universos_mantenimiento:
            texto += f"🔧 <b>{nombre}</b> (ID:{uid}) - YA EN MANTENIMIENTO\n"
        else:
            keyboard.append([InlineKeyboardButton(
                f"🔧 {nombre} (ID:{uid})",
                callback_data=f"admin_mantenimiento_universo_{uid}"
            )])
    
    if not hay_universos_activos:
        texto += "\n<i>No hay universos activos disponibles.</i>\n"
    
    keyboard.append([InlineKeyboardButton("🌍 PANEL DE MANTENIMIENTO", callback_data="admin_mantenimiento")])
    keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="admin_universos")])
    
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")

async def admin_universo_mantenimiento_ejecutar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Ejecuta el cambio de estado a mantenimiento usando mantenimiento.py"""
    query = update.callback_query
    await safe_answer(query)
    user_id = query.from_user.id
    if not es_admin_global(user_id):
        texto = "❌ No tienes permisos."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")
        return
    
    try:
        universo_id = int(query.data.split("_")[3])
    except (IndexError, ValueError) as e:
        logger.error(f"❌ Error parseando universo_id: {e} - data: {query.data}")
        texto = "❌ Error al identificar el universo."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_universos")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")
        return
    
    universos = obtener_universos()
    universo = next((u for u in universos if u.get("id") == universo_id), None)
    if not universo:
        texto = "❌ Universo no encontrado."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_universos")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")
        return
    
    # Verificar que esté activo
    if not universo.get("activo", True):
        texto = f"❌ El universo '{universo['nombre']}' está inactivo. No se puede poner en mantenimiento."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_universos")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")
        return
    
    # Verificar que no esté ya en mantenimiento
    from mantenimiento import obtener_universos_en_mantenimiento
    if universo_id in obtener_universos_en_mantenimiento():
        texto = f"ℹ️ El universo '{universo['nombre']}' ya está en mantenimiento."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_universos")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")
        return
    
    try:
        from mantenimiento import activar_mantenimiento_universo
        exito = activar_mantenimiento_universo(universo_id, user_id)
        
        if not exito:
            texto = f"❌ Error al activar el mantenimiento para el universo {universo_id}."
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_universos")]]
            await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")
            return
        
        logger.info(f"🔧 Universo {universo_id} puesto en mantenimiento por usuario {user_id} (usando mantenimiento.py)")
        
        texto = (
            f"🔧 <b>Universo en mantenimiento</b>\n\n"
            f"🌌 <b>{universo['nombre']}</b> (ID:{universo_id})\n"
            f"📌 Los usuarios <b>NO</b> podrán acceder hasta que se reactive.\n"
            f"🔹 El universo sigue visible para administradores.\n\n"
            f"🔄 Para reactivar, usa la opción 'ACTIVAR/DESACTIVAR' o el panel de mantenimiento."
        )
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_universos")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")
    except Exception as e:
        logger.error(f"❌ Error poniendo universo en mantenimiento: {e}")
        texto = f"❌ Error inesperado: {str(e)}"
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_universos")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")

# ================= ✏️ EDITAR NOMBRE DE UNIVERSO =================
async def admin_editar_universo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    if not es_admin_global(query.from_user.id):
        texto = "❌ No tienes permisos."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")
        return
    
    universos = obtener_universos()
    if not universos:
        universo_directo = obtener_universo_directo(1)
        if universo_directo:
            universos = [universo_directo]
        else:
            texto = "❌ No hay universos disponibles."
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")]]
            await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")
            return
    
    texto = (
        f"🌀 ──────────────── 🌀\n"
        f"✏️ <b>EDITAR NOMBRE DE UNIVERSO</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"Selecciona el universo que deseas renombrar:\n\n"
    )
    keyboard = []
    for u in universos:
        estado = "✅ Activo" if u.get("activo", True) else "❌ Inactivo"
        if u.get("estado") == "mantenimiento":
            estado = "🔧 Mantenimiento"
        texto += f"• {u['nombre']} (ID: {u['id']}) - {estado}\n"
        keyboard.append([InlineKeyboardButton(
            f"✏️ {u['nombre']} (ID:{u['id']})",
            callback_data=f"admin_editar_universo_nombre_{u['id']}"
        )])
    keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="admin_universos")])
    
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")

async def admin_editar_universo_pedir_nombre(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    if not es_admin_global(query.from_user.id):
        texto = "❌ No tienes permisos."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")
        return
    
    universo_id = int(query.data.split("_")[4])
    context.user_data['admin_editar_universo_id'] = universo_id
    
    # 🔒 FIX: usar enviar_menu_con_foto en lugar de edit_message_text (el mensaje actual tiene foto)
    await enviar_menu_con_foto(
        update,
        f"🌀 ──────────────── 🌀\n"
        f"✏️ <b>EDITAR NOMBRE</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"Escribe el <b>NUEVO NOMBRE</b> para el universo ID {universo_id}:\n\n"
        f"<i>Escribe /cancelar para volver</i>\n\n"
        f"🌀 ──────────────── 🌀",
        [[InlineKeyboardButton("◀️ CANCELAR", callback_data="admin_editar_universo_cancelar")]],
        "HTML",
        imagen="themas/panel_admin.jpg"
    )
    return ESTADO_EDITAR_UNIVERSO

async def admin_editar_universo_recibir_nombre(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if not es_admin_global(user_id):
        await update.message.reply_text("❌ No tienes permisos.")
        return ConversationHandler.END
    
    nuevo_nombre = update.message.text.strip()
    if len(nuevo_nombre) < 3:
        await update.message.reply_text("❌ El nombre debe tener al menos 3 caracteres.")
        return ESTADO_EDITAR_UNIVERSO
    
    universo_id = context.user_data.get('admin_editar_universo_id')
    if not universo_id:
        await update.message.reply_text("❌ No se encontró el universo.")
        return ConversationHandler.END
    
    universo = obtener_universo(universo_id)
    if not universo:
        universo = obtener_universo_directo(universo_id)
        if not universo:
            await update.message.reply_text("❌ Universo no encontrado.")
            return ConversationHandler.END
    
    exito = guardar_universo(universo_id, {"nombre": nuevo_nombre})
    if exito:
        texto = f"✅ <b>Nombre actualizado</b>\n\n📌 {nuevo_nombre}\n🆔 ID: {universo_id}"
        keyboard = [[InlineKeyboardButton("◀️ VOLVER A UNIVERSOS", callback_data="admin_universos")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")
    else:
        texto = "❌ Error al guardar el nombre."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER A UNIVERSOS", callback_data="admin_universos")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")
    
    context.user_data.pop('admin_editar_universo_id', None)
    return ConversationHandler.END

async def admin_editar_universo_cancelar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.callback_query:
        await safe_answer(update.callback_query)
        texto = "❌ Edición cancelada."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER A UNIVERSOS", callback_data="admin_universos")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")
    else:
        await update.message.reply_text(
            "❌ Edición cancelada.",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("◀️ VOLVER", callback_data="admin_universos")
            ]])
        )
    return ConversationHandler.END

# ================= 🔑 RESETEO DE CONTRASEÑAS =================

async def _render_reset_contrasena_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Render interno del menú de reset de contraseña (sin safe_answer).
    Usado tanto por el handler público como por el paginador."""
    user_id = update.callback_query.from_user.id if update.callback_query else update.effective_user.id
    
    usuarios = obtener_todos_usuarios()
    if not usuarios:
        texto = "❌ No hay usuarios registrados."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")
        return
    
    # Paginación: 10 usuarios por página
    page = context.user_data.get('reset_pass_page', 0)
    total_pages = (len(usuarios) - 1) // 10 + 1
    if page >= total_pages:
        page = total_pages - 1
    if page < 0:
        page = 0
    context.user_data['reset_pass_page'] = page
    start = page * 10
    end = min(start + 10, len(usuarios))
    usuarios_pagina = usuarios[start:end]
    
    texto = f"🔑 <b>RESETEAR CONTRASEÑA</b>\n\nPágina {page+1}/{total_pages}\nSelecciona un usuario:\n\n"
    keyboard = []
    for u in usuarios_pagina:
        keyboard.append([
            InlineKeyboardButton(
                f"{u['username']} (ID: {u['id']})",
                callback_data=f"admin_resetear_pass_{u['id']}"
            )
        ])
    # Botones de paginación
    nav = []
    if page > 0:
        nav.append(InlineKeyboardButton("◀️ ANTERIOR", callback_data="admin_resetear_contrasena_page_anterior"))
    if page < total_pages - 1:
        nav.append(InlineKeyboardButton("SIGUIENTE ▶️", callback_data="admin_resetear_contrasena_page_siguiente"))
    if nav:
        keyboard.append(nav)
    keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")])
    
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")


async def admin_resetear_contrasena_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Muestra lista de usuarios para resetear contraseña (paginado)"""
    query = update.callback_query
    await safe_answer(query)
    user_id = query.from_user.id
    if not es_admin_global(user_id):
        texto = "❌ No tienes permisos."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")
        return
    
    await _render_reset_contrasena_menu(update, context)


async def admin_resetear_contrasena_pagina(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Cambia de página en el listado de usuarios"""
    query = update.callback_query
    await safe_answer(query)
    direccion = query.data.split("_")[-1]  # 'anterior' o 'siguiente'
    current = context.user_data.get('reset_pass_page', 0)
    if direccion == "anterior":
        current -= 1
    else:
        current += 1
    context.user_data['reset_pass_page'] = max(0, current)
    # 🔒 FIX: llamar directamente al render interno para evitar doble safe_answer
    await _render_reset_contrasena_menu(update, context)


async def admin_resetear_contrasena_ejecutar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Ejecuta el reseteo de la contraseña para el usuario seleccionado"""
    query = update.callback_query
    await safe_answer(query)
    user_id = query.from_user.id
    if not es_admin_global(user_id):
        texto = "❌ No tienes permisos."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")
        return
    
    # 🔒 FIX: el callback es "admin_resetear_pass_XXX" → split("_") → ['admin','resetear','pass','XXX'] → índice [3]
    try:
        target_id = int(query.data.split("_")[3])
    except (IndexError, ValueError):
        texto = "❌ Error al seleccionar usuario."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_resetear_contrasena")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")
        return
    
    from database import load_json, save_json
    data = load_json("usuarios_global.json", {})
    uid_str = str(target_id)
    if uid_str not in data:
        texto = "❌ Usuario no encontrado."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_resetear_contrasena")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")
        return
    
    nueva = ''.join(secrets.choice(string.ascii_letters + string.digits) for _ in range(12))
    data[uid_str]["password"] = hash_password(nueva)
    save_json("usuarios_global.json", data)
    
    texto = (
        f"✅ Contraseña de <b>{data[uid_str].get('username', f'ID {target_id}')}</b> reseteada.\n\n"
        f"📌 Nueva contraseña:\n<code>{nueva}</code>\n\n"
        f"⚠️ Envía esta contraseña al usuario."
    )
    keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_resetear_contrasena")]]
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")


async def admin_resetear_mi_contrasena(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    user_id = query.from_user.id
    if not es_admin_global(user_id):
        texto = "❌ No tienes permisos."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")
        return
    
    nueva = ''.join(secrets.choice(string.ascii_letters + string.digits) for _ in range(12))
    from database import load_json, save_json
    data = load_json("usuarios_global.json", {})
    uid_str = str(user_id)
    if uid_str in data:
        data[uid_str]["password"] = hash_password(nueva)
        save_json("usuarios_global.json", data)
        texto = (
            f"✅ Tu nueva contraseña es:\n\n<code>{nueva}</code>\n\n"
            f"⚠️ Guárdala en un lugar seguro."
        )
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")
    else:
        texto = "❌ Usuario no encontrado."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")

# ================= 🛠️ MENÚ DE SISTEMA =================
async def admin_sistema_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    user_id = query.from_user.id
    if not es_desarrollador(user_id):
        texto = "❌ No tienes permisos."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")
        return
    
    texto = (
        f"🌀 ──────────────── 🌀\n"
        f"⚙️ <b>MENÚ DE SISTEMA</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"📌 <b>Opciones avanzadas:</b>\n"
        f"───────────────────────────────\n"
        f"🌌 <b>Gestión de universos</b>\n"
        f"🌌 <b>Administrar galaxias</b>\n"
        f"🛠️ <b>Gestión de módulos</b>\n"
        f"⚔️ <b>Módulos de batalla</b>\n"
        f"📤 <b>Subir código a GitHub</b>\n"
        f"📥 <b>Bajar código de GitHub</b>\n"
        f"💾 <b>Respaldo BD ahora</b>\n"
        f"🔄 <b>Reiniciar servidor</b>\n"
        f"───────────────────────────────\n\n"
        f"🌀 ──────────────── 🌀"
    )
    
    keyboard = [
        [InlineKeyboardButton("🌌 GESTIONAR UNIVERSOS", callback_data="admin_universos")],
        [InlineKeyboardButton("🌌 ADMINISTRAR GALAXIAS", callback_data="admin_galaxias")],
        [InlineKeyboardButton("🛠️ GESTIONAR MÓDULOS", callback_data="admin_modulos")],
        [InlineKeyboardButton("⚔️ MÓDULOS DE BATALLA", callback_data="admin_modulos_batalla")],
        [InlineKeyboardButton("📤 SUBIR CÓDIGO A GITHUB", callback_data="admin_push_code")],
        [InlineKeyboardButton("📥 BAJAR CÓDIGO DE GITHUB", callback_data="admin_pull_code")],
        [InlineKeyboardButton("💾 RESPALDAR BD AHORA", callback_data="admin_backup_db")],
        [InlineKeyboardButton("🔄 REINICIAR SERVIDOR", callback_data="admin_reiniciar_servidor")],
        [InlineKeyboardButton("◀️ VOLVER AL PANEL", callback_data="panel_admin")]
    ]
    
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")

# ================= 🔄 REINICIAR SERVIDOR (VERSIÓN 60 SEGUNDOS) =================
async def admin_reiniciar_servidor(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Reinicia el servidor manualmente con conteo regresivo de 60 segundos,
    avisos a todos los usuarios, activación de mantenimiento temporal,
    y reinicio real usando os.execv.
    """
    query = update.callback_query
    await safe_answer(query, text="🔄 Iniciando reinicio del servidor...", show_alert=True)

    user_id = query.from_user.id
    if not es_desarrollador(user_id):
        texto = "❌ No tienes permisos."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")
        return

    # Activar mantenimiento temporal
    activar_mantenimiento_temporal()
    logger.info("🔧 Mantenimiento temporal activado para reinicio manual")

    # Mensaje de inicio (broadcast)
    mensaje_inicio = (
        f"🔄 <b>REINICIO MANUAL DEL SERVIDOR</b>\n\n"
        f"⏳ El servidor se reiniciará en <b>60 segundos</b>.\n"
        f"🔄 Guarda tu progreso y prepárate.\n"
        f"📌 Serás desconectado brevemente. Vuelve a iniciar sesión después del reinicio.\n"
        f"🔒 No se perderán datos."
    )
    await enviar_broadcast(context, mensaje_inicio)

    # Conteo regresivo de 60 segundos con avisos en momentos clave
    for i in range(60, -1, -1):
        if i in (60, 30, 10, 5, 3, 2, 1):
            if i == 60:
                # Ya se envió el mensaje de inicio, no repetir
                continue
            elif i == 30:
                texto = (
                    f"🌀 ──────────────── 🌀\n"
                    f"⏱️ <b>30 segundos</b> para el reinicio.\n"
                    f"🌀 ──────────────── 🌀"
                )
            elif i == 10:
                texto = (
                    f"🌀 ──────────────── 🌀\n"
                    f"⏱️ <b>10 segundos</b> para el reinicio.\n"
                    f"🌀 ──────────────── 🌀"
                )
            elif i == 5:
                texto = (
                    f"🌀 ──────────────── 🌀\n"
                    f"⏱️ <b>5 segundos</b> para el reinicio.\n"
                    f"🌀 ──────────────── 🌀"
                )
            elif i in (3, 2, 1):
                texto = (
                    f"🌀 ──────────────── 🌀\n"
                    f"⚠️ <b>¡{i} segundo{'s' if i>1 else ''}!</b>\n"
                    f"🌀 ──────────────── 🌀"
                )
            else:
                continue

            await enviar_broadcast(context, texto)

        await asyncio.sleep(1)

    # Mensaje final justo antes de reiniciar
    mensaje_final = (
        f"🌀 ──────────────── 🌀\n"
        f"🔄 <b>REINICIANDO EL SERVIDOR</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"✅ El servidor se está reiniciando ahora.\n"
        f"⏳ Estaremos de vuelta en unos segundos.\n"
        f"🔄 Vuelve a iniciar sesión cuando termine.\n\n"
        f"🔒 Todos los datos están a salvo.\n\n"
        f"🌀 ──────────────── 🌀"
    )
    await enviar_broadcast(context, mensaje_final)

    # Esperar un momento para que los mensajes se envíen
    await asyncio.sleep(2)

    # Desactivar mantenimiento temporal (ya no será necesario porque el bot se reinicia)
    desactivar_mantenimiento_temporal()

    # Ejecutar reinicio real reemplazando el proceso actual
    logger.info("🔄 Ejecutando reinicio con os.execv...")
    try:
        script = sys.argv[0]
        if not os.path.exists(script):
            script = sys.executable
        os.execv(script, [script] + sys.argv[1:])
    except Exception as e:
        logger.error(f"❌ Error al reiniciar con os.execv: {e}")
        sys.exit(0)

# ================= 🔄 ALIAS PARA COMPATIBILIDAD CON CALLBACK_HANDLER =================
async def reboot_server(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Alias de admin_reiniciar_servidor para mantener compatibilidad con callback_handler.
    """
    return await admin_reiniciar_servidor(update, context)
    

# ================= 📢 ENVIAR ANUNCIO =================
async def admin_enviar_anuncio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    user_id = query.from_user.id
    if not es_admin_global(user_id):
        texto = "❌ No tienes permisos."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/panel_admin.jpg")
        return
    
    # 🔒 FIX: usar enviar_menu_con_foto en lugar de edit_message_text (el mensaje actual tiene foto)
    await enviar_menu_con_foto(
        update,
        "📢 <b>ENVIAR ANUNCIO GLOBAL</b>\n\n"
        "Envía el mensaje que deseas transmitir a todos los usuarios.\n"
        "Responde a este mensaje con el texto del anuncio.\n\n"
        "Para cancelar, escribe /cancelar",
        [[InlineKeyboardButton("◀️ CANCELAR", callback_data="panel_admin")]],
        "HTML",
        imagen="themas/panel_admin.jpg"
    )
    context.user_data['esperando_anuncio'] = True
    return ConversationHandler.END

async def recibir_anuncio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.user_data.get('esperando_anuncio'):
        mensaje = update.message.text
        if mensaje.lower() == "/cancelar":
            await update.message.reply_text("❌ Anuncio cancelado.")
            context.user_data.pop('esperando_anuncio', None)
            return
        
        from database import load_json
        usuarios = load_json("usuarios_global.json", {})
        count = 0
        for uid_str in usuarios:
            try:
                await context.bot.send_message(
                    chat_id=int(uid_str),
                    text=f"📢 <b>ANUNCIO GLOBAL</b>\n\n{mensaje}",
                    parse_mode="HTML"
                )
                count += 1
            except:
                pass
        await update.message.reply_text(f"✅ Anuncio enviado a {count} usuarios.")
        context.user_data.pop('esperando_anuncio', None)

# ================= 🔌 CONVERSATION HANDLERS =================
def obtener_conversation_handler_editar_universo():
    """Devuelve el ConversationHandler para editar nombre de universo"""
    conv = ConversationHandler(
        entry_points=[
            CallbackQueryHandler(admin_editar_universo_pedir_nombre, pattern="^admin_editar_universo_nombre_")
        ],
        states={
            ESTADO_EDITAR_UNIVERSO: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, admin_editar_universo_recibir_nombre),
                CommandHandler("cancelar", admin_editar_universo_cancelar),
                CallbackQueryHandler(admin_editar_universo_cancelar, pattern="^admin_editar_universo_cancelar$"),
            ]
        },
        fallbacks=[
            CommandHandler("cancelar", admin_editar_universo_cancelar),
            CallbackQueryHandler(admin_editar_universo_cancelar, pattern="^admin_editar_universo_cancelar$"),
        ],
        name="editar_universo",
        persistent=False
    )
    return conv

def obtener_conversation_handler_crear_universo():
    """Devuelve el ConversationHandler para crear universo"""
    conv = ConversationHandler(
        entry_points=[
            CallbackQueryHandler(admin_crear_universo_inicio, pattern="^admin_crear_universo$")
        ],
        states={
            60: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, admin_crear_universo_recibir_nombre),
                CommandHandler("cancelar", admin_crear_universo_cancelar),
            ]
        },
        fallbacks=[
            CommandHandler("cancelar", admin_crear_universo_cancelar),
            CallbackQueryHandler(admin_crear_universo_cancelar, pattern="^admin_cancelar_crear_universo$"),
        ],
        name="crear_universo",
        persistent=False
    )
    return conv

# ================= 🔧 CONVERSATION HANDLER PARA PULL =================
def obtener_conversation_handler_pull_mensaje():
    """
    Devuelve el ConversationHandler para recibir el mensaje de novedades al bajar código.
    """
    from sync_manager import admin_recibir_mensaje_pull, admin_cancelar_pull
    conv = ConversationHandler(
        entry_points=[],  # El entry point es admin_pull_code (callback), ya registrado
        states={
            50: [  # Estado definido en admin_pull_code
                MessageHandler(filters.TEXT & ~filters.COMMAND, admin_recibir_mensaje_pull),
                CommandHandler("cancelar", admin_cancelar_pull),
            ]
        },
        fallbacks=[
            CommandHandler("cancelar", admin_cancelar_pull),
        ],
        name="pull_mensaje",
        persistent=False,
        allow_reentry=True
    )
    return conv

def obtener_conversation_handler_resetear_contrasena():
    """
    Devuelve None porque el flujo de reseteo de contraseña propia se maneja con callbacks.
    """
    return None

def obtener_conversation_handler_resetear_usuario():
    """
    Devuelve None porque el flujo de reseteo de contraseña de otro usuario se maneja con callbacks.
    """
    return None

# ================= EXPORTAR =================
__all__ = [
    'panel_admin_menu',
    'admin_universos_handler',
    'admin_usuarios_handler',
    'admin_gestionar_admins_handler',
    'admin_regalos_menu',
    'admin_mantenimiento_handler',
    'admin_estadisticas_handler',
    'admin_sistema_menu',
    'admin_galaxias_menu',
    'admin_galaxia_toggle',
    'admin_galaxia_reiniciar',
    'admin_galaxia_reiniciar_confirmar',
    'mostrar_estado_banco',
    'admin_modulos_panel',
    'admin_modulo_toggle',
    'admin_modulos_batalla',
    'admin_resetear_contrasena_menu',
    'admin_resetear_contrasena_pagina',
    'admin_resetear_contrasena_ejecutar',
    'admin_resetear_mi_contrasena',
    'admin_reiniciar_servidor',
    'reboot_server',  # alias para compatibilidad
    'admin_crear_universo_inicio',
    'admin_crear_universo_recibir_nombre',
    'admin_crear_universo_cancelar',
    'admin_toggle_universo',
    'admin_toggle_universo_ejecutar',
    'admin_universo_mantenimiento',
    'admin_universo_mantenimiento_ejecutar',
    'admin_editar_universo',
    'admin_editar_universo_pedir_nombre',
    'admin_editar_universo_recibir_nombre',
    'admin_editar_universo_cancelar',
    'obtener_conversation_handler_editar_universo',
    'obtener_conversation_handler_crear_universo',
    'obtener_conversation_handler_pull_mensaje',
    'obtener_conversation_handler_resetear_contrasena',
    'obtener_conversation_handler_resetear_usuario',
    'admin_enviar_anuncio',
    'recibir_anuncio',
    'admin_tickets',
    'admin_baneos',
    'menu_banco',
    'admin_noticias',
    'reporte_admin_panel',
    'admin_rifa_panel',
]
