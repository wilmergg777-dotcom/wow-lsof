#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
🏦 BANCO PRINCIPAL - Interfaz principal, gestión de administradores, tarjetas, historial, transferencias, etc.
==========================================
✅ Registro forzoso de administradores
✅ Gestión de administradores (agregar/editar/eliminar)
✅ Gestión de tarjetas y teléfonos (autogestión)
✅ Menú principal del banco (administradores y usuarios)
✅ Panel de administración bancaria
✅ Historial del banco y detalle de administradores
✅ Transferencias entre administradores
✅ Configuración de tasa WAR → NXT-20
✅ Reinicio del banco
✅ Visualización de datos de administradores para jugadores
✅ Configuración de tarjeta para usuarios normales
✅ Manejador central de callbacks del banco
✅ ConversationHandlers para los flujos de este módulo
✅ SISTEMA DE INVERSIONES COMPLETO (solicitudes, toma de admin, foto, confirmación)
✅ CORREGIDO: obtener_admin_bancario ahora lee tarjeta desde tarjetas_magneticas
✅ SIMPLIFICADO: el saldo NXT-20 se lee y escribe SOLO en recursos.json
✅ AÑADIDO: función gastar_nxt20_usuario para descontar NXT-20 desde el juego
✅ MODIFICADO: menu_banco_principal muestra saldo desde recursos.json
✅ CORREGIDO: mis_movimientos ahora muestra saldo desde recursos.json
✅ AÑADIDO: control de retiros según estado de guerra (retiros_habilitados)
✅ CORREGIDO: botón "VER DATOS DE ADMINS" solo visible para administradores
✅ CORREGIDO: callback banco_ver_tarjetas_telefonos protegido para admins
✅ AÑADIDO: sistema "MIS PENDIENTES" para reanudar flujos interrumpidos (retiros/inversiones)
📸 MODIFICADO: Menús con imagen banco.jpg
🔧 CORREGIDO: Separadores ajustados a 20 caracteres
🔒 FIX: continuar_pendientes con try/except + dummies
🔒 FIX: requiere_login/requiere_admin importados de auth_system (con fallback)
🔒 FIX: [] en vez de None para keyboards vacíos
🔒 FIX: enviar_menu_con_foto envuelto en try/except en los except
🔒 FIX: iniciar_registro_admin_callback usa edit_message_text
🔒 FIX: eliminado return ConversationHandler.END inútil en banco_callback_handler
🔒 FIX: reordenado query.answer() en handlers con @requiere_admin
🔒 FIX: menu_banco_principal pasa `keyboard` (lista) a enviar_menu_con_foto, NO `InlineKeyboardMarkup`
🔒 FIX CRÍTICO: editar_tarjeta_inicio, editar_telefono_inicio, recibir_nueva_tarjeta,
              guardar_configuracion_usuario, configurar_moneda ahora son funciones de MÓDULO
              (antes eran closures dentro de obtener_conversation_handlers_banco,
              causando NameError desde banco_callback_handler)
🔒 FIX CRÍTICO: import de continuar_pendientes movido al INICIO del módulo
🔒 FIX: DATA_DIR y UNIVERSOS_DIR tomados de config.py (rutas absolutas)
🔒 FIX: migrar_datos_banco ahora lleva cambios por admin (no global)
"""

import os
import json
import random
import string
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List, Tuple
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, ConversationHandler, CallbackQueryHandler, MessageHandler, filters, CommandHandler

from log_config import setup_module_logger
logger = setup_module_logger(__name__)

# ========== 🔒 FIX: importar requiere_login y requiere_admin desde auth_system ==========
from auth_system import (
    obtener_username,
    es_admin_global,
    cargar_admins_globales,
    enviar_menu_con_foto,
)

try:
    from auth_system import requiere_login, requiere_admin
    DECORADORES_AUTH_DISPONIBLES = True
    logger.info("✅ requiere_login/requiere_admin importados de auth_system")
except ImportError:
    DECORADORES_AUTH_DISPONIBLES = False
    logger.warning("⚠️ auth_system no exporta requiere_login/requiere_admin. Usando fallback local.")

# 🔒 FIX: usar rutas absolutas de config.py (no relativas al CWD)
from config import ADMIN_USER_ID, DATA_DIR, UNIVERSOS_DIR
from database import load_json, save_json, set_current_universo, get_current_universo, clear_current_universo
from utils import abreviar_numero

# ========== 🔒 FIX CRÍTICO: IMPORTAR CONTINUAR PENDIENTES AL INICIO ==========
try:
    from continuar_pendientes import (
        ver_mis_pendientes,
        iniciar_reenvio_foto,
        continuar_pendientes_handler,
    )
    CONTINUAR_PENDIENTES_DISPONIBLE = True
    logger.info("✅ continuar_pendientes importado en banco_principal")
except ImportError as e:
    CONTINUAR_PENDIENTES_DISPONIBLE = False
    logger.warning(f"⚠️ continuar_pendientes no disponible: {e}. Definiré dummies.")
    async def ver_mis_pendientes(update, context):
        if update.callback_query:
            try:
                await update.callback_query.edit_message_text("❌ Módulo de pendientes no disponible.")
            except Exception:
                pass
    async def iniciar_reenvio_foto(update, context):
        if update.callback_query:
            try:
                await update.callback_query.answer("❌ Módulo no disponible.", show_alert=True)
            except Exception:
                pass
    continuar_pendientes_handler = None

# ========== RUTA DE LA IMAGEN ==========
_FILE_DIR = Path(__file__).resolve().parent
IMAGEN_BANCO = os.path.join(_FILE_DIR, "themas", "banco.jpg")

# ========== IMPORTACIÓN PARA CONTROL DE RETIROS ==========
try:
    from admin_guerra import cargar_config_guerra
    ADMIN_GUERRA_DISPONIBLE = True
    logger.info("✅ admin_guerra importado en banco_principal para control de retiros")
except ImportError:
    ADMIN_GUERRA_DISPONIBLE = False
    logger.warning("⚠️ admin_guerra no disponible, retiros siempre habilitados por defecto")
    def cargar_config_guerra(universo_id):
        return {"retiros_habilitados": True}

# ========== NUEVO: IMPORTAR MÓDULO DE CONVERSIÓN ==========
try:
    from banco_conversion import (
        iniciar_conversion,
        confirmar_conversion,
        conversion_handler,
        obtener_tasa_conversion,
        obtener_factor_conversion,
    )
    logger.info("✅ banco_conversion importado correctamente")
except ImportError as e:
    logger.error(f"❌ Error importando banco_conversion: {e}")
    async def iniciar_conversion(update, context):
        await update.callback_query.edit_message_text("❌ Módulo de conversión no disponible.")
        return ConversationHandler.END
    async def confirmar_conversion(update, context):
        return ConversationHandler.END
    conversion_handler = None
    def obtener_tasa_conversion(universo_id):
        return 10
    def obtener_factor_conversion(universo_id):
        return 1.0

# ================= FALLBACK LOCAL DE DECORADORES =================
if not DECORADORES_AUTH_DISPONIBLES:
    def requiere_login(func):
        async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE, *args, **kwargs):
            user_id = update.effective_user.id
            if user_id == ADMIN_USER_ID:
                return await func(update, context, *args, **kwargs)
            try:
                from auth_system import obtener_sesion
                sesion = obtener_sesion(user_id)
                if not sesion:
                    if update.callback_query:
                        try:
                            await update.callback_query.answer("❌ Debes iniciar sesión.", show_alert=True)
                        except Exception:
                            pass
                        return
                    await update.message.reply_text("❌ Debes iniciar sesión. Usa /start")
                    return
            except Exception as e:
                logger.warning(f"Error verificando sesión para {user_id}: {e}")
                if not es_admin_global(user_id):
                    if update.callback_query:
                        try:
                            await update.callback_query.answer("❌ Acceso denegado.", show_alert=True)
                        except Exception:
                            pass
                        return
                    await update.message.reply_text("❌ Acceso denegado.")
                    return
            return await func(update, context, *args, **kwargs)
        return wrapper

    def requiere_admin(func):
        async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE, *args, **kwargs):
            user_id = update.effective_user.id
            if not es_admin_global(user_id):
                if update.callback_query:
                    try:
                        await update.callback_query.answer("❌ Solo administradores pueden ejecutar esta acción.", show_alert=True)
                    except Exception:
                        pass
                    return
                await update.message.reply_text("❌ Solo administradores pueden ejecutar esta acción.")
                return
            return await func(update, context, *args, **kwargs)
        return wrapper

# ================= CONSTANTES =================
BANCO_FILE = "bancort.json"
ADMINS_BANCO_FILE = "admins_bancort.json"
USUARIOS_BANCO_FILE = "usuarios_bancort.json"
TRANSACCIONES_FILE = "transacciones_bancort.json"
PENDIENTES_FILE = "pendientes_bancort.json"
TRANSFERENCIAS_FILE = "transferencias_admin.json"

ITEMS_POR_PAGINA = 5

# Estados para conversaciones (compartidos con otros módulos)
INV_SELECCIONAR_MONEDA, INV_INGRESAR_MONTO, INV_CONFIRMAR = range(50, 53)
RET_INGRESAR_WAR, RET_CONFIRMAR = range(53, 55)
CONFIG_TARJETA_INGRESAR, CONFIG_TELEFONO_INGRESAR = range(55, 57)
ADMIN_SELECCIONAR_LISTA = 57
ADMIN_EDITAR_SELECCIONAR, ADMIN_EDITAR_INGRESAR_VALOR = range(61, 63)
ADMIN_TRANS_ORIGEN, ADMIN_TRANS_DESTINO, ADMIN_TRANS_MONTO, ADMIN_TRANS_CONFIRMAR = range(63, 67)
ADMIN_TARJETA_INGRESAR, ADMIN_TELEFONO_INGRESAR = range(67, 69)
BANCO_BUSCAR_INGRESAR = 69
ADMIN_SOLICITUD_SELECCIONAR = 70
INGRESANDO_TASA = 71
REG_CUP, REG_TELEFONO = range(72, 74)

# ================= FUNCIONES DE RUTAS MULTI-UNIVERSO =================

def get_universe_path(universo_id: int) -> str:
    """🌍 Obtiene la ruta de la carpeta data del universo"""
    return os.path.join(UNIVERSOS_DIR, f"universo_{universo_id}", "data")

def get_file_path(filename: str, universo_id: int = None) -> str:
    """📁 Obtiene la ruta completa de un archivo dentro del universo"""
    if universo_id is None:
        universo_id = get_current_universo()
    if universo_id:
        return os.path.join(UNIVERSOS_DIR, f"universo_{universo_id}", "data", filename)
    return os.path.join(DATA_DIR, filename)

def inicializar_archivos_banco(universo_id: int = None):
    """📁 Inicializa todos los archivos del banco en el universo especificado"""
    if universo_id is None:
        universo_id = get_current_universo()

    try:
        if universo_id is not None:
            universo_id = int(universo_id)
    except (ValueError, TypeError):
        logger.error(f"❌ universol_id inválido en inicializar_archivos_banco: {universo_id}")
        return

    if not universo_id:
        return

    universo_path = get_universe_path(universo_id)
    os.makedirs(universo_path, exist_ok=True)

    ruta = os.path.join(universo_path, BANCO_FILE)
    if not os.path.exists(ruta):
        save_json(BANCO_FILE, {
            "fondo_visible": 0,
            "fondo_reserva": 0,
            "fondo_total": 0,
            "porcentaje_visible": 70,
            "tasa_conversion_war": 10,
            "ultima_actualizacion": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "estadisticas": {
                "total_registrado_ars": 0,
                "total_registrado_nxt20": 0,
                "total_retirado_nxt20": 0,
                "comisiones_acumuladas": 0,
                "total_regalado_admin": 0,
                "total_visible_regalado": 0,
                "total_reserva_regalado": 0,
                "total_entregado_nxt20": 0
            }
        }, universo_id=universo_id)

    ruta_admins = get_file_path(ADMINS_BANCO_FILE, universo_id)
    if not os.path.exists(ruta_admins):
        save_json(ADMINS_BANCO_FILE, {}, universo_id=universo_id)

    admins = load_json(ADMINS_BANCO_FILE, {}, universo_id=universo_id)
    if str(ADMIN_USER_ID) not in admins:
        admins[str(ADMIN_USER_ID)] = {
            "username": obtener_username(ADMIN_USER_ID),
            "nombre": "Admin Principal",
            "cbu_alias": "",
            "banco": "No especificado",
            "telefono": "No registrado",
            "tarjeta": "No registrada",
            "activo": True,
            "ars_recibido": 0,
            "operaciones": [],
            "fecha_registro": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "agregado_por": ADMIN_USER_ID,
            "tarjetas_magneticas": [],
            "telefonos": []
        }
        save_json(ADMINS_BANCO_FILE, admins, universo_id=universo_id)
        logger.info(f"✅ Admin principal agregado automáticamente a admins bancarios en universo {universo_id}")
    else:
        logger.info(f"ℹ️ Admin principal ya existe en universo {universo_id}, conservando sus datos")

    ruta = os.path.join(universo_path, USUARIOS_BANCO_FILE)
    if not os.path.exists(ruta):
        save_json(USUARIOS_BANCO_FILE, {}, universo_id=universo_id)

    ruta = os.path.join(universo_path, TRANSACCIONES_FILE)
    if not os.path.exists(ruta):
        save_json(TRANSACCIONES_FILE, {"transacciones": []}, universo_id=universo_id)

    ruta = os.path.join(universo_path, PENDIENTES_FILE)
    if not os.path.exists(ruta):
        save_json(PENDIENTES_FILE, {"registros": [], "retiros": []}, universo_id=universo_id)

    ruta = os.path.join(universo_path, TRANSFERENCIAS_FILE)
    if not os.path.exists(ruta):
        save_json(TRANSFERENCIAS_FILE, {"transferencias": []}, universo_id=universo_id)

    migrar_datos_banco(universo_id)

    logger.info(f"✅ Archivos del banco inicializados para universo {universo_id}")

# ================= FUNCIONES AUXILIARES CON UNIVERSO =================

def generar_id_transaccion() -> str:
    """🆔 Genera un ID único para la transacción"""
    timestamp = int(datetime.now().timestamp())
    random_str = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
    return f"tx_{timestamp}_{random_str}"

def generar_id_transferencia() -> str:
    """🆔 Genera un ID único para transferencia entre admins"""
    timestamp = int(datetime.now().timestamp())
    random_str = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
    return f"TR-{datetime.now().strftime('%Y%m%d')}-{random_str[:4]}"

def obtener_fondo_global(universo_id: int = None) -> dict:
    """💰 Obtiene el fondo global del banco del universo"""
    if universo_id is None:
        universo_id = get_current_universo()
    try:
        if universo_id is not None:
            universo_id = int(universo_id)
    except (ValueError, TypeError):
        logger.error(f"❌ universo_id inválido en obtener_fondo_global: {universo_id}")
        return {
            "fondo_visible": 0,
            "fondo_reserva": 0,
            "fondo_total": 0,
            "porcentaje_visible": 70,
            "tasa_conversion_war": 10,
            "ultima_actualizacion": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "estadisticas": {}
        }
    return load_json(BANCO_FILE, {
        "fondo_visible": 0,
        "fondo_reserva": 0,
        "fondo_total": 0,
        "porcentaje_visible": 70,
        "tasa_conversion_war": 10,
        "ultima_actualizacion": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "estadisticas": {
            "total_registrado_ars": 0,
            "total_registrado_nxt20": 0,
            "total_retirado_nxt20": 0,
            "comisiones_acumuladas": 0,
            "total_regalado_admin": 0,
            "total_visible_regalado": 0,
            "total_reserva_regalado": 0,
            "total_entregado_nxt20": 0
        }
    }, universo_id=universo_id)

def guardar_fondo_global(fondo: dict, universo_id: int = None) -> bool:
    """💾 Guarda el fondo global del banco del universo"""
    if universo_id is None:
        universo_id = get_current_universo()
    try:
        if universo_id is not None:
            universo_id = int(universo_id)
    except (ValueError, TypeError):
        logger.error(f"❌ universo_id inválido en guardar_fondo_global: {universo_id}")
        return False
    fondo["ultima_actualizacion"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return save_json(BANCO_FILE, fondo, universo_id=universo_id)

def sumar_al_fondo_banco(cantidad: int, universo_id: int = None) -> bool:
    """💰 Añade NXT-20 al fondo visible del banco (para premios de rifas y otros)."""
    if universo_id is None:
        universo_id = get_current_universo()
    try:
        if universo_id is not None:
            universo_id = int(universo_id)
    except (ValueError, TypeError):
        logger.error(f"❌ universo_id inválido en sumar_al_fondo_banco: {universo_id}")
        return False
    fondo = obtener_fondo_global(universo_id)
    fondo["fondo_visible"] = fondo.get("fondo_visible", 0) + cantidad
    fondo["fondo_total"] = fondo.get("fondo_total", 0) + cantidad
    return guardar_fondo_global(fondo, universo_id)

def gastar_nxt20_usuario(user_id: int, cantidad: int, universo_id: int = None, motivo: str = "Gasto en juego") -> bool:
    """💰 Gasta NXT-20 del usuario (solo en recursos.json)."""
    if universo_id is None:
        universo_id = get_current_universo()
    try:
        universo_id = int(universo_id)
    except (ValueError, TypeError):
        logger.error(f"❌ universo_id inválido en gastar_nxt20_usuario: {universo_id}")
        return False

    from recursos import obtener_recursos_usuario, guardar_recursos_usuario
    recursos = obtener_recursos_usuario(user_id, universo_id)
    saldo = recursos.get('nxt20', 0)
    if saldo < cantidad:
        logger.warning(f"⚠️ Usuario {user_id} intentó gastar {cantidad} NXT-20 pero solo tiene {saldo}")
        return False
    recursos['nxt20'] = saldo - cantidad
    guardar_recursos_usuario(user_id, recursos, universo_id)
    logger.info(f"📦 Recursos actualizados: nxt20 {saldo} → {recursos['nxt20']} (-{cantidad}) para usuario {user_id}")

    try:
        usuario_banco = obtener_usuario_banco(user_id, universo_id)
        if "gastos" not in usuario_banco:
            usuario_banco["gastos"] = []
        usuario_banco["gastos"].append({
            "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "monto": cantidad,
            "motivo": motivo,
            "saldo_restante": recursos['nxt20']
        })
        guardar_usuario_banco(user_id, usuario_banco, universo_id)
    except Exception as e:
        logger.warning(f"No se pudo registrar gasto en historial: {e}")

    return True

# ========== COMANDOS PARA ELIMINAR ==========
async def cmd_eliminar_tarjeta(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Comando para que un admin elimine una tarjeta magnética propia."""
    await enviar_menu_con_foto(
        update,
        "📌 Usa el panel de administración del banco para gestionar tus tarjetas.\n"
        "Ve a: MI CUENTA → BANCO → ADMIN BANCO → MIS TARJETAS",
        [[InlineKeyboardButton("🔙 VOLVER AL BANCO", callback_data="menu_banco")]],
        "HTML",
        IMAGEN_BANCO
    )

