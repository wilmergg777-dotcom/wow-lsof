#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
💰 REGALAR NXT-20 Y MATERIA OSCURA - admin_monedas.py (MULTI-UNIVERSO)
Funciones para regalar monedas especiales a usuarios en universos especificos
✅ SELECCION DE UNIVERSO antes de regalar (usando auth_system.obtener_universos)
✅ NXT-20: BOTON para elegir si afecta al fondo del banco (por universo)
✅ Materia Oscura: Recurso especial sin fondo
✅ LISTA PAGINADA DE USUARIOS (10 por pagina)
✅ BUSQUEDA POR NOMBRE para encontrar usuarios rapido

🏦 SISTEMA DE BANCO (por universo):
   - Cuando un admin regala NXT-20 con "AFECTAR AL BANCO":
     • 70% → Se SUMA al fondo visible del universo
     • 30% → Se SUMA a la reserva del banco del universo
     • El banco AUMENTA su fondo total (dinero nuevo en el sistema)
   - Cuando NO afecta al banco: solo se suma al usuario en ese universo
📸 MODIFICADO: Todos los menús muestran imagen loging.jpg
🔧 CORREGIDO: Separadores ajustados a 20 caracteres
🔧 CORREGIDO: edit_message_text sobre mensaje con foto → ahora detecta y usa edit_message_caption
"""

import os
from pathlib import Path
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, ConversationHandler, MessageHandler, filters, CallbackQueryHandler, CommandHandler

from log_config import setup_module_logger
logger = setup_module_logger(__name__)

from login import AuthSystem, requiere_admin, ADMIN_USER_ID
from database import load_json, save_json, set_current_universo, get_current_universo, clear_current_universo
from utils import abreviar_numero
from auth_system import obtener_universos, enviar_menu_con_foto

# ========== RUTA DE LA IMAGEN ==========
BASE_DIR = Path(__file__).resolve().parent
IMAGEN_LOGING = os.path.join(BASE_DIR, "themas", "loging.jpg")

# ================= CONSTANTES =================
DATA_DIR = "data"
UNIVERSOS_DIR = os.path.join(DATA_DIR, "universos")
RECURSOS_FILE = "recursos.json"
BANCO_FILE = "bancort.json"
TRANSACCIONES_FILE = "transacciones_bancort.json"

# Porcentajes del banco
PORCENTAJE_VISIBLE = 70   # 70% para jugadores
PORCENTAJE_RESERVA = 30   # 30% reserva del banco

# Paginacion
USUARIOS_POR_PAGINA = 10

# Estados para ConversationHandler
SELECCIONAR_UNIVERSO, SELECCIONANDO_USUARIO, INGRESANDO_CANTIDAD, CONFIRMAR_OPERACION, ESPERANDO_BUSQUEDA = range(4, 9)

# Tipos de moneda
TIPOS_MONEDA = {
    "nxt20": {
        "nombre": "NXT-20",
        "icono": "🪙",
        "archivo": RECURSOS_FILE,
        "campo": "nxt20",
        "banco": True,
        "descripcion": "Moneda del banco - 70% visible, 30% reserva"
    },
    "materia_oscura": {
        "nombre": "Materia Oscura",
        "icono": "🌑",
        "archivo": RECURSOS_FILE,
        "campo": "materia_oscura",
        "banco": False,
        "descripcion": "Recurso especial sin fondo"
    }
}

# ================= FUNCIONES AUXILIARES =================

def obtener_universos_activos() -> list:
    """🌌 Obtiene lista de universos activos usando auth_system"""
    universos = obtener_universos()
    return [u for u in universos if u.get("activo", True)]

def obtener_lista_usuarios_por_universo(universo_id: int) -> list:
    """👥 Obtiene lista de usuarios registrados en un universo especifico"""
    usuarios_data = load_json("usuarios.json", {}, universo_id=universo_id)
    resultado = []
    
    for uid_str, data in usuarios_data.items():
        uid = int(uid_str)
        username = data.get("username", f"Usuario {uid}")
        resultado.append((uid, username))
    
    return resultado

def obtener_todos_usuarios_por_universo(universo_id: int) -> list:
    """👥 Obtiene lista de IDs de usuarios registrados en un universo especifico"""
    usuarios_data = load_json("usuarios.json", {}, universo_id=universo_id)
    return [int(uid) for uid in usuarios_data.keys()]

def obtener_username_display(user_id: int) -> str:
    """Obtiene username formateado para mostrar"""
    username = AuthSystem.obtener_username(user_id)
    if not username or username == f"@{user_id}":
        return f"Usuario {user_id}"
    return username

def obtener_fondo_banco(universo_id: int = None) -> dict:
    """💰 Obtiene el fondo global del banco para el universo especificado"""
    if universo_id is None:
        universo_id = get_current_universo()
    
    fondo = load_json(BANCO_FILE, {
        "fondo_visible": 0,
        "fondo_reserva": 0,
        "fondo_total": 0,
        "porcentaje_visible": PORCENTAJE_VISIBLE,
        "porcentaje_reserva": PORCENTAJE_RESERVA,
        "estadisticas": {
            "total_registrado_ars": 0,
            "total_registrado_nxt20": 0,
            "total_retirado_nxt20": 0,
            "comisiones_acumuladas": 0,
            "total_regalado_admin": 0,
            "total_visible_regalado": 0,
            "total_reserva_regalado": 0
        }
    }, universo_id=universo_id)
    return fondo

def guardar_fondo_banco(fondo: dict, universo_id: int = None) -> bool:
    """💾 Guarda el fondo del banco para el universo especificado"""
    if universo_id is None:
        universo_id = get_current_universo()
    return save_json(BANCO_FILE, fondo, universo_id=universo_id)

def registrar_transaccion(tipo: str, admin_id: int, user_id: int, cantidad: int, universo_id: int, afecta_banco: bool = False):
    """📝 Registra una transaccion de regalo de moneda en el universo"""
    try:
        transacciones = load_json(TRANSACCIONES_FILE, {"transacciones": []}, universo_id=universo_id)
        
        transaccion = {
            "id": f"regalo_{int(datetime.now().timestamp())}",
            "tipo": "regalo_admin",
            "moneda": tipo,
            "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "admin": admin_id,
            "admin_username": AuthSystem.obtener_username(admin_id),
            "usuario": user_id,
            "username": AuthSystem.obtener_username(user_id) if user_id else "TODOS",
            "cantidad": cantidad,
            "universo_id": universo_id,
            "afecta_banco": afecta_banco,
            "visible": int(cantidad * PORCENTAJE_VISIBLE / 100) if afecta_banco and tipo == "nxt20" else 0,
            "reserva": cantidad - int(cantidad * PORCENTAJE_VISIBLE / 100) if afecta_banco and tipo == "nxt20" else 0
        }
        
        transacciones["transacciones"].insert(0, transaccion)
        
        if len(transacciones["transacciones"]) > 1000:
            transacciones["transacciones"] = transacciones["transacciones"][:1000]
        
        save_json(TRANSACCIONES_FILE, transacciones, universo_id=universo_id)
    except Exception as e:
        logger.error(f"❌ Error registrando transaccion: {e}")

def buscar_usuarios_por_nombre(usuarios: list, termino: str) -> list:
    """🔍 Busca usuarios por nombre (insensible a mayusculas)"""
    termino = termino.lower().strip()
    resultados = []
    for uid, nombre in usuarios:
        if termino in nombre.lower() or termino in str(uid):
            resultados.append((uid, nombre))
    return resultados

# ================= 🌌 SELECCION DE UNIVERSO =================

@requiere_admin
async def menu_regalar_monedas(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """💰 Menu principal para regalar monedas - PRIMERO SELECCIONAR UNIVERSO"""
    query = update.callback_query
    await query.answer()
    
    universos = obtener_universos_activos()
    
    if not universos:
        await enviar_menu_con_foto(
            update,
            "❌ <b>No hay universos activos</b>\n\n"
            "Primero crea un universo en el panel de administracion global.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_admin")]],
            "HTML",
            IMAGEN_LOGING
        )
        return
    
    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"💰 <b>REGALAR MONEDAS ESPECIALES</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"🌌 <b>SELECCIONA EL UNIVERSO</b>\n\n"
        f"Selecciona a que universo quieres regalar las monedas:\n"
    )
    
    keyboard = []
    for universo in universos:
        universo_id = universo.get("id")
        nombre = universo.get("nombre", f"Universo {universo_id}")
        keyboard.append([InlineKeyboardButton(
            f"🌌 {nombre}",
            callback_data=f"admin_monedas_universo_{universo_id}"
        )])
    
    keyboard.append([InlineKeyboardButton("◀️ CANCELAR", callback_data="menu_admin")])
    
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LOGING)
    
    return SELECCIONAR_UNIVERSO

async def seleccionar_universo_monedas(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🌌 Procesa la seleccion de universo y muestra tipo de moneda"""
    query = update.callback_query
    await query.answer()
    
    data = query.data
    universo_id = int(data.split("_")[3])
    
    context.user_data['moneda_universo_id'] = universo_id
    
    # Obtener nombre del universo
    universos = obtener_universos()
    universo_info = next((u for u in universos if u.get("id") == universo_id), None)
    nombre_universo = universo_info.get("nombre", f"Universo {universo_id}") if universo_info else f"Universo {universo_id}"
    
    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"💰 <b>REGALAR MONEDAS</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"🌌 <b>Universo seleccionado:</b> {nombre_universo}\n\n"
        f"Selecciona el tipo de moneda:\n\n"
        f"🪙 <b>NXT-20</b> - Moneda del banco\n"
        f"   • 70% visible / 30% reserva (al afectar al banco)\n"
        f"   • Podras elegir si afecta al fondo\n\n"
        f"🌑 <b>Materia Oscura</b> - Recurso especial\n"
        f"   • No afecta al banco\n"
    )
    
    keyboard = [
        [
            InlineKeyboardButton("🪙 NXT-20", callback_data="admin_monedas_nxt20"),
            InlineKeyboardButton("🌑 MATERIA OSCURA", callback_data="admin_monedas_materia_oscura")
        ],
        [InlineKeyboardButton("◀️ CAMBIAR UNIVERSO", callback_data="admin_regalar_monedas")]
    ]
    
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LOGING)
    
    return SELECCIONANDO_USUARIO

