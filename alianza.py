#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
alianza.py - SISTEMA COMPLETO DE ALIANZAS (DEFINITIVO Y CORREGIDO)
✅ Multi-universo, donaciones, retiros, chat, banco, permisos, etc.
✅ CORREGIDO: uso correcto de obtener_username
✅ CORREGIDO: menu_sin_alianza ahora funciona correctamente
✅ NUEVO: Historial de donaciones y retiros del banco
✅ NUEVO: Donación y retiro con botones interactivos
✅ NUEVO: Integración con misión diaria "donaciones_universo"
✅ DEPURACIÓN: Logs añadidos para detectar problemas de visualización
✅ FIX: Siempre se edita el mensaje, incluso si hay error
✅ NUEVO: Registro automático de usuarios al pulsar el botón de alianza
✅ NUEVO: Archivo alianza_usuarios.json para control de usuarios registrados
📸 MODIFICADO: Todos los menús muestran imagen personalizada
   - alianza.jpg: menús principales (1,2,5,6,7,8,9,10,11,12,15,16,17,18)
   - alianzabanco.jpg: menús de donación/retiro (3,4,13,14)
🔧 CORREGIDO: Separadores ajustados a 20 caracteres
🔒 FIX: cancelar_conversacion maneja callback_query y message
🔒 FIX: donacion_menu/retiro_menu aceptan alianza_id opcional y devuelven estado
🔒 FIX: alianza_callback_handler evalúa patrones específicos ANTES de genéricos
🔒 FIX: ConversationHandler con negative lookahead para no pisar flujos nuevos
"""

import os
import time
from pathlib import Path
from datetime import datetime
from typing import Optional, Tuple
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ContextTypes, ConversationHandler, CommandHandler,
    MessageHandler, filters, CallbackQueryHandler
)

from log_config import setup_module_logger
logger = setup_module_logger(__name__)

from login import requiere_login
from database import load_json, save_json, set_current_universo, get_current_universo, clear_current_universo
from utils import abreviar_numero
from auth_system import obtener_sesion, obtener_usuario_global, obtener_username, enviar_menu_con_foto

# ========== RUTAS DE IMÁGENES ==========
BASE_DIR = Path(__file__).resolve().parent
IMAGEN_LOGING = os.path.join(BASE_DIR, "themas", "loging.jpg")
IMAGEN_ALIANZA = os.path.join(BASE_DIR, "themas", "alianza.jpg")
IMAGEN_ALIANZABANCO = os.path.join(BASE_DIR, "themas", "alianzabanco.jpg")

# ========== 📋 IMPORTAR MISIONES DIARIAS ==========
try:
    from misiones_diarias import actualizar_progreso_por_accion
    MISIONES_DIARIAS_DISPONIBLE = True
except ImportError:
    MISIONES_DIARIAS_DISPONIBLE = False
    def actualizar_progreso_por_accion(*args, **kwargs):
        pass

# ========== 🌍 IMPORTAR RAZAS Y FACCIONES ==========
try:
    from razas_facciones import obtener_bonificaciones_completas
    RAZAS_FACCIONES_DISPONIBLE = True
except ImportError:
    RAZAS_FACCIONES_DISPONIBLE = False
    def obtener_bonificaciones_completas(*args, **kwargs):
        return {}

# ================= CONSTANTES =================
BASE_DIR = os.getcwd()
DATA_DIR = os.path.join(BASE_DIR, "data")
UNIVERSOS_DIR = os.path.join(DATA_DIR, "universos")

ALIANZA_DATOS_FILE = "alianza_datos.json"
ALIANZA_MIEMBROS_FILE = "alianza_miembros.json"
ALIANZA_BANCO_FILE = "alianza_banco.json"
ALIANZA_PERMISOS_FILE = "alianza_permisos.json"
ALIANZA_MENSAJES_FILE = "alianza_mensajes.json"
ALIANZA_SOLICITUDES_FILE = "alianza_solicitudes.json"
ALIANZA_HISTORIAL_FILE = "alianza_historial.json"
ALIANZA_USUARIOS_FILE = "alianza_usuarios.json"
RECURSOS_FILE = "recursos.json"

# Estados
NOMBRE_ALIANZA, ETIQUETA_ALIANZA = range(2)
BUSCAR_NOMBRE, BUSCAR_ETIQUETA = range(2, 4)
DONACION_METAL, DONACION_CRISTAL, DONACION_DEUTERIO = range(4, 7)
RETIRO_METAL, RETIRO_CRISTAL, RETIRO_DEUTERIO = range(7, 10)
MEJORAR_BANCO_CONFIRMAR = 10
MENSAJE_TEXTO = 11
EDITAR_DESCRIPCION = 12
DISOLVER_CONFIRMAR = 13
ESPERANDO_CANTIDAD_DONACION = 14
ESPERANDO_CANTIDAD_RETIRO = 15

BANCO_NIVEL_MAX = 25
BANCO_CAPACIDAD_BASE = 10000
COSTO_MEJORA_BASE = 10

def calcular_capacidad_banco(nivel: int) -> int:
    return BANCO_CAPACIDAD_BASE * nivel

def calcular_costo_mejora_banco(nivel_actual: int) -> int:
    return COSTO_MEJORA_BASE * nivel_actual

# ================= FUNCIONES DE RUTAS =================
def get_universe_path(universo_id: int) -> str:
    return os.path.join(UNIVERSOS_DIR, f"universo_{universo_id}", "data")

def inicializar_archivos_alianza(universo_id: int):
    if not universo_id:
        logger.error("❌ inicializar_archivos_alianza: universo_id es None")
        return
    universo_path = get_universe_path(universo_id)
    os.makedirs(universo_path, exist_ok=True)
    archivos = [ALIANZA_DATOS_FILE, ALIANZA_MIEMBROS_FILE, ALIANZA_BANCO_FILE,
                ALIANZA_PERMISOS_FILE, ALIANZA_MENSAJES_FILE, ALIANZA_SOLICITUDES_FILE,
                ALIANZA_HISTORIAL_FILE, ALIANZA_USUARIOS_FILE]
    for archivo in archivos:
        ruta = os.path.join(universo_path, archivo)
        if not os.path.exists(ruta):
            save_json(archivo, {}, universo_id=universo_id)
            logger.info(f"📁 Archivo creado: {ruta}")

# ================= FUNCION SEGURA PARA OBTENER UNIVERSO =================
async def _obtener_universo_seguro(user_id: int, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Devuelve el universo activo, o 1 por defecto si no se puede determinar."""
    universo_id = get_current_universo()
    if universo_id:
        context.user_data['universo_id'] = universo_id
        logger.info(f"🌍 Universo desde get_current: {universo_id}")
        return universo_id

    universo_id = context.user_data.get('universo_id')
    if universo_id:
        set_current_universo(universo_id)
        logger.info(f"🌍 Universo desde context: {universo_id}")
        return universo_id

    try:
        sesion = obtener_sesion(user_id)
        if sesion and sesion.get('universo_id'):
            universo_id = sesion['universo_id']
            context.user_data['universo_id'] = universo_id
            set_current_universo(universo_id)
            logger.info(f"🌍 Universo desde sesion: {universo_id}")
            return universo_id
    except Exception as e:
        logger.error(f"Error en sesion: {e}")

    try:
        usuario = obtener_usuario_global(user_id)
        universos = usuario.get("universos", [])
        if universos:
            universo_id = universos[0]
            context.user_data['universo_id'] = universo_id
            set_current_universo(universo_id)
            logger.info(f"🌍 Universo desde lista de universos: {universo_id}")
            return universo_id
    except Exception as e:
        logger.error(f"Error al obtener universos del usuario: {e}")

    logger.warning(f"⚠️ Usando Universo 1 por defecto para {user_id}")
    return 1

# ================= FUNCIONES DE REGISTRO DE USUARIOS =================
def registrar_usuario_alianza(user_id: int, username: str, universo_id: int) -> bool:
    if not universo_id:
        logger.warning("⚠️ registrar_usuario_alianza: universo_id es None")
        return False
    try:
        data = load_json(ALIANZA_USUARIOS_FILE, {}, universo_id=universo_id)
        user_id_str = str(user_id)
        if user_id_str in data:
            logger.info(f"ℹ️ Usuario {user_id} ya está registrado en alianza_usuarios.json")
            return True
        data[user_id_str] = {
            "user_id": user_id,
            "username": username,
            "fecha_registro": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "estado": "sin_alianza"
        }
        result = save_json(ALIANZA_USUARIOS_FILE, data, universo_id=universo_id)
        if result:
            logger.info(f"✅ Usuario {user_id} ({username}) registrado en alianza_usuarios.json (Univ:{universo_id})")
        else:
            logger.error(f"❌ Error al guardar registro de usuario {user_id}")
        return result
    except Exception as e:
        logger.error(f"❌ Error en registrar_usuario_alianza: {e}")
        return False