async def cmd_eliminar_telefono(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Comando para que un admin elimine un teléfono propio."""
    await enviar_menu_con_foto(
        update,
        "📌 Usa el panel de administración del banco para gestionar tus teléfonos.\n"
        "Ve a: MI CUENTA → BANCO → ADMIN BANCO → MIS TELÉFONOS",
        [[InlineKeyboardButton("🔙 VOLVER AL BANCO", callback_data="menu_banco")]],
        "HTML",
        IMAGEN_BANCO
    )

# ================= FUNCIONES DE OBTENCIÓN Y GUARDADO =================

def obtener_usuario_banco(user_id: int, universo_id: int = None) -> dict:
    """👤 Obtiene datos bancarios de un usuario en el universo (sin total_nxt20)"""
    if universo_id is None:
        universo_id = get_current_universo()
    try:
        if universo_id is not None:
            universo_id = int(universo_id)
    except (ValueError, TypeError):
        logger.error(f"❌ universo_id inválido en obtener_usuario_banco: {universo_id}")
        return {}
    user_id_str = str(user_id)
    data = load_json(USUARIOS_BANCO_FILE, {}, universo_id=universo_id)
    if user_id_str not in data:
        data[user_id_str] = {
            "username": obtener_username(user_id),
            "moneda_preferida": "CUP",
            "tarjeta": "No registrada",
            "telefono": "No registrado",
            "registros": [],
            "retiros": [],
            "war_points": 0,
            "total_retirado": 0,
            "fecha_registro": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "gastos": []
        }
        save_json(USUARIOS_BANCO_FILE, data, universo_id=universo_id)
    return data[user_id_str]

def guardar_usuario_banco(user_id: int, datos: dict, universo_id: int = None) -> bool:
    """💾 Guarda datos bancarios de un usuario en el universo"""
    if universo_id is None:
        universo_id = get_current_universo()
    try:
        if universo_id is not None:
            universo_id = int(universo_id)
    except (ValueError, TypeError):
        logger.error(f"❌ universo_id inválido en guardar_usuario_banco: {universo_id}")
        return False
    user_id_str = str(user_id)
    data = load_json(USUARIOS_BANCO_FILE, {}, universo_id=universo_id)
    data[user_id_str] = datos
    return save_json(USUARIOS_BANCO_FILE, data, universo_id=universo_id)

def obtener_admin_bancario(user_id: int, universo_id: int = None) -> dict:
    """👑 Obtiene datos bancarios de un admin en el universo"""
    if universo_id is None:
        universo_id = get_current_universo()
    try:
        if universo_id is not None:
            universo_id = int(universo_id)
    except (ValueError, TypeError):
        logger.error(f"❌ universo_id inválido en obtener_admin_bancario: {universo_id}")
        return {}

    user_id_str = str(user_id)
    data = load_json(ADMINS_BANCO_FILE, {}, universo_id=universo_id)
    result = data.get(user_id_str, {})

    if result:
        if "war_points" not in result:
            result["war_points"] = 0
        if "moneda_preferida" not in result:
            result["moneda_preferida"] = "CUP"
        if "retiros" not in result:
            result["retiros"] = []
        if "total_retirado" not in result:
            result["total_retirado"] = 0

        tarjetas = result.get("tarjetas_magneticas", [])
        telefonos = result.get("telefonos", [])

        if tarjetas and len(tarjetas) > 0:
            result["tarjeta"] = tarjetas[0].get("numero", "No registrada")
        else:
            result["tarjeta"] = result.get("tarjeta", "No registrada")

        if telefonos and len(telefonos) > 0:
            result["telefono"] = telefonos[0].get("numero", "No registrado")
        else:
            result["telefono"] = result.get("telefono", "No registrado")

        if "cbu_alias" not in result:
            result["cbu_alias"] = ""

    return result

def guardar_admin_bancario(user_id: int, datos: dict, universo_id: int = None) -> bool:
    """💾 Guarda datos bancarios de un admin en el universo"""
    if universo_id is None:
        universo_id = get_current_universo()
    try:
        if universo_id is not None:
            universo_id = int(universo_id)
    except (ValueError, TypeError):
        logger.error(f"❌ universo_id inválido en guardar_admin_bancario: {universo_id}")
        return False

    ruta = get_file_path(ADMINS_BANCO_FILE, universo_id)
    logger.info(f"💾 Guardando admin en archivo: {ruta}")

    user_id_str = str(user_id)
    data = load_json(ADMINS_BANCO_FILE, {}, universo_id=universo_id)
    data[user_id_str] = datos
    result = save_json(ADMINS_BANCO_FILE, data, universo_id=universo_id)
    logger.info(f"💾 Resultado guardado: {result}")

    if result:
        verificacion = load_json(ADMINS_BANCO_FILE, {}, universo_id=universo_id)
        if user_id_str in verificacion:
            logger.info(f"✅ Verificación exitosa: admin {user_id} guardado correctamente")
        else:
            logger.error(f"❌ Verificación fallida: admin {user_id} no encontrado después de guardar")
            return False

    return result

def obtener_todos_admins_bancarios(universo_id: int = None) -> dict:
    """📋 Obtiene todos los admins bancarios del universo"""
    if universo_id is None:
        universo_id = get_current_universo()
    try:
        if universo_id is not None:
            universo_id = int(universo_id)
    except (ValueError, TypeError):
        logger.error(f"❌ universo_id inválido en obtener_todos_admins_bancarios: {universo_id}")
        return {}
    return load_json(ADMINS_BANCO_FILE, {}, universo_id=universo_id)

def agregar_transaccion(transaccion: dict, universo_id: int = None) -> bool:
    """📝 Agrega una transacción al historial del universo"""
    if universo_id is None:
        universo_id = get_current_universo()
    try:
        if universo_id is not None:
            universo_id = int(universo_id)
    except (ValueError, TypeError):
        logger.error(f"❌ universo_id inválido en agregar_transaccion: {universo_id}")
        return False
    data = load_json(TRANSACCIONES_FILE, {"transacciones": []}, universo_id=universo_id)
    data["transacciones"].insert(0, transaccion)
    if len(data["transacciones"]) > 2000:
        data["transacciones"] = data["transacciones"][:2000]
    return save_json(TRANSACCIONES_FILE, data, universo_id=universo_id)

def obtener_pendientes(universo_id: int = None) -> dict:
    """⏳ Obtiene solicitudes pendientes del universo"""
    if universo_id is None:
        universo_id = get_current_universo()
    try:
        if universo_id is not None:
            universo_id = int(universo_id)
    except (ValueError, TypeError):
        logger.error(f"❌ universo_id inválido en obtener_pendientes: {universo_id}")
        return {"registros": [], "retiros": []}
    return load_json(PENDIENTES_FILE, {"registros": [], "retiros": []}, universo_id=universo_id)

def guardar_pendientes(pendientes: dict, universo_id: int = None) -> bool:
    """💾 Guarda solicitudes pendientes del universo"""
    if universo_id is None:
        universo_id = get_current_universo()
    try:
        if universo_id is not None:
            universo_id = int(universo_id)
    except (ValueError, TypeError):
        logger.error(f"❌ universo_id inválido en guardar_pendientes: {universo_id}")
        return False
    return save_json(PENDIENTES_FILE, pendientes, universo_id=universo_id)

def obtener_transferencias(universo_id: int = None) -> dict:
    """💰 Obtiene el historial de transferencias entre admins"""
    if universo_id is None:
        universo_id = get_current_universo()
    try:
        if universo_id is not None:
            universo_id = int(universo_id)
    except (ValueError, TypeError):
        logger.error(f"❌ universo_id inválido en obtener_transferencias: {universo_id}")
        return {"transferencias": []}
    return load_json(TRANSFERENCIAS_FILE, {"transferencias": []}, universo_id=universo_id)

def guardar_transferencias(transferencias: dict, universo_id: int = None) -> bool:
    """💾 Guarda el historial de transferencias entre admins"""
    if universo_id is None:
        universo_id = get_current_universo()
    try:
        if universo_id is not None:
            universo_id = int(universo_id)
    except (ValueError, TypeError):
        logger.error(f"❌ universo_id inválido en guardar_transferencias: {universo_id}")
        return False
    return save_json(TRANSFERENCIAS_FILE, transferencias, universo_id=universo_id)

def registrar_operacion_admin(admin_id: int, operacion: dict, universo_id: int = None) -> bool:
    """📝 Registra una operación en el historial del administrador"""
    if universo_id is None:
        universo_id = get_current_universo()
    try:
        if universo_id is not None:
            universo_id = int(universo_id)
    except (ValueError, TypeError):
        logger.error(f"❌ universo_id inválido en registrar_operacion_admin: {universo_id}")
        return False
    admin_data = obtener_admin_bancario(admin_id, universo_id)
    if not admin_data:
        return False
    if "operaciones" not in admin_data:
        admin_data["operaciones"] = []
    admin_data["operaciones"].append(operacion)
    if operacion.get("tipo") == "inversion":
        admin_data["ars_recibido"] = admin_data.get("ars_recibido", 0) + operacion.get("monto_ars", 0)
    if len(admin_data["operaciones"]) > 100:
        admin_data["operaciones"] = admin_data["operaciones"][-100:]
    return guardar_admin_bancario(admin_id, admin_data, universo_id)

def obtener_estadisticas_admin(admin_id: int, universo_id: int = None) -> dict:
    """📊 Obtiene estadísticas de un administrador"""
    admin_data = obtener_admin_bancario(admin_id, universo_id)
    if not admin_data:
        return {
            "nombre": "Desconocido",
            "username": "desconocido",
            "ars_recibido": 0,
            "operaciones": [],
            "total_operaciones": 0,
            "ultima_operacion": None,
            "promedio": 0,
            "maximo": 0,
            "minimo": 0
        }
    operaciones = admin_data.get("operaciones", [])
    ars_recibido = admin_data.get("ars_recibido", 0)
    total_ops = len(operaciones)
    ultima_operacion = None
    maximo = 0
    minimo = 0
    if operaciones:
        ultima_operacion = operaciones[-1]
        montos = [op.get("monto_ars", 0) for op in operaciones]
        maximo = max(montos) if montos else 0
        minimo = min(montos) if montos else 0
    promedio = 0
    if total_ops > 0:
        promedio = ars_recibido // total_ops
    return {
        "nombre": admin_data.get("nombre", "Desconocido"),
        "username": admin_data.get("username", "desconocido"),
        "ars_recibido": ars_recibido,
        "operaciones": operaciones,
        "total_operaciones": total_ops,
        "ultima_operacion": ultima_operacion,
        "promedio": promedio,
        "maximo": maximo,
        "minimo": minimo
    }

def obtener_todos_admins_con_estadisticas(universo_id: int = None) -> list:
    """📋 Obtiene todos los admins con sus estadísticas"""
    admins = obtener_todos_admins_bancarios(universo_id)
    resultado = []
    for admin_id, data in admins.items():
        if not data.get("activo", True):
            continue
        estadisticas = obtener_estadisticas_admin(int(admin_id), universo_id)
        resultado.append({
            "id": int(admin_id),
            "data": data,
            "estadisticas": estadisticas
        })
    resultado.sort(key=lambda x: x["estadisticas"]["ars_recibido"], reverse=True)
    return resultado

# ================= FUNCIÓN DE CANCELACIÓN GLOBAL =================

async def cancelar_conversacion_banco(update: Update, context: ContextTypes.DEFAULT_TYPE, silencioso: bool = False):
    """❌ Cancela cualquier conversación del banco y limpia el contexto"""
    keys_to_clear = [
        'inv_universo', 'inv_moneda', 'inv_monto', 'inv_nxt20',
        'ret_universo', 'ret_moneda', 'ret_max_war', 'ret_war_points',
        'ret_tarjeta', 'ret_telefono',
        'config_tarjeta', 'config_telefono',
        'admin_agregar_id', 'admin_agregar_nombre', 'admin_agregar_cbu',
        'admin_agregar_telefono', 'admin_universo',
        'edit_admin_id', 'edit_admin_campo',
        'trans_origen_id', 'trans_destino_id', 'trans_monto',
        'busqueda_items', 'busqueda_pagina',
        'ofertas_pagina', 'ofertas_filtradas',
        'solicitud_seleccionada',
        'admins_disponibles', 'admin_asignado',
        'admin_tarjeta_id', 'admin_telefono_id',
        'tarjeta_a_eliminar_indice', 'telefono_a_eliminar_indice',
        'registro_admin_id', 'registro_universo', 'registro_cup'
    ]
    for key in keys_to_clear:
        context.user_data.pop(key, None)
    if not silencioso:
        if update.callback_query:
            try:
                await update.callback_query.answer()
            except Exception:
                pass
            try:
                await enviar_menu_con_foto(
                    update,
                    "❌ Operación cancelada.",
                    [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_banco")]],
                    "HTML",
                    IMAGEN_BANCO
                )
            except Exception:
                pass
        elif update.message:
            await enviar_menu_con_foto(
                update,
                "❌ Operación cancelada.",
                [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_banco")]],
                "HTML",
                IMAGEN_BANCO
            )
    return ConversationHandler.END

# ================= FUNCIONES DE ADMINISTRADORES (NUEVA VERSIÓN CON LISTA) =================

@requiere_admin
async def agregar_admin_inicio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """➕ Inicia el proceso para agregar un administrador bancario mostrando lista de admins globales"""
    try:
        query = update.callback_query
        try:
            await query.answer()
        except Exception:
            pass
        if query.from_user.id != ADMIN_USER_ID:
            try:
                await query.answer("❌ Solo el admin principal puede agregar admins", show_alert=True)
            except Exception:
                pass
            return ConversationHandler.END
        universo_id = get_current_universo()
        if not universo_id:
            universo_id = context.user_data.get('universo_id')
        try:
            if universo_id is not None:
                universo_id = int(universo_id)
        except (ValueError, TypeError):
            await enviar_menu_con_foto(
                update,
                "❌ El ID del universo no es válido.",
                [],
                "HTML",
                IMAGEN_BANCO
            )
            return ConversationHandler.END
        context.user_data['admin_universo'] = universo_id
        return await mostrar_lista_admins_globales(update, context, 0)
    except Exception as e:
        logger.error(f"❌ Error en agregar_admin_inicio: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(
                    update,
                    f"❌ Error interno: {str(e)[:200]}",
                    [],
                    "HTML",
                    IMAGEN_BANCO
                )
            except Exception:
                pass
        return ConversationHandler.END

async def mostrar_lista_admins_globales(update: Update, context: ContextTypes.DEFAULT_TYPE, pagina: int = 0):
    """👥 Muestra lista paginada de admins globales disponibles para agregar como admin bancario"""
    query = update.callback_query
    if query:
        try:
            await query.answer()
        except Exception:
            pass
    universo_id = context.user_data.get('admin_universo')
    admins_globales = cargar_admins_globales()
    admins_bancarios = obtener_todos_admins_bancarios(universo_id)
    ids_bancarios = {int(aid) for aid in admins_bancarios.keys()}
    admins_disponibles = []
    for admin in admins_globales:
        tid = admin.get("telegram_id")
        if tid == ADMIN_USER_ID:
            continue
        if tid in ids_bancarios:
            continue
        rol = admin.get("rol", "admin")
        if rol.lower() not in ["desarrollador", "soporte"]:
            continue
        admins_disponibles.append({
            "id": tid,
            "nombre": admin.get("nombre", f"Admin {tid}"),
            "username": obtener_username(tid),
            "rol": rol
        })
    if not admins_disponibles:
        mensaje = (
            "📭 No hay administradores globales disponibles para agregar.\n\n"
            "Todos los desarrolladores y soporte ya son administradores bancarios.\n"
            "Si necesitas agregar a alguien que no está en la lista, ponte en contacto con el administrador principal."
        )
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="banco_gestionar_admins")]]
        if query:
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_BANCO)
        else:
            await update.message.reply_text(mensaje, reply_markup=InlineKeyboardMarkup(keyboard))
        return ConversationHandler.END
    total = len(admins_disponibles)
    total_paginas = max(1, (total + ITEMS_POR_PAGINA - 1) // ITEMS_POR_PAGINA)
    if pagina < 0: pagina = 0
    if pagina >= total_paginas: pagina = total_paginas - 1
    inicio = pagina * ITEMS_POR_PAGINA
    fin = min(inicio + ITEMS_POR_PAGINA, total)
    admins_pagina = admins_disponibles[inicio:fin]
    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"👥 <b>SELECCIONAR ADMIN GLOBAL</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"🌌 Universo: {universo_id}\n"
        f"Página {pagina+1}/{total_paginas}\n\n"
        f"Selecciona el administrador que deseas agregar al banco:\n\n"
    )
    keyboard = []
    for idx, admin in enumerate(admins_pagina, 1):
        tid = admin["id"]
        nombre = admin["nombre"]
        username = admin["username"]
        rol = admin["rol"].upper()
        mensaje += f"{idx}. 👤 <b>{nombre}</b> (@{username}) - {rol}\n"
        keyboard.append([
            InlineKeyboardButton(
                f"✅ AGREGAR {nombre}",
                callback_data=f"banco_agregar_admin_sel_{tid}"
            )
        ])
    nav = []
    if pagina > 0:
        nav.append(InlineKeyboardButton("⬅️ ANTERIOR", callback_data=f"banco_admin_lista_page:{pagina-1}"))
    if pagina < total_paginas - 1:
        nav.append(InlineKeyboardButton("➡️ SIGUIENTE", callback_data=f"banco_admin_lista_page:{pagina+1}"))
    if nav:
        keyboard.append(nav)
    keyboard.append([InlineKeyboardButton("◀️ CANCELAR", callback_data="banco_gestionar_admins")])
    mensaje += f"\n🌀 ──────────────── 🌀"
    context.user_data['admins_disponibles'] = admins_disponibles
    context.user_data['admins_pagina_actual'] = pagina
    if query:
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_BANCO)
    else:
        await update.message.reply_text(
            text=mensaje,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="HTML"
        )
    return ADMIN_SELECCIONAR_LISTA

async def admin_lista_cambiar_pagina(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📄 Cambia de página en la lista de admins globales"""
    query = update.callback_query
    try:
        await query.answer()
    except Exception:
        pass
    pagina = int(query.data.split(":")[1])
    await mostrar_lista_admins_globales(update, context, pagina)

async def seleccionar_admin_de_lista(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """✅ Selecciona un admin de la lista y muestra confirmación (Sí/No) en lugar de pedir CUP."""
    query = update.callback_query
    try:
        await query.answer()
    except Exception:
        pass
    try:
        admin_id = int(query.data.split("_")[-1])
    except:
        await enviar_menu_con_foto(
            update,
            "❌ Error al seleccionar administrador.",
            [],
            "HTML",
            IMAGEN_BANCO
        )
        return ConversationHandler.END
    universo_id = context.user_data.get('admin_universo')
    admins_bancarios = obtener_todos_admins_bancarios(universo_id)
    if str(admin_id) in admins_bancarios:
        await enviar_menu_con_foto(
            update,
            "❌ Este administrador ya es administrador bancario.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="banco_gestionar_admins")]],
            "HTML",
            IMAGEN_BANCO
        )
        return ConversationHandler.END
    context.user_data['admin_a_agregar'] = admin_id
    admin_username = obtener_username(admin_id)
    admins_disponibles = context.user_data.get('admins_disponibles', [])
    nombre = None
    for a in admins_disponibles:
        if a['id'] == admin_id:
            nombre = a.get('nombre', admin_username)
            break
    if not nombre:
        nombre = admin_username
    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"⚠️ <b>CONFIRMAR AGREGADO</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"🌌 Universo: {universo_id}\n"
        f"👤 Usuario: {nombre}\n"
        f"🆔 ID: <code>{admin_id}</code>\n\n"
        f"¿Confirmas agregar a este usuario como administrador bancario?\n\n"
        f"Se le notificará y deberá registrar su CUP y teléfono\n"
        f"al ingresar al banco.\n\n"
        f"🌀 ──────────────── 🌀"
    )
    keyboard = [
        [
            InlineKeyboardButton("✅ SÍ, AGREGAR", callback_data=f"banco_confirmar_add_admin_{admin_id}"),
            InlineKeyboardButton("❌ CANCELAR", callback_data="banco_cancelar_add_admin")
        ]
    ]
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_BANCO)
    return ConversationHandler.END

async def confirmar_agregar_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """✅ Confirma la adición de un administrador bancario (sin CUP ni teléfono)."""
    query = update.callback_query
    try:
        await query.answer()
    except Exception:
        pass
    admin_id = int(query.data.split("_")[-1])
    universo_id = context.user_data.get('admin_universo')
    if not universo_id:
        await enviar_menu_con_foto(
            update,
            "❌ No se pudo determinar el universo.",
            [],
            "HTML",
            IMAGEN_BANCO
        )
        return
    try:
        universo_id = int(universo_id)
    except (ValueError, TypeError):
        await enviar_menu_con_foto(
            update,
            "❌ El ID del universo no es válido.",
            [],
            "HTML",
            IMAGEN_BANCO
        )
        return
    admins_bancarios = obtener_todos_admins_bancarios(universo_id)
    if str(admin_id) in admins_bancarios:
        await enviar_menu_con_foto(
            update,
            "❌ Este usuario ya es administrador bancario.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_panel")]],
            "HTML",
            IMAGEN_BANCO
        )
        return
    admin_data = {
        "username": obtener_username(admin_id),
        "nombre": obtener_username(admin_id),
        "cbu_alias": "",
        "banco": "No especificado",
        "telefono": "No registrado",
        "tarjeta": "No registrada",
        "activo": True,
        "ars_recibido": 0,
        "operaciones": [],
        "fecha_registro": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "agregado_por": query.from_user.id,
        "tarjetas_magneticas": [],
        "telefonos": []
    }
    guardar_admin_bancario(admin_id, admin_data, universo_id)
    try:
        await context.bot.send_message(
            chat_id=admin_id,
            text=(
                f"📢 <b>HAS SIDO ASIGNADO COMO ADMINISTRADOR BANCARIO</b>\n"
                f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
                f"🌌 Universo: {universo_id}\n"
                f"👑 Agregado por: {obtener_username(query.from_user.id)}\n\n"
                f"Para operar en el banco, ingresa al menú del banco y\n"
                f"registra tu CUP y teléfono.\n"
                f"Puedes agregar hasta 3 tarjetas y 3 teléfonos.\n\n"
                f"📍 Ve al menú principal y selecciona <b>🏦 BANCO</b>."
            ),
            parse_mode="HTML"
        )
    except Exception as e:
        logger.warning(f"No se pudo notificar al admin {admin_id}: {e}")
    await enviar_menu_con_foto(
        update,
        f"🌀 ──────────────── 🌀\n"
        f"✅ <b>ADMINISTRADOR AGREGADO</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"🌌 Universo: {universo_id}\n"
        f"👤 Usuario: {obtener_username(admin_id)}\n"
        f"🆔 ID: <code>{admin_id}</code>\n\n"
        f"📨 Se ha notificado al nuevo administrador.\n"
        f"💡 El usuario deberá registrar su CUP y teléfono al entrar al banco.\n\n"
        f"🌀 ──────────────── 🌀",
        [[InlineKeyboardButton("🔙 VOLVER AL PANEL", callback_data="admin_panel")]],
        "HTML",
        IMAGEN_BANCO
    )