# ================= SELECCIONAR TIPO DE MONEDA =================

async def seleccionar_tipo_moneda(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📝 Selecciona el tipo de moneda y muestra selector de usuarios"""
    query = update.callback_query
    await query.answer()
    
    tipo = query.data.replace("admin_monedas_", "")
    context.user_data['moneda_tipo'] = tipo
    context.user_data['moneda_config'] = TIPOS_MONEDA.get(tipo, {})
    context.user_data['busqueda_activa'] = False
    context.user_data['pagina_usuarios'] = 0
    universo_id = context.user_data.get('moneda_universo_id')
    
    if tipo == "nxt20":
        context.user_data['afecta_banco'] = False
    
    # Obtener usuarios del universo seleccionado
    usuarios = obtener_lista_usuarios_por_universo(universo_id)
    
    if not usuarios:
        universos = obtener_universos()
        universo_info = next((u for u in universos if u.get("id") == universo_id), None)
        nombre_universo = universo_info.get("nombre", f"Universo {universo_id}") if universo_info else f"Universo {universo_id}"
        
        await enviar_menu_con_foto(
            update,
            f"🌀 ──────────────── 🌀\n"
            f"❌ <b>NO HAY USUARIOS</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 {nombre_universo}\n\n"
            f"No hay usuarios registrados en este universo.\n\n"
            f"🌀 ──────────────── 🌀",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_regalar_monedas")]],
            "HTML",
            IMAGEN_LOGING
        )
        return ConversationHandler.END
    
    context.user_data['moneda_usuarios'] = usuarios
    
    return await mostrar_seleccion_usuario(update, context, pagina=0)

# ================= SELECCIONAR USUARIO (PAGINADO) =================

async def mostrar_seleccion_usuario(update: Update, context: ContextTypes.DEFAULT_TYPE, pagina: int = 0):
    """👤 Muestra lista paginada de usuarios para seleccionar"""
    query = update.callback_query
    
    universo_id = context.user_data.get('moneda_universo_id')
    usuarios = context.user_data.get('moneda_usuarios', [])
    
    if not usuarios:
        await enviar_menu_con_foto(
            update,
            "❌ <b>No hay usuarios en este universo</b>",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_regalar_monedas")]],
            "HTML",
            IMAGEN_LOGING
        )
        return ConversationHandler.END
    
    # Obtener nombre del universo
    universos = obtener_universos()
    universo_info = next((u for u in universos if u.get("id") == universo_id), None)
    nombre_universo = universo_info.get("nombre", f"Universo {universo_id}") if universo_info else f"Universo {universo_id}"
    
    # Aplicar filtro de busqueda si existe
    busqueda = context.user_data.get('busqueda_termino', '')
    if busqueda:
        usuarios = buscar_usuarios_por_nombre(usuarios, busqueda)
        if not usuarios:
            mensaje_busqueda = (
                f"🌀 ──────────────── 🌀\n"
                f"🔍 <b>BUSQUEDA SIN RESULTADOS</b>\n"
                f"🌀 ──────────────── 🌀\n\n"
                f"🌌 {nombre_universo}\n"
                f"No se encontraron usuarios con: '{busqueda}'\n\n"
                f"<i>Intenta con otro termino</i>"
            )
            keyboard = [
                [InlineKeyboardButton("🔍 NUEVA BUSQUEDA", callback_data="admin_monedas_buscar")],
                [InlineKeyboardButton("📋 VER TODOS", callback_data="admin_monedas_limpiar_busqueda")],
                [InlineKeyboardButton("◀️ CANCELAR", callback_data="menu_admin")]
            ]
            await enviar_menu_con_foto(update, mensaje_busqueda, keyboard, "HTML", IMAGEN_LOGING)
            return SELECCIONANDO_USUARIO
    
    # Calcular paginacion
    total_usuarios = len(usuarios)
    total_paginas = max(1, (total_usuarios + USUARIOS_POR_PAGINA - 1) // USUARIOS_POR_PAGINA)
    pagina = max(0, min(pagina, total_paginas - 1))
    start = pagina * USUARIOS_POR_PAGINA
    end = min(start + USUARIOS_POR_PAGINA, total_usuarios)
    usuarios_pagina = usuarios[start:end]
    
    tipo = context.user_data.get('moneda_tipo')
    config = context.user_data.get('moneda_config', {})
    
    # Construir mensaje
    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"💰 <b>REGALAR {config.get('icono', '💰')} {config.get('nombre', 'MONEDA')}</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"🌌 <b>{nombre_universo}</b>\n\n"
    )
    
    if busqueda:
        mensaje += f"🔍 <b>BUSQUEDA:</b> '{busqueda}'\n"
        mensaje += f"📊 <b>Resultados:</b> {total_usuarios} usuarios\n\n"
    
    mensaje += f"👥 <b>USUARIOS (pagina {pagina+1}/{total_paginas}):</b>\n"
    mensaje += f"────────────────────────\n"
    
    keyboard = []
    for uid, username in usuarios_pagina:
        display_name = username[:25] + ".." if len(username) > 25 else username
        keyboard.append([InlineKeyboardButton(
            f"👤 {display_name}",
            callback_data=f"admin_monedas_user_{uid}"
        )])
    
    # Botones de navegacion
    nav_buttons = []
    if pagina > 0:
        nav_buttons.append(InlineKeyboardButton("⬅️ ANTERIOR", callback_data=f"admin_monedas_page:{pagina-1}"))
    if pagina < total_paginas - 1:
        nav_buttons.append(InlineKeyboardButton("➡️ SIGUIENTE", callback_data=f"admin_monedas_page:{pagina+1}"))
    if nav_buttons:
        keyboard.append(nav_buttons)
    
    # Botones de accion
    keyboard.append([InlineKeyboardButton("🔍 BUSCAR POR NOMBRE", callback_data="admin_monedas_buscar")])
    
    if busqueda:
        keyboard.append([InlineKeyboardButton("📋 VER TODOS", callback_data="admin_monedas_limpiar_busqueda")])
    
    keyboard.append([InlineKeyboardButton("👥 REGALAR A TODOS", callback_data="admin_monedas_todos")])
    keyboard.append([InlineKeyboardButton("◀️ CANCELAR", callback_data="menu_admin")])
    
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LOGING)
    
    context.user_data['pagina_usuarios'] = pagina
    return SELECCIONANDO_USUARIO

async def cambiar_pagina_usuarios(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📄 Cambia de pagina en la lista de usuarios"""
    query = update.callback_query
    await query.answer()
    pagina = int(query.data.split(':')[1])
    return await mostrar_seleccion_usuario(update, context, pagina)

async def iniciar_busqueda_usuarios(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🔍 Inicia el proceso de busqueda por nombre"""
    query = update.callback_query
    await query.answer()
    
    universo_id = context.user_data.get('moneda_universo_id')
    universos = obtener_universos()
    universo_info = next((u for u in universos if u.get("id") == universo_id), None)
    nombre_universo = universo_info.get("nombre", f"Universo {universo_id}") if universo_info else f"Universo {universo_id}"
    
    tipo = context.user_data.get('moneda_tipo')
    config = context.user_data.get('moneda_config', {})
    
    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"🔍 <b>BUSCAR USUARIO</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"🌌 {nombre_universo}\n\n"
        f"Escribe el <b>NOMBRE</b> o <b>ID</b> del usuario que deseas buscar:\n\n"
        f"<i>Ejemplos: 'admin', '123456789', 'juan'</i>\n\n"
        f"Escribe /cancelar para cancelar.\n\n"
        f"🌀 ──────────────── 🌀"
    )
    
    keyboard = [[InlineKeyboardButton("◀️ CANCELAR", callback_data="admin_monedas_limpiar_busqueda")]]
    
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LOGING)
    
    return ESPERANDO_BUSQUEDA

async def procesar_busqueda_usuarios(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📝 Procesa el termino de busqueda"""
    termino = update.message.text.strip()
    
    if len(termino) < 2:
        await update.message.reply_text("❌ El termino de busqueda debe tener al menos 2 caracteres.")
        return ESPERANDO_BUSQUEDA
    
    context.user_data['busqueda_termino'] = termino
    context.user_data['busqueda_activa'] = True
    context.user_data['pagina_usuarios'] = 0
    
    # Simular un callback para mostrar resultados
    class FakeQuery:
        def __init__(self, message, from_user):
            self.message = message
            self.from_user = from_user
        async def answer(self):
            pass
        async def edit_message_text(self, text, reply_markup, parse_mode):
            await self.message.reply_text(text, reply_markup=reply_markup, parse_mode=parse_mode)
    
    fake_query = FakeQuery(update.message, update.message.from_user)
    return await mostrar_seleccion_usuario(fake_query, context, 0)

async def limpiar_busqueda_usuarios(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🧹 Limpia la busqueda y muestra todos los usuarios"""
    query = update.callback_query
    await query.answer()
    
    context.user_data.pop('busqueda_termino', None)
    context.user_data['busqueda_activa'] = False
    context.user_data['pagina_usuarios'] = 0
    
    return await mostrar_seleccion_usuario(update, context, 0)

# ================= SELECCIONAR USUARIO FINAL =================

async def seleccionar_usuario_moneda(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📝 Selecciona usuario y muestra pantalla de cantidad"""
    query = update.callback_query
    await query.answer()
    
    data = query.data
    
    if data == "admin_monedas_todos":
        context.user_data['moneda_todos'] = True
        texto_usuario = "A TODOS los usuarios del universo"
    else:
        user_id = int(data.split("_")[3])
        context.user_data['moneda_user'] = user_id
        context.user_data['moneda_todos'] = False
        username = AuthSystem.obtener_username(user_id)
        texto_usuario = f"@{username}"
    
    tipo = context.user_data.get('moneda_tipo')
    config = context.user_data.get('moneda_config', {})
    universo_id = context.user_data.get('moneda_universo_id')
    
    universos = obtener_universos()
    universo_info = next((u for u in universos if u.get("id") == universo_id), None)
    nombre_universo = universo_info.get("nombre", f"Universo {universo_id}") if universo_info else f"Universo {universo_id}"
    
    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"💰 <b>REGALAR {config.get('icono', '💰')} {config.get('nombre', 'MONEDA')}</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"🌌 <b>Universo:</b> {nombre_universo}\n"
        f"👤 Usuario: {texto_usuario}\n\n"
        f"📝 Escribe la <b>CANTIDAD</b> a regalar:\n"
        f"└─ <i>Ej: 1000</i>\n\n"
        f"🌀 ──────────────── 🌀"
    )
    
    keyboard = [[InlineKeyboardButton("◀️ CANCELAR", callback_data="menu_admin")]]
    
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LOGING)
    
    return INGRESANDO_CANTIDAD

# ================= INGRESAR CANTIDAD =================

async def ingresar_cantidad_moneda(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📝 Recibe la cantidad y muestra confirmacion con boton de banco"""
    try:
        cantidad = int(update.message.text.strip())
    except ValueError:
        await update.message.reply_text("❌ Por favor, ingresa un numero valido.")
        return INGRESANDO_CANTIDAD
    
    if cantidad <= 0 or cantidad > 1000000000:
        await update.message.reply_text("❌ La cantidad debe ser entre 1 y 1.000.000.000.")
        return INGRESANDO_CANTIDAD
    
    context.user_data['moneda_cantidad'] = cantidad
    tipo = context.user_data.get('moneda_tipo')
    config = context.user_data.get('moneda_config', {})
    es_todos = context.user_data.get('moneda_todos', False)
    afecta_banco = context.user_data.get('afecta_banco', False)
    universo_id = context.user_data.get('moneda_universo_id')
    
    universos = obtener_universos()
    universo_info = next((u for u in universos if u.get("id") == universo_id), None)
    nombre_universo = universo_info.get("nombre", f"Universo {universo_id}") if universo_info else f"Universo {universo_id}"
    
    texto_usuario = "A TODOS los usuarios del universo" if es_todos else "Al usuario seleccionado"
    
    if tipo == "nxt20":
        estado_banco = "✅ ACTIVADO" if afecta_banco else "❌ DESACTIVADO"
        boton_banco = "🔴 DESACTIVAR" if afecta_banco else "🟢 ACTIVAR"
        
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"💰 <b>CONFIRMAR REGALO</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 <b>Universo:</b> {nombre_universo}\n"
            f"{config.get('icono', '💰')} <b>{config.get('nombre', 'MONEDA')}</b>\n"
            f"📦 Cantidad: {abreviar_numero(cantidad)}\n"
            f"👥 {texto_usuario}\n\n"
            f"🏦 <b>AFECTAR AL BANCO:</b> {estado_banco}\n"
            f"   • ACTIVADO: 70% visible, 30% reserva (en este universo)\n"
            f"   • DESACTIVADO: Solo al usuario\n\n"
            f"¿Confirmas?"
        )
        
        keyboard = [
            [
                InlineKeyboardButton(f"{boton_banco} BANCO", callback_data="admin_monedas_toggle_banco"),
            ],
            [
                InlineKeyboardButton("✅ CONFIRMAR", callback_data="admin_monedas_confirmar"),
                InlineKeyboardButton("❌ CANCELAR", callback_data="menu_admin")
            ]
        ]
    else:
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"💰 <b>CONFIRMAR REGALO</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 <b>Universo:</b> {nombre_universo}\n"
            f"{config.get('icono', '💰')} <b>{config.get('nombre', 'MONEDA')}</b>\n"
            f"📦 Cantidad: {abreviar_numero(cantidad)}\n"
            f"👥 {texto_usuario}\n\n"
            f"¿Confirmas?"
        )
        
        keyboard = [
            [
                InlineKeyboardButton("✅ CONFIRMAR", callback_data="admin_monedas_confirmar"),
                InlineKeyboardButton("❌ CANCELAR", callback_data="menu_admin")
            ]
        ]
    
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LOGING)
    
    return CONFIRMAR_OPERACION

# ================= TOGGLE BANCO =================

async def toggle_afecta_banco(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🔄 Activa/Desactiva si el NXT-20 afecta al banco"""
    query = update.callback_query
    await query.answer()
    
    estado_actual = context.user_data.get('afecta_banco', False)
    context.user_data['afecta_banco'] = not estado_actual
    nuevo_estado = context.user_data['afecta_banco']
    
    tipo = context.user_data.get('moneda_tipo')
    config = context.user_data.get('moneda_config', {})
    cantidad = context.user_data.get('moneda_cantidad', 0)
    es_todos = context.user_data.get('moneda_todos', False)
    universo_id = context.user_data.get('moneda_universo_id')
    
    universos = obtener_universos()
    universo_info = next((u for u in universos if u.get("id") == universo_id), None)
    nombre_universo = universo_info.get("nombre", f"Universo {universo_id}") if universo_info else f"Universo {universo_id}"
    
    texto_usuario = "A TODOS los usuarios del universo" if es_todos else "Al usuario seleccionado"
    estado_banco = "✅ ACTIVADO" if nuevo_estado else "❌ DESACTIVADO"
    boton_banco = "🔴 DESACTIVAR" if nuevo_estado else "🟢 ACTIVAR"
    
    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"💰 <b>CONFIRMAR REGALO</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"🌌 <b>Universo:</b> {nombre_universo}\n"
        f"{config.get('icono', '💰')} <b>{config.get('nombre', 'MONEDA')}</b>\n"
        f"📦 Cantidad: {abreviar_numero(cantidad)}\n"
        f"👥 {texto_usuario}\n\n"
        f"🏦 <b>AFECTAR AL BANCO:</b> {estado_banco}\n"
        f"   • ACTIVADO: 70% visible, 30% reserva (en este universo)\n"
        f"   • DESACTIVADO: Solo al usuario\n\n"
        f"¿Confirmas?"
    )
    
    keyboard = [
        [
            InlineKeyboardButton(f"{boton_banco} BANCO", callback_data="admin_monedas_toggle_banco"),
        ],
        [
            InlineKeyboardButton("✅ CONFIRMAR", callback_data="admin_monedas_confirmar"),
            InlineKeyboardButton("❌ CANCELAR", callback_data="menu_admin")
        ]
    ]
    
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LOGING)
    
    return CONFIRMAR_OPERACION