def actualizar_estado_usuario_alianza(user_id: int, estado: str, universo_id: int) -> bool:
    if not universo_id:
        return False
    try:
        data = load_json(ALIANZA_USUARIOS_FILE, {}, universo_id=universo_id)
        user_id_str = str(user_id)
        if user_id_str not in data:
            logger.warning(f"⚠️ Usuario {user_id} no encontrado en alianza_usuarios.json para actualizar estado")
            return False
        data[user_id_str]["estado"] = estado
        data[user_id_str]["ultima_actualizacion"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        result = save_json(ALIANZA_USUARIOS_FILE, data, universo_id=universo_id)
        if result:
            logger.info(f"✅ Estado de usuario {user_id} actualizado a '{estado}' (Univ:{universo_id})")
        return result
    except Exception as e:
        logger.error(f"❌ Error al actualizar estado de usuario {user_id}: {e}")
        return False

def usuario_registrado_en_alianza(user_id: int, universo_id: int) -> bool:
    if not universo_id:
        return False
    try:
        data = load_json(ALIANZA_USUARIOS_FILE, {}, universo_id=universo_id)
        return str(user_id) in data
    except Exception as e:
        logger.error(f"❌ Error al verificar registro de usuario {user_id}: {e}")
        return False

# ================= FUNCIONES DE ALIANZA =================
def obtener_alianza_usuario(user_id: int, universo_id: int) -> tuple:
    if not universo_id:
        logger.warning("⚠️ obtener_alianza_usuario: universo_id es None")
        return None, None
    user_id_str = str(user_id)
    try:
        miembros_data = load_json(ALIANZA_MIEMBROS_FILE, {}, universo_id=universo_id)
        logger.info(f"🔍 Buscando alianza para {user_id} en universo {universo_id}")
        for alianza_id, miembros in miembros_data.items():
            if user_id_str in miembros:
                datos = load_json(ALIANZA_DATOS_FILE, {}, universo_id=universo_id)
                if alianza_id in datos:
                    logger.info(f"✅ Usuario {user_id} encontrado en alianza {alianza_id}")
                    return alianza_id, datos.get(alianza_id, {})
                else:
                    logger.warning(f"⚠️ Usuario {user_id} está en alianza {alianza_id} pero no existe en alianza_datos.json")
                    del miembros_data[alianza_id][user_id_str]
                    if not miembros_data[alianza_id]:
                        del miembros_data[alianza_id]
                    save_json(ALIANZA_MIEMBROS_FILE, miembros_data, universo_id=universo_id)
                    return None, None
        logger.info(f"ℹ️ Usuario {user_id} no pertenece a ninguna alianza en universo {universo_id}")
        return None, None
    except Exception as e:
        logger.error(f"❌ Error en obtener_alianza_usuario: {e}")
        return None, None

def es_fundador_alianza(user_id: int, alianza_id: str, universo_id: int) -> bool:
    if not universo_id:
        return False
    datos = load_json(ALIANZA_DATOS_FILE, {}, universo_id=universo_id)
    return datos.get(alianza_id, {}).get("fundador") == user_id

def es_admin_alianza(user_id: int, alianza_id: str, universo_id: int) -> bool:
    if not universo_id:
        return False
    if es_fundador_alianza(user_id, alianza_id, universo_id):
        return True
    miembros = load_json(ALIANZA_MIEMBROS_FILE, {}, universo_id=universo_id)
    miembro = miembros.get(alianza_id, {}).get(str(user_id), {})
    return miembro.get("rango") == "admin"

def puede_retirar(user_id: int, alianza_id: str, universo_id: int) -> bool:
    if not universo_id:
        return False
    if es_fundador_alianza(user_id, alianza_id, universo_id):
        return True
    permisos = load_json(ALIANZA_PERMISOS_FILE, {}, universo_id=universo_id)
    alianza_permisos = permisos.get(alianza_id, {})
    return user_id in alianza_permisos.get("retiro", [])

def obtener_banco(alianza_id: str, universo_id: int) -> dict:
    if not universo_id:
        return {"metal": 0, "cristal": 0, "deuterio": 0, "nivel": 1}
    banco_data = load_json(ALIANZA_BANCO_FILE, {}, universo_id=universo_id)
    banco = banco_data.get(alianza_id, {"metal": 0, "cristal": 0, "deuterio": 0})
    datos = load_json(ALIANZA_DATOS_FILE, {}, universo_id=universo_id)
    nivel = datos.get(alianza_id, {}).get("banco_nivel", 1)
    return {"metal": banco.get("metal", 0), "cristal": banco.get("cristal", 0),
            "deuterio": banco.get("deuterio", 0), "nivel": nivel}

def guardar_banco(alianza_id: str, metal: int, cristal: int, deuterio: int, universo_id: int) -> bool:
    if not universo_id:
        return False
    banco_data = load_json(ALIANZA_BANCO_FILE, {}, universo_id=universo_id)
    banco_data[alianza_id] = {"metal": metal, "cristal": cristal, "deuterio": deuterio}
    return save_json(ALIANZA_BANCO_FILE, banco_data, universo_id=universo_id)

def verificar_capacidad_banco(alianza_id: str, metal: int, cristal: int, deuterio: int, universo_id: int) -> tuple:
    if not universo_id:
        return False, "Universo no especificado"
    banco = obtener_banco(alianza_id, universo_id)
    capacidad = calcular_capacidad_banco(banco["nivel"])
    if banco["metal"] + metal > capacidad:
        return False, f"🔩 Metal excede capacidad ({abreviar_numero(capacidad)})"
    if banco["cristal"] + cristal > capacidad:
        return False, f"💎 Cristal excede capacidad ({abreviar_numero(capacidad)})"
    if banco["deuterio"] + deuterio > capacidad:
        return False, f"🧪 Deuterio excede capacidad ({abreviar_numero(capacidad)})"
    return True, ""

# ================= HISTORIAL DEL BANCO =================
def registrar_operacion_banco(alianza_id: str, usuario_id: int, usuario_nombre: str,
                               tipo: str, metal: int, cristal: int, deuterio: int,
                               universo_id: int) -> bool:
    if not universo_id:
        return False
    data = load_json(ALIANZA_HISTORIAL_FILE, {}, universo_id=universo_id)
    if alianza_id not in data:
        data[alianza_id] = []
    registro = {
        "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "usuario_id": usuario_id,
        "usuario_nombre": usuario_nombre,
        "tipo": tipo,
        "metal": metal,
        "cristal": cristal,
        "deuterio": deuterio,
        "total": metal + cristal + deuterio
    }
    data[alianza_id].append(registro)
    if len(data[alianza_id]) > 100:
        data[alianza_id] = data[alianza_id][-100:]
    result = save_json(ALIANZA_HISTORIAL_FILE, data, universo_id=universo_id)
    if result:
        logger.info(f"📜 Historial banco - {tipo}: {usuario_nombre} +{metal}M +{cristal}C +{deuterio}D (Univ:{universo_id})")
    return result

def obtener_historial_banco(alianza_id: str, universo_id: int, limite: int = 20) -> list:
    if not universo_id:
        return []
    data = load_json(ALIANZA_HISTORIAL_FILE, {}, universo_id=universo_id)
    historial = data.get(alianza_id, [])
    historial.sort(key=lambda x: x.get("fecha", ""), reverse=True)
    return historial[:limite]

async def ver_historial_banco(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📜 Muestra el historial de operaciones del banco de la alianza."""
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    alianza_id = query.data.replace("alianza_historial_", "")
    
    universo_id = await _obtener_universo_seguro(user_id, context)
    if not universo_id:
        await enviar_menu_con_foto(update, "❌ No se pudo determinar tu universo actual.", None, "HTML", IMAGEN_ALIANZA)
        return
    
    alianza_actual, _ = obtener_alianza_usuario(user_id, universo_id)
    if alianza_actual != alianza_id:
        await query.answer("❌ No perteneces a esta alianza", show_alert=True)
        return
    
    historial = obtener_historial_banco(alianza_id, universo_id, limite=20)
    
    if not historial:
        await enviar_menu_con_foto(
            update,
            "📭 No hay registros en el historial del banco.\n\nLas donaciones y retiros se registrarán automáticamente a partir de ahora.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_alianza")]],
            "HTML",
            IMAGEN_ALIANZA
        )
        return
    
    datos = load_json(ALIANZA_DATOS_FILE, {}, universo_id=universo_id)
    nombre_alianza = datos.get(alianza_id, {}).get("nombre", "ALIANZA")
    
    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"📜 <b>HISTORIAL DEL BANCO</b>\n"
        f"🌀 ──────────────── 🌀\n"
        f"🏰 {nombre_alianza}\n\n"
    )
    
    for item in historial:
        fecha = item.get("fecha", "")[:16]
        tipo = item.get("tipo", "desconocido")
        usuario = item.get("usuario_nombre", "Desconocido")
        metal = item.get("metal", 0)
        cristal = item.get("cristal", 0)
        deuterio = item.get("deuterio", 0)
        
        icono = "💰" if tipo == "donacion" else "💸"
        tipo_texto = "DONACIÓN" if tipo == "donacion" else "RETIRO"
        
        recursos_texto = ""
        if metal > 0: recursos_texto += f"🔩 +{abreviar_numero(metal)} "
        if cristal > 0: recursos_texto += f"💎 +{abreviar_numero(cristal)} "
        if deuterio > 0: recursos_texto += f"🧪 +{abreviar_numero(deuterio)} "
        if not recursos_texto:
            recursos_texto = "0 recursos"
        
        mensaje += f"{icono} <b>{fecha}</b>\n"
        mensaje += f"   👤 {usuario} - {tipo_texto}\n"
        mensaje += f"   📦 {recursos_texto}\n\n"
    
    mensaje += f"🌀 ──────────────── 🌀"
    
    keyboard = [
        [InlineKeyboardButton("🔄 ACTUALIZAR", callback_data=f"alianza_historial_{alianza_id}")],
        [InlineKeyboardButton("◀️ VOLVER", callback_data="menu_alianza")]
    ]
    
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_ALIANZA)

# ================= DONACIÓN CON BOTONES =================

async def donacion_menu(update: Update, context: ContextTypes.DEFAULT_TYPE, alianza_id: str = None):
    """Muestra el menú de donación con botones interactivos.
    🔒 FIX: acepta alianza_id opcional (extrae de query.data si no viene)."""
    query = update.callback_query
    try:
        await query.answer()
    except Exception:
        pass
    user_id = query.from_user.id
    
    if alianza_id is None:
        alianza_id = query.data.replace("alianza_donar_menu_", "")
    
    universo_id = await _obtener_universo_seguro(user_id, context)
    if not universo_id:
        await enviar_menu_con_foto(update, "❌ No se pudo determinar tu universo actual.", None, "HTML", IMAGEN_ALIANZABANCO)
        return ConversationHandler.END
    
    alianza_actual, _ = obtener_alianza_usuario(user_id, universo_id)
    if alianza_actual != alianza_id:
        await query.answer("❌ No perteneces a esta alianza", show_alert=True)
        return ConversationHandler.END
    
    recursos_data = load_json(RECURSOS_FILE, {}, universo_id=universo_id)
    recursos = recursos_data.get(str(user_id), {"metal": 0, "cristal": 0, "deuterio": 0})
    
    banco_info = obtener_banco(alianza_id, universo_id)
    capacidad = calcular_capacidad_banco(banco_info["nivel"])
    metal_disponible = banco_info["metal"]
    cristal_disponible = banco_info["cristal"]
    deuterio_disponible = banco_info["deuterio"]
    
    metal_max = min(recursos.get("metal", 0), capacidad - metal_disponible)
    cristal_max = min(recursos.get("cristal", 0), capacidad - cristal_disponible)
    deuterio_max = min(recursos.get("deuterio", 0), capacidad - deuterio_disponible)
    
    context.user_data['donacion_alianza'] = alianza_id
    context.user_data['donacion_universo'] = universo_id
    context.user_data['donacion_metal_max'] = metal_max
    context.user_data['donacion_cristal_max'] = cristal_max
    context.user_data['donacion_deuterio_max'] = deuterio_max
    context.user_data['donacion_metal'] = 0
    context.user_data['donacion_cristal'] = 0
    context.user_data['donacion_deuterio'] = 0
    
    nombre_alianza = load_json(ALIANZA_DATOS_FILE, {}, universo_id=universo_id).get(alianza_id, {}).get("nombre", "ALIANZA")
    
    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"💰 <b>DONAR RECURSOS</b>\n"
        f"🌀 ──────────────── 🌀\n"
        f"🏰 {nombre_alianza}\n\n"
        f"📊 <b>TUS RECURSOS</b>\n"
        f"🔩 Metal: {abreviar_numero(recursos.get('metal', 0))}\n"
        f"💎 Cristal: {abreviar_numero(recursos.get('cristal', 0))}\n"
        f"🧪 Deuterio: {abreviar_numero(recursos.get('deuterio', 0))}\n\n"
        f"🏦 <b>CAPACIDAD DEL BANCO</b>\n"
        f"📦 {abreviar_numero(metal_disponible)}/{abreviar_numero(capacidad)} Metal\n"
        f"📦 {abreviar_numero(cristal_disponible)}/{abreviar_numero(capacidad)} Cristal\n"
        f"📦 {abreviar_numero(deuterio_disponible)}/{abreviar_numero(capacidad)} Deuterio\n\n"
        f"Puedes donar hasta:\n"
        f"🔩 +{abreviar_numero(metal_max)} Metal\n"
        f"💎 +{abreviar_numero(cristal_max)} Cristal\n"
        f"🧪 +{abreviar_numero(deuterio_max)} Deuterio\n\n"
        f"Selecciona el recurso y la cantidad:\n"
        f"🌀 ──────────────── 🌀"
    )
    
    keyboard = [
        [InlineKeyboardButton("🔩 METAL", callback_data=f"donacion_recurso:metal"),
         InlineKeyboardButton("💎 CRISTAL", callback_data=f"donacion_recurso:cristal"),
         InlineKeyboardButton("🧪 DEUTERIO", callback_data=f"donacion_recurso:deuterio")],
        [InlineKeyboardButton("✅ CONFIRMAR DONACIÓN", callback_data=f"donacion_confirmar_{alianza_id}")],
        [InlineKeyboardButton("❌ CANCELAR", callback_data="menu_alianza")]
    ]
    
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_ALIANZABANCO)
    context.user_data['donacion_estado'] = "seleccionando_recurso"
    # 🔒 FIX: devolvemos el estado para que el ConversationHandler entre correctamente
    return ESPERANDO_CANTIDAD_DONACION


async def donacion_callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Maneja los callbacks de donación."""
    query = update.callback_query
    try:
        await query.answer()
    except Exception:
        pass
    data = query.data
    user_id = query.from_user.id
    
    universo_id = context.user_data.get('donacion_universo')
    if not universo_id:
        universo_id = await _obtener_universo_seguro(user_id, context)
    
    alianza_id = context.user_data.get('donacion_alianza')
    
    if data.startswith("donacion_recurso:"):
        recurso = data.replace("donacion_recurso:", "")
        context.user_data['donacion_recurso_actual'] = recurso
        
        if recurso == "metal":
            maximo = context.user_data.get('donacion_metal_max', 0)
            icono = "🔩"
            nombre = "Metal"
        elif recurso == "cristal":
            maximo = context.user_data.get('donacion_cristal_max', 0)
            icono = "💎"
            nombre = "Cristal"
        else:
            maximo = context.user_data.get('donacion_deuterio_max', 0)
            icono = "🧪"
            nombre = "Deuterio"
        
        if maximo <= 0:
            await query.answer(f"❌ No puedes donar más {nombre.lower()}. Límite alcanzado.", show_alert=True)
            return
        
        keyboard = [
            [InlineKeyboardButton("10%", callback_data=f"donacion_cantidad:10"),
             InlineKeyboardButton("25%", callback_data=f"donacion_cantidad:25"),
             InlineKeyboardButton("50%", callback_data=f"donacion_cantidad:50")],
            [InlineKeyboardButton("75%", callback_data=f"donacion_cantidad:75"),
             InlineKeyboardButton("100%", callback_data=f"donacion_cantidad:100"),
             InlineKeyboardButton("📝 PERSONALIZADO", callback_data="donacion_cantidad:personalizado")],
            [InlineKeyboardButton("◀️ VOLVER", callback_data=f"donacion_volver_{alianza_id}")]
        ]
        
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"💰 <b>DONAR {nombre.upper()}</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"{icono} <b>{nombre}</b>\n"
            f"📊 Máximo a donar: {abreviar_numero(maximo)}\n\n"
            f"Selecciona la cantidad a donar:\n"
            f"🌀 ──────────────── 🌀"
        )
        
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_ALIANZABANCO)
        context.user_data['donacion_estado'] = "seleccionando_cantidad"
        
    elif data.startswith("donacion_cantidad:"):
        cantidad_raw = data.replace("donacion_cantidad:", "")
        recurso = context.user_data.get('donacion_recurso_actual', "metal")
        
        if recurso == "metal":
            maximo = context.user_data.get('donacion_metal_max', 0)
            clave = "donacion_metal"
        elif recurso == "cristal":
            maximo = context.user_data.get('donacion_cristal_max', 0)
            clave = "donacion_cristal"
        else:
            maximo = context.user_data.get('donacion_deuterio_max', 0)
            clave = "donacion_deuterio"
        
        if cantidad_raw == "personalizado":
            await enviar_menu_con_foto(
                update,
                f"✏️ Escribe la cantidad de {recurso.upper()} que deseas donar (máximo {abreviar_numero(maximo)}):\n\nEscribe /cancelar para volver.",
                None,
                "HTML",
                IMAGEN_ALIANZABANCO
            )
            context.user_data['donacion_estado'] = "esperando_cantidad"
            return
        
        try:
            porcentaje = int(cantidad_raw)
            cantidad = int(maximo * (porcentaje / 100))
            if cantidad <= 0:
                await query.answer("❌ La cantidad seleccionada es 0.", show_alert=True)
                return
        except ValueError:
            await query.answer("❌ Cantidad inválida.", show_alert=True)
            return
        
        context.user_data[clave] = cantidad
        context.user_data['donacion_estado'] = "cantidad_seleccionada"
        await donacion_mostrar_resumen(update, context)
        
    elif data.startswith("donacion_volver_"):
        alianza = data.replace("donacion_volver_", "")
        await donacion_menu(update, context, alianza)
        
    elif data.startswith("donacion_confirmar_"):
        await donacion_confirmar(update, context)
        
    elif data.startswith("donacion_eliminar_"):
        recurso = data.replace("donacion_eliminar_", "")
        clave = f"donacion_{recurso}"
        context.user_data[clave] = 0
        await donacion_mostrar_resumen(update, context)


async def donacion_mostrar_resumen(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Muestra el resumen de la donación."""
    query = update.callback_query
    user_id = query.from_user.id
    alianza_id = context.user_data.get('donacion_alianza')
    
    metal = context.user_data.get('donacion_metal', 0)
    cristal = context.user_data.get('donacion_cristal', 0)
    deuterio = context.user_data.get('donacion_deuterio', 0)
    
    total = metal + cristal + deuterio
    if total == 0:
        await enviar_menu_con_foto(update, "❌ No has seleccionado ningún recurso para donar.", None, "HTML", IMAGEN_ALIANZABANCO)
        return
    
    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"✅ <b>RESUMEN DE DONACIÓN</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"📦 <b>Recursos a donar:</b>\n"
        f"🔩 Metal: +{abreviar_numero(metal)} {'✅' if metal > 0 else ''}\n"
        f"💎 Cristal: +{abreviar_numero(cristal)} {'✅' if cristal > 0 else ''}\n"
        f"🧪 Deuterio: +{abreviar_numero(deuterio)} {'✅' if deuterio > 0 else ''}\n\n"
        f"📊 <b>Total:</b> {abreviar_numero(total)} recursos\n\n"
        f"¿Confirmas esta donación?\n"
        f"🌀 ──────────────── 🌀"
    )
    
    keyboard = [
        [InlineKeyboardButton("✅ CONFIRMAR DONACIÓN", callback_data=f"donacion_ejecutar_{alianza_id}")],
    ]
    
    fila_eliminar = []
    if metal > 0:
        fila_eliminar.append(InlineKeyboardButton("🔩 Eliminar Metal", callback_data="donacion_eliminar_metal"))
    if cristal > 0:
        fila_eliminar.append(InlineKeyboardButton("💎 Eliminar Cristal", callback_data="donacion_eliminar_cristal"))
    if deuterio > 0:
        fila_eliminar.append(InlineKeyboardButton("🧪 Eliminar Deuterio", callback_data="donacion_eliminar_deuterio"))
    if fila_eliminar:
        keyboard.append(fila_eliminar)
    
    keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data=f"donacion_volver_{alianza_id}")])
    keyboard.append([InlineKeyboardButton("❌ CANCELAR", callback_data="menu_alianza")])
    
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_ALIANZABANCO)
    context.user_data['donacion_estado'] = "resumen"


async def donacion_confirmar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Confirma y ejecuta la donación."""
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    alianza_id = context.user_data.get('donacion_alianza')
    universo_id = context.user_data.get('donacion_universo')
    
    if not alianza_id or not universo_id:
        await enviar_menu_con_foto(update, "❌ Sesión expirada. Vuelve a intentarlo.", None, "HTML", IMAGEN_ALIANZABANCO)
        return
    
    metal = context.user_data.get('donacion_metal', 0)
    cristal = context.user_data.get('donacion_cristal', 0)
    deuterio = context.user_data.get('donacion_deuterio', 0)
    
    if metal == 0 and cristal == 0 and deuterio == 0:
        await query.answer("❌ No has seleccionado ningún recurso.", show_alert=True)
        return
    
    ok, msg = verificar_capacidad_banco(alianza_id, metal, cristal, deuterio, universo_id)
    if not ok:
        await enviar_menu_con_foto(update, f"❌ {msg}\n\nLa donación no puede completarse.", None, "HTML", IMAGEN_ALIANZABANCO)
        return
    
    recursos_data = load_json(RECURSOS_FILE, {}, universo_id=universo_id)
    recursos = recursos_data.get(str(user_id), {})
    
    if recursos.get('metal', 0) < metal:
        await query.answer("❌ No tienes suficiente metal.", show_alert=True)
        return
    if recursos.get('cristal', 0) < cristal:
        await query.answer("❌ No tienes suficiente cristal.", show_alert=True)
        return
    if recursos.get('deuterio', 0) < deuterio:
        await query.answer("❌ No tienes suficiente deuterio.", show_alert=True)
        return
    
    recursos['metal'] = recursos.get('metal', 0) - metal
    recursos['cristal'] = recursos.get('cristal', 0) - cristal
    recursos['deuterio'] = recursos.get('deuterio', 0) - deuterio
    recursos_data[str(user_id)] = recursos
    save_json(RECURSOS_FILE, recursos_data, universo_id=universo_id)
    
    banco_info = obtener_banco(alianza_id, universo_id)
    nuevo_metal = banco_info["metal"] + metal
    nuevo_cristal = banco_info["cristal"] + cristal
    nuevo_deuterio = banco_info["deuterio"] + deuterio
    guardar_banco(alianza_id, nuevo_metal, nuevo_cristal, nuevo_deuterio, universo_id)
    
    username = obtener_username(user_id) or f"Usuario_{user_id}"
    registrar_operacion_banco(alianza_id, user_id, username, "donacion", metal, cristal, deuterio, universo_id)
    
    if MISIONES_DIARIAS_DISPONIBLE:
        total_donado = metal + cristal + deuterio
        if total_donado > 0:
            actualizar_progreso_por_accion(user_id, "recursos_donados", total_donado, universo_id)
            actualizar_progreso_por_accion(user_id, "donaciones_universo", total_donado, universo_id)
    
    for key in ['donacion_alianza', 'donacion_universo', 'donacion_metal', 'donacion_cristal', 'donacion_deuterio',
                'donacion_metal_max', 'donacion_cristal_max', 'donacion_deuterio_max', 'donacion_estado',
                'donacion_recurso_actual']:
        context.user_data.pop(key, None)
    
    mensaje = (
        f"✅ <b>DONACIÓN COMPLETADA</b>\n\n"
        f"Has donado a la alianza:\n"
    )
    if metal > 0: mensaje += f"🔩 Metal: {abreviar_numero(metal)}\n"
    if cristal > 0: mensaje += f"💎 Cristal: {abreviar_numero(cristal)}\n"
    if deuterio > 0: mensaje += f"🧪 Deuterio: {abreviar_numero(deuterio)}\n"
    mensaje += f"\n💰 Recursos descontados de tu cuenta.\n🏦 Añadidos al banco de la alianza.\n\n🌀 ──────────────── 🌀"
    
    keyboard = [
        [InlineKeyboardButton("🌍 VOLVER A ALIANZA", callback_data="menu_alianza")],
        [InlineKeyboardButton("📜 VER HISTORIAL", callback_data=f"alianza_historial_{alianza_id}")]
    ]
    
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_ALIANZABANCO)