async def cancelar_agregar_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """❌ Cancela la adición de un administrador."""
    query = update.callback_query
    try:
        await query.answer()
    except Exception:
        pass
    await enviar_menu_con_foto(
        update,
        "❌ Operación cancelada.",
        [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_panel")]],
        "HTML",
        IMAGEN_BANCO
    )

# ================= REGISTRO FORZOSO DE ADMINISTRADORES =================

async def iniciar_registro_admin_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🔥 ENTRY POINT para el registro forzoso."""
    query = update.callback_query
    try:
        await query.answer()
    except Exception:
        pass
    user_id = query.from_user.id
    universo_id = get_current_universo()
    if not universo_id:
        universo_id = context.user_data.get('universo_id')
    if not universo_id:
        await enviar_menu_con_foto(
            update,
            "❌ No se pudo determinar el universo activo.",
            [],
            "HTML",
            IMAGEN_BANCO
        )
        return ConversationHandler.END

    try:
        universo_id = int(universo_id)
    except (ValueError, TypeError):
        await enviar_menu_con_foto(
            update,
            "❌ El ID del universo no es válido.",
            [],
            "HTML",
            IMAGEN_BANCO
        )
        return ConversationHandler.END

    admin_data = obtener_admin_bancario(user_id, universo_id)
    if not admin_data:
        await enviar_menu_con_foto(
            update,
            "❌ No eres administrador bancario.",
            [],
            "HTML",
            IMAGEN_BANCO
        )
        return ConversationHandler.END

    if admin_data.get("cbu_alias"):
        await menu_banco_principal(update, context)
        return ConversationHandler.END

    context.user_data['registro_admin_id'] = user_id
    context.user_data['registro_universo'] = universo_id

    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"📝 <b>REGISTRO OBLIGATORIO</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"🌌 Universo: {universo_id}\n"
        f"👤 Admin: {obtener_username(user_id)}\n\n"
        f"Para poder operar en el banco, debes registrar tu\n"
        f"<b>CUP / ALIAS</b> (para transferencias) y tu <b>teléfono</b>.\n\n"
        f"📌 <b>Paso 1:</b> Envía tu CUP / ALIAS.\n"
        f"⚠️ El CUP debe tener exactamente <b>16 caracteres</b>.\n"
        f"Ejemplo: <code>1234567890123456</code>\n\n"
        f"🌀 ──────────────── 🌀"
    )
    keyboard = [[InlineKeyboardButton("◀️ CANCELAR", callback_data="menu_banco")]]
    try:
        await query.edit_message_text(
            text=mensaje,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="HTML"
        )
    except Exception:
        await query.message.reply_text(
            text=mensaje,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="HTML"
        )
    return REG_CUP

async def recibir_cup_registro(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📝 Recibe el CUP del admin en registro forzoso."""
    logger.info(f"🔍 ENTRANDO A recibir_cup_registro para usuario {update.effective_user.id}")
    cup = update.message.text.strip()

    if not cup:
        await update.message.reply_text(
            "❌ El CUP no puede estar vacío.\n"
            "Envía un CUP válido de exactamente <b>16 caracteres</b>.\n"
            "Ejemplo: <code>1234567890123456</code>"
        )
        return REG_CUP

    if len(cup) != 16:
        await update.message.reply_text(
            f"❌ El CUP debe tener exactamente <b>16 caracteres</b>.\n"
            f"Tu CUP tiene {len(cup)} caracteres.\n"
            f"Ejemplo: <code>1234567890123456</code>\n\n"
            f"Por favor, envía un CUP válido de 16 dígitos."
        )
        return REG_CUP

    context.user_data['registro_cup'] = cup
    logger.info(f"📥 CUP recibido: {cup} para admin {update.effective_user.id}")

    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"📝 <b>REGISTRO OBLIGATORIO</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"✅ CUP registrado temporalmente: <code>{cup}</code>\n\n"
        f"📌 <b>Paso 2:</b> Envía tu número de teléfono.\n"
        f"Ejemplo: <code>+54 9 11 1234-5678</code>\n\n"
        f"🌀 ──────────────── 🌀"
    )
    await update.message.reply_text(mensaje, parse_mode="HTML")
    return REG_TELEFONO

async def recibir_telefono_registro(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📝 Recibe el teléfono y guarda todos los datos del admin, incluyendo en tarjetas_magneticas y telefonos."""
    telefono = update.message.text.strip()
    if not telefono:
        await update.message.reply_text("❌ El teléfono no puede estar vacío. Envía un número válido.")
        return REG_TELEFONO

    user_id = context.user_data.get('registro_admin_id')
    universo_id = context.user_data.get('registro_universo')
    cup = context.user_data.get('registro_cup')

    if not user_id or not universo_id or not cup:
        await update.message.reply_text("❌ Error en el registro. Vuelve a intentar desde el menú del banco.")
        return ConversationHandler.END

    admin_data = obtener_admin_bancario(user_id, universo_id)
    if not admin_data:
        await update.message.reply_text("❌ No eres administrador bancario.")
        return ConversationHandler.END

    if "tarjetas_magneticas" not in admin_data:
        admin_data["tarjetas_magneticas"] = []
    if "telefonos" not in admin_data:
        admin_data["telefonos"] = []

    if cup and not any(t.get("numero") == cup for t in admin_data["tarjetas_magneticas"]):
        admin_data["tarjetas_magneticas"].append({
            "numero": cup,
            "banco": admin_data.get("banco", "No especificado"),
            "fecha_agregado": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })

    if telefono and not any(t.get("numero") == telefono for t in admin_data["telefonos"]):
        admin_data["telefonos"].append({
            "numero": telefono,
            "operador": "No especificado",
            "fecha_agregado": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })

    admin_data["cbu_alias"] = cup
    admin_data["telefono"] = telefono
    resultado = guardar_admin_bancario(user_id, admin_data, universo_id)

    if not resultado:
        logger.error(f"❌ Error guardando datos del admin {user_id} en universo {universo_id}")
        await update.message.reply_text("❌ Error al guardar los datos. Contacta al administrador.")
        return ConversationHandler.END

    context.user_data.pop('registro_admin_id', None)
    context.user_data.pop('registro_universo', None)
    context.user_data.pop('registro_cup', None)

    logger.info(f"✅ Registro completado para admin {user_id} en universo {universo_id}")

    admin_verificado = obtener_admin_bancario(user_id, universo_id)
    if admin_verificado.get("cbu_alias") != cup:
        logger.error(f"⚠️ No se guardó correctamente el CUP para {user_id}")
        await update.message.reply_text("❌ Error interno al guardar los datos. Contacta al administrador.")
        return ConversationHandler.END

    await update.message.reply_text(
        f"🌀 ──────────────── 🌀\n"
        f"✅ <b>REGISTRO COMPLETADO</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"🌌 Universo: {universo_id}\n"
        f"👤 Admin: {obtener_username(user_id)}\n"
        f"🏦 CUP: <code>{cup}</code>\n"
        f"📱 Teléfono: {telefono}\n\n"
        f"Ahora ya puedes operar en el banco.\n"
        f"Usa el menú para gestionar tus tarjetas y teléfonos.\n\n"
        f"🌀 ──────────────── 🌀",
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup([[
            InlineKeyboardButton("🏦 IR AL BANCO", callback_data="menu_banco")
        ]])
    )
    return ConversationHandler.END

# ================= CONFIGURAR TARJETA (USUARIO) =================

@requiere_login
async def configurar_tarjeta_inicio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """💱 Configura tarjeta y teléfono del usuario"""
    try:
        query = update.callback_query
        try:
            await query.answer()
        except Exception:
            pass
        user_id = query.from_user.id
        universo_id = get_current_universo()
        try:
            if universo_id is not None:
                universo_id = int(universo_id)
        except (ValueError, TypeError):
            await enviar_menu_con_foto(
                update,
                "❌ El ID del universo no es válido.",
                [],
                "HTML",
                IMAGEN_BANCO
            )
            return

        usuario_banco = obtener_usuario_banco(user_id, universo_id)
        moneda_actual = usuario_banco.get("moneda_preferida", "CUP")
        tarjeta_actual = usuario_banco.get("tarjeta", "No registrada")
        telefono_actual = usuario_banco.get("telefono", "No registrado")

        es_admin = es_admin_global(user_id)

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"💱 <b>CONFIGURAR TARJETA Y MONEDA</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 Universo: {universo_id}\n"
            f"💱 Moneda actual: {moneda_actual}\n\n"
            f"📋 <b>Tus datos actuales:</b>\n"
            f"   💳 Tarjeta: {tarjeta_actual}\n"
            f"   📱 Teléfono: {telefono_actual}\n\n"
            f"Selecciona tu moneda de operación:\n\n"
            f"🌀 ──────────────── 🌀"
        )

        keyboard = []

        if es_admin:
            keyboard.append([
                InlineKeyboardButton("🇨🇺 CUP", callback_data="banco_config_moneda_CUP"),
                InlineKeyboardButton("🇹🇴 TOM", callback_data="banco_config_moneda_TOM")
            ])
        else:
            keyboard.append([
                InlineKeyboardButton("🇨🇺 CUP", callback_data="banco_config_moneda_CUP")
            ])

        keyboard.append([
            InlineKeyboardButton("✏️ EDITAR TARJETA", callback_data="banco_config_editar_tarjeta"),
            InlineKeyboardButton("✏️ EDITAR TELÉFONO", callback_data="banco_config_editar_telefono")
        ])

        if es_admin:
            keyboard.append([
                InlineKeyboardButton("📋 VER DATOS DE ADMINS", callback_data="banco_ver_tarjetas_telefonos")
            ])

        keyboard.append([
            InlineKeyboardButton("◀️ VOLVER AL BANCO", callback_data="menu_banco")
        ])

        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_BANCO)
    except Exception as e:
        logger.error(f"❌ Error en configurar_tarjeta_inicio: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(
                    update,
                    f"❌ Error interno: {str(e)[:200]}",
                    [],
                    "HTML",
                    IMAGEN_BANCO
                )
            except Exception:
                pass

# ================= 🔒 FIX CRÍTICO: FUNCIONES AUXILIARES DE CONFIG AHORA A NIVEL DE MÓDULO =================

async def editar_tarjeta_inicio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """✏️ Inicia edición de tarjeta para usuario normal."""
    query = update.callback_query
    try:
        await query.answer()
    except Exception:
        pass
    await enviar_menu_con_foto(
        update,
        "📝 Escribe el nuevo número de tarjeta:\n"
        "Ejemplo: 1234-5678-9012-3456\n\n"
        "Escribe 'cancelar' para cancelar.",
        [[InlineKeyboardButton("◀️ CANCELAR", callback_data="banco_config_tarjeta")]],
        "HTML",
        IMAGEN_BANCO
    )
    return CONFIG_TARJETA_INGRESAR

async def editar_telefono_inicio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """✏️ Inicia edición de teléfono para usuario normal."""
    query = update.callback_query
    try:
        await query.answer()
    except Exception:
        pass
    await enviar_menu_con_foto(
        update,
        "📝 Escribe el nuevo número de teléfono:\n"
        "Ejemplo: +54 9 11 1234-5678\n\n"
        "Escribe 'cancelar' para cancelar.",
        [[InlineKeyboardButton("◀️ CANCELAR", callback_data="banco_config_tarjeta")]],
        "HTML",
        IMAGEN_BANCO
    )
    return CONFIG_TELEFONO_INGRESAR

async def recibir_nueva_tarjeta(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📝 Recibe nueva tarjeta para usuario normal."""
    texto = update.message.text.strip()
    if texto.lower() == "cancelar":
        await update.message.reply_text("❌ Operación cancelada.")
        return ConversationHandler.END
    user_id = update.effective_user.id
    universo_id = get_current_universo()
    usuario_banco = obtener_usuario_banco(user_id, universo_id)
    usuario_banco["tarjeta"] = texto
    guardar_usuario_banco(user_id, usuario_banco, universo_id)
    await enviar_menu_con_foto(
        update,
        f"✅ Tarjeta actualizada correctamente.\n💳 Nueva tarjeta: {texto}",
        [[InlineKeyboardButton("◀️ VOLVER", callback_data="banco_config_tarjeta")]],
        "HTML",
        IMAGEN_BANCO
    )
    return ConversationHandler.END

async def guardar_configuracion_usuario(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📝 Guarda teléfono para usuario normal."""
    texto = update.message.text.strip()
    if texto.lower() == "cancelar":
        await update.message.reply_text("❌ Operación cancelada.")
        return ConversationHandler.END
    user_id = update.effective_user.id
    universo_id = get_current_universo()
    usuario_banco = obtener_usuario_banco(user_id, universo_id)
    usuario_banco["telefono"] = texto
    guardar_usuario_banco(user_id, usuario_banco, universo_id)
    await enviar_menu_con_foto(
        update,
        f"✅ Teléfono actualizado correctamente.\n📱 Nuevo teléfono: {texto}",
        [[InlineKeyboardButton("◀️ VOLVER", callback_data="banco_config_tarjeta")]],
        "HTML",
        IMAGEN_BANCO
    )
    return ConversationHandler.END

async def configurar_moneda(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """💱 Configura moneda preferida del usuario."""
    query = update.callback_query
    try:
        await query.answer()
    except Exception:
        pass
    moneda = query.data.split("_")[-1]
    user_id = query.from_user.id
    universo_id = get_current_universo()
    usuario_banco = obtener_usuario_banco(user_id, universo_id)
    usuario_banco["moneda_preferida"] = moneda
    guardar_usuario_banco(user_id, usuario_banco, universo_id)
    await enviar_menu_con_foto(
        update,
        f"✅ Moneda configurada a {moneda} correctamente.",
        [[InlineKeyboardButton("◀️ VOLVER", callback_data="banco_config_tarjeta")]],
        "HTML",
        IMAGEN_BANCO
    )

# ================= MENÚ PRINCIPAL DEL BANCO (VERSIÓN ACTUALIZADA) =================

@requiere_login
async def menu_banco_principal(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🏦 Menú principal del banco - Multi-universo - CON VERIFICACIÓN DE REGISTRO PARA ADMINS Y CONTROL DE RETIROS"""
    try:
        query = update.callback_query
        try:
            await query.answer()
        except Exception:
            pass

        user_id = query.from_user.id
        username_tag = obtener_username(user_id)
        es_admin = es_admin_global(user_id)

        universo_id = get_current_universo()
        if not universo_id:
            universo_id = context.user_data.get('universo_id')
        if not universo_id:
            await enviar_menu_con_foto(
                update,
                "❌ No se pudo determinar el universo activo.",
                [],
                "HTML",
                IMAGEN_BANCO
            )
            return

        try:
            universo_id = int(universo_id)
        except (ValueError, TypeError):
            await enviar_menu_con_foto(
                update,
                "❌ El ID del universo no es válido.",
                [],
                "HTML",
                IMAGEN_BANCO
            )
            return

        inicializar_archivos_banco(universo_id)

        admin_data = obtener_admin_bancario(user_id, universo_id)

        if admin_data and not admin_data.get("cbu_alias"):
            mensaje_registro = (
                f"🌀 ──────────────── 🌀\n"
                f"📝 <b>REGISTRO OBLIGATORIO</b>\n"
                f"🌀 ──────────────── 🌀\n\n"
                f"🌌 Universo: {universo_id}\n"
                f"👤 Admin: {username_tag}\n\n"
                f"Para poder operar en el banco, debes registrar tu\n"
                f"<b>CUP / ALIAS</b> (para transferencias) y tu <b>teléfono</b>.\n\n"
                f"Presiona el botón para iniciar el registro.\n\n"
                f"🌀 ──────────────── 🌀"
            )
            keyboard = [
                [InlineKeyboardButton("📝 REGISTRAR AHORA", callback_data="banco_registro_iniciar")],
                [InlineKeyboardButton("◀️ CANCELAR", callback_data="menu_banco")]
            ]
            try:
                await query.edit_message_text(
                    text=mensaje_registro,
                    reply_markup=InlineKeyboardMarkup(keyboard),
                    parse_mode="HTML"
                )
            except Exception:
                await query.message.reply_text(
                    text=mensaje_registro,
                    reply_markup=InlineKeyboardMarkup(keyboard),
                    parse_mode="HTML"
                )
            return

        old_universo = get_current_universo()
        set_current_universo(universo_id)

        try:
            fondo = obtener_fondo_global(universo_id)
            usuario_banco = obtener_usuario_banco(user_id, universo_id)

            fondo_visible = fondo.get("fondo_visible", 0)
            fondo_reserva = fondo.get("fondo_reserva", 0)

            registros = usuario_banco.get("registros", [])
            from recursos import obtener_recursos_usuario
            recursos = obtener_recursos_usuario(user_id, universo_id)
            saldo_nxt20 = recursos.get('nxt20', 0)

            war_points = usuario_banco.get("war_points", 0)
            moneda = usuario_banco.get("moneda_preferida", "CUP")

            ultimo_movimiento = ""
            if registros:
                ultimo = registros[-1]
                fecha = ultimo.get("fecha", "")[:10]
                monto = ultimo.get("nxt20_recibido", 0)
                ultimo_movimiento = f"📥 {fecha} +{abreviar_numero(monto)}"

            retiros_habilitados = False
            if ADMIN_GUERRA_DISPONIBLE:
                try:
                    config_guerra = cargar_config_guerra(universo_id)
                    retiros_habilitados = config_guerra.get("retiros_habilitados", False)
                    logger.info(f"🔓 retiros_habilitados: {retiros_habilitados} para universo {universo_id}")
                except Exception as e:
                    logger.error(f"Error al leer config_guerra para retiros: {e}")
            else:
                retiros_habilitados = True
                logger.warning("⚠️ admin_guerra no disponible, retiros habilitados por defecto")

            from banco_estadisticas import obtener_grafico_tendencia_bancaria
            grafico = obtener_grafico_tendencia_bancaria(universo_id)

            if es_admin:
                pendientes = obtener_pendientes(universo_id)
                registros_pendientes = len([r for r in pendientes.get("registros", []) if r.get("estado") in ["pendiente", "en_proceso", "esperando_foto", "foto_enviada"]])
                retiros_pendientes = len([r for r in pendientes.get("retiros", []) if r.get("estado") == "pendiente"])

                mensaje = (
                    f"🌀 ──────────────── 🌀\n"
                    f"🏦 <b>BANCO CENTRAL (ADMIN)</b> - {username_tag}\n"
                    f"🌀 ──────────────── 🌀\n\n"
                    f"🌌 Universo: {universo_id}\n\n"
                    f"💰 <b>FONDO GLOBAL DEL BANCO</b>\n"
                    f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                    f"💎 Fondo del Banco: {abreviar_numero(fondo_visible)} NXT-20\n"
                    f"🔒 Reserva del Proyecto: {abreviar_numero(fondo_reserva)} NXT-20\n\n"
                    f"📊 <b>ESTADÍSTICAS ADMIN</b>\n"
                    f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                    f"📥 Total registrado: {abreviar_numero(fondo['estadisticas']['total_registrado_ars'])} ARS\n"
                    f"💸 Total retirado: {abreviar_numero(fondo['estadisticas']['total_retirado_nxt20'])} NXT-20\n"
                    f"📈 Comisiones (30%): {abreviar_numero(fondo['estadisticas']['comisiones_acumuladas'])} NXT-20\n\n"
                    f"⏳ <b>SOLICITUDES PENDIENTES</b>\n"
                    f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                    f"📥 Inversiones: {registros_pendientes} pendiente{'s' if registros_pendientes != 1 else ''}\n"
                    f"📥 Retiros: {retiros_pendientes} pendiente{'s' if retiros_pendientes != 1 else ''}\n\n"
                )

                if grafico and "No hay suficientes datos" not in grafico:
                    mensaje += f"{grafico}\n"
                else:
                    mensaje += "📊 <i>Estadísticas en construcción... (se necesitan 2 días de actividad)</i>\n"

                mensaje += f"🌀 ──────────────── 🌀"

                keyboard = [
                    [InlineKeyboardButton("📥 VER PENDIENTES", callback_data="banco_pendientes")],
                    [InlineKeyboardButton("👑 ADMIN BANCO", callback_data="admin_panel")],
                    [InlineKeyboardButton("🏠 MENÚ PRINCIPAL", callback_data="menu_principal")]
                ]
            else:
                mensaje = (
                    f"🌀 ──────────────── 🌀\n"
                    f"🏦 <b>BANCO CENTRAL</b> - {username_tag}\n"
                    f"🌀 ──────────────── 🌀\n\n"
                    f"🌌 Universo: {universo_id}\n"
                    f"💱 Moneda de operación: {moneda}\n\n"
                    f"💰 <b>FONDO GLOBAL DEL BANCO</b>\n"
                    f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                    f"💎 Fondo del Banco: {abreviar_numero(fondo_visible)} NXT-20\n"
                    f"🔒 Reserva del Proyecto: {abreviar_numero(fondo_reserva)} NXT-20\n\n"
                    f"📊 <b>MI CUENTA</b>\n"
                    f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                    f"📥 Inversión registrada: {abreviar_numero(sum(r.get('nxt20_recibido', 0) for r in registros))} NXT-20\n"
                    f"💰 Saldo actual: {abreviar_numero(saldo_nxt20)} NXT-20\n"
                    f"⚔️ WAR Points acumulados: {abreviar_numero(war_points)}\n"
                    f"   (Disponibles al finalizar la guerra)\n\n"
                    f"📋 Último movimiento: {ultimo_movimiento}\n\n"
                )

                if grafico and "No hay suficientes datos" not in grafico:
                    mensaje += f"{grafico}\n"
                else:
                    mensaje += "📊 <i>Estadísticas en construcción... (se necesitan 2 días de actividad)</i>\n"

                mensaje += f"🌀 ──────────────── 🌀"

                if retiros_habilitados:
                    boton_retiro = [InlineKeyboardButton("⚔️ RETIRAR WAR", callback_data="banco_retirar")]
                else:
                    boton_retiro = [InlineKeyboardButton("🔒 BLOQUEADO (RETIRAR WAR)", callback_data="noop")]

                keyboard = [
                    [InlineKeyboardButton("📥 INVERSIÓN", callback_data="banco_invertir"),
                     *boton_retiro],
                    [InlineKeyboardButton("💎 COMPRAR CRISTALES KYBER", callback_data="banco_conv_iniciar")],
                    [InlineKeyboardButton("💱 CONFIG TARJETA", callback_data="banco_config_tarjeta"),
                     InlineKeyboardButton("📊 MIS MOVIMIENTOS", callback_data="banco_mis_movimientos")],
                    [InlineKeyboardButton("🏠 MENÚ PRINCIPAL", callback_data="menu_principal")]
                ]

                if es_admin:
                    keyboard.insert(-1, [InlineKeyboardButton("📋 VER DATOS DE ADMINS", callback_data="banco_ver_tarjetas_telefonos")])

            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_BANCO)

        finally:
            if old_universo is not None:
                set_current_universo(old_universo)
            else:
                clear_current_universo()
    except Exception as e:
        logger.error(f"❌ Error en menu_banco_principal: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(
                    update,
                    f"❌ Error interno: {str(e)[:200]}",
                    [],
                    "HTML",
                    IMAGEN_BANCO
                )
            except Exception:
                pass

@requiere_admin
async def admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """👑 Panel de administración del banco - CON AUTOGESTIÓN Y CONTADORES DE PENDIENTES"""
    try:
        query = update.callback_query
        try:
            await query.answer()
        except Exception:
            pass
        admin_id = query.from_user.id
        es_principal = (admin_id == ADMIN_USER_ID)
        universo_id = get_current_universo()
        try:
            if universo_id is not None:
                universo_id = int(universo_id)
        except (ValueError, TypeError):
            await enviar_menu_con_foto(
                update,
                "❌ El ID del universo no es válido.",
                [],
                "HTML",
                IMAGEN_BANCO
            )
            return

        tarjetas = obtener_tarjetas_admin(admin_id, universo_id)
        telefonos = obtener_telefonos_admin(admin_id, universo_id)

        pendientes = obtener_pendientes(universo_id)
        inversiones_pendientes = len([
            r for r in pendientes.get("registros", [])
            if r.get("estado") in ["pendiente", "en_proceso", "esperando_foto", "foto_enviada"]
        ])
        retiros_pendientes = len([
            r for r in pendientes.get("retiros", [])
            if r.get("estado") == "pendiente"
        ])
        total_pendientes = inversiones_pendientes + retiros_pendientes

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"👑 <b>ADMIN BANCO</b> - {obtener_username(admin_id)}\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 Universo: {universo_id}\n"
            f"💳 Tus tarjetas: {len(tarjetas)}/3\n"
            f"📱 Tus teléfonos: {len(telefonos)}/3\n\n"
            f"📋 <b>Opciones disponibles:</b>\n"
        )

        if total_pendientes > 0:
            mensaje += (
                f"   📥 Inversiones pendientes: {inversiones_pendientes}\n"
                f"   📥 Retiros pendientes: {retiros_pendientes}\n"
                f"   📌 Total: {total_pendientes}\n\n"
            )
        else:
            mensaje += f"   ✅ No hay solicitudes pendientes.\n\n"

        keyboard = []

        keyboard.append([
            InlineKeyboardButton("💳 MIS TARJETAS", callback_data="banco_mis_tarjetas"),
            InlineKeyboardButton("📱 MIS TELÉFONOS", callback_data="banco_mis_telefonos")
        ])

        boton_pendientes = f"📥 SOLICITUDES PENDIENTES ({total_pendientes})"
        keyboard.append([
            InlineKeyboardButton(boton_pendientes, callback_data="banco_pendientes")
        ])

        keyboard.append([
            InlineKeyboardButton("📊 HISTORIAL DEL BANCO", callback_data="banco_historial")
        ])

        if es_principal:
            keyboard.append([
                InlineKeyboardButton("👑 GESTIONAR ADMINS", callback_data="banco_gestionar_admins"),
                InlineKeyboardButton("➕ AGREGAR ADMIN", callback_data="banco_agregar_admin")
            ])
            keyboard.append([
                InlineKeyboardButton("💰 TRANSFERENCIAS BANCARIAS", callback_data="banco_transferencias"),
                InlineKeyboardButton("⚙️ CONFIGURAR TASA", callback_data="banco_configurar_tasa")
            ])
            keyboard.append([
                InlineKeyboardButton("🔄 REINICIAR BANCO", callback_data="banco_reiniciar")
            ])

        keyboard.append([
            InlineKeyboardButton("🔙 VOLVER AL BANCO", callback_data="menu_banco")
        ])

        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_BANCO)

    except Exception as e:
        logger.error(f"❌ Error en admin_panel: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(
                    update,
                    f"❌ Error interno: {str(e)[:200]}",
                    [],
                    "HTML",
                    IMAGEN_BANCO
                )
            except Exception:
                pass