# ================= CONFIRMAR REGALO =================

async def confirmar_regalo_moneda(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """✅ Ejecuta el regalo confirmado en el universo seleccionado"""
    query = update.callback_query
    await query.answer()
    
    tipo = context.user_data.get('moneda_tipo')
    config = context.user_data.get('moneda_config', {})
    cantidad = context.user_data.get('moneda_cantidad', 0)
    afecta_banco = context.user_data.get('afecta_banco', False)
    es_todos = context.user_data.get('moneda_todos', False)
    universo_id = context.user_data.get('moneda_universo_id')
    admin_id = query.from_user.id
    admin_username = AuthSystem.obtener_username(admin_id)
    
    campo = config.get('campo')
    archivo = config.get('archivo')
    
    universos = obtener_universos()
    universo_info = next((u for u in universos if u.get("id") == universo_id), None)
    nombre_universo = universo_info.get("nombre", f"Universo {universo_id}") if universo_info else f"Universo {universo_id}"
    
    # 🔥 CORREGIDO: el mensaje anterior tiene foto → usar edit_message_caption con fallback
    texto_procesando = f"🔄 Procesando regalo en {nombre_universo}..."
    try:
        if query.message and query.message.photo:
            await query.edit_message_caption(caption=texto_procesando, parse_mode="HTML")
        else:
            await query.edit_message_text(text=texto_procesando, parse_mode="HTML")
    except Exception as e:
        logger.warning(f"⚠️ No se pudo editar el mensaje 'Procesando': {e}")
    
    if es_todos:
        usuarios = obtener_todos_usuarios_por_universo(universo_id)
        usuarios_procesados = 0
        cantidad_total = 0
        
        for user_id in usuarios:
            try:
                recursos_data = load_json(archivo, {}, universo_id=universo_id)
                usuario_recursos = recursos_data.get(str(user_id), {})
                usuario_recursos[campo] = usuario_recursos.get(campo, 0) + cantidad
                recursos_data[str(user_id)] = usuario_recursos
                save_json(archivo, recursos_data, universo_id=universo_id)
                
                usuarios_procesados += 1
                cantidad_total += cantidad
                
                try:
                    await context.bot.send_message(
                        chat_id=user_id,
                        text=(
                            f"🌀 ──────────────── 🌀\n"
                            f"💰 <b>¡HAS RECIBIDO {config.get('icono', '💰')} {config.get('nombre', 'MONEDA')}!</b>\n"
                            f"🌀 ──────────────── 🌀\n\n"
                            f"🌌 <b>Universo:</b> {nombre_universo}\n"
                            f"{config.get('icono', '💰')} Cantidad: +{abreviar_numero(cantidad)}\n"
                            f"📊 Total ahora: {abreviar_numero(usuario_recursos.get(campo, 0))}\n\n"
                            f"👑 Admin: {admin_username}\n\n"
                            f"🌀 ──────────────── 🌀"
                        ),
                        parse_mode="HTML"
                    )
                except:
                    pass
                    
            except Exception as e:
                logger.error(f"❌ Error procesando usuario {user_id} en universo {universo_id}: {e}")
        
        if afecta_banco and tipo == "nxt20":
            fondo = obtener_fondo_banco(universo_id)
            visible = int(cantidad_total * PORCENTAJE_VISIBLE / 100)
            reserva = cantidad_total - visible
            
            fondo["fondo_visible"] = fondo.get("fondo_visible", 0) + visible
            fondo["fondo_reserva"] = fondo.get("fondo_reserva", 0) + reserva
            fondo["fondo_total"] = fondo.get("fondo_total", 0) + cantidad_total
            fondo["estadisticas"]["total_regalado_admin"] = fondo["estadisticas"].get("total_regalado_admin", 0) + cantidad_total
            fondo["estadisticas"]["total_visible_regalado"] = fondo["estadisticas"].get("total_visible_regalado", 0) + visible
            fondo["estadisticas"]["total_reserva_regalado"] = fondo["estadisticas"].get("total_reserva_regalado", 0) + reserva
            guardar_fondo_banco(fondo, universo_id)
            logger.info(f"💰 Banco del universo {universo_id} ACTUALIZADO: +{visible} visible, +{reserva} reserva")
        
        for user_id in usuarios:
            registrar_transaccion(tipo, admin_id, user_id, cantidad, universo_id, afecta_banco)
        
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"✅ <b>MONEDA REGALADA A TODOS</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 <b>Universo:</b> {nombre_universo}\n"
            f"{config.get('icono', '💰')} <b>{config.get('nombre', 'MONEDA')}</b>\n"
            f"📦 Cantidad por usuario: +{abreviar_numero(cantidad)}\n"
            f"👥 Usuarios afectados: {usuarios_procesados}\n"
            f"📊 Total regalado: {abreviar_numero(cantidad_total)}\n"
        )
        
        if tipo == "nxt20" and afecta_banco:
            visible = int(cantidad_total * PORCENTAJE_VISIBLE / 100)
            reserva = cantidad_total - visible
            fondo = obtener_fondo_banco(universo_id)
            mensaje += (
                f"\n🏦 <b>IMPACTO EN EL BANCO DE {nombre_universo}:</b>\n"
                f"   💎 Visible: +{abreviar_numero(visible)}\n"
                f"   🔒 Reserva: +{abreviar_numero(reserva)}\n"
            )
        
        mensaje += f"\n👑 Admin: {admin_username}\n\n🌀 ──────────────── 🌀"
        
    else:
        user_id = context.user_data.get('moneda_user')
        
        recursos_data = load_json(archivo, {}, universo_id=universo_id)
        usuario_recursos = recursos_data.get(str(user_id), {})
        nivel_anterior = usuario_recursos.get(campo, 0)
        usuario_recursos[campo] = nivel_anterior + cantidad
        recursos_data[str(user_id)] = usuario_recursos
        save_json(archivo, recursos_data, universo_id=universo_id)
        
        if afecta_banco and tipo == "nxt20":
            fondo = obtener_fondo_banco(universo_id)
            visible = int(cantidad * PORCENTAJE_VISIBLE / 100)
            reserva = cantidad - visible
            
            fondo["fondo_visible"] = fondo.get("fondo_visible", 0) + visible
            fondo["fondo_reserva"] = fondo.get("fondo_reserva", 0) + reserva
            fondo["fondo_total"] = fondo.get("fondo_total", 0) + cantidad
            fondo["estadisticas"]["total_regalado_admin"] = fondo["estadisticas"].get("total_regalado_admin", 0) + cantidad
            fondo["estadisticas"]["total_visible_regalado"] = fondo["estadisticas"].get("total_visible_regalado", 0) + visible
            fondo["estadisticas"]["total_reserva_regalado"] = fondo["estadisticas"].get("total_reserva_regalado", 0) + reserva
            guardar_fondo_banco(fondo, universo_id)
            logger.info(f"💰 Banco del universo {universo_id} ACTUALIZADO: +{visible} visible, +{reserva} reserva")
        
        registrar_transaccion(tipo, admin_id, user_id, cantidad, universo_id, afecta_banco)
        
        username = AuthSystem.obtener_username(user_id)
        
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"✅ <b>MONEDA REGALADA</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 <b>Universo:</b> {nombre_universo}\n"
            f"👤 Usuario: {username}\n"
            f"{config.get('icono', '💰')} <b>{config.get('nombre', 'MONEDA')}</b>\n"
            f"📦 Cantidad: +{abreviar_numero(cantidad)}\n"
            f"📊 Antes: {abreviar_numero(nivel_anterior)}\n"
            f"📊 Ahora: {abreviar_numero(usuario_recursos.get(campo, 0))}\n"
        )
        
        if tipo == "nxt20" and afecta_banco:
            visible = int(cantidad * PORCENTAJE_VISIBLE / 100)
            reserva = cantidad - visible
            mensaje += f"\n🏦 <b>IMPACTO EN EL BANCO DE {nombre_universo}:</b>\n"
            mensaje += f"   💎 Visible: +{abreviar_numero(visible)}\n"
            mensaje += f"   🔒 Reserva: +{abreviar_numero(reserva)}\n"
        
        mensaje += f"\n👑 Admin: {admin_username}\n\n🌀 ──────────────── 🌀"
        
        try:
            await context.bot.send_message(
                chat_id=user_id,
                text=(
                    f"🌀 ──────────────── 🌀\n"
                    f"💰 <b>¡HAS RECIBIDO {config.get('icono', '💰')} {config.get('nombre', 'MONEDA')}!</b>\n"
                    f"🌀 ──────────────── 🌀\n\n"
                    f"🌌 <b>Universo:</b> {nombre_universo}\n"
                    f"{config.get('icono', '💰')} Cantidad: +{abreviar_numero(cantidad)}\n"
                    f"📊 Antes: {abreviar_numero(nivel_anterior)}\n"
                    f"📊 Ahora: {abreviar_numero(usuario_recursos.get(campo, 0))}\n\n"
                    f"👑 Administrador: {admin_username}\n\n"
                    f"🌀 ──────────────── 🌀"
                ),
                parse_mode="HTML"
            )
        except Exception as e:
            logger.error(f"❌ Error notificando a {user_id} en universo {universo_id}: {e}")
    
    keyboard = [[InlineKeyboardButton("◀️ VOLVER AL PANEL", callback_data="menu_admin")]]
    
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LOGING)
    
    # Limpiar datos
    keys = ['moneda_tipo', 'moneda_config', 'moneda_user', 'moneda_todos', 'moneda_cantidad', 
            'afecta_banco', 'busqueda_termino', 'busqueda_activa', 'pagina_usuarios', 
            'moneda_universo_id', 'moneda_usuarios']
    for key in keys:
        if key in context.user_data:
            del context.user_data[key]
    
    return ConversationHandler.END