async def donacion_recibir_cantidad(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Recibe la cantidad personalizada para donación."""
    user_id = update.effective_user.id
    texto = update.message.text.strip()
    
    if texto.lower() == "/cancelar":
        await update.message.reply_text("❌ Donación cancelada.")
        return ConversationHandler.END
    
    try:
        cantidad = int(texto)
        if cantidad < 0:
            await update.message.reply_text("❌ La cantidad no puede ser negativa. Intenta de nuevo:")
            return ESPERANDO_CANTIDAD_DONACION
    except ValueError:
        await update.message.reply_text("❌ Ingresa un número válido. Intenta de nuevo:")
        return ESPERANDO_CANTIDAD_DONACION
    
    recurso = context.user_data.get('donacion_recurso_actual', "metal")
    
    if recurso == "metal":
        maximo = context.user_data.get('donacion_metal_max', 0)
        clave = "donacion_metal"
    elif recurso == "cristal":
        maximo = context.user_data.get('donacion_cristal_max', 0)
        clave = "donacion_cristal"
    else:
        maximo = context.user_data.get('donacion_deuterio_max', 0)
        clave = "donacion_deuterio"
    
    if cantidad > maximo:
        await update.message.reply_text(f"❌ No puedes donar más de {abreviar_numero(maximo)}. Intenta de nuevo:")
        return ESPERANDO_CANTIDAD_DONACION
    
    context.user_data[clave] = cantidad
    context.user_data['donacion_estado'] = "cantidad_seleccionada"
    
    class FakeQuery:
        def __init__(self, message, from_user):
            self.message = message
            self.from_user = from_user
        async def answer(self):
            pass
        async def edit_message_text(self, text, reply_markup, parse_mode):
            await self.message.reply_text(text, reply_markup=reply_markup, parse_mode=parse_mode)
    
    fake_query = FakeQuery(update.message, update.effective_user)
    update.callback_query = fake_query
    
    await donacion_mostrar_resumen(update, context)
    return ConversationHandler.END


# ================= RETIRO CON BOTONES =================

async def retiro_menu(update: Update, context: ContextTypes.DEFAULT_TYPE, alianza_id: str = None):
    """Muestra el menú de retiro con botones interactivos.
    🔒 FIX: acepta alianza_id opcional (extrae de query.data si no viene)."""
    query = update.callback_query
    try:
        await query.answer()
    except Exception:
        pass
    user_id = query.from_user.id
    
    if alianza_id is None:
        alianza_id = query.data.replace("alianza_retirar_menu_", "")
    
    universo_id = await _obtener_universo_seguro(user_id, context)
    if not universo_id:
        await enviar_menu_con_foto(update, "❌ No se pudo determinar tu universo actual.", None, "HTML", IMAGEN_ALIANZABANCO)
        return ConversationHandler.END
    
    alianza_actual, _ = obtener_alianza_usuario(user_id, universo_id)
    if alianza_actual != alianza_id:
        await query.answer("❌ No perteneces a esta alianza", show_alert=True)
        return ConversationHandler.END
    
    if not puede_retirar(user_id, alianza_id, universo_id):
        await query.answer("❌ No tienes permiso para retirar recursos", show_alert=True)
        return ConversationHandler.END
    
    banco_info = obtener_banco(alianza_id, universo_id)
    metal_max = banco_info["metal"]
    cristal_max = banco_info["cristal"]
    deuterio_max = banco_info["deuterio"]
    
    context.user_data['retiro_alianza'] = alianza_id
    context.user_data['retiro_universo'] = universo_id
    context.user_data['retiro_metal_max'] = metal_max
    context.user_data['retiro_cristal_max'] = cristal_max
    context.user_data['retiro_deuterio_max'] = deuterio_max
    context.user_data['retiro_metal'] = 0
    context.user_data['retiro_cristal'] = 0
    context.user_data['retiro_deuterio'] = 0
    
    nombre_alianza = load_json(ALIANZA_DATOS_FILE, {}, universo_id=universo_id).get(alianza_id, {}).get("nombre", "ALIANZA")
    
    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"💸 <b>RETIRAR RECURSOS</b>\n"
        f"🌀 ──────────────── 🌀\n"
        f"🏰 {nombre_alianza}\n\n"
        f"🏦 <b>RECURSOS EN EL BANCO</b>\n"
        f"🔩 Metal: {abreviar_numero(metal_max)}\n"
        f"💎 Cristal: {abreviar_numero(cristal_max)}\n"
        f"🧪 Deuterio: {abreviar_numero(deuterio_max)}\n\n"
        f"Selecciona el recurso y la cantidad a retirar:\n"
        f"🌀 ──────────────── 🌀"
    )
    
    keyboard = [
        [InlineKeyboardButton("🔩 METAL", callback_data=f"retiro_recurso:metal"),
         InlineKeyboardButton("💎 CRISTAL", callback_data=f"retiro_recurso:cristal"),
         InlineKeyboardButton("🧪 DEUTERIO", callback_data=f"retiro_recurso:deuterio")],
        [InlineKeyboardButton("✅ CONFIRMAR RETIRO", callback_data=f"retiro_confirmar_{alianza_id}")],
        [InlineKeyboardButton("❌ CANCELAR", callback_data="menu_alianza")]
    ]
    
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_ALIANZABANCO)
    context.user_data['retiro_estado'] = "seleccionando_recurso"
    # 🔒 FIX: devolvemos el estado para que el ConversationHandler entre correctamente
    return ESPERANDO_CANTIDAD_RETIRO


async def retiro_callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Maneja los callbacks de retiro."""
    query = update.callback_query
    try:
        await query.answer()
    except Exception:
        pass
    data = query.data
    user_id = query.from_user.id
    
    universo_id = context.user_data.get('retiro_universo')
    if not universo_id:
        universo_id = await _obtener_universo_seguro(user_id, context)
    
    alianza_id = context.user_data.get('retiro_alianza')
    
    if data.startswith("retiro_recurso:"):
        recurso = data.replace("retiro_recurso:", "")
        context.user_data['retiro_recurso_actual'] = recurso
        
        if recurso == "metal":
            maximo = context.user_data.get('retiro_metal_max', 0)
            icono = "🔩"
            nombre = "Metal"
        elif recurso == "cristal":
            maximo = context.user_data.get('retiro_cristal_max', 0)
            icono = "💎"
            nombre = "Cristal"
        else:
            maximo = context.user_data.get('retiro_deuterio_max', 0)
            icono = "🧪"
            nombre = "Deuterio"
        
        if maximo <= 0:
            await query.answer(f"❌ No hay {nombre.lower()} disponible en el banco.", show_alert=True)
            return
        
        keyboard = [
            [InlineKeyboardButton("10%", callback_data=f"retiro_cantidad:10"),
             InlineKeyboardButton("25%", callback_data=f"retiro_cantidad:25"),
             InlineKeyboardButton("50%", callback_data=f"retiro_cantidad:50")],
            [InlineKeyboardButton("75%", callback_data=f"retiro_cantidad:75"),
             InlineKeyboardButton("100%", callback_data=f"retiro_cantidad:100"),
             InlineKeyboardButton("📝 PERSONALIZADO", callback_data="retiro_cantidad:personalizado")],
            [InlineKeyboardButton("◀️ VOLVER", callback_data=f"retiro_volver_{alianza_id}")]
        ]
        
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"💸 <b>RETIRAR {nombre.upper()}</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"{icono} <b>{nombre}</b>\n"
            f"📊 Disponible en banco: {abreviar_numero(maximo)}\n\n"
            f"Selecciona la cantidad a retirar:\n"
            f"🌀 ──────────────── 🌀"
        )
        
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_ALIANZABANCO)
        context.user_data['retiro_estado'] = "seleccionando_cantidad"
        
    elif data.startswith("retiro_cantidad:"):
        cantidad_raw = data.replace("retiro_cantidad:", "")
        recurso = context.user_data.get('retiro_recurso_actual', "metal")
        
        if recurso == "metal":
            maximo = context.user_data.get('retiro_metal_max', 0)
            clave = "retiro_metal"
        elif recurso == "cristal":
            maximo = context.user_data.get('retiro_cristal_max', 0)
            clave = "retiro_cristal"
        else:
            maximo = context.user_data.get('retiro_deuterio_max', 0)
            clave = "retiro_deuterio"
        
        if cantidad_raw == "personalizado":
            await enviar_menu_con_foto(
                update,
                f"✏️ Escribe la cantidad de {recurso.upper()} que deseas retirar (máximo {abreviar_numero(maximo)}):\n\nEscribe /cancelar para volver.",
                None,
                "HTML",
                IMAGEN_ALIANZABANCO
            )
            context.user_data['retiro_estado'] = "esperando_cantidad"
            return
        
        try:
            porcentaje = int(cantidad_raw)
            cantidad = int(maximo * (porcentaje / 100))
            if cantidad <= 0:
                await query.answer("❌ La cantidad seleccionada es 0.", show_alert=True)
                return
        except ValueError:
            await query.answer("❌ Cantidad inválida.", show_alert=True)
            return
        
        context.user_data[clave] = cantidad
        context.user_data['retiro_estado'] = "cantidad_seleccionada"
        await retiro_mostrar_resumen(update, context)
        
    elif data.startswith("retiro_volver_"):
        alianza = data.replace("retiro_volver_", "")
        await retiro_menu(update, context, alianza)
        
    elif data.startswith("retiro_confirmar_"):
        await retiro_confirmar(update, context)
        
    elif data.startswith("retiro_eliminar_"):
        recurso = data.replace("retiro_eliminar_", "")
        clave = f"retiro_{recurso}"
        context.user_data[clave] = 0
        await retiro_mostrar_resumen(update, context)


async def retiro_mostrar_resumen(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Muestra el resumen del retiro."""
    query = update.callback_query
    user_id = query.from_user.id
    alianza_id = context.user_data.get('retiro_alianza')
    
    metal = context.user_data.get('retiro_metal', 0)
    cristal = context.user_data.get('retiro_cristal', 0)
    deuterio = context.user_data.get('retiro_deuterio', 0)
    
    total = metal + cristal + deuterio
    if total == 0:
        await enviar_menu_con_foto(update, "❌ No has seleccionado ningún recurso para retirar.", None, "HTML", IMAGEN_ALIANZABANCO)
        return
    
    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"✅ <b>RESUMEN DE RETIRO</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"📦 <b>Recursos a retirar:</b>\n"
        f"🔩 Metal: {abreviar_numero(metal)} {'✅' if metal > 0 else ''}\n"
        f"💎 Cristal: {abreviar_numero(cristal)} {'✅' if cristal > 0 else ''}\n"
        f"🧪 Deuterio: {abreviar_numero(deuterio)} {'✅' if deuterio > 0 else ''}\n\n"
        f"📊 <b>Total:</b> {abreviar_numero(total)} recursos\n\n"
        f"¿Confirmas este retiro?\n"
        f"🌀 ──────────────── 🌀"
    )
    
    keyboard = [
        [InlineKeyboardButton("✅ CONFIRMAR RETIRO", callback_data=f"retiro_ejecutar_{alianza_id}")],
    ]
    
    fila_eliminar = []
    if metal > 0:
        fila_eliminar.append(InlineKeyboardButton("🔩 Eliminar Metal", callback_data="retiro_eliminar_metal"))
    if cristal > 0:
        fila_eliminar.append(InlineKeyboardButton("💎 Eliminar Cristal", callback_data="retiro_eliminar_cristal"))
    if deuterio > 0:
        fila_eliminar.append(InlineKeyboardButton("🧪 Eliminar Deuterio", callback_data="retiro_eliminar_deuterio"))
    if fila_eliminar:
        keyboard.append(fila_eliminar)
    
    keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data=f"retiro_volver_{alianza_id}")])
    keyboard.append([InlineKeyboardButton("❌ CANCELAR", callback_data="menu_alianza")])
    
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_ALIANZABANCO)
    context.user_data['retiro_estado'] = "resumen"


async def retiro_confirmar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Confirma y ejecuta el retiro."""
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    alianza_id = context.user_data.get('retiro_alianza')
    universo_id = context.user_data.get('retiro_universo')
    
    if not alianza_id or not universo_id:
        await enviar_menu_con_foto(update, "❌ Sesión expirada. Vuelve a intentarlo.", None, "HTML", IMAGEN_ALIANZABANCO)
        return
    
    if not puede_retirar(user_id, alianza_id, universo_id):
        await query.answer("❌ No tienes permiso para retirar recursos", show_alert=True)
        return
    
    metal = context.user_data.get('retiro_metal', 0)
    cristal = context.user_data.get('retiro_cristal', 0)
    deuterio = context.user_data.get('retiro_deuterio', 0)
    
    if metal == 0 and cristal == 0 and deuterio == 0:
        await query.answer("❌ No has seleccionado ningún recurso.", show_alert=True)
        return
    
    banco_info = obtener_banco(alianza_id, universo_id)
    if banco_info["metal"] < metal:
        await query.answer("❌ Metal insuficiente en el banco.", show_alert=True)
        return
    if banco_info["cristal"] < cristal:
        await query.answer("❌ Cristal insuficiente en el banco.", show_alert=True)
        return
    if banco_info["deuterio"] < deuterio:
        await query.answer("❌ Deuterio insuficiente en el banco.", show_alert=True)
        return
    
    nuevo_metal = banco_info["metal"] - metal
    nuevo_cristal = banco_info["cristal"] - cristal
    nuevo_deuterio = banco_info["deuterio"] - deuterio
    guardar_banco(alianza_id, nuevo_metal, nuevo_cristal, nuevo_deuterio, universo_id)
    
    recursos_data = load_json(RECURSOS_FILE, {}, universo_id=universo_id)
    recursos = recursos_data.get(str(user_id), {"metal": 0, "cristal": 0, "deuterio": 0})
    recursos['metal'] = recursos.get('metal', 0) + metal
    recursos['cristal'] = recursos.get('cristal', 0) + cristal
    recursos['deuterio'] = recursos.get('deuterio', 0) + deuterio
    recursos_data[str(user_id)] = recursos
    save_json(RECURSOS_FILE, recursos_data, universo_id=universo_id)
    
    username = obtener_username(user_id) or f"Usuario_{user_id}"
    registrar_operacion_banco(alianza_id, user_id, username, "retiro", metal, cristal, deuterio, universo_id)
    
    for key in ['retiro_alianza', 'retiro_universo', 'retiro_metal', 'retiro_cristal', 'retiro_deuterio',
                'retiro_metal_max', 'retiro_cristal_max', 'retiro_deuterio_max', 'retiro_estado',
                'retiro_recurso_actual']:
        context.user_data.pop(key, None)
    
    mensaje = (
        f"✅ <b>RETIRO COMPLETADO</b>\n\n"
        f"Has retirado de la alianza:\n"
    )
    if metal > 0: mensaje += f"🔩 Metal: {abreviar_numero(metal)}\n"
    if cristal > 0: mensaje += f"💎 Cristal: {abreviar_numero(cristal)}\n"
    if deuterio > 0: mensaje += f"🧪 Deuterio: {abreviar_numero(deuterio)}\n"
    mensaje += f"\n💰 Recursos añadidos a tu cuenta.\n🏦 Descontados del banco.\n\n🌀 ──────────────── 🌀"
    
    keyboard = [
        [InlineKeyboardButton("🌍 VOLVER A ALIANZA", callback_data="menu_alianza")],
        [InlineKeyboardButton("📜 VER HISTORIAL", callback_data=f"alianza_historial_{alianza_id}")]
    ]
    
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_ALIANZABANCO)