# ================= HISTORIAL DEL BANCO =================

async def ver_historial_banco(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📊 Muestra el historial del banco con saldos de admins"""
    try:
        query = update.callback_query
        try:
            await query.answer()
        except Exception:
            pass
        if not es_admin_global(query.from_user.id):
            try:
                await query.answer("❌ Solo administradores pueden ver esto", show_alert=True)
            except Exception:
                pass
            return
        universo_id = get_current_universo() or context.user_data.get('universo_id')
        try:
            if universo_id is not None:
                universo_id = int(universo_id)
        except (ValueError, TypeError):
            await enviar_menu_con_foto(
                update,
                "❌ El ID del universo no es válido.",
                [],
                "HTML",
                IMAGEN_BANCO
            )
            return
        admins_stats = obtener_todos_admins_con_estadisticas(universo_id)
        total_general = sum(a["estadisticas"]["ars_recibido"] for a in admins_stats)
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"📊 <b>HISTORIAL DEL BANCO</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 Universo: {universo_id}\n"
            f"📅 Actualizado: {datetime.now().strftime('%d/%m/%Y %H:%M')}\n\n"
            f"📋 <b>ADMINISTRADORES Y SUS SALDOS</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
        )
        if not admins_stats:
            mensaje += "📭 No hay administradores registrados.\n\n"
        else:
            for idx, admin in enumerate(admins_stats[:10], 1):
                stats = admin["estadisticas"]
                data = admin["data"]
                admin_id = admin["id"]
                username = stats["username"]
                nombre = stats["nombre"]
                ars_recibido = stats["ars_recibido"]
                total_ops = stats["total_operaciones"]
                ultima_op = stats["ultima_operacion"]
                ultima_texto = "N/A"
                if ultima_op:
                    fecha = ultima_op.get("fecha", "")[:16]
                    usuario = ultima_op.get("username", "usuario")
                    monto = ultima_op.get("monto_ars", 0)
                    ultima_texto = f"{fecha} | 📥 {usuario}: +{abreviar_numero(monto)} ARS"
                mensaje += (
                    f"👑 <b>{username}</b> ({nombre})\n"
                    f"   💰 Saldo en tarjeta: <b>{abreviar_numero(ars_recibido)} ARS</b>\n"
                    f"   📊 Inversiones procesadas: {total_ops}\n"
                    f"   📅 Última operación: {ultima_texto}\n\n"
                )
        mensaje += (
            f"─────────────────────────────────\n"
            f"💵 <b>TOTAL GENERAL: {abreviar_numero(total_general)} ARS</b>\n\n"
            f"🌀 ──────────────── 🌀"
        )
        keyboard = []
        for admin in admins_stats[:5]:
            admin_id = admin["id"]
            username = admin["estadisticas"]["username"]
            keyboard.append([
                InlineKeyboardButton(
                    f"🔍 DETALLE {username}",
                    callback_data=f"banco_admin_detalle_{admin_id}"
                )
            ])
        keyboard.append([InlineKeyboardButton("🔙 VOLVER", callback_data="admin_panel")])
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_BANCO)
    except Exception as e:
        logger.error(f"❌ Error en ver_historial_banco: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(
                    update,
                    f"❌ Error interno: {str(e)[:200]}",
                    [],
                    "HTML",
                    IMAGEN_BANCO
                )
            except Exception:
                pass

async def ver_detalle_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🔍 Muestra el detalle de un administrador específico"""
    try:
        query = update.callback_query
        try:
            await query.answer()
        except Exception:
            pass
        admin_id = int(query.data.split("_")[3])
        universo_id = get_current_universo() or context.user_data.get('universo_id')
        try:
            if universo_id is not None:
                universo_id = int(universo_id)
        except (ValueError, TypeError):
            await enviar_menu_con_foto(
                update,
                "❌ El ID del universo no es válido.",
                [],
                "HTML",
                IMAGEN_BANCO
            )
            return
        stats = obtener_estadisticas_admin(admin_id, universo_id)
        data = obtener_admin_bancario(admin_id, universo_id)
        if not data:
            await enviar_menu_con_foto(
                update,
                "❌ Administrador no encontrado.",
                [],
                "HTML",
                IMAGEN_BANCO
            )
            return
        tarjetas = obtener_tarjetas_admin(admin_id, universo_id)
        telefonos = obtener_telefonos_admin(admin_id, universo_id)
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"👑 <b>DETALLE DE ADMINISTRADOR</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"👤 <b>{stats['username']}</b> ({stats['nombre']})\n"
            f"🆔 ID: <code>{admin_id}</code>\n"
            f"🏦 Banco: {data.get('banco', 'No especificado')}\n"
            f"💳 CUP: {data.get('cbu_alias', 'No especificado')}\n\n"
            f"💳 <b>Tarjetas Magnéticas ({len(tarjetas)}/3):</b>\n"
        )
        if tarjetas:
            for i, t in enumerate(tarjetas):
                mensaje += f"   {i+1}. {t.get('banco', 'N/A')}: <code>{t.get('numero', 'N/A')}</code>\n"
        else:
            mensaje += "   📭 Sin tarjetas registradas\n"
        mensaje += f"\n📱 <b>Teléfonos ({len(telefonos)}/3):</b>\n"
        if telefonos:
            for i, t in enumerate(telefonos):
                mensaje += f"   {i+1}. {t.get('operador', 'N/A')}: <code>{t.get('numero', 'N/A')}</code>\n"
        else:
            mensaje += "   📭 Sin teléfonos registrados\n"
        mensaje += (
            f"\n💰 <b>SALDO EN TARJETA</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"💵 Total ARS recibido: <b>{abreviar_numero(stats['ars_recibido'])} ARS</b>\n"
            f"📊 Inversiones procesadas: {stats['total_operaciones']}\n"
            f"📈 Comisiones generadas: {abreviar_numero(int(stats['ars_recibido'] * 0.3))} ARS (30%)\n"
            f"📊 Promedio por operación: {abreviar_numero(stats['promedio'])} ARS\n\n"
        )
        if stats['operaciones']:
            mensaje += f"📋 <b>ÚLTIMAS 5 OPERACIONES</b>\n"
            mensaje += f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            for op in stats['operaciones'][-5:][::-1]:
                fecha = op.get("fecha", "")[:16]
                usuario = op.get("username", "usuario")
                monto = op.get("monto_ars", 0)
                moneda = op.get("moneda", "ARS")
                nxt20 = op.get("nxt20_entregado", 0)
                mensaje += (
                    f"📥 {fecha}\n"
                    f"   👤 {usuario} | +{abreviar_numero(monto)} {moneda}\n"
                    f"   📦 → {abreviar_numero(nxt20)} NXT-20\n\n"
                )
            if stats['maximo'] > 0:
                mensaje += f"📈 <b>MONTO MÁXIMO:</b> {abreviar_numero(stats['maximo'])} ARS\n"
            if stats['minimo'] > 0:
                mensaje += f"📉 <b>MONTO MÍNIMO:</b> {abreviar_numero(stats['minimo'])} ARS\n"
        else:
            mensaje += "📭 No hay operaciones registradas.\n\n"
        mensaje += f"\n🌀 ──────────────── 🌀"
        keyboard = [
            [InlineKeyboardButton("🔙 VOLVER AL HISTORIAL", callback_data="banco_historial")],
            [InlineKeyboardButton("🔙 VOLVER AL PANEL", callback_data="admin_panel")]
        ]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_BANCO)
    except Exception as e:
        logger.error(f"❌ Error en ver_detalle_admin: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(
                    update,
                    f"❌ Error interno: {str(e)[:200]}",
                    [],
                    "HTML",
                    IMAGEN_BANCO
                )
            except Exception:
                pass

# ================= TRANSFERENCIAS ENTRE ADMINS =================

@requiere_admin
async def transferencias_inicio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """💰 Muestra el historial de transferencias y opciones"""
    try:
        query = update.callback_query
        if query.from_user.id != ADMIN_USER_ID:
            try:
                await query.answer("❌ Solo el admin principal puede gestionar transferencias", show_alert=True)
            except Exception:
                pass
            return
        try:
            await query.answer()
        except Exception:
            pass
        universo_id = get_current_universo() or context.user_data.get('universo_id')
        try:
            if universo_id is not None:
                universo_id = int(universo_id)
        except (ValueError, TypeError):
            await enviar_menu_con_foto(
                update,
                "❌ El ID del universo no es válido.",
                [],
                "HTML",
                IMAGEN_BANCO
            )
            return
        transferencias_data = obtener_transferencias(universo_id)
        transferencias = transferencias_data.get("transferencias", [])
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"💰 <b>TRANSFERENCIAS BANCARIAS</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 Universo: {universo_id}\n\n"
        )
        if not transferencias:
            mensaje += "📭 No hay transferencias registradas.\n\n"
        else:
            mensaje += "📋 <b>ÚLTIMAS 10 TRANSFERENCIAS</b>\n"
            mensaje += "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
            for t in transferencias[-10:][::-1]:
                fecha = t.get("fecha", "")[:16]
                origen = t.get("origen_username", "?")
                destino = t.get("destino_username", "?")
                monto = t.get("monto", 0)
                motivo = t.get("motivo", "Sin motivo")
                realizada_por = t.get("realizada_por_username", "?")
                mensaje += (
                    f"📅 {fecha}\n"
                    f"   📤 {origen} → 📥 {destino}\n"
                    f"   💰 {abreviar_numero(monto)} ARS\n"
                    f"   📝 {motivo}\n"
                    f"   👑 Por: {realizada_por}\n\n"
                )
        admins_stats = obtener_todos_admins_con_estadisticas(universo_id)
        if admins_stats:
            mensaje += "📊 <b>SALDOS ACTUALES:</b>\n"
            mensaje += "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            for a in admins_stats[:5]:
                mensaje += f"   {a['estadisticas']['username']}: {abreviar_numero(a['estadisticas']['ars_recibido'])} ARS\n"
            mensaje += "\n"
        mensaje += f"🌀 ──────────────── 🌀"
        keyboard = [
            [InlineKeyboardButton("➕ NUEVA TRANSFERENCIA", callback_data="banco_transferencia_nueva")],
            [InlineKeyboardButton("🔙 VOLVER", callback_data="admin_panel")]
        ]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_BANCO)
    except Exception as e:
        logger.error(f"❌ Error en transferencias_inicio: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(
                    update,
                    f"❌ Error interno: {str(e)[:200]}",
                    [],
                    "HTML",
                    IMAGEN_BANCO
                )
            except Exception:
                pass

@requiere_admin
async def transferencia_nueva_inicio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """➕ Inicia una nueva transferencia entre admins"""
    try:
        query = update.callback_query
        if query.from_user.id != ADMIN_USER_ID:
            try:
                await query.answer("❌ Solo el admin principal puede gestionar transferencias", show_alert=True)
            except Exception:
                pass
            return
        try:
            await query.answer()
        except Exception:
            pass
        universo_id = get_current_universo() or context.user_data.get('universo_id')
        try:
            if universo_id is not None:
                universo_id = int(universo_id)
        except (ValueError, TypeError):
            await enviar_menu_con_foto(
                update,
                "❌ El ID del universo no es válido.",
                [],
                "HTML",
                IMAGEN_BANCO
            )
            return ConversationHandler.END
        admins_stats = obtener_todos_admins_con_estadisticas(universo_id)
        if len(admins_stats) < 2:
            await enviar_menu_con_foto(
                update,
                "❌ Se necesitan al menos 2 administradores para realizar una transferencia.",
                [[InlineKeyboardButton("🔙 VOLVER", callback_data="banco_transferencias")]],
                "HTML",
                IMAGEN_BANCO
            )
            return
        context.user_data['admins_para_transferir'] = admins_stats
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"💰 <b>NUEVA TRANSFERENCIA BANCARIA</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 Universo: {universo_id}\n\n"
            f"Selecciona el <b>ADMINISTRADOR ORIGEN</b> (de quien se resta):\n\n"
        )
        keyboard = []
        for idx, admin in enumerate(admins_stats, 1):
            stats = admin["estadisticas"]
            keyboard.append([
                InlineKeyboardButton(
                    f"{idx}. {stats['username']} - {abreviar_numero(stats['ars_recibido'])} ARS",
                    callback_data=f"banco_trans_origen_{admin['id']}"
                )
            ])
        keyboard.append([InlineKeyboardButton("◀️ CANCELAR", callback_data="banco_transferencias")])
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_BANCO)
        return ADMIN_TRANS_ORIGEN
    except Exception as e:
        logger.error(f"❌ Error en transferencia_nueva_inicio: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(
                    update,
                    f"❌ Error interno: {str(e)[:200]}",
                    [],
                    "HTML",
                    IMAGEN_BANCO
                )
            except Exception:
                pass
        return ConversationHandler.END

async def transferencia_seleccionar_origen(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📤 Selecciona el admin origen"""
    try:
        query = update.callback_query
        try:
            await query.answer()
        except Exception:
            pass
        origen_id = int(query.data.split("_")[3])
        context.user_data['trans_origen_id'] = origen_id
        universo_id = get_current_universo() or context.user_data.get('universo_id')
        try:
            if universo_id is not None:
                universo_id = int(universo_id)
        except (ValueError, TypeError):
            await enviar_menu_con_foto(
                update,
                "❌ El ID del universo no es válido.",
                [],
                "HTML",
                IMAGEN_BANCO
            )
            return ConversationHandler.END
        admins_stats = context.user_data.get('admins_para_transferir', [])
        destinos = [a for a in admins_stats if a['id'] != origen_id]
        if not destinos:
            await enviar_menu_con_foto(
                update,
                "❌ No hay otros administradores para transferir.",
                [[InlineKeyboardButton("🔙 VOLVER", callback_data="banco_transferencias")]],
                "HTML",
                IMAGEN_BANCO
            )
            return ConversationHandler.END
        origen = next((a for a in admins_stats if a['id'] == origen_id), None)
        if not origen:
            await enviar_menu_con_foto(
                update,
                "❌ Administrador no encontrado.",
                [],
                "HTML",
                IMAGEN_BANCO
            )
            return ConversationHandler.END
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"💰 <b>NUEVA TRANSFERENCIA BANCARIA</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 Universo: {universo_id}\n"
            f"📤 Origen: {origen['estadisticas']['username']} ({abreviar_numero(origen['estadisticas']['ars_recibido'])} ARS)\n\n"
            f"Selecciona el <b>ADMINISTRADOR DESTINO</b> (quien recibe):\n\n"
        )
        keyboard = []
        for idx, admin in enumerate(destinos, 1):
            stats = admin["estadisticas"]
            keyboard.append([
                InlineKeyboardButton(
                    f"{idx}. {stats['username']} - {abreviar_numero(stats['ars_recibido'])} ARS",
                    callback_data=f"banco_trans_destino_{admin['id']}"
                )
            ])
        keyboard.append([InlineKeyboardButton("◀️ CANCELAR", callback_data="banco_transferencias")])
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_BANCO)
        return ADMIN_TRANS_DESTINO
    except Exception as e:
        logger.error(f"❌ Error en transferencia_seleccionar_origen: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(
                    update,
                    f"❌ Error interno: {str(e)[:200]}",
                    [],
                    "HTML",
                    IMAGEN_BANCO
                )
            except Exception:
                pass
        return ConversationHandler.END

async def transferencia_seleccionar_destino(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📥 Selecciona el admin destino"""
    try:
        query = update.callback_query
        try:
            await query.answer()
        except Exception:
            pass
        destino_id = int(query.data.split("_")[3])
        context.user_data['trans_destino_id'] = destino_id
        origen_id = context.user_data.get('trans_origen_id')
        universo_id = get_current_universo() or context.user_data.get('universo_id')
        try:
            if universo_id is not None:
                universo_id = int(universo_id)
        except (ValueError, TypeError):
            await enviar_menu_con_foto(
                update,
                "❌ El ID del universo no es válido.",
                [],
                "HTML",
                IMAGEN_BANCO
            )
            return ConversationHandler.END
        admins_stats = context.user_data.get('admins_para_transferir', [])
        origen = next((a for a in admins_stats if a['id'] == origen_id), None)
        destino = next((a for a in admins_stats if a['id'] == destino_id), None)
        if not origen or not destino:
            await enviar_menu_con_foto(
                update,
                "❌ Administrador no encontrado.",
                [],
                "HTML",
                IMAGEN_BANCO
            )
            return ConversationHandler.END
        saldo_origen = origen['estadisticas']['ars_recibido']
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"💰 <b>NUEVA TRANSFERENCIA BANCARIA</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 Universo: {universo_id}\n"
            f"📤 Origen: {origen['estadisticas']['username']} ({abreviar_numero(saldo_origen)} ARS)\n"
            f"📥 Destino: {destino['estadisticas']['username']} ({abreviar_numero(destino['estadisticas']['ars_recibido'])} ARS)\n\n"
            f"📝 Escribe el <b>MONTO</b> a transferir:\n\n"
            f"Máximo: {abreviar_numero(saldo_origen)} ARS\n"
            f"Mínimo: 1 ARS\n\n"
            f"🌀 ──────────────── 🌀"
        )
        keyboard = [[InlineKeyboardButton("◀️ CANCELAR", callback_data="banco_transferencias")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_BANCO)
        return ADMIN_TRANS_MONTO
    except Exception as e:
        logger.error(f"❌ Error en transferencia_seleccionar_destino: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(
                    update,
                    f"❌ Error interno: {str(e)[:200]}",
                    [],
                    "HTML",
                    IMAGEN_BANCO
                )
            except Exception:
                pass
        return ConversationHandler.END

async def transferencia_recibir_monto(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """💰 Recibe el monto a transferir"""
    try:
        try:
            monto = int(update.message.text.strip())
        except ValueError:
            await update.message.reply_text("❌ Por favor, ingresa un número válido.")
            return ADMIN_TRANS_MONTO
        if monto <= 0:
            await update.message.reply_text("❌ El monto debe ser mayor a 0.")
            return ADMIN_TRANS_MONTO
        origen_id = context.user_data.get('trans_origen_id')
        universo_id = get_current_universo() or context.user_data.get('universo_id')
        try:
            if universo_id is not None:
                universo_id = int(universo_id)
        except (ValueError, TypeError):
            await update.message.reply_text("❌ El ID del universo no es válido.")
            return ConversationHandler.END
        admins_stats = context.user_data.get('admins_para_transferir', [])
        origen = next((a for a in admins_stats if a['id'] == origen_id), None)
        if not origen:
            await update.message.reply_text("❌ Administrador origen no encontrado.")
            return ConversationHandler.END
        saldo_origen = origen['estadisticas']['ars_recibido']
        if monto > saldo_origen:
            await update.message.reply_text(
                f"❌ <b>FONDO INSUFICIENTE</b>\n\n"
                f"📤 Origen: {origen['estadisticas']['username']}\n"
                f"💰 Saldo disponible: {abreviar_numero(saldo_origen)} ARS\n"
                f"📥 Monto solicitado: {abreviar_numero(monto)} ARS\n\n"
                f"💡 Te faltan: {abreviar_numero(monto - saldo_origen)} ARS",
                parse_mode="HTML"
            )
            return ADMIN_TRANS_MONTO
        context.user_data['trans_monto'] = monto
        destino_id = context.user_data.get('trans_destino_id')
        destino = next((a for a in admins_stats if a['id'] == destino_id), None)
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"⚠️ <b>CONFIRMAR TRANSFERENCIA</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 Universo: {universo_id}\n\n"
            f"📤 <b>ORIGEN:</b> {origen['estadisticas']['username']}\n"
            f"   💰 Saldo actual: {abreviar_numero(saldo_origen)} ARS\n\n"
            f"📥 <b>DESTINO:</b> {destino['estadisticas']['username']}\n"
            f"   💰 Saldo actual: {abreviar_numero(destino['estadisticas']['ars_recibido'])} ARS\n\n"
            f"💰 <b>MONTO A TRANSFERIR:</b> {abreviar_numero(monto)} ARS\n\n"
            f"📊 <b>DESPUÉS DE LA TRANSFERENCIA:</b>\n"
            f"   {origen['estadisticas']['username']}: {abreviar_numero(saldo_origen - monto)} ARS ({'-' + abreviar_numero(monto)})\n"
            f"   {destino['estadisticas']['username']}: {abreviar_numero(destino['estadisticas']['ars_recibido'] + monto)} ARS ({'+' + abreviar_numero(monto)})\n\n"
            f"📝 Motivo: Transferencia interna\n\n"
            f"¿Confirmas esta transferencia?\n\n"
            f"🌀 ──────────────── 🌀"
        )
        keyboard = [
            [InlineKeyboardButton("✅ CONFIRMAR TRANSFERENCIA", callback_data="banco_trans_confirmar")],
            [InlineKeyboardButton("❌ CANCELAR", callback_data="banco_transferencias")]
        ]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_BANCO)
        return ADMIN_TRANS_CONFIRMAR
    except Exception as e:
        logger.error(f"❌ Error en transferencia_recibir_monto: {e}", exc_info=True)
        await update.message.reply_text(f"❌ Error interno: {str(e)[:200]}")
        return ConversationHandler.END