# ================= CANCELAR =================

async def cancelar_operacion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """❌ Cancela la operacion"""
    query = update.callback_query
    await query.answer()
    
    keys = ['moneda_tipo', 'moneda_config', 'moneda_user', 'moneda_todos', 'moneda_cantidad', 
            'afecta_banco', 'busqueda_termino', 'busqueda_activa', 'pagina_usuarios', 
            'moneda_universo_id', 'moneda_usuarios']
    for key in keys:
        if key in context.user_data:
            del context.user_data[key]
    
    await enviar_menu_con_foto(
        update,
        "❌ Operacion cancelada.",
        [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_admin")]],
        "HTML",
        IMAGEN_LOGING
    )
    
    return ConversationHandler.END

# ================= CONVERSATION HANDLER =================

def obtener_conversation_handler_monedas():
    """🔄 Retorna el ConversationHandler para regalar monedas multi-universo"""
    return ConversationHandler(
        entry_points=[CallbackQueryHandler(menu_regalar_monedas, pattern="^admin_regalar_monedas$")],
        states={
            SELECCIONAR_UNIVERSO: [
                CallbackQueryHandler(seleccionar_universo_monedas, pattern="^admin_monedas_universo_")
            ],
            SELECCIONANDO_USUARIO: [
                CallbackQueryHandler(seleccionar_tipo_moneda, pattern="^admin_monedas_(nxt20|materia_oscura)$"),
                CallbackQueryHandler(cambiar_pagina_usuarios, pattern="^admin_monedas_page:"),
                CallbackQueryHandler(iniciar_busqueda_usuarios, pattern="^admin_monedas_buscar$"),
                CallbackQueryHandler(limpiar_busqueda_usuarios, pattern="^admin_monedas_limpiar_busqueda$"),
                CallbackQueryHandler(seleccionar_usuario_moneda, pattern="^admin_monedas_user_"),
                CallbackQueryHandler(seleccionar_usuario_moneda, pattern="^admin_monedas_todos$"),
            ],
            ESPERANDO_BUSQUEDA: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, procesar_busqueda_usuarios),
                CommandHandler("cancelar", lambda u,c: ConversationHandler.END)
            ],
            INGRESANDO_CANTIDAD: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, ingresar_cantidad_moneda),
            ],
            CONFIRMAR_OPERACION: [
                CallbackQueryHandler(toggle_afecta_banco, pattern="^admin_monedas_toggle_banco$"),
                CallbackQueryHandler(confirmar_regalo_moneda, pattern="^admin_monedas_confirmar$"),
                CallbackQueryHandler(cancelar_operacion, pattern="^menu_admin$"),
            ],
        },
        fallbacks=[
            CommandHandler("cancelar", cancelar_operacion),
            CallbackQueryHandler(cancelar_operacion, pattern="^menu_admin$")
        ],
        name="admin_monedas",
        persistent=False
    )

# ================= EXPORTAR =================

__all__ = [
    'menu_regalar_monedas',
    'obtener_conversation_handler_monedas'
]