async def retiro_recibir_cantidad(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Recibe la cantidad personalizada para retiro."""
    user_id = update.effective_user.id
    texto = update.message.text.strip()
    
    if texto.lower() == "/cancelar":
        await update.message.reply_text("❌ Retiro cancelado.")
        return ConversationHandler.END
    
    try:
        cantidad = int(texto)
        if cantidad < 0:
            await update.message.reply_text("❌ La cantidad no puede ser negativa. Intenta de nuevo:")
            return ESPERANDO_CANTIDAD_RETIRO
    except ValueError:
        await update.message.reply_text("❌ Ingresa un número válido. Intenta de nuevo:")
        return ESPERANDO_CANTIDAD_RETIRO
    
    recurso = context.user_data.get('retiro_recurso_actual', "metal")
    
    if recurso == "metal":
        maximo = context.user_data.get('retiro_metal_max', 0)
        clave = "retiro_metal"
    elif recurso == "cristal":
        maximo = context.user_data.get('retiro_cristal_max', 0)
        clave = "retiro_cristal"
    else:
        maximo = context.user_data.get('retiro_deuterio_max', 0)
        clave = "retiro_deuterio"
    
    if cantidad > maximo:
        await update.message.reply_text(f"❌ No puedes retirar más de {abreviar_numero(maximo)}. Intenta de nuevo:")
        return ESPERANDO_CANTIDAD_RETIRO
    
    context.user_data[clave] = cantidad
    context.user_data['retiro_estado'] = "cantidad_seleccionada"
    
    class FakeQuery:
        def __init__(self, message, from_user):
            self.message = message
            self.from_user = from_user
        async def answer(self):
            pass
        async def edit_message_text(self, text, reply_markup, parse_mode):
            await self.message.reply_text(text, reply_markup=reply_markup, parse_mode=parse_mode)
    
    fake_query = FakeQuery(update.message, update.effective_user)
    update.callback_query = fake_query
    
    await retiro_mostrar_resumen(update, context)
    return ConversationHandler.END


# ================= MENU PRINCIPAL =================
@requiere_login
async def menu_alianza_principal(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query:
        logger.warning("⚠️ menu_alianza_principal: query es None")
        return
    await query.answer()
    user_id = query.from_user.id

    universo_id = await _obtener_universo_seguro(user_id, context)
    logger.info(f"🔍 menu_alianza_principal -> universo_id = {universo_id}")

    inicializar_archivos_alianza(universo_id)
    old_universo = get_current_universo()
    set_current_universo(universo_id)

    try:
        username = obtener_username(user_id) or f"Usuario_{user_id}"
        registro_ok = registrar_usuario_alianza(user_id, username, universo_id)
        if registro_ok:
            logger.info(f"✅ Usuario {user_id} verificado/registrado en alianza_usuarios")
        else:
            logger.warning(f"⚠️ No se pudo registrar/verificar usuario {user_id} en alianza_usuarios")

        alianza_id, alianza_datos = obtener_alianza_usuario(user_id, universo_id)
        logger.info(f"📊 Resultado obtener_alianza_usuario: alianza_id={alianza_id}, alianza_datos={alianza_datos}")
        
        if alianza_id and alianza_datos:
            actualizar_estado_usuario_alianza(user_id, "con_alianza", universo_id)
        else:
            actualizar_estado_usuario_alianza(user_id, "sin_alianza", universo_id)

        if alianza_id and alianza_datos:
            await menu_alianza_interno(update, context, alianza_id, alianza_datos, universo_id)
        else:
            await menu_sin_alianza(update, context, universo_id)

    except Exception as e:
        logger.error(f"❌ Error en menu_alianza_principal: {e}")
        import traceback
        traceback.print_exc()
        try:
            await enviar_menu_con_foto(
                update,
                f"❌ Error al cargar el menú de alianzas: {str(e)}\n\nPor favor, intenta de nuevo más tarde.",
                [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal")]],
                "HTML",
                IMAGEN_ALIANZA
            )
        except Exception as e2:
            logger.error(f"❌ Error enviando mensaje de error: {e2}")
    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()

async def menu_sin_alianza(update: Update, context: ContextTypes.DEFAULT_TYPE, universo_id: int):
    query = update.callback_query
    if not query:
        logger.warning("⚠️ menu_sin_alianza: query es None")
        return
    user_id = query.from_user.id
    username_tag = obtener_username(user_id) or f"Usuario_{user_id}"

    logger.info(f"📋 Mostrando menú sin alianza para usuario {user_id} en universo {universo_id}")

    try:
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"🌍 <b>SISTEMA DE ALIANZAS</b> - {username_tag}\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"No perteneces a ninguna alianza.\n\n"
            f"📌 <b>CREAR ALIANZA</b>\n"
            f"🔍 <b>BUSCAR ALIANZA</b>\n\n"
            f"🌀 ──────────────── 🌀"
        )
        keyboard = [
            [InlineKeyboardButton("📌 CREAR ALIANZA", callback_data="alianza_crear"),
             InlineKeyboardButton("🔍 BUSCAR ALIANZA", callback_data="alianza_buscar")],
            [InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal")]
        ]
        logger.info(f"✉️ Enviando menú sin alianza para {user_id}")
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_ALIANZA)
        logger.info(f"✅ Menú sin alianza enviado para {user_id}")
    except Exception as e:
        logger.error(f"❌ Error en menu_sin_alianza: {e}")
        await enviar_menu_con_foto(
            update,
            "❌ Error al mostrar el menú de alianzas. Por favor, intenta de nuevo.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal")]],
            "HTML",
            IMAGEN_ALIANZA
        )

async def menu_alianza_interno(update: Update, context: ContextTypes.DEFAULT_TYPE,
                                alianza_id: str, alianza_datos: dict, universo_id: int):
    query = update.callback_query
    user_id = query.from_user.id
    username_tag = obtener_username(user_id) or f"Usuario_{user_id}"
    banco_info = obtener_banco(alianza_id, universo_id)
    metal, cristal, deuterio = banco_info["metal"], banco_info["cristal"], banco_info["deuterio"]
    nivel_banco = banco_info["nivel"]
    capacidad = calcular_capacidad_banco(nivel_banco)
    miembros = load_json(ALIANZA_MIEMBROS_FILE, {}, universo_id=universo_id)
    total_miembros = len(miembros.get(alianza_id, {}))
    es_fundador = es_fundador_alianza(user_id, alianza_id, universo_id)
    es_admin = es_admin_alianza(user_id, alianza_id, universo_id)
    descripcion = alianza_datos.get("descripcion", "Sin descripcion.")

    factor_defensa_raza = 1.0
    if RAZAS_FACCIONES_DISPONIBLE:
        bonus_raza = obtener_bonificaciones_completas(user_id, universo_id)
        factor_defensa_raza = bonus_raza.get("defensa", 1.0)

    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"🌍 <b>{alianza_datos.get('nombre', 'ALIANZA')}</b> [{alianza_id}]\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"📝 {descripcion}\n\n"
        f"👑 Fundador: {alianza_datos.get('fundador_username', '@Desconocido')}\n"
        f"👥 Miembros: {total_miembros}\n"
        f"📅 Fundacion: {alianza_datos.get('fecha_creacion', 'Desconocida')[:10]}\n\n"
        f"💰 <b>BANCO</b> (Nivel {nivel_banco}/{BANCO_NIVEL_MAX})\n"
        f"📦 Capacidad: {abreviar_numero(capacidad)} por recurso\n"
        f"🔩 {abreviar_numero(metal)}/{abreviar_numero(capacidad)}\n"
        f"💎 {abreviar_numero(cristal)}/{abreviar_numero(capacidad)}\n"
        f"🧪 {abreviar_numero(deuterio)}/{abreviar_numero(capacidad)}\n\n"
        f"📋 <b>TU RANGO:</b> {'👑 Fundador' if es_fundador else '🔰 Administrador' if es_admin else '👤 Miembro'}\n"
    )

    if RAZAS_FACCIONES_DISPONIBLE and factor_defensa_raza != 1.0:
        if factor_defensa_raza > 1.0:
            pct = int((factor_defensa_raza - 1) * 100)
            mensaje += f"🛡️ <b>Raza/Faccion:</b> +{pct}% defensa\n"
        else:
            pct = int((1 - factor_defensa_raza) * 100)
            mensaje += f"🛡️ <b>Raza/Faccion:</b> -{pct}% defensa (malus)\n"

    mensaje += f"\n🌀 ──────────────── 🌀\n"
    mensaje += f"<i>Selecciona una opcion:</i>"

    keyboard = [
        [InlineKeyboardButton("💰 DONAR", callback_data=f"alianza_donar_menu_{alianza_id}"),
         InlineKeyboardButton("💸 RETIRAR", callback_data=f"alianza_retirar_menu_{alianza_id}")],
        [InlineKeyboardButton("📋 MIEMBROS", callback_data=f"alianza_miembros_{alianza_id}"),
         InlineKeyboardButton("💬 CHAT", callback_data=f"alianza_chat_{alianza_id}")],
        [InlineKeyboardButton("📊 ESTADISTICAS", callback_data=f"alianza_stats_{alianza_id}"),
         InlineKeyboardButton("📜 HISTORIAL", callback_data=f"alianza_historial_{alianza_id}")],
    ]
    if es_fundador or es_admin:
        admin_row = [
            InlineKeyboardButton("🔑 PERMISOS", callback_data=f"alianza_permisos_{alianza_id}"),
            InlineKeyboardButton("⚙️ ADMIN", callback_data=f"alianza_admin_{alianza_id}")
        ]
        if nivel_banco < BANCO_NIVEL_MAX:
            admin_row.append(InlineKeyboardButton("🏦 MEJORAR BANCO", callback_data=f"alianza_mejorar_banco_{alianza_id}"))
        keyboard.append(admin_row)
    if not es_fundador:
        keyboard.append([InlineKeyboardButton("🚪 SALIR DE ALIANZA", callback_data=f"alianza_salir_{alianza_id}")])
    keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal")])
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_ALIANZA)

# ================= CREACION DE ALIANZA =================
@requiere_login
async def iniciar_creacion_alianza(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    username_tag = obtener_username(user_id) or f"Usuario_{user_id}"

    universo_id = await _obtener_universo_seguro(user_id, context)
    if not universo_id:
        await enviar_menu_con_foto(
            update,
            "❌ No se pudo determinar tu universo actual.\n\nPor favor, usa /start y selecciona tu universo nuevamente.",
            [[InlineKeyboardButton("🌍 IR AL INICIO", callback_data="start")]],
            "HTML",
            IMAGEN_ALIANZA
        )
        return ConversationHandler.END

    alianza_id, _ = obtener_alianza_usuario(user_id, universo_id)
    if alianza_id:
        await enviar_menu_con_foto(
            update,
            f"🌀 ──────────────── 🌀\n❌ <b>YA PERTENECES A UNA ALIANZA</b>\n🌀 ──────────────── 🌀\n\nDebes salir de tu alianza actual antes de crear una nueva.\n\n🌀 ──────────────── 🌀",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_alianza")]],
            "HTML",
            IMAGEN_ALIANZA
        )
        return ConversationHandler.END

    context.user_data['crear_alianza_universo'] = universo_id
    inicializar_archivos_alianza(universo_id)

    mensaje = (
        f"🌀 ──────────────── 🌀\n📌 <b>CREAR NUEVA ALIANZA</b> - {username_tag}\n"
        f"🌀 ──────────────── 🌀\n\nPaso 1/2: <b>Nombre de la alianza</b>\n\n"
        f"Escribe el nombre (3-30 caracteres, unico).\n\n🌀 ──────────────── 🌀\n<i>Escribe el nombre:</i>"
    )
    await enviar_menu_con_foto(update, mensaje, [[InlineKeyboardButton("❌ CANCELAR", callback_data="menu_alianza")]], "HTML", IMAGEN_ALIANZA)
    return NOMBRE_ALIANZA

async def recibir_nombre_alianza(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    username_tag = obtener_username(user_id) or f"Usuario_{user_id}"
    nombre = update.message.text.strip()
    universo_id = context.user_data.get('crear_alianza_universo')
    if not universo_id:
        universo_id = await _obtener_universo_seguro(user_id, context)
    if not universo_id:
        await update.message.reply_text(
            "❌ No se pudo determinar el universo. Reinicia el proceso con /start.",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("🌍 IR AL INICIO", callback_data="start")
            ]])
        )
        return ConversationHandler.END

    if len(nombre) < 3 or len(nombre) > 30:
        await update.message.reply_text("❌ El nombre debe tener entre 3 y 30 caracteres.\n\nEscribe otro nombre:", parse_mode="HTML")
        return NOMBRE_ALIANZA

    datos = load_json(ALIANZA_DATOS_FILE, {}, universo_id=universo_id)
    for alianza in datos.values():
        if alianza.get("nombre", "").lower() == nombre.lower():
            await update.message.reply_text(f"❌ El nombre '{nombre}' ya esta en uso.\n\nEscribe otro nombre:", parse_mode="HTML")
            return NOMBRE_ALIANZA

    context.user_data['alianza_nombre'] = nombre
    await update.message.reply_text(
        f"🌀 ──────────────── 🌀\n📌 <b>CREAR NUEVA ALIANZA</b> - {username_tag}\n"
        f"🌀 ──────────────── 🌀\n\nPaso 2/2: <b>Etiqueta (tag)</b>\n\n"
        f"Escribe la etiqueta (2-5 letras mayusculas). Ej: IG, AE, COSMO\n\n"
        f"🌀 ──────────────── 🌀\n<i>Escribe la etiqueta:</i>",
        parse_mode="HTML", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("❌ CANCELAR", callback_data="menu_alianza")]]))
    return ETIQUETA_ALIANZA

async def recibir_etiqueta_alianza(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    username_tag = obtener_username(user_id) or f"Usuario_{user_id}"
    etiqueta = update.message.text.strip().upper()
    universo_id = context.user_data.get('crear_alianza_universo')
    if not universo_id:
        universo_id = await _obtener_universo_seguro(user_id, context)
    if not universo_id:
        await update.message.reply_text(
            "❌ No se pudo determinar el universo. Usa /start y selecciona un universo.",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("🌍 IR AL INICIO", callback_data="start")
            ]])
        )
        return ConversationHandler.END

    logger.info(f"🔍 DEBUG - Universo final para crear alianza: {universo_id}")
    if len(etiqueta) < 2 or len(etiqueta) > 5 or not etiqueta.isalpha():
        await update.message.reply_text("❌ La etiqueta debe tener 2-5 letras mayusculas.\n\nEscribe otra:", parse_mode="HTML")
        return ETIQUETA_ALIANZA

    datos = load_json(ALIANZA_DATOS_FILE, {}, universo_id=universo_id)
    if etiqueta in datos:
        await update.message.reply_text(f"❌ La etiqueta '{etiqueta}' ya esta en uso.\n\nEscribe otra:", parse_mode="HTML")
        return ETIQUETA_ALIANZA

    nombre = context.user_data.get('alianza_nombre', 'Alianza sin nombre')
    alianza_id = etiqueta
    ahora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    inicializar_archivos_alianza(universo_id)
    logger.info(f"💾 Guardando en universo {universo_id}, ruta: {get_universe_path(universo_id)}")

    datos[alianza_id] = {
        "id": alianza_id, "nombre": nombre, "etiqueta": etiqueta,
        "fundador": user_id, "fundador_username": username_tag,
        "fecha_creacion": ahora, "descripcion": "", "banco_nivel": 1
    }
    save_json(ALIANZA_DATOS_FILE, datos, universo_id=universo_id)

    miembros = load_json(ALIANZA_MIEMBROS_FILE, {}, universo_id=universo_id)
    if alianza_id not in miembros:
        miembros[alianza_id] = {}
    miembros[alianza_id][str(user_id)] = {
        "user_id": user_id, "username": username_tag,
        "rango": "fundador", "fecha_ingreso": ahora
    }
    save_json(ALIANZA_MIEMBROS_FILE, miembros, universo_id=universo_id)

    banco = load_json(ALIANZA_BANCO_FILE, {}, universo_id=universo_id)
    banco[alianza_id] = {"metal": 0, "cristal": 0, "deuterio": 0}
    save_json(ALIANZA_BANCO_FILE, banco, universo_id=universo_id)

    permisos = load_json(ALIANZA_PERMISOS_FILE, {}, universo_id=universo_id)
    if alianza_id not in permisos:
        permisos[alianza_id] = {}
    permisos[alianza_id]["retiro"] = [user_id]
    save_json(ALIANZA_PERMISOS_FILE, permisos, universo_id=universo_id)

    actualizar_estado_usuario_alianza(user_id, "con_alianza", universo_id)

    context.user_data.pop('alianza_nombre', None)
    context.user_data.pop('crear_alianza_universo', None)

    mensaje = (
        f"🌀 ──────────────── 🌀\n✅ <b>¡ALIANZA CREADA CON EXITO!</b>\n"
        f"🌀 ──────────────── 🌀\n\n📌 <b>{nombre}</b> [{etiqueta}]\n\n"
        f"👑 Fundador: {username_tag}\n📅 Fecha: {ahora[:10]}\n\n"
        f"Ya puedes invitar miembros y gestionar tu alianza.\n\n🌀 ──────────────── 🌀"
    )
    keyboard = [
        [InlineKeyboardButton("🌍 IR A MI ALIANZA", callback_data="menu_alianza")],
        [InlineKeyboardButton("🏠 MENU PRINCIPAL", callback_data="menu_principal")]
    ]
    await update.message.reply_text(text=mensaje, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")
    logger.info(f"✅ Alianza creada: {nombre} [{etiqueta}] por {username_tag} (Univ:{universo_id})")
    return ConversationHandler.END

# ================= BUSQUEDA DE ALIANZA =================
@requiere_login
async def iniciar_busqueda_alianza(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    username_tag = obtener_username(user_id) or f"Usuario_{user_id}"

    universo_id = await _obtener_universo_seguro(user_id, context)
    if not universo_id:
        await enviar_menu_con_foto(update, "❌ No se pudo determinar tu universo actual.", None, "HTML", IMAGEN_ALIANZA)
        return ConversationHandler.END

    alianza_id, _ = obtener_alianza_usuario(user_id, universo_id)
    if alianza_id:
        await enviar_menu_con_foto(
            update,
            f"🌀 ──────────────── 🌀\n❌ <b>YA PERTENECES A UNA ALIANZA</b>\n🌀 ──────────────── 🌀\n\nDebes salir de tu alianza actual antes de buscar otra.\n\n🌀 ──────────────── 🌀",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_alianza")]],
            "HTML",
            IMAGEN_ALIANZA
        )
        return ConversationHandler.END
    context.user_data['buscar_alianza_universo'] = universo_id
    mensaje = (
        f"🌀 ──────────────── 🌀\n🔍 <b>BUSCAR ALIANZA</b> - {username_tag}\n"
        f"🌀 ──────────────── 🌀\n\nEscribe el <b>nombre</b> o la <b>etiqueta</b> de la alianza.\n\n"
        f"Ejemplo: 'Imperio Galactico' o 'IG'\n\n🌀 ──────────────── 🌀\n<i>Escribe el nombre/etiqueta:</i>"
    )
    await enviar_menu_con_foto(update, mensaje, [[InlineKeyboardButton("❌ CANCELAR", callback_data="menu_alianza")]], "HTML", IMAGEN_ALIANZA)
    return BUSCAR_NOMBRE

async def recibir_busqueda_alianza(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    busqueda = update.message.text.strip()
    universo_id = context.user_data.get('buscar_alianza_universo')
    if not universo_id:
        universo_id = await _obtener_universo_seguro(user_id, context)
    if not universo_id:
        await update.message.reply_text("❌ No se pudo determinar el universo.")
        return ConversationHandler.END

    datos = load_json(ALIANZA_DATOS_FILE, {}, universo_id=universo_id)
    alianza_id = None
    alianza_encontrada = None
    if busqueda.upper() in datos:
        alianza_id = busqueda.upper()
        alianza_encontrada = datos[alianza_id]
    else:
        for aid, alianza in datos.items():
            if alianza.get("nombre", "").lower() == busqueda.lower():
                alianza_id = aid
                alianza_encontrada = alianza
                break
    if not alianza_encontrada:
        await update.message.reply_text(f"❌ No se encontro ninguna alianza con '{busqueda}'.\n\nEscribe otro nombre/etiqueta:", parse_mode="HTML")
        return BUSCAR_NOMBRE
    miembros = load_json(ALIANZA_MIEMBROS_FILE, {}, universo_id=universo_id)
    total_miembros = len(miembros.get(alianza_id, {}))
    mensaje = (
        f"🌀 ──────────────── 🌀\n🔍 <b>ALIANZA ENCONTRADA</b>\n"
        f"🌀 ──────────────── 🌀\n\n📌 <b>{alianza_encontrada.get('nombre')}</b> [{alianza_id}]\n"
        f"👑 Fundador: {alianza_encontrada.get('fundador_username')}\n👥 Miembros: {total_miembros}\n"
        f"📅 Fundacion: {alianza_encontrada.get('fecha_creacion', 'Desconocida')[:10]}\n\n"
        f"¿Deseas enviar una solicitud para unirte?\n\n🌀 ──────────────── 🌀"
    )
    keyboard = [[InlineKeyboardButton("✅ ENVIAR SOLICITUD", callback_data=f"alianza_solicitar_{alianza_id}"),
                 InlineKeyboardButton("❌ CANCELAR", callback_data="menu_alianza")]]
    await update.message.reply_text(text=mensaje, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")
    return ConversationHandler.END

# ================= SOLICITUDES =================
@requiere_login
async def enviar_solicitud_alianza(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    username_tag = obtener_username(user_id) or f"Usuario_{user_id}"
    alianza_id = query.data.replace("alianza_solicitar_", "")

    universo_id = await _obtener_universo_seguro(user_id, context)
    if not universo_id:
        await enviar_menu_con_foto(update, "❌ No se pudo determinar tu universo actual.", None, "HTML", IMAGEN_ALIANZA)
        return

    alianza_actual, _ = obtener_alianza_usuario(user_id, universo_id)
    if alianza_actual:
        await enviar_menu_con_foto(
            update,
            "❌ Ya perteneces a una alianza.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_alianza")]],
            "HTML",
            IMAGEN_ALIANZA
        )
        return
    datos = load_json(ALIANZA_DATOS_FILE, {}, universo_id=universo_id)
    if alianza_id not in datos:
        await enviar_menu_con_foto(update, "❌ La alianza ya no existe.", None, "HTML", IMAGEN_ALIANZA)
        return
    solicitudes_data = load_json(ALIANZA_SOLICITUDES_FILE, {}, universo_id=universo_id)
    if alianza_id not in solicitudes_data:
        solicitudes_data[alianza_id] = []
    for s in solicitudes_data[alianza_id]:
        if s["user_id"] == user_id:
            await enviar_menu_con_foto(update, "❌ Ya enviaste una solicitud a esta alianza.", None, "HTML", IMAGEN_ALIANZA)
            return
    solicitudes_data[alianza_id].append({"user_id": user_id, "username": username_tag, "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S")})
    save_json(ALIANZA_SOLICITUDES_FILE, solicitudes_data, universo_id=universo_id)
    miembros = load_json(ALIANZA_MIEMBROS_FILE, {}, universo_id=universo_id)
    for uid_str in miembros.get(alianza_id, {}).keys():
        if es_admin_alianza(int(uid_str), alianza_id, universo_id):
            try:
                await context.bot.send_message(chat_id=int(uid_str), text=f"📨 Nueva solicitud de {username_tag} para unirse a {datos[alianza_id].get('nombre')}. Usa el panel de administracion.", parse_mode="HTML")
            except:
                pass
    await enviar_menu_con_foto(
        update,
        f"✅ Solicitud enviada a los administradores de {datos[alianza_id].get('nombre')}.\nRecibiras una notificacion cuando sea respondida.",
        [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_alianza")]],
        "HTML",
        IMAGEN_ALIANZA
    )
    logger.info(f"📨 Solicitud de {username_tag} para unirse a {alianza_id} (Univ:{universo_id})")

# ================= DONACIONES (FLUJO VIEJO POR TEXTO) =================
@requiere_login
async def iniciar_donacion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    alianza_id = query.data.replace("alianza_donar_", "")

    universo_id = await _obtener_universo_seguro(user_id, context)
    if not universo_id:
        await enviar_menu_con_foto(update, "❌ No se pudo determinar tu universo actual.", None, "HTML", IMAGEN_ALIANZABANCO)
        return ConversationHandler.END

    alianza_actual, _ = obtener_alianza_usuario(user_id, universo_id)
    if alianza_actual != alianza_id:
        await query.answer("❌ No perteneces a esta alianza", show_alert=True)
        return ConversationHandler.END

    context.user_data['donacion_alianza'] = alianza_id
    context.user_data['donacion_universo'] = universo_id
    context.user_data['donacion_metal'] = 0
    context.user_data['donacion_cristal'] = 0
    context.user_data['donacion_deuterio'] = 0
    recursos_data = load_json(RECURSOS_FILE, {}, universo_id=universo_id)
    recursos = recursos_data.get(str(user_id), {"metal": 0, "cristal": 0, "deuterio": 0})
    mensaje = (
        f"🌀 ──────────────── 🌀\n💰 <b>DONAR METAL</b>\n"
        f"🌀 ──────────────── 🌀\n\nTus recursos disponibles: 🔩 {abreviar_numero(recursos.get('metal', 0))}\n\n"
        f"Escribe la cantidad de metal que deseas donar (0 para omitir):\n\n🌀 ──────────────── 🌀"
    )
    await enviar_menu_con_foto(update, mensaje, [[InlineKeyboardButton("❌ CANCELAR", callback_data="menu_alianza")]], "HTML", IMAGEN_ALIANZABANCO)
    return DONACION_METAL

async def recibir_donacion_metal(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    alianza_id = context.user_data.get('donacion_alianza')
    universo_id = context.user_data.get('donacion_universo')
    if not universo_id:
        universo_id = await _obtener_universo_seguro(user_id, context)
        if not universo_id:
            await update.message.reply_text("❌ No se pudo determinar tu universo.")
            return ConversationHandler.END
    if not alianza_id or not universo_id:
        await update.message.reply_text("❌ Sesion expirada")
        return ConversationHandler.END
    try:
        cantidad = int(update.message.text.strip())
    except ValueError:
        await update.message.reply_text("❌ Ingresa un numero valido.")
        return DONACION_METAL
    if cantidad < 0:
        await update.message.reply_text("❌ La cantidad no puede ser negativa.")
        return DONACION_METAL
    if cantidad > 0:
        recursos_data = load_json(RECURSOS_FILE, {}, universo_id=universo_id)
        recursos = recursos_data.get(str(user_id), {})
        if recursos.get('metal', 0) < cantidad:
            await update.message.reply_text(f"❌ No tienes suficiente metal. Disponible: 🔩 {abreviar_numero(recursos.get('metal', 0))}\n\nEscribe otra cantidad:", parse_mode="HTML")
            return DONACION_METAL
    context.user_data['donacion_metal'] = cantidad
    recursos_data = load_json(RECURSOS_FILE, {}, universo_id=universo_id)
    recursos = recursos_data.get(str(user_id), {})
    mensaje = (
        f"🌀 ──────────────── 🌀\n💰 <b>DONAR CRISTAL</b>\n"
        f"🌀 ──────────────── 🌀\n\nTus recursos disponibles: 💎 {abreviar_numero(recursos.get('cristal', 0))}\n\n"
        f"Escribe la cantidad de cristal que deseas donar (0 para omitir):\n\n🌀 ──────────────── 🌀"
    )
    await update.message.reply_text(text=mensaje, parse_mode="HTML")
    return DONACION_CRISTAL

async def recibir_donacion_cristal(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    alianza_id = context.user_data.get('donacion_alianza')
    universo_id = context.user_data.get('donacion_universo')
    if not universo_id:
        universo_id = await _obtener_universo_seguro(user_id, context)
        if not universo_id:
            await update.message.reply_text("❌ No se pudo determinar tu universo.")
            return ConversationHandler.END
    if not alianza_id or not universo_id:
        await update.message.reply_text("❌ Sesion expirada")
        return ConversationHandler.END
    try:
        cantidad = int(update.message.text.strip())
    except ValueError:
        await update.message.reply_text("❌ Ingresa un numero valido.")
        return DONACION_CRISTAL
    if cantidad < 0:
        await update.message.reply_text("❌ La cantidad no puede ser negativa.")
        return DONACION_CRISTAL
    if cantidad > 0:
        recursos_data = load_json(RECURSOS_FILE, {}, universo_id=universo_id)
        recursos = recursos_data.get(str(user_id), {})
        if recursos.get('cristal', 0) < cantidad:
            await update.message.reply_text(f"❌ No tienes suficiente cristal. Disponible: 💎 {abreviar_numero(recursos.get('cristal', 0))}\n\nEscribe otra cantidad:", parse_mode="HTML")
            return DONACION_CRISTAL
    context.user_data['donacion_cristal'] = cantidad
    recursos_data = load_json(RECURSOS_FILE, {}, universo_id=universo_id)
    recursos = recursos_data.get(str(user_id), {})
    mensaje = (
        f"🌀 ──────────────── 🌀\n💰 <b>DONAR DEUTERIO</b>\n"
        f"🌀 ──────────────── 🌀\n\nTus recursos disponibles: 🧪 {abreviar_numero(recursos.get('deuterio', 0))}\n\n"
        f"Escribe la cantidad de deuterio que deseas donar (0 para omitir):\n\n🌀 ──────────────── 🌀"
    )
    await update.message.reply_text(text=mensaje, parse_mode="HTML")
    return DONACION_DEUTERIO

async def recibir_donacion_deuterio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    alianza_id = context.user_data.get('donacion_alianza')
    universo_id = context.user_data.get('donacion_universo')
    if not universo_id:
        universo_id = await _obtener_universo_seguro(user_id, context)
        if not universo_id:
            await update.message.reply_text("❌ No se pudo determinar tu universo.")
            return ConversationHandler.END
    if not alianza_id or not universo_id:
        await update.message.reply_text("❌ Sesion expirada")
        return ConversationHandler.END
    try:
        cantidad = int(update.message.text.strip())
    except ValueError:
        await update.message.reply_text("❌ Ingresa un numero valido.")
        return DONACION_DEUTERIO
    if cantidad < 0:
        await update.message.reply_text("❌ La cantidad no puede ser negativa.")
        return DONACION_DEUTERIO
    if cantidad > 0:
        recursos_data = load_json(RECURSOS_FILE, {}, universo_id=universo_id)
        recursos = recursos_data.get(str(user_id), {})
        if recursos.get('deuterio', 0) < cantidad:
            await update.message.reply_text(f"❌ No tienes suficiente deuterio. Disponible: 🧪 {abreviar_numero(recursos.get('deuterio', 0))}\n\nEscribe otra cantidad:", parse_mode="HTML")
            return DONACION_DEUTERIO
    metal = context.user_data.get('donacion_metal', 0)
    cristal = context.user_data.get('donacion_cristal', 0)
    deuterio = cantidad
    if metal == 0 and cristal == 0 and deuterio == 0:
        await update.message.reply_text("❌ No has donado ningun recurso.", parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🌍 VOLVER A ALIANZA", callback_data="menu_alianza")]]))
        for key in ['donacion_alianza', 'donacion_metal', 'donacion_cristal', 'donacion_universo']:
            context.user_data.pop(key, None)
        return ConversationHandler.END
    ok, msg = verificar_capacidad_banco(alianza_id, metal, cristal, deuterio, universo_id)
    if not ok:
        await update.message.reply_text(f"❌ {msg}\n\nLa donacion no puede completarse.", parse_mode="HTML")
        return ConversationHandler.END
    mensaje = (
        f"🌀 ──────────────── 🌀\n✅ <b>CONFIRMAR DONACION</b>\n"
        f"🌀 ──────────────── 🌀\n\nVas a donar a la alianza:\n\n"
        f"🔩 Metal: {abreviar_numero(metal) if metal > 0 else '0 (omitido)'}\n"
        f"💎 Cristal: {abreviar_numero(cristal) if cristal > 0 else '0 (omitido)'}\n"
        f"🧪 Deuterio: {abreviar_numero(deuterio) if deuterio > 0 else '0 (omitido)'}\n\n"
        f"¿Confirmas esta donacion?\n\n🌀 ──────────────── 🌀"
    )
    keyboard = [[InlineKeyboardButton("✅ CONFIRMAR", callback_data=f"alianza_confirmar_donacion_{alianza_id}_{metal}_{cristal}_{deuterio}"),
                 InlineKeyboardButton("❌ CANCELAR", callback_data="menu_alianza")]]
    await update.message.reply_text(text=mensaje, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")
    return ConversationHandler.END

@requiere_login
async def confirmar_donacion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    partes = query.data.split("_")
    alianza_id = partes[3]
    metal = int(partes[4])
    cristal = int(partes[5])
    deuterio = int(partes[6])
    user_id = query.from_user.id
    username_tag = obtener_username(user_id) or f"Usuario_{user_id}"
    universo_id = context.user_data.get('donacion_universo')
    if not universo_id:
        universo_id = await _obtener_universo_seguro(user_id, context)
    if not universo_id:
        await enviar_menu_con_foto(update, "❌ No se pudo determinar tu universo.", None, "HTML", IMAGEN_ALIANZABANCO)
        return
    ok, msg = verificar_capacidad_banco(alianza_id, metal, cristal, deuterio, universo_id)
    if not ok:
        await enviar_menu_con_foto(update, f"❌ {msg}\n\nLa donacion no pudo completarse.", None, "HTML", IMAGEN_ALIANZABANCO)
        return
    recursos_data = load_json(RECURSOS_FILE, {}, universo_id=universo_id)
    recursos = recursos_data.get(str(user_id), {})
    if metal > 0:
        recursos['metal'] = recursos.get('metal', 0) - metal
    if cristal > 0:
        recursos['cristal'] = recursos.get('cristal', 0) - cristal
    if deuterio > 0:
        recursos['deuterio'] = recursos.get('deuterio', 0) - deuterio
    recursos_data[str(user_id)] = recursos
    save_json(RECURSOS_FILE, recursos_data, universo_id=universo_id)
    banco_info = obtener_banco(alianza_id, universo_id)
    nuevo_metal = banco_info["metal"] + metal
    nuevo_cristal = banco_info["cristal"] + cristal
    nuevo_deuterio = banco_info["deuterio"] + deuterio
    guardar_banco(alianza_id, nuevo_metal, nuevo_cristal, nuevo_deuterio, universo_id)

    registrar_operacion_banco(alianza_id, user_id, username_tag, "donacion", metal, cristal, deuterio, universo_id)

    if MISIONES_DIARIAS_DISPONIBLE:
        total_donado = metal + cristal + deuterio
        if total_donado > 0:
            actualizar_progreso_por_accion(user_id, "recursos_donados", total_donado, universo_id)
            actualizar_progreso_por_accion(user_id, "donaciones_universo", total_donado, universo_id)
            logger.info(f"📋 Misiones diarias: +{total_donado} recursos donados (recursos_donados y donaciones_universo) para usuario {user_id}")

    mensaje = f"✅ <b>DONACION COMPLETADA</b>\n\nHas donado:\n"
    if metal > 0: mensaje += f"🔩 Metal: {abreviar_numero(metal)}\n"
    if cristal > 0: mensaje += f"💎 Cristal: {abreviar_numero(cristal)}\n"
    if deuterio > 0: mensaje += f"🧪 Deuterio: {abreviar_numero(deuterio)}\n"
    mensaje += f"\n💰 Recursos descontados de tu cuenta.\n🏦 Anadidos al banco de la alianza.\n\n🌀 ──────────────── 🌀"
    keyboard = [[InlineKeyboardButton("🌍 VOLVER A ALIANZA", callback_data="menu_alianza")],
                [InlineKeyboardButton("🏠 MENU PRINCIPAL", callback_data="menu_principal")]]
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_ALIANZABANCO)
    logger.info(f"💰 {username_tag} dono {metal}M {cristal}C {deuterio}D a {alianza_id} (Univ:{universo_id})")
    for key in ['donacion_alianza', 'donacion_metal', 'donacion_cristal', 'donacion_universo']:
        context.user_data.pop(key, None)

# ================= RETIRO DE RECURSOS (FLUJO VIEJO POR TEXTO) =================
@requiere_login
async def iniciar_retiro(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    alianza_id = query.data.replace("alianza_retirar_", "")

    universo_id = await _obtener_universo_seguro(user_id, context)
    if not universo_id:
        await enviar_menu_con_foto(update, "❌ No se pudo determinar tu universo actual.", None, "HTML", IMAGEN_ALIANZABANCO)
        return ConversationHandler.END

    alianza_actual, _ = obtener_alianza_usuario(user_id, universo_id)
    if alianza_actual != alianza_id:
        await query.answer("❌ No perteneces a esta alianza", show_alert=True)
        return ConversationHandler.END
    if not puede_retirar(user_id, alianza_id, universo_id):
        await query.answer("❌ No tienes permiso para retirar recursos", show_alert=True)
        return ConversationHandler.END

    context.user_data['retiro_alianza'] = alianza_id
    context.user_data['retiro_universo'] = universo_id
    context.user_data['retiro_metal'] = 0
    context.user_data['retiro_cristal'] = 0
    context.user_data['retiro_deuterio'] = 0
    banco = obtener_banco(alianza_id, universo_id)
    mensaje = (
        f"🌀 ──────────────── 🌀\n💸 <b>RETIRAR METAL</b>\n"
        f"🌀 ──────────────── 🌀\n\n💰 <b>METAL EN BANCO:</b> {abreviar_numero(banco['metal'])}\n\n"
        f"Escribe la cantidad de metal que deseas retirar (0 para omitir):\n\n🌀 ──────────────── 🌀"
    )
    await enviar_menu_con_foto(update, mensaje, [[InlineKeyboardButton("❌ CANCELAR", callback_data="menu_alianza")]], "HTML", IMAGEN_ALIANZABANCO)
    return RETIRO_METAL

async def recibir_retiro_metal(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    alianza_id = context.user_data.get('retiro_alianza')
    universo_id = context.user_data.get('retiro_universo')
    if not universo_id:
        universo_id = await _obtener_universo_seguro(user_id, context)
        if not universo_id:
            await update.message.reply_text("❌ No se pudo determinar tu universo.")
            return ConversationHandler.END
    if not alianza_id or not universo_id:
        await update.message.reply_text("❌ Sesion expirada")
        return ConversationHandler.END
    try:
        cantidad = int(update.message.text.strip())
    except ValueError:
        await update.message.reply_text("❌ Ingresa un numero valido.")
        return RETIRO_METAL
    if cantidad < 0:
        await update.message.reply_text("❌ La cantidad no puede ser negativa.")
        return RETIRO_METAL
    if cantidad > 0:
        banco = obtener_banco(alianza_id, universo_id)
        if banco['metal'] < cantidad:
            await update.message.reply_text(f"❌ Metal insuficiente en banco. Disponible: {abreviar_numero(banco['metal'])}\n\nEscribe otra cantidad:", parse_mode="HTML")
            return RETIRO_METAL
    context.user_data['retiro_metal'] = cantidad
    banco = obtener_banco(alianza_id, universo_id)
    mensaje = (
        f"🌀 ──────────────── 🌀\n💸 <b>RETIRAR CRISTAL</b>\n"
        f"🌀 ──────────────── 🌀\n\n💰 <b>CRISTAL EN BANCO:</b> {abreviar_numero(banco['cristal'])}\n\n"
        f"Escribe la cantidad de cristal que deseas retirar (0 para omitir):\n\n🌀 ──────────────── 🌀"
    )
    await update.message.reply_text(text=mensaje, parse_mode="HTML")
    return RETIRO_CRISTAL

async def recibir_retiro_cristal(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    alianza_id = context.user_data.get('retiro_alianza')
    universo_id = context.user_data.get('retiro_universo')
    if not universo_id:
        universo_id = await _obtener_universo_seguro(user_id, context)
        if not universo_id:
            await update.message.reply_text("❌ No se pudo determinar tu universo.")
            return ConversationHandler.END
    if not alianza_id or not universo_id:
        await update.message.reply_text("❌ Sesion expirada")
        return ConversationHandler.END
    try:
        cantidad = int(update.message.text.strip())
    except ValueError:
        await update.message.reply_text("❌ Ingresa un numero valido.")
        return RETIRO_CRISTAL
    if cantidad < 0:
        await update.message.reply_text("❌ La cantidad no puede ser negativa.")
        return RETIRO_CRISTAL
    if cantidad > 0:
        banco = obtener_banco(alianza_id, universo_id)
        if banco['cristal'] < cantidad:
            await update.message.reply_text(f"❌ Cristal insuficiente en banco. Disponible: {abreviar_numero(banco['cristal'])}\n\nEscribe otra cantidad:", parse_mode="HTML")
            return RETIRO_CRISTAL
    context.user_data['retiro_cristal'] = cantidad
    banco = obtener_banco(alianza_id, universo_id)
    mensaje = (
        f"🌀 ──────────────── 🌀\n💸 <b>RETIRAR DEUTERIO</b>\n"
        f"🌀 ──────────────── 🌀\n\n💰 <b>DEUTERIO EN BANCO:</b> {abreviar_numero(banco['deuterio'])}\n\n"
        f"Escribe la cantidad de deuterio que deseas retirar (0 para omitir):\n\n🌀 ──────────────── 🌀"
    )
    await update.message.reply_text(text=mensaje, parse_mode="HTML")
    return RETIRO_DEUTERIO

async def recibir_retiro_deuterio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    alianza_id = context.user_data.get('retiro_alianza')
    universo_id = context.user_data.get('retiro_universo')
    if not universo_id:
        universo_id = await _obtener_universo_seguro(user_id, context)
        if not universo_id:
            await update.message.reply_text("❌ No se pudo determinar tu universo.")
            return ConversationHandler.END
    if not alianza_id or not universo_id:
        await update.message.reply_text("❌ Sesion expirada")
        return ConversationHandler.END
    try:
        cantidad = int(update.message.text.strip())
    except ValueError:
        await update.message.reply_text("❌ Ingresa un numero valido.")
        return RETIRO_DEUTERIO
    if cantidad < 0:
        await update.message.reply_text("❌ La cantidad no puede ser negativa.")
        return RETIRO_DEUTERIO
    metal = context.user_data.get('retiro_metal', 0)
    cristal = context.user_data.get('retiro_cristal', 0)
    deuterio = cantidad
    if metal == 0 and cristal == 0 and deuterio == 0:
        await update.message.reply_text("❌ No has retirado ningun recurso.", parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🌍 VOLVER A ALIANZA", callback_data="menu_alianza")]]))
        for key in ['retiro_alianza', 'retiro_metal', 'retiro_cristal', 'retiro_universo']:
            context.user_data.pop(key, None)
        return ConversationHandler.END
    banco = obtener_banco(alianza_id, universo_id)
    if metal > 0 and banco['metal'] < metal:
        await update.message.reply_text(f"❌ Metal insuficiente en banco. Disponible: {abreviar_numero(banco['metal'])}", parse_mode="HTML")
        return ConversationHandler.END
    if cristal > 0 and banco['cristal'] < cristal:
        await update.message.reply_text(f"❌ Cristal insuficiente en banco. Disponible: {abreviar_numero(banco['cristal'])}", parse_mode="HTML")
        return ConversationHandler.END
    if deuterio > 0 and banco['deuterio'] < deuterio:
        await update.message.reply_text(f"❌ Deuterio insuficiente en banco. Disponible: {abreviar_numero(banco['deuterio'])}", parse_mode="HTML")
        return ConversationHandler.END
    mensaje = (
        f"🌀 ──────────────── 🌀\n✅ <b>CONFIRMAR RETIRO</b>\n"
        f"🌀 ──────────────── 🌀\n\nVas a retirar de la alianza:\n\n"
        f"🔩 Metal: {abreviar_numero(metal) if metal > 0 else '0 (omitido)'}\n"
        f"💎 Cristal: {abreviar_numero(cristal) if cristal > 0 else '0 (omitido)'}\n"
        f"🧪 Deuterio: {abreviar_numero(deuterio) if deuterio > 0 else '0 (omitido)'}\n\n"
        f"¿Confirmas este retiro?\n\n🌀 ──────────────── 🌀"
    )
    keyboard = [[InlineKeyboardButton("✅ CONFIRMAR", callback_data=f"alianza_confirmar_retiro_{alianza_id}_{metal}_{cristal}_{deuterio}"),
                 InlineKeyboardButton("❌ CANCELAR", callback_data="menu_alianza")]]
    await update.message.reply_text(text=mensaje, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")
    return ConversationHandler.END

@requiere_login
async def confirmar_retiro(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    partes = query.data.split("_")
    alianza_id = partes[3]
    metal = int(partes[4])
    cristal = int(partes[5])
    deuterio = int(partes[6])
    user_id = query.from_user.id
    username_tag = obtener_username(user_id) or f"Usuario_{user_id}"
    universo_id = context.user_data.get('retiro_universo')
    if not universo_id:
        universo_id = await _obtener_universo_seguro(user_id, context)
    if not universo_id:
        await enviar_menu_con_foto(update, "❌ No se pudo determinar tu universo.", None, "HTML", IMAGEN_ALIANZABANCO)
        return
    if not puede_retirar(user_id, alianza_id, universo_id):
        await query.answer("❌ No tienes permiso para retirar", show_alert=True)
        return
    banco = obtener_banco(alianza_id, universo_id)
    if metal > 0 and banco['metal'] < metal:
        await enviar_menu_con_foto(update, "❌ Metal insuficiente en banco.", None, "HTML", IMAGEN_ALIANZABANCO)
        return
    if cristal > 0 and banco['cristal'] < cristal:
        await enviar_menu_con_foto(update, "❌ Cristal insuficiente en banco.", None, "HTML", IMAGEN_ALIANZABANCO)
        return
    if deuterio > 0 and banco['deuterio'] < deuterio:
        await enviar_menu_con_foto(update, "❌ Deuterio insuficiente en banco.", None, "HTML", IMAGEN_ALIANZABANCO)
        return
    nuevo_metal = banco['metal'] - metal
    nuevo_cristal = banco['cristal'] - cristal
    nuevo_deuterio = banco['deuterio'] - deuterio
    guardar_banco(alianza_id, nuevo_metal, nuevo_cristal, nuevo_deuterio, universo_id)
    recursos_data = load_json(RECURSOS_FILE, {}, universo_id=universo_id)
    recursos = recursos_data.get(str(user_id), {"metal": 0, "cristal": 0, "deuterio": 0})
    if metal > 0: recursos['metal'] = recursos.get('metal', 0) + metal
    if cristal > 0: recursos['cristal'] = recursos.get('cristal', 0) + cristal
    if deuterio > 0: recursos['deuterio'] = recursos.get('deuterio', 0) + deuterio
    recursos_data[str(user_id)] = recursos
    save_json(RECURSOS_FILE, recursos_data, universo_id=universo_id)

    registrar_operacion_banco(alianza_id, user_id, username_tag, "retiro", metal, cristal, deuterio, universo_id)

    mensaje = f"✅ <b>RETIRO COMPLETADO</b>\n\nHas retirado:\n"
    if metal > 0: mensaje += f"🔩 Metal: {abreviar_numero(metal)}\n"
    if cristal > 0: mensaje += f"💎 Cristal: {abreviar_numero(cristal)}\n"
    if deuterio > 0: mensaje += f"🧪 Deuterio: {abreviar_numero(deuterio)}\n"
    mensaje += f"\n💰 Recursos anadidos a tu cuenta.\n🏦 Descontados del banco.\n\n🌀 ──────────────── 🌀"
    keyboard = [[InlineKeyboardButton("🌍 VOLVER A ALIANZA", callback_data="menu_alianza")],
                [InlineKeyboardButton("🏠 MENU PRINCIPAL", callback_data="menu_principal")]]
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_ALIANZABANCO)
    logger.info(f"💸 {username_tag} retiro {metal}M {cristal}C {deuterio}D de {alianza_id} (Univ:{universo_id})")
    for key in ['retiro_alianza', 'retiro_metal', 'retiro_cristal', 'retiro_universo']:
        context.user_data.pop(key, None)

# ================= MEJORA DE BANCO =================
@requiere_login
async def iniciar_mejora_banco(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    alianza_id = query.data.replace("alianza_mejorar_banco_", "")

    universo_id = await _obtener_universo_seguro(user_id, context)
    if not universo_id:
        await enviar_menu_con_foto(update, "❌ No se pudo determinar tu universo actual.", None, "HTML", IMAGEN_ALIANZA)
        return ConversationHandler.END

    if not es_admin_alianza(user_id, alianza_id, universo_id):
        await query.answer("❌ No tienes permisos", show_alert=True)
        return ConversationHandler.END
    banco_info = obtener_banco(alianza_id, universo_id)
    nivel_actual = banco_info["nivel"]
    if nivel_actual >= BANCO_NIVEL_MAX:
        await enviar_menu_con_foto(update, f"❌ El banco ya esta en nivel maximo ({BANCO_NIVEL_MAX}).", None, "HTML", IMAGEN_ALIANZA)
        return ConversationHandler.END
    costo = calcular_costo_mejora_banco(nivel_actual)
    nueva_capacidad = calcular_capacidad_banco(nivel_actual + 1)
    recursos = load_json(RECURSOS_FILE, {}, universo_id=universo_id)
    nxt20 = recursos.get(str(user_id), {}).get("nxt20", 0)
    if nxt20 < costo:
        await enviar_menu_con_foto(update, f"❌ Necesitas {abreviar_numero(costo)} NXT-20. Tienes: {abreviar_numero(nxt20)}", None, "HTML", IMAGEN_ALIANZA)
        return ConversationHandler.END
    context.user_data['mejora_banco_alianza'] = alianza_id
    context.user_data['mejora_banco_universo'] = universo_id
    context.user_data['mejora_banco_costo'] = costo
    context.user_data['mejora_banco_nuevo_nivel'] = nivel_actual + 1
    mensaje = (
        f"🌀 ──────────────── 🌀\n🏦 <b>MEJORAR BANCO</b>\n"
        f"🌀 ──────────────── 🌀\n\nBanco actual: Nivel {nivel_actual}\nCapacidad: {abreviar_numero(calcular_capacidad_banco(nivel_actual))} por recurso\n\n"
        f"Banco nuevo: Nivel {nivel_actual + 1}\nCapacidad: {abreviar_numero(nueva_capacidad)} por recurso\n\n"
        f"💰 Costo: {abreviar_numero(costo)} NXT-20\n\n¿Confirmas la mejora?\n\n🌀 ──────────────── 🌀"
    )
    keyboard = [[InlineKeyboardButton("✅ CONFIRMAR", callback_data="alianza_confirmar_mejora_banco"),
                 InlineKeyboardButton("❌ CANCELAR", callback_data="menu_alianza")]]
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_ALIANZA)
    return MEJORAR_BANCO_CONFIRMAR

async def confirmar_mejora_banco(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    alianza_id = context.user_data.get('mejora_banco_alianza')
    universo_id = context.user_data.get('mejora_banco_universo')
    if not universo_id:
        universo_id = await _obtener_universo_seguro(user_id, context)
    if not universo_id:
        await enviar_menu_con_foto(update, "❌ No se pudo determinar tu universo.", None, "HTML", IMAGEN_ALIANZA)
        return ConversationHandler.END
    costo = context.user_data.get('mejora_banco_costo')
    nuevo_nivel = context.user_data.get('mejora_banco_nuevo_nivel')
    if not alianza_id or not universo_id:
        await enviar_menu_con_foto(update, "❌ Sesion expirada", None, "HTML", IMAGEN_ALIANZA)
        return ConversationHandler.END
    recursos = load_json(RECURSOS_FILE, {}, universo_id=universo_id)
    nxt20 = recursos.get(str(user_id), {}).get("nxt20", 0)
    if nxt20 < costo:
        await enviar_menu_con_foto(update, "❌ No tienes suficiente NXT-20.", None, "HTML", IMAGEN_ALIANZA)
        return ConversationHandler.END
    recursos[str(user_id)]["nxt20"] = nxt20 - costo
    save_json(RECURSOS_FILE, recursos, universo_id=universo_id)
    datos = load_json(ALIANZA_DATOS_FILE, {}, universo_id=universo_id)
    if alianza_id not in datos:
        datos[alianza_id] = {}
    datos[alianza_id]["banco_nivel"] = nuevo_nivel
    save_json(ALIANZA_DATOS_FILE, datos, universo_id=universo_id)
    await enviar_menu_con_foto(
        update,
        f"✅ Banco mejorado a nivel {nuevo_nivel}. Capacidad: {abreviar_numero(calcular_capacidad_banco(nuevo_nivel))} por recurso.\nSe han descontado {abreviar_numero(costo)} NXT-20.",
        [[InlineKeyboardButton("🌍 VOLVER A ALIANZA", callback_data="menu_alianza")]],
        "HTML",
        IMAGEN_ALIANZA
    )
    for key in ['mejora_banco_alianza', 'mejora_banco_universo', 'mejora_banco_costo', 'mejora_banco_nuevo_nivel']:
        context.user_data.pop(key, None)
    logger.info(f"🏦 {obtener_username(user_id)} mejoro banco de {alianza_id} a nivel {nuevo_nivel} (Univ:{universo_id})")
    return ConversationHandler.END

# ================= CHAT DE ALIANZA =================
@requiere_login
async def ver_chat_alianza(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id

    universo_id = await _obtener_universo_seguro(user_id, context)
    if not universo_id:
        await enviar_menu_con_foto(update, "❌ No se pudo determinar tu universo actual.", None, "HTML", IMAGEN_ALIANZA)
        return

    alianza_id, alianza_datos = obtener_alianza_usuario(user_id, universo_id)
    if not alianza_id:
        await query.answer("❌ No perteneces a ninguna alianza", show_alert=True)
        return
    mensajes_data = load_json(ALIANZA_MENSAJES_FILE, {}, universo_id=universo_id)
    mensajes = mensajes_data.get(alianza_id, [])
    mensajes = sorted(mensajes, key=lambda x: x["fecha"], reverse=True)[:20]
    texto = f"🌀 ──────────────── 🌀\n💬 <b>CHAT DE {alianza_datos.get('nombre', 'ALIANZA')}</b>\n🌀 ──────────────── 🌀\n\n"
    if not mensajes:
        texto += "📭 No hay mensajes aun.\n\n"
    else:
        for msg in mensajes:
            fecha = msg["fecha"][:16]
            texto += f"<b>{msg['username']}</b> [{fecha}]:\n{msg['texto']}\n\n"
    texto += f"🌀 ──────────────── 🌀"
    keyboard = [[InlineKeyboardButton("✏️ ESCRIBIR MENSAJE", callback_data=f"alianza_escribir_chat_{alianza_id}")],
                [InlineKeyboardButton("🔄 ACTUALIZAR", callback_data=f"alianza_chat_{alianza_id}")],
                [InlineKeyboardButton("◀️ VOLVER", callback_data="menu_alianza")]]
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", IMAGEN_ALIANZA)

@requiere_login
async def iniciar_escribir_chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id

    universo_id = await _obtener_universo_seguro(user_id, context)
    if not universo_id:
        await enviar_menu_con_foto(update, "❌ No se pudo determinar tu universo actual.", None, "HTML", IMAGEN_ALIANZA)
        return ConversationHandler.END

    alianza_id, _ = obtener_alianza_usuario(user_id, universo_id)
    if not alianza_id:
        await query.answer("❌ No perteneces a ninguna alianza", show_alert=True)
        return ConversationHandler.END
    context.user_data['chat_alianza'] = alianza_id
    context.user_data['chat_universo'] = universo_id
    mensaje = (
        f"🌀 ──────────────── 🌀\n✏️ <b>ESCRIBIR MENSAJE</b>\n"
        f"🌀 ──────────────── 🌀\n\nEscribe tu mensaje. Sera visible para todos los miembros.\n\n"
        f"<i>Puedes usar formato HTML: &lt;b&gt;negrita&lt;/b&gt;, etc.</i>\n\n🌀 ──────────────── 🌀"
    )
    keyboard = [[InlineKeyboardButton("❌ CANCELAR", callback_data=f"alianza_chat_{alianza_id}")]]
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_ALIANZA)
    return MENSAJE_TEXTO

async def recibir_mensaje_chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    alianza_id = context.user_data.get('chat_alianza')
    universo_id = context.user_data.get('chat_universo')
    if not universo_id:
        universo_id = await _obtener_universo_seguro(user_id, context)
        if not universo_id:
            await update.message.reply_text("❌ No se pudo determinar tu universo.")
            return ConversationHandler.END
    if not alianza_id or not universo_id:
        await update.message.reply_text("❌ Sesion expirada")
        return ConversationHandler.END
    texto = update.message.text.strip()
    if not texto:
        await update.message.reply_text("❌ El mensaje no puede estar vacio.")
        return MENSAJE_TEXTO
    username = obtener_username(user_id) or f"Usuario_{user_id}"
    mensajes_data = load_json(ALIANZA_MENSAJES_FILE, {}, universo_id=universo_id)
    if alianza_id not in mensajes_data:
        mensajes_data[alianza_id] = []
    mensajes_data[alianza_id].append({"fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "user_id": user_id, "username": username, "texto": texto})
    if len(mensajes_data[alianza_id]) > 20:
        mensajes_data[alianza_id] = mensajes_data[alianza_id][-20:]
    save_json(ALIANZA_MENSAJES_FILE, mensajes_data, universo_id=universo_id)
    await update.message.reply_text("✅ Mensaje enviado al chat de la alianza.",
        reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("💬 VER CHAT", callback_data=f"alianza_chat_{alianza_id}")]]))
    context.user_data.pop('chat_alianza', None)
    context.user_data.pop('chat_universo', None)
    return ConversationHandler.END

# ================= LISTA DE MIEMBROS =================
@requiere_login
async def ver_miembros(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    alianza_id = query.data.replace("alianza_miembros_", "")

    universo_id = await _obtener_universo_seguro(user_id, context)
    if not universo_id:
        await enviar_menu_con_foto(update, "❌ No se pudo determinar tu universo actual.", None, "HTML", IMAGEN_ALIANZA)
        return

    alianza_actual, _ = obtener_alianza_usuario(user_id, universo_id)
    if alianza_actual != alianza_id:
        await query.answer("❌ No perteneces a esta alianza", show_alert=True)
        return
    datos = load_json(ALIANZA_DATOS_FILE, {}, universo_id=universo_id)
    alianza = datos.get(alianza_id, {})
    miembros = load_json(ALIANZA_MIEMBROS_FILE, {}, universo_id=universo_id)
    alianza_miembros = miembros.get(alianza_id, {})
    if not alianza_miembros:
        await enviar_menu_con_foto(update, "❌ No hay miembros registrados.", None, "HTML", IMAGEN_ALIANZA)
        return
    mensaje = f"🌀 ──────────────── 🌀\n📋 <b>MIEMBROS DE {alianza.get('nombre', 'ALIANZA')}</b> [{alianza_id}]\n🌀 ──────────────── 🌀\n\n"
    fundador = None
    admins = []
    normales = []
    for uid_str, miembro in alianza_miembros.items():
        username = miembro.get("username", f"@{uid_str}")
        rango = miembro.get("rango", "miembro")
        if rango == "fundador":
            fundador = f"👑 {username} (ID: <code>{uid_str}</code>)\n"
        elif rango == "admin":
            admins.append(f"🔰 {username} (ID: <code>{uid_str}</code>)\n")
        else:
            normales.append(f"👤 {username} (ID: <code>{uid_str}</code>)\n")
    if fundador: mensaje += f"<b>FUNDADOR:</b>\n{fundador}\n"
    if admins:
        mensaje += f"<b>ADMINISTRADORES:</b>\n"
        for a in admins[:10]: mensaje += a
        if len(admins) > 10: mensaje += f"   ... y {len(admins)-10} mas\n"
        mensaje += "\n"
    if normales:
        mensaje += f"<b>MIEMBROS:</b>\n"
        for n in normales[:15]: mensaje += n
        if len(normales) > 15: mensaje += f"   ... y {len(normales)-15} mas\n"
        mensaje += "\n"
    mensaje += f"📊 <b>TOTAL:</b> {len(alianza_miembros)} miembros\n\n🌀 ──────────────── 🌀"
    keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_alianza")],
                [InlineKeyboardButton("🏠 MENU PRINCIPAL", callback_data="menu_principal")]]
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_ALIANZA)

# ================= SALIR DE ALIANZA =================
@requiere_login
async def salir_alianza(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    username_tag = obtener_username(user_id) or f"Usuario_{user_id}"
    alianza_id = query.data.replace("alianza_salir_", "")

    universo_id = await _obtener_universo_seguro(user_id, context)
    if not universo_id:
        await enviar_menu_con_foto(update, "❌ No se pudo determinar tu universo actual.", None, "HTML", IMAGEN_ALIANZA)
        return

    if es_fundador_alianza(user_id, alianza_id, universo_id):
        await query.answer("❌ Los fundadores no pueden salir, deben disolver la alianza", show_alert=True)
        return
    miembros = load_json(ALIANZA_MIEMBROS_FILE, {}, universo_id=universo_id)
    if alianza_id in miembros and str(user_id) in miembros[alianza_id]:
        del miembros[alianza_id][str(user_id)]
        save_json(ALIANZA_MIEMBROS_FILE, miembros, universo_id=universo_id)
        permisos = load_json(ALIANZA_PERMISOS_FILE, {}, universo_id=universo_id)
        if alianza_id in permisos and user_id in permisos[alianza_id].get("retiro", []):
            permisos[alianza_id]["retiro"].remove(user_id)
            save_json(ALIANZA_PERMISOS_FILE, permisos, universo_id=universo_id)
        actualizar_estado_usuario_alianza(user_id, "sin_alianza", universo_id)
        await enviar_menu_con_foto(
            update,
            "✅ Has salido de la alianza.",
            [[InlineKeyboardButton("🌍 VOLVER", callback_data="menu_alianza")]],
            "HTML",
            IMAGEN_ALIANZA
        )
        logger.info(f"🚪 {username_tag} salio de {alianza_id} (Univ:{universo_id})")
    else:
        await enviar_menu_con_foto(update, "❌ Error al procesar tu solicitud.", None, "HTML", IMAGEN_ALIANZA)

# ================= PANEL DE ADMINISTRACION =================
@requiere_login
async def panel_admin_alianza(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    alianza_id = query.data.replace("alianza_admin_", "")

    universo_id = await _obtener_universo_seguro(user_id, context)
    if not universo_id:
        await enviar_menu_con_foto(update, "❌ No se pudo determinar tu universo actual.", None, "HTML", IMAGEN_ALIANZA)
        return

    if not es_admin_alianza(user_id, alianza_id, universo_id):
        await query.answer("❌ No tienes permisos de administrador", show_alert=True)
        return
    datos = load_json(ALIANZA_DATOS_FILE, {}, universo_id=universo_id)
    alianza = datos.get(alianza_id, {})
    banco_info = obtener_banco(alianza_id, universo_id)
    nivel_banco = banco_info["nivel"]
    mensaje = f"🌀 ──────────────── 🌀\n⚙️ <b>ADMINISTRACION DE {alianza.get('nombre', 'ALIANZA')}</b>\n🌀 ──────────────── 🌀\n\nSelecciona una opcion:\n\n"
    keyboard = [
        [InlineKeyboardButton("📥 SOLICITUDES PENDIENTES", callback_data=f"alianza_solicitudes_{alianza_id}")],
        [InlineKeyboardButton("🔑 GESTIONAR PERMISOS", callback_data=f"alianza_permisos_{alianza_id}")],
        [InlineKeyboardButton("❌ EXPULSAR MIEMBRO", callback_data=f"alianza_expulsar_{alianza_id}")],
        [InlineKeyboardButton("📝 EDITAR DESCRIPCION", callback_data=f"alianza_editar_{alianza_id}")]
    ]
    if nivel_banco < BANCO_NIVEL_MAX:
        keyboard.append([InlineKeyboardButton("🏦 MEJORAR BANCO", callback_data=f"alianza_mejorar_banco_{alianza_id}")])
    if es_fundador_alianza(user_id, alianza_id, universo_id):
        keyboard.append([InlineKeyboardButton("⚠️ DISOLVER ALIANZA", callback_data=f"alianza_disolver_{alianza_id}")])
    keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="menu_alianza")])
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_ALIANZA)

# ================= SOLICITUDES PENDIENTES =================
@requiere_login
async def ver_solicitudes(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    alianza_id = query.data.replace("alianza_solicitudes_", "")

    universo_id = await _obtener_universo_seguro(user_id, context)
    if not universo_id:
        await enviar_menu_con_foto(update, "❌ No se pudo determinar tu universo actual.", None, "HTML", IMAGEN_ALIANZA)
        return

    if not es_admin_alianza(user_id, alianza_id, universo_id):
        await query.answer("❌ No tienes permisos", show_alert=True)
        return
    solicitudes_data = load_json(ALIANZA_SOLICITUDES_FILE, {}, universo_id=universo_id)
    solicitudes = solicitudes_data.get(alianza_id, [])
    if not solicitudes:
        await enviar_menu_con_foto(
            update,
            "📭 No hay solicitudes pendientes.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data=f"alianza_admin_{alianza_id}")]],
            "HTML",
            IMAGEN_ALIANZA
        )
        return
    mensaje = f"🌀 ──────────────── 🌀\n📥 <b>SOLICITUDES PENDIENTES</b>\n🌀 ──────────────── 🌀\n\n"
    keyboard = []
    for sol in solicitudes[:10]:
        uid = sol["user_id"]
        username = sol["username"]
        fecha = sol["fecha"][:16]
        mensaje += f"👤 {username} (ID: <code>{uid}</code>)\n   🕐 {fecha}\n\n"
        keyboard.append([InlineKeyboardButton(f"✅ Aceptar {username}", callback_data=f"alianza_aceptar_solicitud_{alianza_id}_{uid}"),
                         InlineKeyboardButton(f"❌ Rechazar {username}", callback_data=f"alianza_rechazar_solicitud_{alianza_id}_{uid}")])
    keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data=f"alianza_admin_{alianza_id}")])
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_ALIANZA)

@requiere_login
async def aceptar_solicitud(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    partes = query.data.split("_")
    alianza_id = partes[3]
    solicitante_id = int(partes[4])
    admin_id = query.from_user.id

    universo_id = await _obtener_universo_seguro(admin_id, context)
    if not universo_id:
        await enviar_menu_con_foto(update, "❌ No se pudo determinar tu universo actual.", None, "HTML", IMAGEN_ALIANZA)
        return

    if not es_admin_alianza(admin_id, alianza_id, universo_id):
        await query.answer("❌ No tienes permisos", show_alert=True)
        return
    ahora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    username_sol = obtener_username(solicitante_id) or f"Usuario_{solicitante_id}"
    miembros = load_json(ALIANZA_MIEMBROS_FILE, {}, universo_id=universo_id)
    if alianza_id not in miembros:
        miembros[alianza_id] = {}
    miembros[alianza_id][str(solicitante_id)] = {"user_id": solicitante_id, "username": username_sol, "rango": "miembro", "fecha_ingreso": ahora}
    save_json(ALIANZA_MIEMBROS_FILE, miembros, universo_id=universo_id)
    solicitudes_data = load_json(ALIANZA_SOLICITUDES_FILE, {}, universo_id=universo_id)
    if alianza_id in solicitudes_data:
        solicitudes_data[alianza_id] = [s for s in solicitudes_data[alianza_id] if s["user_id"] != solicitante_id]
        save_json(ALIANZA_SOLICITUDES_FILE, solicitudes_data, universo_id=universo_id)
    actualizar_estado_usuario_alianza(solicitante_id, "con_alianza", universo_id)
    datos = load_json(ALIANZA_DATOS_FILE, {}, universo_id=universo_id)
    nombre_alianza = datos.get(alianza_id, {}).get("nombre", alianza_id)
    try:
        await context.bot.send_message(chat_id=solicitante_id, text=f"✅ ¡Solicitud aceptada! Has sido aceptado en <b>{nombre_alianza}</b> [{alianza_id}].\n\nUsa el boton para ir a tu alianza:", parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🌍 VER MI ALIANZA", callback_data="menu_alianza")]]))
    except Exception as e:
        logger.error(f"Error notificando a {solicitante_id}: {e}")
    await enviar_menu_con_foto(
        update,
        f"✅ Solicitud aceptada. {username_sol} ahora es miembro.",
        [[InlineKeyboardButton("🌍 VER ALIANZA", callback_data="menu_alianza")]],
        "HTML",
        IMAGEN_ALIANZA
    )
    logger.info(f"✅ {username_sol} aceptado en {alianza_id} por {obtener_username(admin_id)} (Univ:{universo_id})")

@requiere_login
async def rechazar_solicitud(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    partes = query.data.split("_")
    alianza_id = partes[3]
    solicitante_id = int(partes[4])
    admin_id = query.from_user.id

    universo_id = await _obtener_universo_seguro(admin_id, context)
    if not universo_id:
        await enviar_menu_con_foto(update, "❌ No se pudo determinar tu universo actual.", None, "HTML", IMAGEN_ALIANZA)
        return

    if not es_admin_alianza(admin_id, alianza_id, universo_id):
        await query.answer("❌ No tienes permisos", show_alert=True)
        return
    username_sol = obtener_username(solicitante_id) or f"Usuario_{solicitante_id}"
    solicitudes_data = load_json(ALIANZA_SOLICITUDES_FILE, {}, universo_id=universo_id)
    if alianza_id in solicitudes_data:
        solicitudes_data[alianza_id] = [s for s in solicitudes_data[alianza_id] if s["user_id"] != solicitante_id]
        save_json(ALIANZA_SOLICITUDES_FILE, solicitudes_data, universo_id=universo_id)
    datos = load_json(ALIANZA_DATOS_FILE, {}, universo_id=universo_id)
    nombre_alianza = datos.get(alianza_id, {}).get("nombre", alianza_id)
    try:
        await context.bot.send_message(chat_id=solicitante_id, text=f"❌ Tu solicitud para unirte a <b>{nombre_alianza}</b> ha sido rechazada.", parse_mode="HTML")
    except:
        pass
    await enviar_menu_con_foto(
        update,
        f"❌ Solicitud rechazada. {username_sol} ha sido notificado.",
        [[InlineKeyboardButton("◀️ VOLVER", callback_data=f"alianza_solicitudes_{alianza_id}")]],
        "HTML",
        IMAGEN_ALIANZA
    )
    logger.info(f"❌ {username_sol} rechazado en {alianza_id} por {obtener_username(admin_id)} (Univ:{universo_id})")

# ================= EXPULSAR MIEMBRO =================
@requiere_login
async def expulsar_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    alianza_id = query.data.replace("alianza_expulsar_", "")

    universo_id = await _obtener_universo_seguro(user_id, context)
    if not universo_id:
        await enviar_menu_con_foto(update, "❌ No se pudo determinar tu universo actual.", None, "HTML", IMAGEN_ALIANZA)
        return

    if not es_admin_alianza(user_id, alianza_id, universo_id):
        await query.answer("❌ No tienes permisos", show_alert=True)
        return
    miembros = load_json(ALIANZA_MIEMBROS_FILE, {}, universo_id=universo_id)
    alianza_miembros = miembros.get(alianza_id, {})
    datos = load_json(ALIANZA_DATOS_FILE, {}, universo_id=universo_id)
    fundador_id = datos.get(alianza_id, {}).get("fundador")
    mensaje = f"🌀 ──────────────── 🌀\n❌ <b>EXPULSAR MIEMBRO</b>\n🌀 ──────────────── 🌀\n\nSelecciona el miembro a expulsar:\n\n"
    keyboard = []
    for uid_str, miembro in alianza_miembros.items():
        uid = int(uid_str)
        if uid == fundador_id or uid == user_id:
            continue
        username = miembro.get("username", f"@{uid}")
        keyboard.append([InlineKeyboardButton(f"❌ {username}", callback_data=f"alianza_confirmar_expulsion_{alianza_id}_{uid}")])
    keyboard.append([InlineKeyboardButton("◀️ CANCELAR", callback_data=f"alianza_admin_{alianza_id}")])
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_ALIANZA)

@requiere_login
async def confirmar_expulsion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    partes = query.data.split("_")
    alianza_id = partes[3]
    miembro_id = int(partes[4])
    admin_id = query.from_user.id

    universo_id = await _obtener_universo_seguro(admin_id, context)
    if not universo_id:
        await enviar_menu_con_foto(update, "❌ No se pudo determinar tu universo actual.", None, "HTML", IMAGEN_ALIANZA)
        return

    if not es_admin_alianza(admin_id, alianza_id, universo_id):
        await query.answer("❌ No tienes permisos", show_alert=True)
        return
    miembros = load_json(ALIANZA_MIEMBROS_FILE, {}, universo_id=universo_id)
    if alianza_id in miembros and str(miembro_id) in miembros[alianza_id]:
        del miembros[alianza_id][str(miembro_id)]
        save_json(ALIANZA_MIEMBROS_FILE, miembros, universo_id=universo_id)
        permisos = load_json(ALIANZA_PERMISOS_FILE, {}, universo_id=universo_id)
        if alianza_id in permisos and miembro_id in permisos[alianza_id].get("retiro", []):
            permisos[alianza_id]["retiro"].remove(miembro_id)
            save_json(ALIANZA_PERMISOS_FILE, permisos, universo_id=universo_id)
        actualizar_estado_usuario_alianza(miembro_id, "sin_alianza", universo_id)
        username = obtener_username(miembro_id) or f"Usuario_{miembro_id}"
        await enviar_menu_con_foto(
            update,
            f"✅ Miembro {username} expulsado.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data=f"alianza_admin_{alianza_id}")]],
            "HTML",
            IMAGEN_ALIANZA
        )
        logger.info(f"❌ {username} expulsado de {alianza_id} por {obtener_username(admin_id)} (Univ:{universo_id})")
    else:
        await enviar_menu_con_foto(update, "❌ Error al expulsar.", None, "HTML", IMAGEN_ALIANZA)

# ================= EDITAR DESCRIPCION =================
@requiere_login
async def editar_descripcion_inicio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    alianza_id = query.data.replace("alianza_editar_", "")

    universo_id = await _obtener_universo_seguro(user_id, context)
    if not universo_id:
        await enviar_menu_con_foto(update, "❌ No se pudo determinar tu universo actual.", None, "HTML", IMAGEN_ALIANZA)
        return ConversationHandler.END

    if not es_admin_alianza(user_id, alianza_id, universo_id):
        await query.answer("❌ No tienes permisos", show_alert=True)
        return ConversationHandler.END
    context.user_data['editando_desc_alianza'] = alianza_id
    context.user_data['editando_desc_universo'] = universo_id
    mensaje = (
        f"🌀 ──────────────── 🌀\n📝 <b>EDITAR DESCRIPCION</b>\n"
        f"🌀 ──────────────── 🌀\n\nEscribe la nueva descripcion (max 200 caracteres):\n\n"
        f"<i>Puedes usar el boton CANCELAR para abortar.</i>"
    )
    await enviar_menu_con_foto(update, mensaje, [[InlineKeyboardButton("❌ CANCELAR", callback_data=f"alianza_admin_{alianza_id}")]], "HTML", IMAGEN_ALIANZA)
    return EDITAR_DESCRIPCION

async def recibir_nueva_descripcion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    alianza_id = context.user_data.get('editando_desc_alianza')
    universo_id = context.user_data.get('editando_desc_universo')
    if not universo_id:
        universo_id = await _obtener_universo_seguro(user_id, context)
        if not universo_id:
            await update.message.reply_text("❌ No se pudo determinar tu universo.")
            return ConversationHandler.END
    if not alianza_id or not universo_id:
        await update.message.reply_text("❌ Sesion expirada")
        return ConversationHandler.END
    texto = update.message.text.strip()
    if len(texto) > 200:
        await update.message.reply_text("❌ La descripcion no puede exceder 200 caracteres. Intenta de nuevo.")
        return EDITAR_DESCRIPCION
    datos = load_json(ALIANZA_DATOS_FILE, {}, universo_id=universo_id)
    if alianza_id not in datos:
        await update.message.reply_text("❌ Alianza no encontrada")
        return ConversationHandler.END
    datos[alianza_id]["descripcion"] = texto
    save_json(ALIANZA_DATOS_FILE, datos, universo_id=universo_id)
    await update.message.reply_text("✅ Descripcion actualizada.",
        reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🌍 VOLVER A ALIANZA", callback_data="menu_alianza")]]))
    context.user_data.pop('editando_desc_alianza', None)
    context.user_data.pop('editando_desc_universo', None)
    return ConversationHandler.END

# ================= DISOLVER ALIANZA =================
@requiere_login
async def disolver_confirmar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    alianza_id = query.data.replace("alianza_disolver_", "")

    universo_id = await _obtener_universo_seguro(user_id, context)
    if not universo_id:
        await enviar_menu_con_foto(update, "❌ No se pudo determinar tu universo actual.", None, "HTML", IMAGEN_ALIANZA)
        return ConversationHandler.END

    if not es_fundador_alianza(user_id, alianza_id, universo_id):
        await query.answer("❌ Solo el fundador puede disolver la alianza", show_alert=True)
        return ConversationHandler.END
    context.user_data['disolver_alianza'] = alianza_id
    context.user_data['disolver_universo'] = universo_id
    mensaje = (
        f"🌀 ──────────────── 🌀\n⚠️ <b>DISOLVER ALIANZA</b>\n"
        f"🌀 ──────────────── 🌀\n\n¿Estas seguro de que quieres disolver la alianza?\n"
        f"Esta accion es irreversible y todos los datos se perderan.\n\n"
        f"<i>Confirma escribiendo 'DISOLVER' exactamente:</i>"
    )
    await enviar_menu_con_foto(update, mensaje, [[InlineKeyboardButton("❌ CANCELAR", callback_data="menu_alianza")]], "HTML", IMAGEN_ALIANZA)
    return DISOLVER_CONFIRMAR

async def disolver_ejecutar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    alianza_id = context.user_data.get('disolver_alianza')
    universo_id = context.user_data.get('disolver_universo')
    if not universo_id:
        universo_id = await _obtener_universo_seguro(user_id, context)
        if not universo_id:
            await update.message.reply_text("❌ No se pudo determinar tu universo.")
            return ConversationHandler.END
    if not alianza_id or not universo_id:
        await update.message.reply_text("❌ Sesion expirada")
        return ConversationHandler.END
    texto = update.message.text.strip()
    if texto != "DISOLVER":
        await update.message.reply_text("❌ Confirmacion incorrecta. Operacion cancelada.",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_alianza")]]))
        context.user_data.pop('disolver_alianza', None)
        context.user_data.pop('disolver_universo', None)
        return ConversationHandler.END
    archivos = [ALIANZA_DATOS_FILE, ALIANZA_MIEMBROS_FILE, ALIANZA_BANCO_FILE,
                ALIANZA_PERMISOS_FILE, ALIANZA_MENSAJES_FILE, ALIANZA_SOLICITUDES_FILE,
                ALIANZA_HISTORIAL_FILE]
    for archivo in archivos:
        data = load_json(archivo, {}, universo_id=universo_id)
        if alianza_id in data:
            del data[alianza_id]
            save_json(archivo, data, universo_id=universo_id)
    await update.message.reply_text("✅ La alianza ha sido disuelta.",
        reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🌍 VOLVER", callback_data="menu_alianza")]]))
    context.user_data.pop('disolver_alianza', None)
    context.user_data.pop('disolver_universo', None)
    logger.info(f"💥 Alianza {alianza_id} disuelta por {obtener_username(user_id)} (Univ:{universo_id})")
    return ConversationHandler.END

# ================= GESTIONAR PERMISOS =================
@requiere_login
async def gestionar_permisos(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    alianza_id = query.data.replace("alianza_permisos_", "")

    universo_id = await _obtener_universo_seguro(user_id, context)
    if not universo_id:
        await enviar_menu_con_foto(update, "❌ No se pudo determinar tu universo actual.", None, "HTML", IMAGEN_ALIANZA)
        return

    if not es_admin_alianza(user_id, alianza_id, universo_id):
        await query.answer("❌ No tienes permisos", show_alert=True)
        return
    datos = load_json(ALIANZA_DATOS_FILE, {}, universo_id=universo_id)
    fundador_id = datos.get(alianza_id, {}).get("fundador")
    miembros = load_json(ALIANZA_MIEMBROS_FILE, {}, universo_id=universo_id)
    alianza_miembros = miembros.get(alianza_id, {})
    permisos = load_json(ALIANZA_PERMISOS_FILE, {}, universo_id=universo_id)
    retiro_permisos = permisos.get(alianza_id, {}).get("retiro", [])
    mensaje = f"🌀 ──────────────── 🌀\n🔑 <b>PERMISOS DE RETIRO</b>\n🌀 ──────────────── 🌀\n\nLos miembros con permiso pueden retirar recursos del banco.\n\n<b>MIEMBROS CON PERMISO:</b>\n"
    if not retiro_permisos:
        mensaje += "   ❌ No hay miembros con permiso de retiro.\n\n"
    else:
        for uid in retiro_permisos[:10]:
            miembro = alianza_miembros.get(str(uid), {})
            username = miembro.get("username", f"@{uid}")
            mensaje += f"   ✅ {username}\n"
        if len(retiro_permisos) > 10:
            mensaje += f"   ... y {len(retiro_permisos)-10} mas\n"
        mensaje += "\n"
    mensaje += f"<i>Selecciona un miembro para dar/quitar permiso:</i>\n\n🌀 ──────────────── 🌀"
    keyboard = []
    fila = []
    for uid_str, miembro in alianza_miembros.items():
        uid = int(uid_str)
        if uid == fundador_id:
            continue
        username = miembro.get("username", f"@{uid}")[:10]
        tiene = uid in retiro_permisos
        prefijo = "✅" if tiene else "❌"
        fila.append(InlineKeyboardButton(f"{prefijo} {username}", callback_data=f"alianza_toggle_permiso_{alianza_id}_{uid}"))
        if len(fila) == 2:
            keyboard.append(fila)
            fila = []
    if fila:
        keyboard.append(fila)
    keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="menu_alianza")])
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_ALIANZA)

@requiere_login
async def toggle_permiso(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    partes = query.data.split("_")
    alianza_id = partes[3]
    miembro_id = int(partes[4])
    admin_id = query.from_user.id

    universo_id = await _obtener_universo_seguro(admin_id, context)
    if not universo_id:
        await enviar_menu_con_foto(update, "❌ No se pudo determinar tu universo actual.", None, "HTML", IMAGEN_ALIANZA)
        return

    if not es_admin_alianza(admin_id, alianza_id, universo_id):
        await query.answer("❌ No tienes permisos", show_alert=True)
        return
    permisos = load_json(ALIANZA_PERMISOS_FILE, {}, universo_id=universo_id)
    if alianza_id not in permisos:
        permisos[alianza_id] = {"retiro": []}
    if miembro_id in permisos[alianza_id].get("retiro", []):
        permisos[alianza_id]["retiro"].remove(miembro_id)
        accion = "quitado"
    else:
        permisos[alianza_id]["retiro"].append(miembro_id)
        accion = "otorgado"
    save_json(ALIANZA_PERMISOS_FILE, permisos, universo_id=universo_id)
    miembro_username = obtener_username(miembro_id) or f"Usuario_{miembro_id}"
    admin_username = obtener_username(admin_id) or f"Usuario_{admin_id}"
    await enviar_menu_con_foto(
        update,
        f"✅ Permiso de retiro {accion.upper()}\n\nMiembro: {miembro_username}\nAccion: {accion}\nAdmin: {admin_username}",
        [[InlineKeyboardButton("◀️ VOLVER", callback_data=f"alianza_permisos_{alianza_id}")]],
        "HTML",
        IMAGEN_ALIANZA
    )
    logger.info(f"🔑 Permiso de retiro {accion} para {miembro_username} por {admin_username} (Univ:{universo_id})")

# ================= 🆕 FUNCIÓN PARA VERIFICAR SI SON ALIADOS =================
def es_aliado(user_id: int, target_id: int, universo_id: int) -> bool:
    if not universo_id:
        return False
    alianza_user, _ = obtener_alianza_usuario(user_id, universo_id)
    alianza_target, _ = obtener_alianza_usuario(target_id, universo_id)
    return alianza_user is not None and alianza_user == alianza_target

# ================= CANCELAR CONVERSACION =================
async def cancelar_conversacion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🔒 FIX: maneja tanto callback_query como message (antes crasheaba al pulsar CANCELAR desde botón)."""
    user_id = update.effective_user.id
    keys_to_clear = ['alianza_nombre', 'crear_alianza_universo', 'donacion_alianza', 'donacion_metal', 'donacion_cristal', 'donacion_universo',
                     'retiro_alianza', 'retiro_metal', 'retiro_cristal', 'retiro_universo', 'mejora_banco_alianza', 'mejora_banco_costo',
                     'mejora_banco_nuevo_nivel', 'mejora_banco_universo', 'chat_alianza', 'chat_universo', 'editando_desc_alianza',
                     'editando_desc_universo', 'disolver_alianza', 'disolver_universo', 'buscar_alianza_universo',
                     'donacion_metal_max', 'donacion_cristal_max', 'donacion_deuterio_max', 'donacion_estado',
                     'donacion_recurso_actual', 'retiro_metal_max', 'retiro_cristal_max', 'retiro_deuterio_max',
                     'retiro_estado', 'retiro_recurso_actual']
    for key in keys_to_clear:
        context.user_data.pop(key, None)
    
    keyboard = [[InlineKeyboardButton("🌍 VOLVER A ALIANZA", callback_data="menu_alianza")]]
    mensaje = "❌ Operacion cancelada."
    
    if update.callback_query:
        try:
            await update.callback_query.answer()
        except Exception:
            pass
        try:
            await update.callback_query.edit_message_text(
                mensaje,
                reply_markup=InlineKeyboardMarkup(keyboard),
                parse_mode="HTML"
            )
        except Exception:
            try:
                if update.callback_query.message:
                    await update.callback_query.message.reply_text(
                        mensaje,
                        reply_markup=InlineKeyboardMarkup(keyboard),
                        parse_mode="HTML"
                    )
            except Exception:
                pass
    elif update.message:
        await update.message.reply_text(
            mensaje,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="HTML"
        )
    return ConversationHandler.END

# ================= HANDLER PRINCIPAL DE CALLBACKS =================
async def alianza_callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Manejador de callbacks para alianzas.
    🔒 FIX: los patrones específicos (alianza_donar_menu_, alianza_retirar_menu_) se evalúan ANTES
    que los genéricos (alianza_donar_, alianza_retirar_) para evitar que los botones del menú
    principal queden atrapados por el flujo viejo por texto.
    """
    query = update.callback_query
    data = query.data
    if data == "menu_alianza":
        await menu_alianza_principal(update, context)
        return ConversationHandler.END
    elif data == "alianza_crear":
        return await iniciar_creacion_alianza(update, context)
    elif data == "alianza_buscar":
        return await iniciar_busqueda_alianza(update, context)
    elif data.startswith("alianza_solicitar_"):
        await enviar_solicitud_alianza(update, context)
    # 🔒 FIX: patrones ESPECÍFICOS primero (botones nuevos con menú interactivo)
    elif data.startswith("alianza_donar_menu_"):
        alianza_id = data.replace("alianza_donar_menu_", "")
        await donacion_menu(update, context, alianza_id)
    elif data.startswith("alianza_retirar_menu_"):
        alianza_id = data.replace("alianza_retirar_menu_", "")
        await retiro_menu(update, context, alianza_id)
    # 🔽 Patrones GENÉRICOS después (flujo viejo por texto)
    elif data.startswith("alianza_donar_"):
        return await iniciar_donacion(update, context)
    elif data.startswith("alianza_confirmar_donacion_"):
        await confirmar_donacion(update, context)
    elif data.startswith("alianza_retirar_"):
        return await iniciar_retiro(update, context)
    elif data.startswith("alianza_confirmar_retiro_"):
        await confirmar_retiro(update, context)
    elif data.startswith("alianza_miembros_"):
        await ver_miembros(update, context)
    elif data.startswith("alianza_salir_"):
        await salir_alianza(update, context)
    elif data.startswith("alianza_admin_"):
        await panel_admin_alianza(update, context)
    elif data.startswith("alianza_permisos_"):
        await gestionar_permisos(update, context)
    elif data.startswith("alianza_toggle_permiso_"):
        await toggle_permiso(update, context)
    elif data.startswith("alianza_mejorar_banco_"):
        return await iniciar_mejora_banco(update, context)
    elif data == "alianza_confirmar_mejora_banco":
        return await confirmar_mejora_banco(update, context)
    elif data.startswith("alianza_chat_"):
        await ver_chat_alianza(update, context)
    elif data.startswith("alianza_escribir_chat_"):
        return await iniciar_escribir_chat(update, context)
    elif data.startswith("alianza_solicitudes_"):
        await ver_solicitudes(update, context)
    elif data.startswith("alianza_aceptar_solicitud_"):
        await aceptar_solicitud(update, context)
    elif data.startswith("alianza_rechazar_solicitud_"):
        await rechazar_solicitud(update, context)
    elif data.startswith("alianza_expulsar_"):
        await expulsar_menu(update, context)
    elif data.startswith("alianza_confirmar_expulsion_"):
        await confirmar_expulsion(update, context)
    elif data.startswith("alianza_editar_"):
        return await editar_descripcion_inicio(update, context)
    elif data.startswith("alianza_disolver_"):
        return await disolver_confirmar(update, context)
    elif data.startswith("alianza_historial_"):
        await ver_historial_banco(update, context)
    elif data.startswith("donacion_"):
        await donacion_callback_handler(update, context)
    elif data.startswith("retiro_"):
        await retiro_callback_handler(update, context)
    return ConversationHandler.END

# ================= CONVERSATION HANDLERS =================
def obtener_conversation_handlers():
    crear_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(iniciar_creacion_alianza, pattern="^alianza_crear$")],
        states={NOMBRE_ALIANZA: [MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_nombre_alianza)],
                ETIQUETA_ALIANZA: [MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_etiqueta_alianza)]},
        fallbacks=[CommandHandler("cancelar", cancelar_conversacion)],
        per_message=False
    )
    buscar_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(iniciar_busqueda_alianza, pattern="^alianza_buscar$")],
        states={BUSCAR_NOMBRE: [MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_busqueda_alianza)]},
        fallbacks=[CommandHandler("cancelar", cancelar_conversacion)],
        per_message=False
    )
    # 🔒 FIX: negative lookahead para no capturar alianza_donar_menu_XX (flujo nuevo)
    donacion_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(iniciar_donacion, pattern="^alianza_donar_(?!menu_)")],
        states={DONACION_METAL: [MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_donacion_metal)],
                DONACION_CRISTAL: [MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_donacion_cristal)],
                DONACION_DEUTERIO: [MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_donacion_deuterio)]},
        fallbacks=[CommandHandler("cancelar", cancelar_conversacion)],
        per_message=False
    )
    # 🔒 FIX: negative lookahead para no capturar alianza_retirar_menu_XX (flujo nuevo)
    retiro_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(iniciar_retiro, pattern="^alianza_retirar_(?!menu_)")],
        states={RETIRO_METAL: [MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_retiro_metal)],
                RETIRO_CRISTAL: [MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_retiro_cristal)],
                RETIRO_DEUTERIO: [MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_retiro_deuterio)]},
        fallbacks=[CommandHandler("cancelar", cancelar_conversacion)],
        per_message=False
    )
    mejora_banco_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(iniciar_mejora_banco, pattern="^alianza_mejorar_banco_")],
        states={MEJORAR_BANCO_CONFIRMAR: [CallbackQueryHandler(confirmar_mejora_banco, pattern="^alianza_confirmar_mejora_banco$")]},
        fallbacks=[CommandHandler("cancelar", cancelar_conversacion)],
        per_message=False
    )
    chat_escribir_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(iniciar_escribir_chat, pattern="^alianza_escribir_chat_")],
        states={MENSAJE_TEXTO: [MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_mensaje_chat)]},
        fallbacks=[CommandHandler("cancelar", cancelar_conversacion)],
        per_message=False
    )
    editar_desc_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(editar_descripcion_inicio, pattern="^alianza_editar_")],
        states={EDITAR_DESCRIPCION: [MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_nueva_descripcion)]},
        fallbacks=[CommandHandler("cancelar", cancelar_conversacion)],
        per_message=False
    )
    disolver_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(disolver_confirmar, pattern="^alianza_disolver_")],
        states={DISOLVER_CONFIRMAR: [MessageHandler(filters.TEXT & ~filters.COMMAND, disolver_ejecutar)]},
        fallbacks=[CommandHandler("cancelar", cancelar_conversacion)],
        per_message=False
    )
    # 🔒 FIX: donacion_botones_handler ahora tiene fallback para el callback "menu_alianza"
    # para que la conversación no quede colgada si el usuario cancela.
    donacion_botones_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(donacion_menu, pattern="^alianza_donar_menu_")],
        states={ESPERANDO_CANTIDAD_DONACION: [MessageHandler(filters.TEXT & ~filters.COMMAND, donacion_recibir_cantidad)]},
        fallbacks=[
            CommandHandler("cancelar", cancelar_conversacion),
            CallbackQueryHandler(cancelar_conversacion, pattern="^menu_alianza$")
        ],
        per_message=False
    )
    # 🔒 FIX: retiro_botones_handler ahora tiene fallback para el callback "menu_alianza"
    retiro_botones_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(retiro_menu, pattern="^alianza_retirar_menu_")],
        states={ESPERANDO_CANTIDAD_RETIRO: [MessageHandler(filters.TEXT & ~filters.COMMAND, retiro_recibir_cantidad)]},
        fallbacks=[
            CommandHandler("cancelar", cancelar_conversacion),
            CallbackQueryHandler(cancelar_conversacion, pattern="^menu_alianza$")
        ],
        per_message=False
    )
    return [crear_handler, buscar_handler, donacion_handler, retiro_handler,
            mejora_banco_handler, chat_escribir_handler, editar_desc_handler,
            disolver_handler, donacion_botones_handler, retiro_botones_handler]

# ================= EXPORTAR =================
__all__ = [
    'menu_alianza_principal',
    'alianza_callback_handler',
    'obtener_conversation_handlers',
    'inicializar_archivos_alianza',
    'es_aliado'
]