async def transferencia_confirmar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """✅ Confirma y ejecuta la transferencia"""
    try:
        query = update.callback_query
        if query.from_user.id != ADMIN_USER_ID:
            try:
                await query.answer("❌ Solo el admin principal puede gestionar transferencias", show_alert=True)
            except Exception:
                pass
            return
        try:
            await query.answer()
        except Exception:
            pass
        admin_principal_id = query.from_user.id
        origen_id = context.user_data.get('trans_origen_id')
        destino_id = context.user_data.get('trans_destino_id')
        monto = context.user_data.get('trans_monto')
        universo_id = get_current_universo() or context.user_data.get('universo_id')
        try:
            if universo_id is not None:
                universo_id = int(universo_id)
        except (ValueError, TypeError):
            await enviar_menu_con_foto(
                update,
                "❌ El ID del universo no es válido.",
                [],
                "HTML",
                IMAGEN_BANCO
            )
            return
        origen_data = obtener_admin_bancario(origen_id, universo_id)
        if not origen_data:
            await enviar_menu_con_foto(
                update,
                "❌ Administrador origen no encontrado.",
                [],
                "HTML",
                IMAGEN_BANCO
            )
            return
        saldo_origen = origen_data.get("ars_recibido", 0)
        if saldo_origen < monto:
            await enviar_menu_con_foto(
                update,
                f"❌ <b>FONDO INSUFICIENTE</b>\n\n"
                f"El administrador origen no tiene suficiente saldo.\n"
                f"💰 Saldo: {abreviar_numero(saldo_origen)} ARS\n"
                f"📥 Necesario: {abreviar_numero(monto)} ARS",
                [],
                "HTML",
                IMAGEN_BANCO
            )
            return
        destino_data = obtener_admin_bancario(destino_id, universo_id)
        if not destino_data:
            await enviar_menu_con_foto(
                update,
                "❌ Administrador destino no encontrado.",
                [],
                "HTML",
                IMAGEN_BANCO
            )
            return
        origen_data["ars_recibido"] = saldo_origen - monto
        destino_data["ars_recibido"] = destino_data.get("ars_recibido", 0) + monto
        guardar_admin_bancario(origen_id, origen_data, universo_id)
        guardar_admin_bancario(destino_id, destino_data, universo_id)
        transferencias = obtener_transferencias(universo_id)
        transferencia_id = generar_id_transferencia()
        transferencias["transferencias"].append({
            "id": transferencia_id,
            "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "origen": origen_id,
            "origen_username": origen_data.get("username", f"@{origen_id}"),
            "destino": destino_id,
            "destino_username": destino_data.get("username", f"@{destino_id}"),
            "monto": monto,
            "motivo": "Transferencia interna",
            "realizada_por": admin_principal_id,
            "realizada_por_username": obtener_username(admin_principal_id)
        })
        guardar_transferencias(transferencias, universo_id)
        try:
            await context.bot.send_message(
                chat_id=origen_id,
                text=(
                    f"📤 <b>CONFIRMACIÓN DE TRANSFERENCIA</b>\n"
                    f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
                    f"🌌 Universo: {universo_id}\n"
                    f"💰 Has realizado una transferencia bancaria:\n\n"
                    f"📥 A: {destino_data.get('username', f'@{destino_id}')}\n"
                    f"💰 Monto: {abreviar_numero(monto)} ARS\n"
                    f"📝 Motivo: Transferencia interna\n"
                    f"📅 Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M')}\n\n"
                    f"💵 <b>NUEVO SALDO:</b> {abreviar_numero(saldo_origen - monto)} ARS\n\n"
                    f"👑 Realizada por: {obtener_username(admin_principal_id)}"
                ),
                parse_mode="HTML"
            )
        except Exception as e:
            logger.error(f"❌ Error notificando a origen {origen_id}: {e}")
        try:
            await context.bot.send_message(
                chat_id=destino_id,
                text=(
                    f"📥 <b>NOTIFICACIÓN DE TRANSFERENCIA</b>\n"
                    f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
                    f"🌌 Universo: {universo_id}\n"
                    f"💰 Has recibido una transferencia bancaria:\n\n"
                    f"📤 De: {origen_data.get('username', f'@{origen_id}')}\n"
                    f"💰 Monto: {abreviar_numero(monto)} ARS\n"
                    f"📝 Motivo: Transferencia interna\n"
                    f"📅 Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M')}\n\n"
                    f"💵 <b>NUEVO SALDO:</b> {abreviar_numero(destino_data.get('ars_recibido', 0))} ARS\n\n"
                    f"👑 Realizada por: {obtener_username(admin_principal_id)}"
                ),
                parse_mode="HTML"
            )
        except Exception as e:
            logger.error(f"❌ Error notificando a destino {destino_id}: {e}")
        await enviar_menu_con_foto(
            update,
            f"🌀 ──────────────── 🌀\n"
            f"✅ <b>TRANSFERENCIA REALIZADA</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 Universo: {universo_id}\n\n"
            f"📤 ORIGEN: {origen_data.get('username', f'@{origen_id}')}\n"
            f"   💰 Nuevo saldo: {abreviar_numero(saldo_origen - monto)} ARS\n\n"
            f"📥 DESTINO: {destino_data.get('username', f'@{destino_id}')}\n"
            f"   💰 Nuevo saldo: {abreviar_numero(destino_data.get('ars_recibido', 0))} ARS\n\n"
            f"💰 MONTO TRANSFERIDO: {abreviar_numero(monto)} ARS\n"
            f"📝 Motivo: Transferencia interna\n"
            f"📅 Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n"
            f"🆔 ID: {transferencia_id}\n\n"
            f"👑 Realizada por: {obtener_username(admin_principal_id)}\n\n"
            f"🌀 ──────────────── 🌀",
            [[InlineKeyboardButton("📊 VER HISTORIAL", callback_data="banco_transferencias"),
              InlineKeyboardButton("🔙 VOLVER", callback_data="admin_panel")]],
            "HTML",
            IMAGEN_BANCO
        )
        for key in ['trans_origen_id', 'trans_destino_id', 'trans_monto', 'admins_para_transferir']:
            if key in context.user_data:
                del context.user_data[key]
        return ConversationHandler.END
    except Exception as e:
        logger.error(f"❌ Error en transferencia_confirmar: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(
                    update,
                    f"❌ Error interno: {str(e)[:200]}",
                    [],
                    "HTML",
                    IMAGEN_BANCO
                )
            except Exception:
                pass
        return ConversationHandler.END

# ================= CONFIGURAR TASA =================

@requiere_admin
async def configurar_tasa_inicio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """⚙️ Inicia configuración de tasa WAR"""
    try:
        query = update.callback_query
        if query.from_user.id != ADMIN_USER_ID:
            try:
                await query.answer("❌ Solo el admin principal puede configurar la tasa", show_alert=True)
            except Exception:
                pass
            return ConversationHandler.END
        try:
            await query.answer()
        except Exception:
            pass
        universo_id = get_current_universo() or context.user_data.get('universo_id')
        try:
            if universo_id is not None:
                universo_id = int(universo_id)
        except (ValueError, TypeError):
            await enviar_menu_con_foto(
                update,
                "❌ El ID del universo no es válido.",
                [],
                "HTML",
                IMAGEN_BANCO
            )
            return ConversationHandler.END
        fondo = obtener_fondo_global(universo_id)
        tasa_actual = fondo.get("tasa_conversion_war", 10)
        await enviar_menu_con_foto(
            update,
            f"🌀 ──────────────── 🌀\n"
            f"⚙️ <b>CONFIGURAR TASA WAR → NXT-20</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 Universo: {universo_id}\n"
            f"Tasa actual: 1 WAR = {tasa_actual} NXT-20\n\n"
            f"📊 ESTADÍSTICAS:\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"💰 Fondo visible: {abreviar_numero(fondo.get('fondo_visible', 0))} NXT-20\n"
            f"🔒 Reserva: {abreviar_numero(fondo.get('fondo_reserva', 0))} NXT-20\n\n"
            f"📝 Escribe la nueva tasa (1 WAR = X NXT-20):\n"
            f"└─ <i>Ej: 12</i>\n\n"
            f"🌀 ──────────────── 🌀",
            [[InlineKeyboardButton("◀️ CANCELAR", callback_data="admin_panel")]],
            "HTML",
            IMAGEN_BANCO
        )
        return INGRESANDO_TASA
    except Exception as e:
        logger.error(f"❌ Error en configurar_tasa_inicio: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(
                    update,
                    f"❌ Error interno: {str(e)[:200]}",
                    [],
                    "HTML",
                    IMAGEN_BANCO
                )
            except Exception:
                pass
        return ConversationHandler.END

async def recibir_nueva_tasa(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📝 Recibe y guarda la nueva tasa"""
    try:
        try:
            nueva_tasa = int(update.message.text.strip())
        except ValueError:
            await update.message.reply_text("❌ Por favor, ingresa un número válido.")
            return INGRESANDO_TASA
        if nueva_tasa < 1 or nueva_tasa > 1000:
            await update.message.reply_text("❌ La tasa debe ser entre 1 y 1000.")
            return INGRESANDO_TASA
        universo_id = get_current_universo()
        try:
            if universo_id is not None:
                universo_id = int(universo_id)
        except (ValueError, TypeError):
            await update.message.reply_text("❌ El ID del universo no es válido.")
            return ConversationHandler.END
        fondo = obtener_fondo_global(universo_id)
        tasa_anterior = fondo.get("tasa_conversion_war", 10)
        fondo["tasa_conversion_war"] = nueva_tasa
        guardar_fondo_global(fondo, universo_id)
        await enviar_menu_con_foto(
            update,
            f"🌀 ──────────────── 🌀\n"
            f"✅ <b>TASA ACTUALIZADA</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 Universo: {universo_id}\n"
            f"📊 Tasa anterior: 1 WAR = {tasa_anterior} NXT-20\n"
            f"📊 Nueva tasa: 1 WAR = {nueva_tasa} NXT-20\n\n"
            f"⚙️ La nueva tasa afectará a todos los retiros futuros.\n\n"
            f"🌀 ──────────────── 🌀",
            [[InlineKeyboardButton("🔙 VOLVER", callback_data="admin_panel")]],
            "HTML",
            IMAGEN_BANCO
        )
        return ConversationHandler.END
    except Exception as e:
        logger.error(f"❌ Error en recibir_nueva_tasa: {e}", exc_info=True)
        await update.message.reply_text(f"❌ Error interno: {str(e)[:200]}")
        return ConversationHandler.END

# ================= REINICIAR BANCO =================

@requiere_admin
async def reiniciar_banco_confirmar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🔄 Muestra confirmación para reiniciar el banco del universo"""
    try:
        query = update.callback_query
        if query.from_user.id != ADMIN_USER_ID:
            try:
                await query.answer("❌ Solo el admin principal puede reiniciar el banco", show_alert=True)
            except Exception:
                pass
            return
        try:
            await query.answer()
        except Exception:
            pass
        universo_id = get_current_universo() or context.user_data.get('universo_id')
        try:
            if universo_id is not None:
                universo_id = int(universo_id)
        except (ValueError, TypeError):
            await enviar_menu_con_foto(
                update,
                "❌ El ID del universo no es válido.",
                [],
                "HTML",
                IMAGEN_BANCO
            )
            return
        fondo = obtener_fondo_global(universo_id)
        usuarios = load_json(USUARIOS_BANCO_FILE, {}, universo_id=universo_id)
        usuarios_con_registros = sum(1 for u in usuarios.values() if u.get("registros"))
        transacciones = load_json(TRANSACCIONES_FILE, {"transacciones": []}, universo_id=universo_id)
        total_transacciones = len(transacciones.get("transacciones", []))
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"⚠️ <b>REINICIAR REGISTROS DEL BANCO</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 Universo: {universo_id}\n"
            f"👑 SOLO ADMIN PRINCIPAL\n\n"
            f"📊 <b>ESTADO ACTUAL:</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"💰 Fondo visible: {abreviar_numero(fondo.get('fondo_visible', 0))} NXT-20\n"
            f"🔒 Fondo reserva: {abreviar_numero(fondo.get('fondo_reserva', 0))} NXT-20\n"
            f"💎 Total: {abreviar_numero(fondo.get('fondo_total', 0))} NXT-20\n"
            f"📥 Registros: {total_transacciones} transacciones\n"
            f"👥 Usuarios con registros: {usuarios_con_registros}\n\n"
            f"✅ <b>LO QUE SE BORRARÁ:</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"• Todos los registros de jugadores\n"
            f"• Todas las transacciones\n"
            f"• El fondo global (volverá a 0)\n"
            f"• Solicitudes pendientes\n\n"
            f"🔒 <b>LO QUE SE CONSERVARÁ:</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"• Datos de administradores (CUP, teléfonos, tarjetas)\n"
            f"• Tasa de conversión WAR → NXT-20\n"
            f"• Configuración del banco\n\n"
            f"⚠️ ¿ESTÁS ABSOLUTAMENTE SEGURO?\n"
            f"Esta acción NO SE PUEDE DESHACER.\n\n"
            f"🌀 ──────────────── 🌀"
        )
        keyboard = [
            [InlineKeyboardButton("✅ SÍ, REINICIAR TODO", callback_data="banco_reiniciar_confirmado")],
            [InlineKeyboardButton("❌ CANCELAR", callback_data="admin_panel")]
        ]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_BANCO)
    except Exception as e:
        logger.error(f"❌ Error en reiniciar_banco_confirmar: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(
                    update,
                    f"❌ Error interno: {str(e)[:200]}",
                    [],
                    "HTML",
                    IMAGEN_BANCO
                )
            except Exception:
                pass

@requiere_admin
async def reiniciar_banco_ejecutar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """💥 Ejecuta el reinicio del banco del universo"""
    try:
        query = update.callback_query
        if query.from_user.id != ADMIN_USER_ID:
            try:
                await query.answer("❌ Solo el admin principal puede reiniciar el banco", show_alert=True)
            except Exception:
                pass
            return
        try:
            await query.answer()
        except Exception:
            pass
        universo_id = get_current_universo() or context.user_data.get('universo_id')
        try:
            if universo_id is not None:
                universo_id = int(universo_id)
        except (ValueError, TypeError):
            await enviar_menu_con_foto(
                update,
                "❌ El ID del universo no es válido.",
                [],
                "HTML",
                IMAGEN_BANCO
            )
            return
        admins = obtener_todos_admins_bancarios(universo_id)
        tasa = obtener_fondo_global(universo_id).get("tasa_conversion_war", 10)
        save_json(BANCO_FILE, {
            "fondo_visible": 0,
            "fondo_reserva": 0,
            "fondo_total": 0,
            "porcentaje_visible": 70,
            "tasa_conversion_war": tasa,
            "ultima_actualizacion": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "estadisticas": {
                "total_registrado_ars": 0,
                "total_registrado_nxt20": 0,
                "total_retirado_nxt20": 0,
                "comisiones_acumuladas": 0,
                "total_regalado_admin": 0,
                "total_visible_regalado": 0,
                "total_reserva_regalado": 0,
                "total_entregado_nxt20": 0
            }
        }, universo_id=universo_id)
        save_json(USUARIOS_BANCO_FILE, {}, universo_id=universo_id)
        save_json(TRANSACCIONES_FILE, {"transacciones": []}, universo_id=universo_id)
        save_json(PENDIENTES_FILE, {"registros": [], "retiros": []}, universo_id=universo_id)
        save_json(ADMINS_BANCO_FILE, admins, universo_id=universo_id)
        save_json(TRANSFERENCIAS_FILE, {"transferencias": []}, universo_id=universo_id)
        await enviar_menu_con_foto(
            update,
            f"🌀 ──────────────── 🌀\n"
            f"✅ <b>BANCO REINICIADO CORRECTAMENTE</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 Universo: {universo_id}\n"
            f"👑 Admin principal: {obtener_username(ADMIN_USER_ID)}\n"
            f"📅 Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n\n"
            f"📊 <b>ESTADO NUEVO DEL BANCO:</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"💰 Fondo visible: 0 NXT-20\n"
            f"🔒 Fondo reserva: 0 NXT-20\n"
            f"💎 Total: 0 NXT-20\n"
            f"📥 Registros: 0\n"
            f"👥 Usuarios: 0\n\n"
            f"🔒 <b>DATOS CONSERVADOS:</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"👥 Administradores: {len(admins)} registros intactos\n"
            f"⚙️ Tasa conversión: {tasa} (sin cambios)\n\n"
            f"🌀 ──────────────── 🌀",
            [[InlineKeyboardButton("🔙 VOLVER", callback_data="admin_panel")]],
            "HTML",
            IMAGEN_BANCO
        )
    except Exception as e:
        logger.error(f"❌ Error en reiniciar_banco_ejecutar: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(
                    update,
                    f"❌ Error interno: {str(e)[:200]}",
                    [],
                    "HTML",
                    IMAGEN_BANCO
                )
            except Exception:
                pass

# ================= MIS MOVIMIENTOS =================

async def mis_movimientos(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📊 Muestra los movimientos del usuario en el universo"""
    try:
        query = update.callback_query
        try:
            await query.answer()
        except Exception:
            pass
        user_id = query.from_user.id
        universo_id = get_current_universo() or context.user_data.get('universo_id')
        try:
            if universo_id is not None:
                universo_id = int(universo_id)
        except (ValueError, TypeError):
            await enviar_menu_con_foto(
                update,
                "❌ El ID del universo no es válido.",
                [],
                "HTML",
                IMAGEN_BANCO
            )
            return
        usuario_banco = obtener_usuario_banco(user_id, universo_id)
        registros = usuario_banco.get("registros", [])
        retiros = usuario_banco.get("retiros", [])
        gastos = usuario_banco.get("gastos", [])

        total_registrado = sum(r.get("nxt20_recibido", 0) for r in registros)
        total_retirado = sum(r.get("nxt20_recibido", 0) for r in retiros)
        total_gastado = sum(g.get("monto", 0) for g in gastos)

        from recursos import obtener_recursos_usuario
        recursos = obtener_recursos_usuario(user_id, universo_id)
        saldo_actual = recursos.get('nxt20', 0)

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"📊 <b>MIS MOVIMIENTOS</b> - {obtener_username(user_id)}\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 Universo: {universo_id}\n\n"
        )

        if registros:
            mensaje += f"📥 <b>REGISTROS (INVERSIONES)</b>\n"
            mensaje += f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            for reg in registros[-5:]:
                fecha = reg.get("fecha", "")[:10]
                monto = reg.get("nxt20_recibido", 0)
                admin = reg.get("admin", "?")
                mensaje += f"{fecha} | +{abreviar_numero(monto)} NXT-20 | 👑 {admin}\n"
            mensaje += f"Total registrado: {abreviar_numero(total_registrado)} NXT-20\n\n"
        else:
            mensaje += f"📥 No hay registros de inversión.\n\n"

        if retiros:
            mensaje += f"⚔️ <b>RETIROS (WAR POINTS)</b>\n"
            mensaje += f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            for ret in retiros[-5:]:
                fecha = ret.get("fecha", "")[:10]
                war = ret.get("war_points", 0)
                nxt = ret.get("nxt20_recibido", 0)
                admin = ret.get("admin", "?")
                mensaje += f"{fecha} | -{abreviar_numero(war)} WAR | +{abreviar_numero(nxt)} NXT-20 | 👑 {admin}\n"
            mensaje += f"Total retirado: {abreviar_numero(total_retirado)} NXT-20\n\n"
        else:
            mensaje += f"⚔️ No hay retiros de WAR Points.\n\n"

        if gastos:
            mensaje += f"💸 <b>GASTOS (JUEGO)</b>\n"
            mensaje += f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            for g in gastos[-5:]:
                fecha = g.get("fecha", "")[:10]
                monto = g.get("monto", 0)
                motivo = g.get("motivo", "Gasto")
                mensaje += f"{fecha} | -{abreviar_numero(monto)} NXT-20 | {motivo}\n"
            mensaje += f"Total gastado: {abreviar_numero(total_gastado)} NXT-20\n\n"
        else:
            mensaje += f"💸 No hay gastos registrados.\n\n"

        mensaje += f"💰 <b>BALANCE PERSONAL</b>\n"
        mensaje += f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        mensaje += f"📥 Registrado: {abreviar_numero(total_registrado)} NXT-20\n"
        mensaje += f"💸 Retirado: {abreviar_numero(total_retirado)} NXT-20\n"
        mensaje += f"💸 Gastado: {abreviar_numero(total_gastado)} NXT-20\n"
        mensaje += f"⚔️ WAR Points actuales: {abreviar_numero(usuario_banco.get('war_points', 0))}\n"
        mensaje += f"💰 Saldo actual: {abreviar_numero(saldo_actual)} NXT-20\n\n"
        mensaje += f"🌀 ──────────────── 🌀"
        keyboard = [[InlineKeyboardButton("◀️ VOLVER AL BANCO", callback_data="menu_banco")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_BANCO)
    except Exception as e:
        logger.error(f"❌ Error en mis_movimientos: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(
                    update,
                    f"❌ Error interno: {str(e)[:200]}",
                    [],
                    "HTML",
                    IMAGEN_BANCO
                )
            except Exception:
                pass

# ================= GESTIONAR ADMINISTRADORES (EDITAR) =================

async def gestionar_admins(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """👑 Muestra lista de admins para gestionar en el universo"""
    try:
        query = update.callback_query
        if query.from_user.id != ADMIN_USER_ID:
            try:
                await query.answer("❌ Solo el admin principal puede gestionar admins", show_alert=True)
            except Exception:
                pass
            return
        try:
            await query.answer()
        except Exception:
            pass
        universo_id = get_current_universo() or context.user_data.get('universo_id')
        try:
            if universo_id is not None:
                universo_id = int(universo_id)
        except (ValueError, TypeError):
            await enviar_menu_con_foto(
                update,
                "❌ El ID del universo no es válido.",
                [],
                "HTML",
                IMAGEN_BANCO
            )
            return
        admins = obtener_todos_admins_bancarios(universo_id)
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"👑 <b>GESTIÓN DE ADMINISTRADORES</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 Universo: {universo_id}\n\n"
            f"📋 <b>LISTA DE ADMINISTRADORES:</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
        )
        keyboard = []
        for admin_id, data in admins.items():
            username = data.get("username", f"@{admin_id}")
            activo = "🟢" if data.get("activo", True) else "🔴"
            nombre = data.get("nombre", "Sin nombre")
            ars_recibido = data.get("ars_recibido", 0)
            operaciones = len(data.get("operaciones", []))
            tarjetas = len(data.get("tarjetas_magneticas", []))
            telefonos = len(data.get("telefonos", []))
            mensaje += f"{activo} <b>{username}</b> ({nombre})\n"
            mensaje += f"   💰 ARS recibido: {abreviar_numero(ars_recibido)}\n"
            mensaje += f"   📊 Operaciones: {operaciones}\n"
            mensaje += f"   💳 Tarjetas: {tarjetas}/3\n"
            mensaje += f"   📱 Teléfonos: {telefonos}/3\n"
            mensaje += f"   🏦 CUP: {data.get('cbu_alias', 'No especificado')}\n\n"
            keyboard.append([
                InlineKeyboardButton(f"📝 EDITAR {username}", callback_data=f"banco_editar_admin_{admin_id}")
            ])
        if not admins:
            mensaje += "No hay administradores registrados.\n\n"
        keyboard.append([InlineKeyboardButton("➕ AGREGAR NUEVO ADMIN", callback_data="banco_agregar_admin")])
        keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="admin_panel")])
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_BANCO)
    except Exception as e:
        logger.error(f"❌ Error en gestionar_admins: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(
                    update,
                    f"❌ Error interno: {str(e)[:200]}",
                    [],
                    "HTML",
                    IMAGEN_BANCO
                )
            except Exception:
                pass

async def editar_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """✏️ Muestra menú para editar un admin"""
    try:
        query = update.callback_query
        if query.from_user.id != ADMIN_USER_ID:
            try:
                await query.answer("❌ Solo el admin principal puede editar admins", show_alert=True)
            except Exception:
                pass
            return
        try:
            await query.answer()
        except Exception:
            pass
        admin_id = int(query.data.split("_")[3])
        context.user_data['edit_admin_id'] = admin_id
        universo_id = get_current_universo()
        try:
            if universo_id is not None:
                universo_id = int(universo_id)
        except (ValueError, TypeError):
            await enviar_menu_con_foto(
                update,
                "❌ El ID del universo no es válido.",
                [],
                "HTML",
                IMAGEN_BANCO
            )
            return ConversationHandler.END
        admin_data = obtener_admin_bancario(admin_id, universo_id)
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"✏️ <b>EDITAR ADMINISTRADOR</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 Universo: {universo_id}\n"
            f"👤 Usuario: {admin_data.get('username', f'@{admin_id}')}\n"
            f"📛 Nombre: {admin_data.get('nombre', 'No especificado')}\n"
            f"🏦 CUP: {admin_data.get('cbu_alias', 'No especificado')}\n"
            f"🏧 Banco: {admin_data.get('banco', 'No especificado')}\n"
            f"📱 Teléfono: {admin_data.get('telefono', 'No especificado')}\n\n"
            f"¿Qué deseas editar?\n\n"
            f"🌀 ──────────────── 🌀"
        )
        keyboard = [
            [InlineKeyboardButton("📛 NOMBRE", callback_data=f"banco_editar_campo_nombre_{admin_id}")],
            [InlineKeyboardButton("🏦 CUP/ALIAS", callback_data=f"banco_editar_campo_cbu_{admin_id}")],
            [InlineKeyboardButton("🏧 BANCO", callback_data=f"banco_editar_campo_banco_{admin_id}")],
            [InlineKeyboardButton("📱 TELÉFONO", callback_data=f"banco_editar_campo_telefono_{admin_id}")],
            [InlineKeyboardButton("🔄 ACTIVAR/DESACTIVAR", callback_data=f"banco_editar_campo_estado_{admin_id}")],
            [InlineKeyboardButton("◀️ CANCELAR", callback_data="admin_panel")]
        ]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_BANCO)
        return ADMIN_EDITAR_SELECCIONAR
    except Exception as e:
        logger.error(f"❌ Error en editar_admin: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(
                    update,
                    f"❌ Error interno: {str(e)[:200]}",
                    [],
                    "HTML",
                    IMAGEN_BANCO
                )
            except Exception:
                pass
        return ConversationHandler.END

async def editar_campo_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """✏️ Inicia edición de un campo específico"""
    try:
        query = update.callback_query
        try:
            await query.answer()
        except Exception:
            pass
        data = query.data
        partes = data.split("_")
        campo = partes[4]
        admin_id = int(partes[5])
        context.user_data['edit_admin_campo'] = campo
        context.user_data['edit_admin_id'] = admin_id
        campos = {
            "nombre": "📛 NUEVO NOMBRE",
            "cbu": "🏦 NUEVO CUP/ALIAS",
            "banco": "🏧 NUEVO BANCO",
            "telefono": "📱 NUEVO TELÉFONO",
            "estado": "🔄 CAMBIAR ESTADO"
        }
        if campo == "estado":
            universo_id = get_current_universo()
            admin_data = obtener_admin_bancario(admin_id, universo_id)
            estado_actual = admin_data.get("activo", True)
            nuevo_estado = not estado_actual
            admin_data["activo"] = nuevo_estado
            guardar_admin_bancario(admin_id, admin_data, universo_id)
            await enviar_menu_con_foto(
                update,
                f"✅ Estado actualizado: {'🟢 ACTIVO' if nuevo_estado else '🔴 INACTIVO'}",
                [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_panel")]],
                "HTML",
                IMAGEN_BANCO
            )
            return ConversationHandler.END
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"{campos.get(campo, 'EDITAR CAMPO')}\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"Escribe el nuevo valor:\n\n"
            f"🌀 ──────────────── 🌀"
        )
        keyboard = [[InlineKeyboardButton("◀️ CANCELAR", callback_data="admin_panel")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_BANCO)
        return ADMIN_EDITAR_INGRESAR_VALOR
    except Exception as e:
        logger.error(f"❌ Error en editar_campo_admin: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(
                    update,
                    f"❌ Error interno: {str(e)[:200]}",
                    [],
                    "HTML",
                    IMAGEN_BANCO
                )
            except Exception:
                pass
        return ConversationHandler.END

async def recibir_nuevo_valor_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📝 Recibe el nuevo valor y actualiza"""
    try:
        nuevo_valor = update.message.text.strip()
        campo = context.user_data.get('edit_admin_campo')
        admin_id = context.user_data.get('edit_admin_id')
        universo_id = get_current_universo()
        admin_data = obtener_admin_bancario(admin_id, universo_id)
        if campo == "nombre":
            admin_data["nombre"] = nuevo_valor
        elif campo == "cbu":
            admin_data["cbu_alias"] = nuevo_valor
        elif campo == "banco":
            admin_data["banco"] = nuevo_valor
        elif campo == "telefono":
            admin_data["telefono"] = nuevo_valor
        guardar_admin_bancario(admin_id, admin_data, universo_id)
        await enviar_menu_con_foto(
            update,
            f"✅ Campo actualizado correctamente.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_panel")]],
            "HTML",
            IMAGEN_BANCO
        )
        for key in ['edit_admin_campo', 'edit_admin_id']:
            if key in context.user_data:
                del context.user_data[key]
        return ConversationHandler.END
    except Exception as e:
        logger.error(f"❌ Error en recibir_nuevo_valor_admin: {e}", exc_info=True)
        await update.message.reply_text(f"❌ Error interno: {str(e)[:200]}")
        return ConversationHandler.END

# ================= FUNCIONES PARA TARJETAS MÚLTIPLES Y TELÉFONOS =================

def migrar_datos_banco(universo_id: int = None):
    """🔄 Migra los datos de tarjeta y teléfono al nuevo formato"""
    if universo_id is None:
        universo_id = get_current_universo()
    try:
        if universo_id is not None:
            universo_id = int(universo_id)
    except (ValueError, TypeError):
        logger.error(f"❌ universo_id inválido en migrar_datos_banco: {universo_id}")
        return False
    if not universo_id:
        return False
    admins = obtener_todos_admins_bancarios(universo_id)
    cambios_totales = False
    for admin_id_str, data in admins.items():
        cambios_este_admin = False
        try:
            admin_id = int(admin_id_str)
        except (ValueError, TypeError):
            continue

        if "tarjetas_magneticas" not in data:
            tarjeta_antigua = data.get("tarjeta", "No registrada")
            if tarjeta_antigua != "No registrada":
                data["tarjetas_magneticas"] = [{
                    "numero": tarjeta_antigua,
                    "banco": data.get("banco", "No especificado"),
                    "fecha_agregado": data.get("fecha_registro", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
                }]
            else:
                data["tarjetas_magneticas"] = []
            cambios_este_admin = True

        if "telefonos" not in data:
            telefono_antiguo = data.get("telefono", "No registrado")
            if telefono_antiguo != "No registrado":
                data["telefonos"] = [{
                    "numero": telefono_antiguo,
                    "operador": "No especificado",
                    "fecha_agregado": data.get("fecha_registro", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
                }]
            else:
                data["telefonos"] = []
            cambios_este_admin = True

        if cambios_este_admin:
            guardar_admin_bancario(admin_id, data, universo_id)
            cambios_totales = True

    if cambios_totales:
        logger.info(f"✅ Datos del banco migrados para universo {universo_id}")
    return cambios_totales

def obtener_todas_tarjetas_telefonos(universo_id: int = None) -> dict:
    """📋 Obtiene TODAS las tarjetas y teléfonos de TODOS los administradores"""
    if universo_id is None:
        universo_id = get_current_universo()
    try:
        if universo_id is not None:
            universo_id = int(universo_id)
    except (ValueError, TypeError):
        logger.error(f"❌ universo_id inválido en obtener_todas_tarjetas_telefonos: {universo_id}")
        return {}
    if not universo_id:
        return {}
    admins = obtener_todos_admins_bancarios(universo_id)
    resultado = {}
    for admin_id_str, data in admins.items():
        admin_id = int(admin_id_str)
        if not data.get("activo", True):
            continue
        tarjetas = data.get("tarjetas_magneticas", [])
        if not tarjetas and data.get("tarjeta", "No registrada") != "No registrada":
            tarjetas = [{
                "numero": data.get("tarjeta", "No registrada"),
                "banco": data.get("banco", "No especificado"),
                "fecha_agregado": data.get("fecha_registro", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
            }]
        telefonos = data.get("telefonos", [])
        if not telefonos and data.get("telefono", "No registrado") != "No registrado":
            telefonos = [{
                "numero": data.get("telefono", "No registrado"),
                "operador": "No especificado",
                "fecha_agregado": data.get("fecha_registro", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
            }]
        resultado[admin_id] = {
            "nombre": data.get("nombre", "Desconocido"),
            "username": data.get("username", f"@{admin_id}"),
            "tarjetas": tarjetas,
            "telefonos": telefonos,
            "cbu_alias": data.get("cbu_alias", "No especificado"),
            "banco": data.get("banco", "No especificado")
        }
    return resultado

def obtener_tarjetas_admin(admin_id: int, universo_id: int = None) -> list:
    """💳 Obtiene todas las tarjetas magnéticas de un administrador (migra cbu_alias)"""
    if universo_id is None:
        universo_id = get_current_universo()
    try:
        if universo_id is not None:
            universo_id = int(universo_id)
    except (ValueError, TypeError):
        logger.error(f"❌ universo_id inválido en obtener_tarjetas_admin: {universo_id}")
        return []
    if not universo_id:
        return []
    admin_data = obtener_admin_bancario(admin_id, universo_id)
    if not admin_data:
        return []

    tarjetas = admin_data.get("tarjetas_magneticas", [])
    cbu = admin_data.get("cbu_alias")

    if cbu and cbu != "No especificado" and cbu != "":
        if not any(t.get("numero") == cbu for t in tarjetas):
            tarjetas.insert(0, {
                "numero": cbu,
                "banco": admin_data.get("banco", "No especificado"),
                "fecha_agregado": admin_data.get("fecha_registro", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
            })
            admin_data["tarjetas_magneticas"] = tarjetas
            guardar_admin_bancario(admin_id, admin_data, universo_id)

    if not tarjetas and cbu and cbu != "No especificado":
        return [{
            "numero": cbu,
            "banco": admin_data.get("banco", "No especificado"),
            "fecha_agregado": admin_data.get("fecha_registro", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        }]

    return tarjetas

def agregar_tarjeta_admin(admin_id: int, numero_tarjeta: str, banco: str = "No especificado", universo_id: int = None) -> dict:
    """💳 Agrega una nueva tarjeta magnética a un administrador (máximo 3)"""
    if universo_id is None:
        universo_id = get_current_universo()
    try:
        if universo_id is not None:
            universo_id = int(universo_id)
    except (ValueError, TypeError):
        logger.error(f"❌ universo_id inválido en agregar_tarjeta_admin: {universo_id}")
        return {"error": "Universo no válido"}
    if not universo_id:
        return {"error": "Universo no válido"}
    admin_data = obtener_admin_bancario(admin_id, universo_id)
    if not admin_data:
        return {"error": "Administrador no encontrado"}
    if "tarjetas_magneticas" not in admin_data:
        admin_data["tarjetas_magneticas"] = []
    if len(admin_data["tarjetas_magneticas"]) >= 3:
        return {"error": "❌ Límite de 3 tarjetas alcanzado. Elimina una primero."}
    for t in admin_data["tarjetas_magneticas"]:
        if t.get("numero") == numero_tarjeta:
            return {"error": "❌ Esta tarjeta ya está registrada"}
    nueva_tarjeta = {
        "numero": numero_tarjeta,
        "banco": banco,
        "fecha_agregado": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    admin_data["tarjetas_magneticas"].append(nueva_tarjeta)
    admin_data["tarjeta"] = numero_tarjeta
    guardar_admin_bancario(admin_id, admin_data, universo_id)
    registrar_operacion_admin(admin_id, {
        "tipo": "agregar_tarjeta",
        "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "detalle": f"Tarjeta {numero_tarjeta} - {banco}"
    }, universo_id)
    return {"success": True, "tarjeta": nueva_tarjeta}

def eliminar_tarjeta_admin(admin_id: int, indice: int, universo_id: int = None) -> dict:
    """🗑️ Elimina una tarjeta magnética de un administrador por índice"""
    if universo_id is None:
        universo_id = get_current_universo()
    try:
        if universo_id is not None:
            universo_id = int(universo_id)
    except (ValueError, TypeError):
        logger.error(f"❌ universo_id inválido en eliminar_tarjeta_admin: {universo_id}")
        return {"error": "Universo no válido"}
    if not universo_id:
        return {"error": "Universo no válido"}
    admin_data = obtener_admin_bancario(admin_id, universo_id)
    if not admin_data:
        return {"error": "Administrador no encontrado"}
    if "tarjetas_magneticas" not in admin_data:
        admin_data["tarjetas_magneticas"] = []
    tarjetas = admin_data["tarjetas_magneticas"]
    if indice < 0 or indice >= len(tarjetas):
        return {"error": f"❌ Tarjeta no encontrada. Hay {len(tarjetas)} tarjetas (0-{len(tarjetas)-1})"}
    tarjeta_eliminada = tarjetas.pop(indice)
    admin_data["tarjetas_magneticas"] = tarjetas
    if not tarjetas:
        admin_data["tarjeta"] = "No registrada"
    guardar_admin_bancario(admin_id, admin_data, universo_id)
    registrar_operacion_admin(admin_id, {
        "tipo": "eliminar_tarjeta",
        "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "detalle": f"Tarjeta {tarjeta_eliminada.get('numero', '')} eliminada"
    }, universo_id)
    return {"success": True, "tarjeta": tarjeta_eliminada}

def obtener_telefonos_admin(admin_id: int, universo_id: int = None) -> list:
    """📱 Obtiene todos los teléfonos de un administrador (migra telefono)"""
    if universo_id is None:
        universo_id = get_current_universo()
    try:
        if universo_id is not None:
            universo_id = int(universo_id)
    except (ValueError, TypeError):
        logger.error(f"❌ universo_id inválido en obtener_telefonos_admin: {universo_id}")
        return []
    if not universo_id:
        return []
    admin_data = obtener_admin_bancario(admin_id, universo_id)
    if not admin_data:
        return []

    telefonos = admin_data.get("telefonos", [])
    telefono_principal = admin_data.get("telefono")

    if telefono_principal and telefono_principal != "No registrado" and telefono_principal != "":
        if not any(t.get("numero") == telefono_principal for t in telefonos):
            telefonos.insert(0, {
                "numero": telefono_principal,
                "operador": "No especificado",
                "fecha_agregado": admin_data.get("fecha_registro", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
            })
            admin_data["telefonos"] = telefonos
            guardar_admin_bancario(admin_id, admin_data, universo_id)

    if not telefonos and telefono_principal and telefono_principal != "No registrado":
        return [{
            "numero": telefono_principal,
            "operador": "No especificado",
            "fecha_agregado": admin_data.get("fecha_registro", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        }]

    return telefonos

def agregar_telefono_admin(admin_id: int, numero: str, operador: str = "No especificado", universo_id: int = None) -> dict:
    """📱 Agrega un nuevo teléfono a un administrador (máximo 3)"""
    if universo_id is None:
        universo_id = get_current_universo()
    try:
        if universo_id is not None:
            universo_id = int(universo_id)
    except (ValueError, TypeError):
        logger.error(f"❌ universo_id inválido en agregar_telefono_admin: {universo_id}")
        return {"error": "Universo no válido"}
    if not universo_id:
        return {"error": "Universo no válido"}
    admin_data = obtener_admin_bancario(admin_id, universo_id)
    if not admin_data:
        return {"error": "Administrador no encontrado"}
    if "telefonos" not in admin_data:
        admin_data["telefonos"] = []
    if len(admin_data["telefonos"]) >= 3:
        return {"error": "❌ Límite de 3 teléfonos alcanzado. Elimina uno primero."}
    for t in admin_data["telefonos"]:
        if t.get("numero") == numero:
            return {"error": "❌ Este teléfono ya está registrado"}
    nuevo_telefono = {
        "numero": numero,
        "operador": operador,
        "fecha_agregado": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    admin_data["telefonos"].append(nuevo_telefono)
    admin_data["telefono"] = numero
    guardar_admin_bancario(admin_id, admin_data, universo_id)
    registrar_operacion_admin(admin_id, {
        "tipo": "agregar_telefono",
        "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "detalle": f"Teléfono {numero} - {operador}"
    }, universo_id)
    return {"success": True, "telefono": nuevo_telefono}

def eliminar_telefono_admin(admin_id: int, indice: int, universo_id: int = None) -> dict:
    """🗑️ Elimina un teléfono de un administrador por índice"""
    if universo_id is None:
        universo_id = get_current_universo()
    try:
        if universo_id is not None:
            universo_id = int(universo_id)
    except (ValueError, TypeError):
        logger.error(f"❌ universo_id inválido en eliminar_telefono_admin: {universo_id}")
        return {"error": "Universo no válido"}
    if not universo_id:
        return {"error": "Universo no válido"}
    admin_data = obtener_admin_bancario(admin_id, universo_id)
    if not admin_data:
        return {"error": "Administrador no encontrado"}
    if "telefonos" not in admin_data:
        admin_data["telefonos"] = []
    telefonos = admin_data["telefonos"]
    if indice < 0 or indice >= len(telefonos):
        return {"error": f"❌ Teléfono no encontrado. Hay {len(telefonos)} teléfonos (0-{len(telefonos)-1})"}
    telefono_eliminado = telefonos.pop(indice)
    admin_data["telefonos"] = telefonos
    if not telefonos:
        admin_data["telefono"] = "No registrado"
    guardar_admin_bancario(admin_id, admin_data, universo_id)
    registrar_operacion_admin(admin_id, {
        "tipo": "eliminar_telefono",
        "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "detalle": f"Teléfono {telefono_eliminado.get('numero', '')} eliminado"
    }, universo_id)
    return {"success": True, "telefono": telefono_eliminado}

# ================= AUTOGESTIÓN DE TARJETAS Y TELÉFONOS =================

async def admin_ver_mis_tarjetas(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """💳 Muestra las tarjetas del administrador que ejecuta el comando."""
    try:
        query = update.callback_query
        try:
            await query.answer()
        except Exception:
            pass
        admin_id = query.from_user.id
        universo_id = get_current_universo() or context.user_data.get('universo_id')
        try:
            if universo_id is not None:
                universo_id = int(universo_id)
        except (ValueError, TypeError):
            await enviar_menu_con_foto(
                update,
                "❌ El ID del universo no es válido.",
                [],
                "HTML",
                IMAGEN_BANCO
            )
            return
        admin_data = obtener_admin_bancario(admin_id, universo_id)
        if not admin_data:
            await enviar_menu_con_foto(
                update,
                "❌ No eres administrador bancario.\nContacta al administrador principal.",
                [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_panel")]],
                "HTML",
                IMAGEN_BANCO
            )
            return
        tarjetas = obtener_tarjetas_admin(admin_id, universo_id)
        nombre = obtener_username(admin_id) or admin_data.get("nombre", f"@{admin_id}")
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"💳 <b>MIS TARJETAS MAGNÉTICAS</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"👤 Admin: {nombre}\n"
            f"🆔 ID: <code>{admin_id}</code>\n\n"
        )
        keyboard = []
        if not tarjetas:
            mensaje += "📭 No tienes tarjetas registradas.\n\n"
            mensaje += "💡 Puedes agregar una tarjeta para que los jugadores\n"
            mensaje += "   la vean al momento de invertir.\n\n"
        else:
            mensaje += f"📋 <b>Tus tarjetas registradas ({len(tarjetas)}/3):</b>\n"
            mensaje += "───────────────────────────────\n\n"
            for i, t in enumerate(tarjetas):
                mensaje += f"{i+1}. 🏦 <b>{t.get('banco', 'N/A')}</b>\n"
                mensaje += f"   ?? Número: <code>{t.get('numero', 'N/A')}</code>\n"
                mensaje += f"   📅 Agregado: {t.get('fecha_agregado', 'N/A')}\n"
                mensaje += "   ───────────────────────────────\n"
                mensaje += f"\n   [🗑️ ELIMINAR TARJETA {i+1}]\n\n"
                keyboard.append([
                    InlineKeyboardButton(
                        f"🗑️ ELIMINAR TARJETA {i+1}",
                        callback_data=f"banco_mis_tarjetas_eliminar_{i}"
                    )
                ])
        mensaje += f"───────────────────────────────\n"
        mensaje += f"🌀 ──────────────── 🌀"
        if len(tarjetas) < 3:
            keyboard.append([
                InlineKeyboardButton("➕ AGREGAR TARJETA", callback_data="banco_mis_tarjetas_agregar")
            ])
        else:
            mensaje += "\n⚠️ <b>Límite de 3 tarjetas alcanzado.</b>"
        keyboard.append([InlineKeyboardButton("◀️ VOLVER AL PANEL", callback_data="admin_panel")])
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_BANCO)
    except Exception as e:
        logger.error(f"❌ Error en admin_ver_mis_tarjetas: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(
                    update,
                    f"❌ Error interno: {str(e)[:200]}",
                    [],
                    "HTML",
                    IMAGEN_BANCO
                )
            except Exception:
                pass

async def admin_confirmar_eliminar_tarjeta(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """⚠️ Muestra confirmación antes de eliminar una tarjeta."""
    try:
        query = update.callback_query
        try:
            await query.answer()
        except Exception:
            pass
        indice = int(query.data.split("_")[-1])
        admin_id = query.from_user.id
        universo_id = get_current_universo() or context.user_data.get('universo_id')
        try:
            if universo_id is not None:
                universo_id = int(universo_id)
        except (ValueError, TypeError):
            await enviar_menu_con_foto(
                update,
                "❌ El ID del universo no es válido.",
                [],
                "HTML",
                IMAGEN_BANCO
            )
            return
        tarjetas = obtener_tarjetas_admin(admin_id, universo_id)
        if indice < 0 or indice >= len(tarjetas):
            await enviar_menu_con_foto(
                update,
                "❌ Tarjeta no encontrada.",
                [],
                "HTML",
                IMAGEN_BANCO
            )
            return
        tarjeta = tarjetas[indice]
        context.user_data['tarjeta_a_eliminar_indice'] = indice
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"⚠️ <b>¿ELIMINAR ESTA TARJETA?</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"💳 Tarjeta: <code>{tarjeta.get('numero', 'N/A')}</code>\n"
            f"🏦 Banco: {tarjeta.get('banco', 'N/A')}\n"
            f"📅 Agregado: {tarjeta.get('fecha_agregado', 'N/A')}\n\n"
            f"⚠️ Esta acción no se puede deshacer.\n"
            f"Los jugadores ya no verán esta tarjeta al invertir.\n\n"
            f"🌀 ──────────────── 🌀"
        )
        keyboard = [
            [
                InlineKeyboardButton("✅ SÍ, ELIMINAR", callback_data=f"banco_mis_tarjetas_eliminar_confirmar_{indice}"),
                InlineKeyboardButton("❌ CANCELAR", callback_data="banco_mis_tarjetas")
            ]
        ]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_BANCO)
    except Exception as e:
        logger.error(f"❌ Error en admin_confirmar_eliminar_tarjeta: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(
                    update,
                    f"❌ Error interno: {str(e)[:200]}",
                    [],
                    "HTML",
                    IMAGEN_BANCO
                )
            except Exception:
                pass

async def admin_ejecutar_eliminar_tarjeta(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """✅ Ejecuta la eliminación de la tarjeta."""
    try:
        query = update.callback_query
        try:
            await query.answer()
        except Exception:
            pass
        indice = int(query.data.split("_")[-1])
        admin_id = query.from_user.id
        universo_id = get_current_universo() or context.user_data.get('universo_id')
        try:
            if universo_id is not None:
                universo_id = int(universo_id)
        except (ValueError, TypeError):
            await enviar_menu_con_foto(
                update,
                "❌ El ID del universo no es válido.",
                [],
                "HTML",
                IMAGEN_BANCO
            )
            return
        tarjetas = obtener_tarjetas_admin(admin_id, universo_id)
        if indice < 0 or indice >= len(tarjetas):
            await enviar_menu_con_foto(
                update,
                "❌ Tarjeta no encontrada.",
                [],
                "HTML",
                IMAGEN_BANCO
            )
            return
        tarjeta_eliminada = tarjetas[indice]
        resultado = eliminar_tarjeta_admin(admin_id, indice, universo_id)
        if "error" in resultado:
            await enviar_menu_con_foto(
                update,
                f"❌ {resultado['error']}",
                [],
                "HTML",
                IMAGEN_BANCO
            )
            return
        tarjetas_restantes = obtener_tarjetas_admin(admin_id, universo_id)
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"✅ <b>TARJETA ELIMINADA EXITOSAMENTE</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"💳 Tarjeta: <code>{tarjeta_eliminada.get('numero', 'N/A')}</code>\n"
            f"🏦 Banco: {tarjeta_eliminada.get('banco', 'N/A')}\n\n"
            f"📊 Tarjetas restantes: {len(tarjetas_restantes)}/3\n\n"
            f"💡 Los jugadores ya no verán esta tarjeta al invertir.\n\n"
            f"🌀 ──────────────── 🌀"
        )
        keyboard = [
            [InlineKeyboardButton("◀️ VOLVER A MIS TARJETAS", callback_data="banco_mis_tarjetas")]
        ]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_BANCO)
        context.user_data.pop('tarjeta_a_eliminar_indice', None)
    except Exception as e:
        logger.error(f"❌ Error en admin_ejecutar_eliminar_tarjeta: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(
                    update,
                    f"❌ Error interno: {str(e)[:200]}",
                    [],
                    "HTML",
                    IMAGEN_BANCO
                )
            except Exception:
                pass

async def admin_agregar_mi_tarjeta(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """➕ Inicia el proceso para agregar una tarjeta al admin actual."""
    try:
        query = update.callback_query
        try:
            await query.answer()
        except Exception:
            pass
        admin_id = query.from_user.id
        universo_id = get_current_universo() or context.user_data.get('universo_id')
        try:
            if universo_id is not None:
                universo_id = int(universo_id)
        except (ValueError, TypeError):
            await enviar_menu_con_foto(
                update,
                "❌ El ID del universo no es válido.",
                [],
                "HTML",
                IMAGEN_BANCO
            )
            return
        admin_data = obtener_admin_bancario(admin_id, universo_id)
        nombre = obtener_username(admin_id) or admin_data.get("nombre", f"@{admin_id}")
        tarjetas_actuales = len(obtener_tarjetas_admin(admin_id, universo_id))
        if tarjetas_actuales >= 3:
            await enviar_menu_con_foto(
                update,
                f"❌ <b>LÍMITE ALCANZADO</b>\n\n"
                f"👤 Admin: {nombre}\n"
                f"💳 Tarjetas actuales: {tarjetas_actuales}/3\n\n"
                f"No se pueden agregar más tarjetas.\n"
                f"Elimina una tarjeta existente primero.\n\n"
                f"🌀 ──────────────── 🌀",
                [[InlineKeyboardButton("◀️ VOLVER", callback_data="banco_mis_tarjetas")]],
                "HTML",
                IMAGEN_BANCO
            )
            return
        context.user_data['admin_tarjeta_id'] = admin_id
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"➕ <b>AGREGAR TARJETA MAGNÉTICA</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"👤 Admin: {nombre}\n"
            f"💳 Tarjetas actuales: {tarjetas_actuales}/3\n\n"
            f"📝 Escribe el <b>NÚMERO DE TARJETA</b>:\n"
            f"└─ <i>Ejemplo: 1234-5678-9012-3456</i>\n\n"
            f"📝 Escribe el <b>NOMBRE DEL BANCO</b>:\n"
            f"└─ <i>Ejemplo: Banco Nacional</i>\n\n"
            f"Formato: <code>NUMERO|BANCO</code>\n"
            f"Ejemplo: <code>1234-5678-9012-3456|Banco Nacional</code>\n\n"
            f"🌀 ──────────────── 🌀"
        )
        keyboard = [[InlineKeyboardButton("◀️ CANCELAR", callback_data="banco_mis_tarjetas")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_BANCO)
        return ConversationHandler.END
    except Exception as e:
        logger.error(f"❌ Error en admin_agregar_mi_tarjeta: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(
                    update,
                    f"❌ Error interno: {str(e)[:200]}",
                    [],
                    "HTML",
                    IMAGEN_BANCO
                )
            except Exception:
                pass

async def admin_ver_mis_telefonos(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📱 Muestra los teléfonos del administrador."""
    try:
        query = update.callback_query
        try:
            await query.answer()
        except Exception:
            pass
        admin_id = query.from_user.id
        universo_id = get_current_universo() or context.user_data.get('universo_id')
        try:
            if universo_id is not None:
                universo_id = int(universo_id)
        except (ValueError, TypeError):
            await enviar_menu_con_foto(
                update,
                "❌ El ID del universo no es válido.",
                [],
                "HTML",
                IMAGEN_BANCO
            )
            return
        admin_data = obtener_admin_bancario(admin_id, universo_id)
        if not admin_data:
            await enviar_menu_con_foto(
                update,
                "❌ No eres administrador bancario.\nContacta al administrador principal.",
                [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_panel")]],
                "HTML",
                IMAGEN_BANCO
            )
            return
        telefonos = obtener_telefonos_admin(admin_id, universo_id)
        nombre = obtener_username(admin_id) or admin_data.get("nombre", f"@{admin_id}")
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"📱 <b>MIS TELÉFONOS</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"👤 Admin: {nombre}\n"
            f"🆔 ID: <code>{admin_id}</code>\n\n"
        )
        keyboard = []
        if not telefonos:
            mensaje += "📭 No tienes teléfonos registrados.\n\n"
            mensaje += "💡 Puedes agregar un teléfono para que los jugadores\n"
            mensaje += "   lo vean al momento de invertir.\n\n"
        else:
            mensaje += f"📋 <b>Tus teléfonos registrados ({len(telefonos)}/3):</b>\n"
            mensaje += "───────────────────────────────\n\n"
            for i, t in enumerate(telefonos):
                mensaje += f"{i+1}. 📱 <b>{t.get('operador', 'N/A')}</b>\n"
                mensaje += f"   Número: <code>{t.get('numero', 'N/A')}</code>\n"
                mensaje += f"   📅 Agregado: {t.get('fecha_agregado', 'N/A')}\n"
                mensaje += "   ───────────────────────────────\n"
                mensaje += f"\n   [🗑️ ELIMINAR TELÉFONO {i+1}]\n\n"
                keyboard.append([
                    InlineKeyboardButton(
                        f"🗑️ ELIMINAR TELÉFONO {i+1}",
                        callback_data=f"banco_mis_telefonos_eliminar_{i}"
                    )
                ])
        mensaje += f"───────────────────────────────\n"
        mensaje += f"🌀 ──────────────── 🌀"
        if len(telefonos) < 3:
            keyboard.append([
                InlineKeyboardButton("➕ AGREGAR TELÉFONO", callback_data="banco_mis_telefonos_agregar")
            ])
        else:
            mensaje += "\n⚠️ <b>Límite de 3 teléfonos alcanzado.</b>"
        keyboard.append([InlineKeyboardButton("◀️ VOLVER AL PANEL", callback_data="admin_panel")])
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_BANCO)
    except Exception as e:
        logger.error(f"❌ Error en admin_ver_mis_telefonos: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(
                    update,
                    f"❌ Error interno: {str(e)[:200]}",
                    [],
                    "HTML",
                    IMAGEN_BANCO
                )
            except Exception:
                pass

async def admin_confirmar_eliminar_telefono(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """⚠️ Muestra confirmación antes de eliminar un teléfono."""
    try:
        query = update.callback_query
        try:
            await query.answer()
        except Exception:
            pass
        indice = int(query.data.split("_")[-1])
        admin_id = query.from_user.id
        universo_id = get_current_universo() or context.user_data.get('universo_id')
        try:
            if universo_id is not None:
                universo_id = int(universo_id)
        except (ValueError, TypeError):
            await enviar_menu_con_foto(
                update,
                "❌ El ID del universo no es válido.",
                [],
                "HTML",
                IMAGEN_BANCO
            )
            return
        telefonos = obtener_telefonos_admin(admin_id, universo_id)
        if indice < 0 or indice >= len(telefonos):
            await enviar_menu_con_foto(
                update,
                "❌ Teléfono no encontrado.",
                [],
                "HTML",
                IMAGEN_BANCO
            )
            return
        telefono = telefonos[indice]
        context.user_data['telefono_a_eliminar_indice'] = indice
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"⚠️ <b>¿ELIMINAR ESTE TELÉFONO?</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"📱 Teléfono: <code>{telefono.get('numero', 'N/A')}</code>\n"
            f"📱 Operador: {telefono.get('operador', 'N/A')}\n"
            f"📅 Agregado: {telefono.get('fecha_agregado', 'N/A')}\n\n"
            f"⚠️ Esta acción no se puede deshacer.\n"
            f"Los jugadores ya no verán este teléfono al invertir.\n\n"
            f"🌀 ──────────────── 🌀"
        )
        keyboard = [
            [
                InlineKeyboardButton("✅ SÍ, ELIMINAR", callback_data=f"banco_mis_telefonos_eliminar_confirmar_{indice}"),
                InlineKeyboardButton("❌ CANCELAR", callback_data="banco_mis_telefonos")
            ]
        ]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_BANCO)
    except Exception as e:
        logger.error(f"❌ Error en admin_confirmar_eliminar_telefono: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(
                    update,
                    f"❌ Error interno: {str(e)[:200]}",
                    [],
                    "HTML",
                    IMAGEN_BANCO
                )
            except Exception:
                pass

async def admin_ejecutar_eliminar_telefono(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """✅ Ejecuta la eliminación del teléfono."""
    try:
        query = update.callback_query
        try:
            await query.answer()
        except Exception:
            pass
        indice = int(query.data.split("_")[-1])
        admin_id = query.from_user.id
        universo_id = get_current_universo() or context.user_data.get('universo_id')
        try:
            if universo_id is not None:
                universo_id = int(universo_id)
        except (ValueError, TypeError):
            await enviar_menu_con_foto(
                update,
                "❌ El ID del universo no es válido.",
                [],
                "HTML",
                IMAGEN_BANCO
            )
            return
        telefonos = obtener_telefonos_admin(admin_id, universo_id)
        if indice < 0 or indice >= len(telefonos):
            await enviar_menu_con_foto(
                update,
                "❌ Teléfono no encontrado.",
                [],
                "HTML",
                IMAGEN_BANCO
            )
            return
        telefono_eliminado = telefonos[indice]
        resultado = eliminar_telefono_admin(admin_id, indice, universo_id)
        if "error" in resultado:
            await enviar_menu_con_foto(
                update,
                f"❌ {resultado['error']}",
                [],
                "HTML",
                IMAGEN_BANCO
            )
            return
        telefonos_restantes = obtener_telefonos_admin(admin_id, universo_id)
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"✅ <b>TELÉFONO ELIMINADO EXITOSAMENTE</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"📱 Teléfono: <code>{telefono_eliminado.get('numero', 'N/A')}</code>\n"
            f"📱 Operador: {telefono_eliminado.get('operador', 'N/A')}\n\n"
            f"📱 Teléfonos restantes: {len(telefonos_restantes)}/3\n\n"
            f"💡 Los jugadores ya no verán este teléfono al invertir.\n\n"
            f"🌀 ──────────────── 🌀"
        )
        keyboard = [
            [InlineKeyboardButton("◀️ VOLVER A MIS TELÉFONOS", callback_data="banco_mis_telefonos")]
        ]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_BANCO)
        context.user_data.pop('telefono_a_eliminar_indice', None)
    except Exception as e:
        logger.error(f"❌ Error en admin_ejecutar_eliminar_telefono: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(
                    update,
                    f"❌ Error interno: {str(e)[:200]}",
                    [],
                    "HTML",
                    IMAGEN_BANCO
                )
            except Exception:
                pass

async def admin_agregar_mi_telefono(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """➕ Inicia el proceso para agregar un teléfono al admin actual."""
    try:
        query = update.callback_query
        try:
            await query.answer()
        except Exception:
            pass
        admin_id = query.from_user.id
        universo_id = get_current_universo() or context.user_data.get('universo_id')
        try:
            if universo_id is not None:
                universo_id = int(universo_id)
        except (ValueError, TypeError):
            await enviar_menu_con_foto(
                update,
                "❌ El ID del universo no es válido.",
                [],
                "HTML",
                IMAGEN_BANCO
            )
            return
        admin_data = obtener_admin_bancario(admin_id, universo_id)
        nombre = obtener_username(admin_id) or admin_data.get("nombre", f"@{admin_id}")
        telefonos_actuales = len(obtener_telefonos_admin(admin_id, universo_id))
        if telefonos_actuales >= 3:
            await enviar_menu_con_foto(
                update,
                f"❌ <b>LÍMITE ALCANZADO</b>\n\n"
                f"👤 Admin: {nombre}\n"
                f"📱 Teléfonos actuales: {telefonos_actuales}/3\n\n"
                f"No se pueden agregar más teléfonos.\n"
                f"Elimina un teléfono existente primero.\n\n"
                f"🌀 ──────────────── 🌀",
                [[InlineKeyboardButton("◀️ VOLVER", callback_data="banco_mis_telefonos")]],
                "HTML",
                IMAGEN_BANCO
            )
            return
        context.user_data['admin_telefono_id'] = admin_id
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"➕ <b>AGREGAR TELÉFONO</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"👤 Admin: {nombre}\n"
            f"📱 Teléfonos actuales: {telefonos_actuales}/3\n\n"
            f"📝 Escribe el <b>NÚMERO DE TELÉFONO</b>:\n"
            f"└─ <i>Ejemplo: +54 9 11 1234-5678</i>\n\n"
            f"📝 Escribe el <b>OPERADOR</b>:\n"
            f"└─ <i>Ejemplo: Movistar</i>\n\n"
            f"Formato: <code>NUMERO|OPERADOR</code>\n"
            f"Ejemplo: <code>+54 9 11 1234-5678|Movistar</code>\n\n"
            f"🌀 ──────────────── 🌀"
        )
        keyboard = [[InlineKeyboardButton("◀️ CANCELAR", callback_data="banco_mis_telefonos")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_BANCO)
        return ConversationHandler.END
    except Exception as e:
        logger.error(f"❌ Error en admin_agregar_mi_telefono: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(
                    update,
                    f"❌ Error interno: {str(e)[:200]}",
                    [],
                    "HTML",
                    IMAGEN_BANCO
                )
            except Exception:
                pass

# ================= VER TODAS LAS TARJETAS Y TELÉFONOS =================

async def ver_todas_tarjetas_telefonos(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📋 Muestra TODAS las tarjetas y teléfonos de TODOS los administradores"""
    try:
        query = update.callback_query
        try:
            await query.answer()
        except Exception:
            pass
        user_id = query.from_user.id
        universo_id = get_current_universo() or context.user_data.get('universo_id')
        try:
            if universo_id is not None:
                universo_id = int(universo_id)
        except (ValueError, TypeError):
            await enviar_menu_con_foto(
                update,
                "❌ El ID del universo no es válido.",
                [],
                "HTML",
                IMAGEN_BANCO
            )
            return
        if not universo_id:
            await enviar_menu_con_foto(
                update,
                "❌ No se pudo determinar el universo activo.",
                [],
                "HTML",
                IMAGEN_BANCO
            )
            return

        if not es_admin_global(user_id):
            await enviar_menu_con_foto(
                update,
                "❌ <b>Acceso denegado</b>\n\nSolo los administradores pueden ver los datos de contacto de los administradores.",
                [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_banco")]],
                "HTML",
                IMAGEN_BANCO
            )
            return

        datos_admins = obtener_todas_tarjetas_telefonos(universo_id)
        if not datos_admins:
            mensaje = (
                f"🌀 ──────────────── 🌀\n"
                f"📋 <b>INFORMACIÓN DE ADMINISTRADORES</b>\n"
                f"🌀 ──────────────── 🌀\n\n"
                f"❌ No hay administradores registrados.\n"
                f"Contacta al administrador principal.\n\n"
                f"🌀 ──────────────── 🌀"
            )
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_banco")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_BANCO)
            return
        total_tarjetas = sum(len(data.get("tarjetas", [])) for data in datos_admins.values())
        total_telefonos = sum(len(data.get("telefonos", [])) for data in datos_admins.values())
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"📋 <b>INFORMACIÓN DE ADMINISTRADORES</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 Universo: {universo_id}\n"
            f"📊 <b>Resumen:</b> {len(datos_admins)} admins | "
            f"💳 {total_tarjetas} tarjetas | 📱 {total_telefonos} teléfonos\n\n"
            f"📌 <i>Datos para realizar inversiones:</i>\n"
            f"───────────────────────────────\n\n"
        )
        for admin_id, data in datos_admins.items():
            mensaje += f"👤 <b>{data['nombre']}</b> (@{data['username'].replace('@', '')})\n"
            mensaje += f"🆔 ID: <code>{admin_id}</code>\n"
            mensaje += f"🏦 Banco: {data.get('banco', 'No especificado')}\n"
            mensaje += f"🏦 CUP/Alias: {data.get('cbu_alias', 'No especificado')}\n\n"
            tarjetas = data.get('tarjetas', [])
            if tarjetas:
                mensaje += f"💳 <b>Tarjetas Magnéticas ({len(tarjetas)}):</b>\n"
                for i, t in enumerate(tarjetas, 1):
                    mensaje += f"   {i}. {t.get('banco', 'N/A')}: <code>{t.get('numero', 'N/A')}</code>\n"
                    mensaje += f"      📅 {t.get('fecha_agregado', 'N/A')}\n"
                mensaje += "\n"
            else:
                mensaje += f"💳 <b>Tarjetas:</b> Sin tarjetas registradas\n\n"
            telefonos = data.get('telefonos', [])
            if telefonos:
                mensaje += f"📱 <b>Teléfonos ({len(telefonos)}):</b>\n"
                for i, t in enumerate(telefonos, 1):
                    mensaje += f"   {i}. {t.get('operador', 'N/A')}: <code>{t.get('numero', 'N/A')}</code>\n"
                    mensaje += f"      📅 {t.get('fecha_agregado', 'N/A')}\n"
                mensaje += "\n"
            else:
                mensaje += f"📱 <b>Teléfonos:</b> Sin teléfonos registrados\n\n"
            mensaje += f"───────────────────────────────\n\n"
        mensaje += f"🌀 ──────────────── 🌀"
        keyboard = [
            [InlineKeyboardButton("💰 INVERTIR AHORA", callback_data="banco_invertir")],
            [InlineKeyboardButton("◀️ VOLVER AL BANCO", callback_data="menu_banco")]
        ]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_BANCO)
    except Exception as e:
        logger.error(f"❌ Error en ver_todas_tarjetas_telefonos: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(
                    update,
                    f"❌ Error interno: {str(e)[:200]}",
                    [],
                    "HTML",
                    IMAGEN_BANCO
                )
            except Exception:
                pass

# ================= CALLBACK HANDLER PRINCIPAL =================

async def banco_callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🎯 Manejador principal para callbacks del banco"""
    query = update.callback_query
    data = query.data

    if data == "menu_banco":
        await menu_banco_principal(update, context)
    elif data == "admin_panel":
        await admin_panel(update, context)
    elif data == "banco_invertir":
        from banco_inversion import iniciar_inversion
        return await iniciar_inversion(update, context)
    elif data.startswith("banco_inv_moneda_"):
        from banco_inversion import seleccionar_moneda_inversion
        return await seleccionar_moneda_inversion(update, context)
    elif data == "banco_inv_confirmar":
        from banco_inversion import confirmar_inversion
        return await confirmar_inversion(update, context)
    elif data == "banco_retirar":
        from banco_retiro import iniciar_retiro
        return await iniciar_retiro(update, context)
    elif data == "banco_ret_confirmar":
        from banco_retiro import confirmar_retiro
        return await confirmar_retiro(update, context)
    elif data == "banco_config_tarjeta":
        await configurar_tarjeta_inicio(update, context)
    elif data.startswith("banco_config_moneda_"):
        await configurar_moneda(update, context)
    elif data == "banco_config_editar_tarjeta":
        return await editar_tarjeta_inicio(update, context)
    elif data == "banco_config_editar_telefono":
        return await editar_telefono_inicio(update, context)
    elif data == "banco_mis_movimientos":
        await mis_movimientos(update, context)

    elif data == "banco_pendientes":
        from banco_pendientes import ver_pendientes
        return await ver_pendientes(update, context)

    elif data == "banco_pend_inversiones":
        from banco_pendientes import ver_pendientes_inversiones
        return await ver_pendientes_inversiones(update, context)
    elif data.startswith("banco_pend_inv_page:"):
        from banco_pendientes import pend_inv_cambiar_pagina
        return await pend_inv_cambiar_pagina(update, context)

    elif data == "banco_pend_retiros":
        from banco_pendientes import ver_pendientes_retiros
        return await ver_pendientes_retiros(update, context)
    elif data.startswith("banco_pend_ret_page:"):
        from banco_pendientes import pend_ret_cambiar_pagina
        return await pend_ret_cambiar_pagina(update, context)

    elif data.startswith("banco_tomar_solicitud_"):
        from banco_inversion import tomar_solicitud_inversion
        return await tomar_solicitud_inversion(update, context)
    elif data.startswith("banco_admin_confirmar_foto_"):
        from banco_pendientes import admin_confirmar_inversion_foto
        return await admin_confirmar_inversion_foto(update, context)
    elif data.startswith("banco_admin_cancelar_foto_"):
        from banco_pendientes import admin_cancelar_inversion_foto
        return await admin_cancelar_inversion_foto(update, context)

    elif data.startswith("banco_admin_cancelar_inversion_"):
        from banco_pendientes import admin_cancelar_inversion
        return await admin_cancelar_inversion(update, context)
    elif data.startswith("banco_admin_cancelar_retiro_"):
        from banco_pendientes import admin_cancelar_retiro
        return await admin_cancelar_retiro(update, context)

    elif data.startswith("banco_aceptar_registro_"):
        try:
            from banco_pendientes import aceptar_registro
            return await aceptar_registro(update, context)
        except ImportError:
            await query.edit_message_text("❌ Módulo de pendientes no disponible.")
            return
    elif data.startswith("banco_rechazar_registro_"):
        try:
            from banco_pendientes import rechazar_registro
            return await rechazar_registro(update, context)
        except ImportError:
            await query.edit_message_text("❌ Módulo de pendientes no disponible.")
            return
    elif data.startswith("banco_usuario_confirma_"):
        try:
            from banco_pendientes import usuario_confirma_transferencia
            return await usuario_confirma_transferencia(update, context)
        except ImportError:
            await query.edit_message_text("❌ Módulo de pendientes no disponible.")
            return
    elif data.startswith("banco_admin_entregar_"):
        try:
            from banco_pendientes import admin_entregar_nxt
            return await admin_entregar_nxt(update, context)
        except ImportError:
            await query.edit_message_text("❌ Módulo de pendientes no disponible.")
            return
    elif data.startswith("banco_admin_no_entregar_"):
        try:
            from banco_pendientes import admin_no_entregar_nxt
            return await admin_no_entregar_nxt(update, context)
        except ImportError:
            await query.edit_message_text("❌ Módulo de pendientes no disponible.")
            return

    elif data == "banco_mis_pendientes":
        return await ver_mis_pendientes(update, context)
    elif data.startswith("continuar_reenviar_foto_"):
        return await iniciar_reenvio_foto(update, context)

    elif data.startswith("banco_confirmar_retiro_"):
        from banco_retiro import confirmar_retiro_admin
        return await confirmar_retiro_admin(update, context)
    elif data.startswith("banco_rechazar_retiro_"):
        from banco_retiro import rechazar_retiro_admin
        return await rechazar_retiro_admin(update, context)
    elif data == "banco_agregar_admin":
        return await agregar_admin_inicio(update, context)
    elif data == "banco_gestionar_admins":
        await gestionar_admins(update, context)
    elif data.startswith("banco_editar_admin_"):
        return await editar_admin(update, context)
    elif data.startswith("banco_editar_campo_"):
        return await editar_campo_admin(update, context)
    elif data == "banco_mis_tarjetas":
        await admin_ver_mis_tarjetas(update, context)
    elif data == "banco_mis_tarjetas_agregar":
        return await admin_agregar_mi_tarjeta(update, context)
    elif data.startswith("banco_mis_tarjetas_eliminar_"):
        if "confirmar" in data:
            await admin_ejecutar_eliminar_tarjeta(update, context)
        else:
            await admin_confirmar_eliminar_tarjeta(update, context)
    elif data == "banco_mis_telefonos":
        await admin_ver_mis_telefonos(update, context)
    elif data == "banco_mis_telefonos_agregar":
        return await admin_agregar_mi_telefono(update, context)
    elif data.startswith("banco_mis_telefonos_eliminar_"):
        if "confirmar" in data:
            await admin_ejecutar_eliminar_telefono(update, context)
        else:
            await admin_confirmar_eliminar_telefono(update, context)
    elif data.startswith("banco_admin_lista_page:"):
        await admin_lista_cambiar_pagina(update, context)
    elif data.startswith("banco_agregar_admin_sel_"):
        return await seleccionar_admin_de_lista(update, context)
    elif data.startswith("banco_confirmar_add_admin_"):
        await confirmar_agregar_admin(update, context)
    elif data == "banco_cancelar_add_admin":
        await cancelar_agregar_admin(update, context)
    elif data == "banco_admin_gestionar_tarjetas":
        await admin_ver_mis_tarjetas(update, context)
    elif data == "banco_admin_gestionar_telefonos":
        await admin_ver_mis_telefonos(update, context)
    elif data == "banco_ver_tarjetas_telefonos":
        await ver_todas_tarjetas_telefonos(update, context)
    elif data == "banco_historial":
        await ver_historial_banco(update, context)
    elif data.startswith("banco_admin_detalle_"):
        await ver_detalle_admin(update, context)
    elif data == "banco_transferencias":
        await transferencias_inicio(update, context)
    elif data == "banco_transferencia_nueva":
        return await transferencia_nueva_inicio(update, context)
    elif data.startswith("banco_trans_origen_"):
        return await transferencia_seleccionar_origen(update, context)
    elif data.startswith("banco_trans_destino_"):
        return await transferencia_seleccionar_destino(update, context)
    elif data == "banco_trans_confirmar":
        return await transferencia_confirmar(update, context)
    elif data == "banco_configurar_tasa":
        return await configurar_tasa_inicio(update, context)
    elif data == "banco_reiniciar":
        await reiniciar_banco_confirmar(update, context)
    elif data == "banco_reiniciar_confirmado":
        await reiniciar_banco_ejecutar(update, context)
    elif data == "banco_conv_iniciar":
        return await iniciar_conversion(update, context)
    else:
        logger.warning(f"⚠️ Callback no manejado: {data}")
        try:
            await query.answer("Opción no disponible", show_alert=True)
        except Exception:
            pass

# ================= CONVERSATION HANDLERS =================

def obtener_conversation_handlers_banco():
    """🔄 Retorna los ConversationHandlers para el banco (solo los de este módulo)"""

    config_tarjeta_handler = ConversationHandler(
        entry_points=[
            CallbackQueryHandler(editar_tarjeta_inicio, pattern="^banco_config_editar_tarjeta$"),
            CallbackQueryHandler(editar_telefono_inicio, pattern="^banco_config_editar_telefono$")
        ],
        states={
            CONFIG_TARJETA_INGRESAR: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_nueva_tarjeta)
            ],
            CONFIG_TELEFONO_INGRESAR: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, guardar_configuracion_usuario)
            ],
        },
        fallbacks=[
            CommandHandler("cancelar", cancelar_conversacion_banco),
            CallbackQueryHandler(cancelar_conversacion_banco, pattern="^banco_config_tarjeta$")
        ],
        name="banco_config_tarjeta",
        persistent=False,
        allow_reentry=True
    )

    agregar_admin_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(agregar_admin_inicio, pattern="^banco_agregar_admin$")],
        states={
            ADMIN_SELECCIONAR_LISTA: [
                CallbackQueryHandler(admin_lista_cambiar_pagina, pattern="^banco_admin_lista_page:"),
                CallbackQueryHandler(seleccionar_admin_de_lista, pattern="^banco_agregar_admin_sel_"),
            ],
        },
        fallbacks=[
            CommandHandler("cancelar", cancelar_conversacion_banco),
            CallbackQueryHandler(cancelar_conversacion_banco, pattern="^banco_gestionar_admins$")
        ],
        name="banco_agregar_admin",
        persistent=False,
        allow_reentry=True
    )

    registro_admin_handler = ConversationHandler(
        entry_points=[
            CallbackQueryHandler(iniciar_registro_admin_callback, pattern="^banco_registro_iniciar$")
        ],
        states={
            REG_CUP: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_cup_registro)
            ],
            REG_TELEFONO: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_telefono_registro)
            ],
        },
        fallbacks=[
            CommandHandler("cancelar", cancelar_conversacion_banco),
            CallbackQueryHandler(cancelar_conversacion_banco, pattern="^menu_banco$")
        ],
        name="banco_registro_admin",
        persistent=False,
        allow_reentry=True
    )

    editar_admin_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(editar_admin, pattern="^banco_editar_admin_")],
        states={
            ADMIN_EDITAR_SELECCIONAR: [
                CallbackQueryHandler(editar_campo_admin, pattern="^banco_editar_campo_")
            ],
            ADMIN_EDITAR_INGRESAR_VALOR: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_nuevo_valor_admin)
            ],
        },
        fallbacks=[
            CommandHandler("cancelar", cancelar_conversacion_banco),
            CallbackQueryHandler(cancelar_conversacion_banco, pattern="^admin_panel$")
        ],
        name="banco_editar_admin",
        persistent=False,
        allow_reentry=True
    )

    transferencia_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(transferencia_nueva_inicio, pattern="^banco_transferencia_nueva$")],
        states={
            ADMIN_TRANS_ORIGEN: [
                CallbackQueryHandler(transferencia_seleccionar_origen, pattern="^banco_trans_origen_")
            ],
            ADMIN_TRANS_DESTINO: [
                CallbackQueryHandler(transferencia_seleccionar_destino, pattern="^banco_trans_destino_")
            ],
            ADMIN_TRANS_MONTO: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, transferencia_recibir_monto)
            ],
            ADMIN_TRANS_CONFIRMAR: [
                CallbackQueryHandler(transferencia_confirmar, pattern="^banco_trans_confirmar$"),
                CallbackQueryHandler(cancelar_conversacion_banco, pattern="^banco_transferencias$")
            ],
        },
        fallbacks=[
            CommandHandler("cancelar", cancelar_conversacion_banco),
            CallbackQueryHandler(cancelar_conversacion_banco, pattern="^banco_transferencias$")
        ],
        name="banco_transferencias",
        persistent=False,
        allow_reentry=True
    )

    tasa_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(configurar_tasa_inicio, pattern="^banco_configurar_tasa$")],
        states={
            INGRESANDO_TASA: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_nueva_tasa)
            ],
        },
        fallbacks=[
            CommandHandler("cancelar", cancelar_conversacion_banco),
            CallbackQueryHandler(cancelar_conversacion_banco, pattern="^admin_panel$")
        ],
        name="banco_tasa",
        persistent=False,
        allow_reentry=True
    )

    async def admin_recibir_nueva_tarjeta(update, context):
        texto = update.message.text.strip()
        partes = texto.split("|")
        if len(partes) < 2:
            await update.message.reply_text("❌ Formato incorrecto. Usa: NUMERO|BANCO")
            return ADMIN_TARJETA_INGRESAR
        numero = partes[0].strip()
        banco = partes[1].strip()
        if not numero or not banco:
            await update.message.reply_text("❌ Ambos campos son obligatorios.")
            return ADMIN_TARJETA_INGRESAR
        admin_id = context.user_data.get('admin_tarjeta_id')
        if not admin_id:
            await update.message.reply_text("❌ Error: no se pudo identificar al administrador.")
            return ConversationHandler.END
        universo_id = get_current_universo()
        resultado = agregar_tarjeta_admin(admin_id, numero, banco, universo_id)
        if "error" in resultado:
            await update.message.reply_text(f"❌ {resultado['error']}")
            return ADMIN_TARJETA_INGRESAR
        await update.message.reply_text(
            f"✅ Tarjeta agregada exitosamente.\n"
            f"🏦 {banco}: <code>{numero}</code>",
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("◀️ VOLVER A MIS TARJETAS", callback_data="banco_mis_tarjetas")
            ]])
        )
        context.user_data.pop('admin_tarjeta_id', None)
        return ConversationHandler.END

    async def admin_recibir_nuevo_telefono(update, context):
        texto = update.message.text.strip()
        partes = texto.split("|")
        if len(partes) < 2:
            await update.message.reply_text("❌ Formato incorrecto. Usa: NUMERO|OPERADOR")
            return ADMIN_TELEFONO_INGRESAR
        numero = partes[0].strip()
        operador = partes[1].strip()
        if not numero or not operador:
            await update.message.reply_text("❌ Ambos campos son obligatorios.")
            return ADMIN_TELEFONO_INGRESAR
        admin_id = context.user_data.get('admin_telefono_id')
        if not admin_id:
            await update.message.reply_text("❌ Error: no se pudo identificar al administrador.")
            return ConversationHandler.END
        universo_id = get_current_universo()
        resultado = agregar_telefono_admin(admin_id, numero, operador, universo_id)
        if "error" in resultado:
            await update.message.reply_text(f"❌ {resultado['error']}")
            return ADMIN_TELEFONO_INGRESAR
        await update.message.reply_text(
            f"✅ Teléfono agregado exitosamente.\n"
            f"📱 {operador}: <code>{numero}</code>",
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("◀️ VOLVER A MIS TELÉFONOS", callback_data="banco_mis_telefonos")
            ]])
        )
        context.user_data.pop('admin_telefono_id', None)
        return ConversationHandler.END

    agregar_mi_tarjeta_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(admin_agregar_mi_tarjeta, pattern="^banco_mis_tarjetas_agregar$")],
        states={
            ADMIN_TARJETA_INGRESAR: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, admin_recibir_nueva_tarjeta)
            ],
        },
        fallbacks=[
            CommandHandler("cancelar", cancelar_conversacion_banco),
            CallbackQueryHandler(cancelar_conversacion_banco, pattern="^banco_mis_tarjetas$")
        ],
        name="banco_agregar_mi_tarjeta",
        persistent=False,
        allow_reentry=True
    )

    agregar_mi_telefono_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(admin_agregar_mi_telefono, pattern="^banco_mis_telefonos_agregar$")],
        states={
            ADMIN_TELEFONO_INGRESAR: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, admin_recibir_nuevo_telefono)
            ],
        },
        fallbacks=[
            CommandHandler("cancelar", cancelar_conversacion_banco),
            CallbackQueryHandler(cancelar_conversacion_banco, pattern="^banco_mis_telefonos$")
        ],
        name="banco_agregar_mi_telefono",
        persistent=False,
        allow_reentry=True
    )

    handlers = [
        config_tarjeta_handler,
        agregar_admin_handler,
        registro_admin_handler,
        editar_admin_handler,
        transferencia_handler,
        tasa_handler,
        agregar_mi_tarjeta_handler,
        agregar_mi_telefono_handler,
    ]
    if CONTINUAR_PENDIENTES_DISPONIBLE and continuar_pendientes_handler is not None:
        handlers.append(continuar_pendientes_handler)
    if conversion_handler is not None:
        handlers.append(conversion_handler)
    return handlers

# ================= EXPORTAR =================

__all__ = [
    'menu_banco_principal',
    'banco_callback_handler',
    'obtener_conversation_handlers_banco',
    'inicializar_archivos_banco',
    'cancelar_conversacion_banco',
    'migrar_datos_banco',
    'sumar_al_fondo_banco',
    'cmd_eliminar_tarjeta',
    'cmd_eliminar_telefono',
    'obtener_todas_tarjetas_telefonos',
    'obtener_tarjetas_admin',
    'agregar_tarjeta_admin',
    'eliminar_tarjeta_admin',
    'obtener_telefonos_admin',
    'agregar_telefono_admin',
    'eliminar_telefono_admin',
    'admin_ver_mis_tarjetas',
    'admin_confirmar_eliminar_tarjeta',
    'admin_ejecutar_eliminar_tarjeta',
    'admin_agregar_mi_tarjeta',
    'admin_ver_mis_telefonos',
    'admin_confirmar_eliminar_telefono',
    'admin_ejecutar_eliminar_telefono',
    'admin_agregar_mi_telefono',
    'ver_todas_tarjetas_telefonos',
    'configurar_tarjeta_inicio',
    'admin_panel',
    'gestionar_admins',
    'editar_admin',
    'editar_campo_admin',
    'recibir_nuevo_valor_admin',
    'transferencias_inicio',
    'transferencia_nueva_inicio',
    'transferencia_seleccionar_origen',
    'transferencia_seleccionar_destino',
    'transferencia_recibir_monto',
    'transferencia_confirmar',
    'configurar_tasa_inicio',
    'recibir_nueva_tasa',
    'reiniciar_banco_confirmar',
    'reiniciar_banco_ejecutar',
    'mis_movimientos',
    'ver_historial_banco',
    'ver_detalle_admin',
    'agregar_admin_inicio',
    'mostrar_lista_admins_globales',
    'admin_lista_cambiar_pagina',
    'seleccionar_admin_de_lista',
    'confirmar_agregar_admin',
    'cancelar_agregar_admin',
    'iniciar_registro_admin_callback',
    'recibir_cup_registro',
    'recibir_telefono_registro',
    'obtener_fondo_global',
    'guardar_fondo_global',
    'obtener_usuario_banco',
    'guardar_usuario_banco',
    'obtener_admin_bancario',
    'guardar_admin_bancario',
    'obtener_todos_admins_bancarios',
    'agregar_transaccion',
    'obtener_pendientes',
    'guardar_pendientes',
    'obtener_transferencias',
    'guardar_transferencias',
    'registrar_operacion_admin',
    'obtener_estadisticas_admin',
    'obtener_todos_admins_con_estadisticas',
    # 🔒 FIX: nuevas funciones globales (antes eran closures)
    'editar_tarjeta_inicio',
    'editar_telefono_inicio',
    'recibir_nueva_tarjeta',
    'guardar_configuracion_usuario',
    'configurar_moneda',
    'gastar_nxt20_usuario',
]
