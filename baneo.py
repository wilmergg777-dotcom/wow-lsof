#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
🚫 SISTEMA DE BANEO - baneo.py
Permite banear usuarios y evitar que accedan al bot
✅ MODIFICADO: Soporte MULTI-UNIVERSO + BANEO GLOBAL
✅ Baneo por universo: usuario baneado solo en un universo especifico
✅ Baneo global: usuario baneado en TODOS los universos
✅ Los baneos globales tienen prioridad sobre los por universo
📸 MODIFICADO: Menús con imagen baneo.jpg
🔧 CORREGIDO: Separadores ajustados a 20 caracteres
🔒 FIX: baneados_global.json ahora se trata como global (universo_id=0)
🔒 FIX: BASE_DIR ya no colisiona con el segundo uso
🔒 FIX: DATA_DIR y UNIVERSOS_DIR vienen de config.py (rutas absolutas)
🔒 FIX: except Exception en lugar de except desnudo
🔒 FIX: inicializar_archivo_baneos_global() con try/except
🔒 FIX: @requiere_admin en handlers de entrada de ConversationHandler
"""

import os
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional, Tuple, Dict

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ContextTypes, ConversationHandler, CommandHandler,
    CallbackQueryHandler, MessageHandler, filters
)

from log_config import setup_module_logger
logger = setup_module_logger(__name__)

# 🔥 CAMBIOS: usar auth_system en lugar de login
from auth_system import (
    obtener_username, es_admin_global,
    requiere_admin, enviar_menu_con_foto
)
from config import ADMIN_USER_ID, DATA_DIR, UNIVERSOS_DIR
from database import load_json, save_json, get_current_universo, set_current_universo

# ========== RUTA DE LA IMAGEN ==========
# 🔒 FIX: usamos un nombre distinto para no colisionar con BASE_DIR de config.py
_FILE_DIR = Path(__file__).resolve().parent
IMAGEN_BANEO = os.path.join(_FILE_DIR, "themas", "baneo.jpg")

# ================= CONSTANTES =================
# 🔒 FIX: usar basenames — load_json/save_json los resuelven con DATA_DIR/UNIVERSOS_DIR
BANEADOS_GLOBAL_FILE = "baneados_global.json"
BANEADOS_UNIVERSO_FILE = "baneados.json"
USUARIOS_GLOBAL_FILE = "usuarios_global.json"

# ⚠️ IMPORTANTE: baneados_global.json debe añadirse a is_global_file() en
# database.py para que se trate como GLOBAL. Mientras eso no ocurra, en este
# módulo forzamos el uso de DATA_DIR pasando universo_id=0 a load_json/save_json
# (universo_id=0 → falsy → se usa DATA_DIR).
_UNIVERSO_GLOBAL = 0

# Estados para ConversationHandler
SELECCIONANDO_TIPO_BANEO, SELECCIONANDO_USUARIO, INGRESANDO_MOTIVO, INGRESANDO_DURACION = range(3, 7)

# Duracion de baneos (en segundos)
DURACIONES = {
    "1h": 3600,
    "6h": 21600,
    "12h": 43200,
    "1d": 86400,
    "3d": 259200,
    "7d": 604800,
    "30d": 2592000,
    "permanente": -1
}

# ================= FUNCIONES DE RUTAS =================

def get_universe_baneos_path(universo_id: int = None) -> str:
    """🌍 Obtiene la ruta ABSOLUTA del archivo de baneos del universo."""
    if universo_id is None:
        universo_id = get_current_universo()

    if universo_id:
        return os.path.join(UNIVERSOS_DIR, f"universo_{universo_id}", "data", BANEADOS_UNIVERSO_FILE)
    return os.path.join(DATA_DIR, BANEADOS_UNIVERSO_FILE)

# ================= FUNCIONES AUXILIARES PARA OBTENER USUARIOS =================

def obtener_lista_usuarios_autorizados() -> list:
    """
    📋 Obtiene lista de todos los usuarios registrados en el sistema global.
    Retorna lista de tuplas (user_id, username)
    """
    data = load_json(USUARIOS_GLOBAL_FILE, {})
    usuarios = []
    for uid_str, info in data.items():
        try:
            uid = int(uid_str)
        except (ValueError, TypeError):
            logger.warning(f"⚠️ obtener_lista_usuarios_autorizados: clave no numérica '{uid_str}', ignorando")
            continue
        username = info.get("username", f"Usuario_{uid}") if isinstance(info, dict) else f"Usuario_{uid}"
        usuarios.append((uid, username))
    return usuarios

# ================= FUNCIONES DE DATOS GLOBALES =================

def inicializar_archivo_baneos_global():
    """📁 Inicializa el archivo de baneos globales (en DATA_DIR)."""
    os.makedirs(DATA_DIR, exist_ok=True)

    # 🔒 FIX: universo_id=0 fuerza DATA_DIR (aunque is_global_file no lo reconozca)
    data = load_json(BANEADOS_GLOBAL_FILE, None, universo_id=_UNIVERSO_GLOBAL)
    if not data:
        estructura_inicial = {
            "baneados": {},
            "historial": []
        }
        save_json(BANEADOS_GLOBAL_FILE, estructura_inicial, universo_id=_UNIVERSO_GLOBAL)
        logger.info("✅ Archivo de baneos globales inicializado")

def obtener_baneados_globales() -> dict:
    """🌍 Obtiene la lista de usuarios baneados GLOBALMENTE (en DATA_DIR)."""
    # 🔒 FIX: universo_id=0 → DATA_DIR, no el universo del thread-local
    data = load_json(BANEADOS_GLOBAL_FILE, {}, universo_id=_UNIVERSO_GLOBAL) or {}

    if "baneados" not in data:
        data = {
            "baneados": {},
            "historial": data.get("historial", []) if isinstance(data, dict) else []
        }
        save_json(BANEADOS_GLOBAL_FILE, data, universo_id=_UNIVERSO_GLOBAL)

    return data

def guardar_baneados_globales(data: dict) -> bool:
    """💾 Guarda la lista de baneados globales (en DATA_DIR)."""
    # 🔒 FIX: universo_id=0 → DATA_DIR
    return save_json(BANEADOS_GLOBAL_FILE, data, universo_id=_UNIVERSO_GLOBAL)

# ================= FUNCIONES DE DATOS POR UNIVERSO =================

def inicializar_archivo_baneos_universo(universo_id: int = None):
    """📁 Inicializa el archivo de baneos de un universo especifico."""
    if universo_id is None:
        universo_id = get_current_universo()

    if not universo_id:
        return

    universo_path = os.path.join(UNIVERSOS_DIR, f"universo_{universo_id}", "data")
    os.makedirs(universo_path, exist_ok=True)

    data = load_json(BANEADOS_UNIVERSO_FILE, None, universo_id=universo_id)
    if not data:
        estructura_inicial = {
            "baneados": {},
            "historial": []
        }
        save_json(BANEADOS_UNIVERSO_FILE, estructura_inicial, universo_id=universo_id)
        logger.info(f"✅ Archivo de baneos inicializado para universo {universo_id}")

def obtener_baneados_universo(universo_id: int = None) -> dict:
    """🚫 Obtiene la lista de usuarios baneados en un universo especifico."""
    if universo_id is None:
        universo_id = get_current_universo()

    if not universo_id:
        return {"baneados": {}, "historial": []}

    data = load_json(BANEADOS_UNIVERSO_FILE, {}, universo_id=universo_id)

    if "baneados" not in data:
        data = {
            "baneados": {},
            "historial": data.get("historial", []) if isinstance(data, dict) else []
        }
        save_json(BANEADOS_UNIVERSO_FILE, data, universo_id=universo_id)

    return data

def guardar_baneados_universo(data: dict, universo_id: int = None) -> bool:
    """💾 Guarda la lista de baneados de un universo."""
    if universo_id is None:
        universo_id = get_current_universo()

    if not universo_id:
        return False

    return save_json(BANEADOS_UNIVERSO_FILE, data, universo_id=universo_id)

# ================= FUNCIONES DE VERIFICACION DE BANEO =================

def esta_baneado_global(user_id: int) -> Tuple[bool, Optional[dict]]:
    """
    🌍 Verifica si un usuario esta baneado GLOBALMENTE.
    Retorna: (bool, dict) - (esta baneado, datos del baneo)
    """
    data = obtener_baneados_globales()
    user_id_str = str(user_id)

    if user_id_str not in data["baneados"]:
        return False, None

    baneo = data["baneados"][user_id_str]

    if not baneo.get("activo", False):
        return False, None

    if baneo.get("expira") and baneo["expira"] != -1:
        ahora = datetime.now()
        try:
            expira = datetime.fromisoformat(baneo["expira"])
            if ahora > expira:
                baneo["activo"] = False
                guardar_baneados_globales(data)
                return False, None
        except Exception as e:
            # 🔒 FIX: except Exception en vez de except desnudo
            logger.warning(f"⚠️ esta_baneado_global: fecha inválida '{baneo.get('expira')}': {e}")

    return True, baneo

def esta_baneado_universo(user_id: int, universo_id: int = None) -> Tuple[bool, Optional[dict]]:
    """
    🌍 Verifica si un usuario esta baneado en un universo especifico.
    Retorna: (bool, dict) - (esta baneado, datos del baneo)
    """
    if universo_id is None:
        universo_id = get_current_universo()

    if not universo_id:
        return False, None

    data = obtener_baneados_universo(universo_id)
    user_id_str = str(user_id)

    if user_id_str not in data["baneados"]:
        return False, None

    baneo = data["baneados"][user_id_str]

    if not baneo.get("activo", False):
        return False, None

    if baneo.get("expira") and baneo["expira"] != -1:
        ahora = datetime.now()
        try:
            expira = datetime.fromisoformat(baneo["expira"])
            if ahora > expira:
                baneo["activo"] = False
                guardar_baneados_universo(data, universo_id)
                return False, None
        except Exception as e:
            # 🔒 FIX: except Exception en vez de except desnudo
            logger.warning(f"⚠️ esta_baneado_universo: fecha inválida '{baneo.get('expira')}': {e}")

    return True, baneo

def esta_baneado(user_id: int, universo_id: int = None) -> Tuple[bool, Optional[dict], str]:
    """
    🚫 Verifica si un usuario esta baneado (GLOBAL o por UNIVERSO).
    Los baneos GLOBALES tienen prioridad.

    Retorna: (bool, dict, tipo) - (esta baneado, datos del baneo, "global" o "universo")
    """
    # 1. Verificar baneo GLOBAL (prioridad maxima)
    global_baneado, global_data = esta_baneado_global(user_id)
    if global_baneado:
        return True, global_data, "global"

    # 2. Verificar baneo por UNIVERSO
    if universo_id is None:
        universo_id = get_current_universo()

    if universo_id:
        universo_baneado, universo_data = esta_baneado_universo(user_id, universo_id)
        if universo_baneado:
            return True, universo_data, "universo"

    return False, None, None

# ================= FUNCIONES DE BANEO (GLOBAL Y POR UNIVERSO) =================

def banear_usuario_global(user_id: int, admin_id: int, motivo: str, duracion: str) -> bool:
    """🌍 Banea a un usuario GLOBALMENTE (en TODOS los universos)."""
    data = obtener_baneados_globales()
    user_id_str = str(user_id)
    ahora = datetime.now()

    segundos = DURACIONES.get(duracion, 86400)
    if segundos == -1:
        expira = -1
    else:
        expira = (ahora + timedelta(seconds=segundos)).isoformat()

    # Guardar baneo anterior en historial si existe
    if user_id_str in data["baneados"]:
        baneo_anterior = data["baneados"][user_id_str]
        baneo_anterior["activo"] = False
        data["historial"].append({
            "user_id": user_id,
            "username": obtener_username(user_id),
            "fecha": baneo_anterior.get("fecha"),
            "motivo": baneo_anterior.get("motivo"),
            "admin": baneo_anterior.get("admin"),
            "expira": baneo_anterior.get("expira"),
            "tipo": "global"
        })

    data["baneados"][user_id_str] = {
        "user_id": user_id,
        "username": obtener_username(user_id),
        "fecha": ahora.isoformat(),
        "motivo": motivo,
        "admin": admin_id,
        "admin_username": obtener_username(admin_id),
        "duracion": duracion,
        "expira": expira,
        "activo": True,
        "tipo": "global"
    }

    if len(data["historial"]) > 100:
        data["historial"] = data["historial"][-100:]

    return guardar_baneados_globales(data)

def banear_usuario_universo(user_id: int, admin_id: int, motivo: str, duracion: str, universo_id: int = None) -> bool:
    """🌍 Banea a un usuario en un universo especifico."""
    if universo_id is None:
        universo_id = get_current_universo()

    if not universo_id:
        return False

    data = obtener_baneados_universo(universo_id)
    user_id_str = str(user_id)
    ahora = datetime.now()

    segundos = DURACIONES.get(duracion, 86400)
    if segundos == -1:
        expira = -1
    else:
        expira = (ahora + timedelta(seconds=segundos)).isoformat()

    if user_id_str in data["baneados"]:
        baneo_anterior = data["baneados"][user_id_str]
        baneo_anterior["activo"] = False
        data["historial"].append({
            "user_id": user_id,
            "username": obtener_username(user_id),
            "fecha": baneo_anterior.get("fecha"),
            "motivo": baneo_anterior.get("motivo"),
            "admin": baneo_anterior.get("admin"),
            "expira": baneo_anterior.get("expira"),
            "tipo": "universo",
            "universo_id": universo_id
        })

    data["baneados"][user_id_str] = {
        "user_id": user_id,
        "username": obtener_username(user_id),
        "fecha": ahora.isoformat(),
        "motivo": motivo,
        "admin": admin_id,
        "admin_username": obtener_username(admin_id),
        "duracion": duracion,
        "expira": expira,
        "activo": True,
        "tipo": "universo",
        "universo_id": universo_id
    }

    if len(data["historial"]) > 100:
        data["historial"] = data["historial"][-100:]

    return guardar_baneados_universo(data, universo_id)

def desbanear_usuario_global(user_id: int, admin_id: int) -> bool:
    """🔓 Desbanea a un usuario GLOBALMENTE."""
    data = obtener_baneados_globales()
    user_id_str = str(user_id)

    if user_id_str not in data["baneados"]:
        return False

    baneo = data["baneados"][user_id_str]

    data["historial"].append({
        "user_id": user_id,
        "username": baneo.get("username"),
        "fecha": baneo.get("fecha"),
        "motivo": baneo.get("motivo"),
        "admin": baneo.get("admin"),
        "expira": baneo.get("expira"),
        "desbaneado_por": admin_id,
        "desbaneado_username": obtener_username(admin_id),
        "fecha_desbaneo": datetime.now().isoformat(),
        "tipo": "global"
    })

    del data["baneados"][user_id_str]
    return guardar_baneados_globales(data)

def desbanear_usuario_universo(user_id: int, admin_id: int, universo_id: int = None) -> bool:
    """🔓 Desbanea a un usuario en un universo especifico."""
    if universo_id is None:
        universo_id = get_current_universo()

    if not universo_id:
        return False

    data = obtener_baneados_universo(universo_id)
    user_id_str = str(user_id)

    if user_id_str not in data["baneados"]:
        return False

    baneo = data["baneados"][user_id_str]

    data["historial"].append({
        "user_id": user_id,
        "username": baneo.get("username"),
        "fecha": baneo.get("fecha"),
        "motivo": baneo.get("motivo"),
        "admin": baneo.get("admin"),
        "expira": baneo.get("expira"),
        "desbaneado_por": admin_id,
        "desbaneado_username": obtener_username(admin_id),
        "fecha_desbaneo": datetime.now().isoformat(),
        "tipo": "universo",
        "universo_id": universo_id
    })

    del data["baneados"][user_id_str]
    return guardar_baneados_universo(data, universo_id)

# ================= FUNCIONES DE LISTADO =================

def obtener_lista_baneados_globales() -> list:
    """🌍 Obtiene lista de usuarios baneados globalmente."""
    data = obtener_baneados_globales()
    baneados = []

    for uid_str, info in data["baneados"].items():
        if info.get("activo", False):
            baneados.append({
                "user_id": int(uid_str),
                "username": info.get("username", f"@{uid_str}"),
                "motivo": info.get("motivo", "Sin motivo"),
                "fecha": info.get("fecha"),
                "expira": info.get("expira"),
                "admin": info.get("admin_username"),
                "tipo": "global"
            })

    return baneados

def obtener_lista_baneados_universo(universo_id: int = None) -> list:
    """🌍 Obtiene lista de usuarios baneados en un universo especifico."""
    if universo_id is None:
        universo_id = get_current_universo()

    if not universo_id:
        return []

    data = obtener_baneados_universo(universo_id)
    baneados = []

    for uid_str, info in data["baneados"].items():
        if info.get("activo", False):
            baneados.append({
                "user_id": int(uid_str),
                "username": info.get("username", f"@{uid_str}"),
                "motivo": info.get("motivo", "Sin motivo"),
                "fecha": info.get("fecha"),
                "expira": info.get("expira"),
                "admin": info.get("admin_username"),
                "tipo": "universo",
                "universo_id": universo_id
            })

    return baneados

def obtener_historial_baneos_globales(limite: int = 20) -> list:
    """📜 Obtiene historial de baneos globales."""
    data = obtener_baneados_globales()
    return data.get("historial", [])[-limite:]

def obtener_historial_baneos_universo(universo_id: int = None, limite: int = 20) -> list:
    """📜 Obtiene historial de baneos de un universo."""
    if universo_id is None:
        universo_id = get_current_universo()

    if not universo_id:
        return []

    data = obtener_baneados_universo(universo_id)
    return data.get("historial", [])[-limite:]

def obtener_estadisticas_baneos(universo_id: int = None) -> dict:
    """📊 Obtiene estadisticas de baneos (globales + del universo)."""
    global_data = obtener_baneados_globales()
    global_baneados = [b for b in global_data["baneados"].values() if b.get("activo", False)]

    universo_baneados = []
    if universo_id:
        universo_data = obtener_baneados_universo(universo_id)
        universo_baneados = [b for b in universo_data["baneados"].values() if b.get("activo", False)]

    global_permanentes = 0
    global_temporales = 0
    for b in global_baneados:
        if b.get("expira") == -1:
            global_permanentes += 1
        else:
            global_temporales += 1

    universo_permanentes = 0
    universo_temporales = 0
    for b in universo_baneados:
        if b.get("expira") == -1:
            universo_permanentes += 1
        else:
            universo_temporales += 1

    return {
        "global": {
            "total_baneados": len(global_baneados),
            "permanentes": global_permanentes,
            "temporales": global_temporales
        },
        "universo": {
            "total_baneados": len(universo_baneados),
            "permanentes": universo_permanentes,
            "temporales": universo_temporales
        },
        "total_general": len(global_baneados) + len(universo_baneados)
    }

# ================= 👁️ FUNCION PUBLICA PARA USUARIOS =================

def formatear_lista_baneados_publica(universo_id: int = None) -> str:
    """
    👁️ Formatea la lista de baneados para que los usuarios normales puedan verla.
    Muestra SOLO los baneos del universo actual (no los globales).
    """
    if universo_id is None:
        universo_id = get_current_universo()

    baneados = obtener_lista_baneados_universo(universo_id)

    if not baneados:
        return "📭 No hay usuarios baneados en este universo actualmente."

    texto = "🚫 **LISTA DE USUARIOS BANEADOS EN ESTE UNIVERSO**\n\n"

    for b in baneados:
        expira = b.get("expira")
        if expira == -1:
            expira_txt = "🔴 PERMANENTE"
        else:
            try:
                expira_date = datetime.fromisoformat(expira)
                dias = (expira_date - datetime.now()).days
                if dias > 0:
                    expira_txt = f"⏳ {dias} dia(s)"
                else:
                    horas = (expira_date - datetime.now()).seconds // 3600
                    expira_txt = f"⏳ {horas} hora(s)"
            except Exception:
                expira_txt = "⏳ ?"

        texto += f"👤 {b['username']}\n"
        texto += f"   📝 Motivo: {b['motivo']}\n"
        texto += f"   ⏱️ Expira: {expira_txt}\n"
        texto += f"   👑 Admin: {b['admin']}\n\n"

    return texto

# ================= HANDLERS DE TELEGRAM =================

@requiere_admin
async def menu_baneos_principal(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🚫 Menu principal de gestion de baneos."""
    try:
        query = update.callback_query
        try:
            await query.answer()
        except Exception:
            pass

        admin_id = query.from_user.id
        universo_id = get_current_universo()
        es_admin_principal = (admin_id == ADMIN_USER_ID)

        estadisticas = obtener_estadisticas_baneos(universo_id)
        baneados_global = obtener_lista_baneados_globales()
        baneados_universo = obtener_lista_baneados_universo(universo_id)

        texto = (
            f"🌀 ──────────────── 🌀\n"
            f"🚫 <b>GESTION DE BANEOS</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"📊 <b>ESTADISTICAS GLOBALES:</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"🌍 Baneos globales: {estadisticas['global']['total_baneados']}\n"
            f"   ├ 🔴 Permanentes: {estadisticas['global']['permanentes']}\n"
            f"   └ 🟡 Temporales: {estadisticas['global']['temporales']}\n"
            f"🌌 Baneos en este universo: {estadisticas['universo']['total_baneados']}\n"
            f"   ├ 🔴 Permanentes: {estadisticas['universo']['permanentes']}\n"
            f"   └ 🟡 Temporales: {estadisticas['universo']['temporales']}\n"
            f"📊 Total general: {estadisticas['total_general']}\n\n"
        )

        if baneados_global:
            texto += f"🌍 <b>ULTIMOS BANEADOS GLOBALES:</b>\n"
            texto += f"━━━━━━━━━━━━━━━━━━━━\n"
            for b in baneados_global[:3]:
                texto += f"• {b['username']} - {b['motivo'][:30]}\n"
            texto += "\n"

        if baneados_universo:
            texto += f"🌌 <b>ULTIMOS BANEADOS EN ESTE UNIVERSO:</b>\n"
            texto += f"━━━━━━━━━━━━━━━━━━━━\n"
            for b in baneados_universo[:3]:
                texto += f"• {b['username']} - {b['motivo'][:30]}\n"
            texto += "\n"

        texto += f"🌀 ──────────────── 🌀"

        keyboard = [
            [InlineKeyboardButton("🔨 BANEAR USUARIO", callback_data="admin_baneo_banear")],
            [InlineKeyboardButton("📋 LISTA BANEADOS", callback_data="admin_baneo_lista")],
            [InlineKeyboardButton("🔓 DESBANEAR", callback_data="admin_baneo_desbanear")],
            [InlineKeyboardButton("📜 HISTORIAL", callback_data="admin_baneo_historial")],
            [InlineKeyboardButton("📊 ESTADISTICAS", callback_data="admin_baneo_estadisticas")],
            [InlineKeyboardButton("◀️ VOLVER", callback_data="menu_admin")]
        ]

        await enviar_menu_con_foto(
            update,
            texto,
            keyboard,
            "HTML",
            IMAGEN_BANEO
        )
    except Exception as e:
        logger.error(f"❌ Error en menu_baneos_principal: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(
                    update,
                    f"❌ Error interno: {str(e)[:200]}",
                    None,
                    "HTML",
                    IMAGEN_BANEO
                )
            except Exception:
                pass

@requiere_admin
async def menu_banear_inicio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🔨 Inicia el proceso de baneo - pregunta tipo de baneo."""
    try:
        query = update.callback_query
        try:
            await query.answer()
        except Exception:
            pass

        admin_id = query.from_user.id
        es_admin_principal = (admin_id == ADMIN_USER_ID)

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"🔨 <b>BANEAR USUARIO</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"Selecciona el tipo de baneo:\n\n"
            f"🌍 <b>BANEO GLOBAL</b> - El usuario NO podra acceder a NINGUN universo\n"
            f"   (Solo disponible para el administrador principal)\n\n"
            f"🌌 <b>BANEO POR UNIVERSO</b> - El usuario solo sera baneado en este universo\n"
            f"   Puede seguir jugando en otros universos\n\n"
            f"🌀 ──────────────── 🌀"
        )

        keyboard = []

        if es_admin_principal:
            keyboard.append([InlineKeyboardButton("🌍 BANEO GLOBAL", callback_data="admin_baneo_tipo_global")])

        keyboard.append([InlineKeyboardButton("🌌 BANEO POR UNIVERSO", callback_data="admin_baneo_tipo_universo")])
        keyboard.append([InlineKeyboardButton("◀️ CANCELAR", callback_data="admin_baneos")])

        await enviar_menu_con_foto(
            update,
            mensaje,
            keyboard,
            "HTML",
            IMAGEN_BANEO
        )

        return SELECCIONANDO_TIPO_BANEO
    except Exception as e:
        logger.error(f"❌ Error en menu_banear_inicio: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(update, f"❌ Error interno: {str(e)[:200]}", None, "HTML", IMAGEN_BANEO)
            except Exception:
                pass
        return ConversationHandler.END

async def seleccionar_tipo_baneo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📝 Selecciona el tipo de baneo (global o por universo)."""
    try:
        query = update.callback_query
        try:
            await query.answer()
        except Exception:
            pass

        tipo = query.data.replace("admin_baneo_tipo_", "")
        context.user_data['baneo_tipo'] = tipo

        if tipo == "global" and query.from_user.id != ADMIN_USER_ID:
            await query.answer("❌ Solo el admin principal puede hacer baneos globales", show_alert=True)
            return SELECCIONANDO_TIPO_BANEO

        usuarios = obtener_lista_usuarios_autorizados()
        usuarios = [(uid, nombre) for uid, nombre in usuarios if uid != query.from_user.id]

        if not usuarios:
            await enviar_menu_con_foto(
                update,
                "❌ No hay usuarios autorizados para banear.",
                [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_baneos")]],
                "HTML",
                IMAGEN_BANEO
            )
            return ConversationHandler.END

        context.user_data['baneo_usuarios'] = usuarios
        context.user_data['baneo_pagina'] = 0

        return await mostrar_seleccion_usuario_baneo(update, context, 0)
    except Exception as e:
        logger.error(f"❌ Error en seleccionar_tipo_baneo: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(update, f"❌ Error interno: {str(e)[:200]}", None, "HTML", IMAGEN_BANEO)
            except Exception:
                pass
        return ConversationHandler.END

async def mostrar_seleccion_usuario_baneo(update: Update, context: ContextTypes.DEFAULT_TYPE, pagina: int = 0):
    """👤 Muestra lista paginada de usuarios para banear."""
    try:
        usuarios = context.user_data.get('baneo_usuarios', [])
        tipo = context.user_data.get('baneo_tipo', 'universo')

        if not usuarios:
            await enviar_menu_con_foto(
                update,
                "❌ No hay usuarios disponibles.",
                [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_baneos")]],
                "HTML",
                IMAGEN_BANEO
            )
            return ConversationHandler.END

        USUARIOS_POR_PAGINA = 10
        total_usuarios = len(usuarios)
        total_paginas = max(1, (total_usuarios + USUARIOS_POR_PAGINA - 1) // USUARIOS_POR_PAGINA)
        pagina = max(0, min(pagina, total_paginas - 1))
        start = pagina * USUARIOS_POR_PAGINA
        end = min(start + USUARIOS_POR_PAGINA, total_usuarios)
        usuarios_pagina = usuarios[start:end]

        tipo_texto = "GLOBAL" if tipo == "global" else "EN ESTE UNIVERSO"

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"🔨 <b>BANEAR USUARIO ({tipo_texto})</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"Selecciona el usuario a banear (pagina {pagina+1}/{total_paginas}):\n\n"
        )

        keyboard = []
        for uid, username in usuarios_pagina:
            display_name = username[:25] + ".." if len(username) > 25 else username
            keyboard.append([InlineKeyboardButton(
                f"👤 {display_name}",
                callback_data=f"admin_baneo_user_{uid}"
            )])

        nav_buttons = []
        if pagina > 0:
            nav_buttons.append(InlineKeyboardButton("⬅️ ANTERIOR", callback_data=f"admin_baneo_page:{pagina-1}"))
        if pagina < total_paginas - 1:
            nav_buttons.append(InlineKeyboardButton("➡️ SIGUIENTE", callback_data=f"admin_baneo_page:{pagina+1}"))
        if nav_buttons:
            keyboard.append(nav_buttons)

        keyboard.append([InlineKeyboardButton("◀️ CANCELAR", callback_data="admin_baneos")])

        await enviar_menu_con_foto(
            update,
            mensaje,
            keyboard,
            "HTML",
            IMAGEN_BANEO
        )

        context.user_data['baneo_pagina'] = pagina
        return SELECCIONANDO_USUARIO
    except Exception as e:
        logger.error(f"❌ Error en mostrar_seleccion_usuario_baneo: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(update, f"❌ Error interno: {str(e)[:200]}", None, "HTML", IMAGEN_BANEO)
            except Exception:
                pass
        return ConversationHandler.END

async def seleccionar_usuario_baneo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """👤 Selecciona usuario para banear."""
    try:
        query = update.callback_query
        try:
            await query.answer()
        except Exception:
            pass

        user_id = int(query.data.split("_")[3])
        context.user_data['baneo_usuario_id'] = user_id

        username = obtener_username(user_id)
        tipo = context.user_data.get('baneo_tipo', 'universo')
        tipo_texto = "GLOBAL" if tipo == "global" else "EN ESTE UNIVERSO"

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"🔨 <b>BANEAR USUARIO ({tipo_texto})</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"👤 Usuario: {username}\n"
            f"🆔 ID: <code>{user_id}</code>\n\n"
            f"📝 Escribe el <b>MOTIVO</b> del baneo:\n\n"
            f"<i>Ej: Spam, Ataque personal, Trampas</i>\n\n"
            f"🌀 ──────────────── 🌀"
        )

        keyboard = [[InlineKeyboardButton("◀️ CANCELAR", callback_data="admin_baneos")]]

        await enviar_menu_con_foto(
            update,
            mensaje,
            keyboard,
            "HTML",
            IMAGEN_BANEO
        )

        return INGRESANDO_MOTIVO
    except Exception as e:
        logger.error(f"❌ Error en seleccionar_usuario_baneo: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(update, f"❌ Error interno: {str(e)[:200]}", None, "HTML", IMAGEN_BANEO)
            except Exception:
                pass
        return ConversationHandler.END

async def recibir_motivo_baneo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📝 Recibe el motivo del baneo."""
    motivo = update.message.text.strip()

    if len(motivo) < 3 or len(motivo) > 200:
        await update.message.reply_text("❌ El motivo debe tener entre 3 y 200 caracteres.")
        return INGRESANDO_MOTIVO

    context.user_data['baneo_motivo'] = motivo

    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"🔨 <b>SELECCIONAR DURACION</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"📝 Motivo: {motivo}\n\n"
        f"Selecciona la duracion del baneo:\n\n"
        f"🟡 1 hora\n"
        f"🟡 6 horas\n"
        f"🟡 12 horas\n"
        f"🟡 1 dia\n"
        f"🟡 3 dias\n"
        f"🟡 7 dias\n"
        f"🟡 30 dias\n"
        f"🔴 PERMANENTE\n\n"
        f"🌀 ──────────────── 🌀"
    )

    keyboard = [
        [InlineKeyboardButton("🟡 1 HORA", callback_data="admin_baneo_duracion_1h"),
         InlineKeyboardButton("🟡 6 HORAS", callback_data="admin_baneo_duracion_6h")],
        [InlineKeyboardButton("🟡 12 HORAS", callback_data="admin_baneo_duracion_12h"),
         InlineKeyboardButton("🟡 1 DIA", callback_data="admin_baneo_duracion_1d")],
        [InlineKeyboardButton("🟡 3 DIAS", callback_data="admin_baneo_duracion_3d"),
         InlineKeyboardButton("🟡 7 DIAS", callback_data="admin_baneo_duracion_7d")],
        [InlineKeyboardButton("🟡 30 DIAS", callback_data="admin_baneo_duracion_30d"),
         InlineKeyboardButton("🔴 PERMANENTE", callback_data="admin_baneo_duracion_permanente")],
        [InlineKeyboardButton("◀️ CANCELAR", callback_data="admin_baneos")]
    ]

    await enviar_menu_con_foto(
        update,
        mensaje,
        keyboard,
        "HTML",
        IMAGEN_BANEO
    )

    return INGRESANDO_DURACION

async def ejecutar_baneo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """✅ Ejecuta el baneo."""
    try:
        query = update.callback_query
        try:
            await query.answer()
        except Exception:
            pass

        duracion = query.data.replace("admin_baneo_duracion_", "")
        duracion_map = {
            "1h": "1h", "6h": "6h", "12h": "12h",
            "1d": "1d", "3d": "3d", "7d": "7d", "30d": "30d",
            "permanente": "permanente"
        }
        duracion_key = duracion_map.get(duracion, "1d")

        user_id = context.user_data.get('baneo_usuario_id')
        motivo = context.user_data.get('baneo_motivo')
        tipo = context.user_data.get('baneo_tipo', 'universo')
        admin_id = query.from_user.id

        if not user_id:
            await enviar_menu_con_foto(update, "❌ Error: No se encontro el usuario.", None, "HTML", IMAGEN_BANEO)
            return ConversationHandler.END

        username = obtener_username(user_id)

        if tipo == "global":
            if admin_id != ADMIN_USER_ID:
                await enviar_menu_con_foto(update, "❌ Solo el admin principal puede hacer baneos globales.", None, "HTML", IMAGEN_BANEO)
                return ConversationHandler.END

            exito = banear_usuario_global(user_id, admin_id, motivo, duracion_key)
            tipo_texto = "GLOBALMENTE"
            tipo_icono = "🌍"
        else:
            universo_id = get_current_universo()
            exito = banear_usuario_universo(user_id, admin_id, motivo, duracion_key, universo_id)
            tipo_texto = f"EN ESTE UNIVERSO"
            tipo_icono = "🌌"

        if exito:
            duracion_texto = {
                "1h": "1 hora", "6h": "6 horas", "12h": "12 horas",
                "1d": "1 dia", "3d": "3 dias", "7d": "7 dias", "30d": "30 dias",
                "permanente": "PERMANENTE"
            }.get(duracion_key, "desconocida")

            mensaje = (
                f"🌀 ──────────────── 🌀\n"
                f"✅ <b>USUARIO BANEADO {tipo_icono}</b>\n"
                f"🌀 ──────────────── 🌀\n\n"
                f"👤 Usuario: {username}\n"
                f"🆔 ID: <code>{user_id}</code>\n"
                f"📝 Motivo: {motivo}\n"
                f"⏱️ Duracion: {duracion_texto}\n"
                f"🌍 Tipo: {tipo_texto}\n"
                f"👑 Admin: {obtener_username(admin_id)}\n\n"
                f"🌀 ──────────────── 🌀"
            )

            try:
                await context.bot.send_message(
                    chat_id=user_id,
                    text=(
                        f"🚫 <b>HAS SIDO BANEADO {tipo_icono}</b>\n\n"
                        f"📝 Motivo: {motivo}\n"
                        f"⏱️ Duracion: {duracion_texto}\n"
                        f"🌍 Tipo: {tipo_texto}\n\n"
                        f"No podras acceder al bot durante este periodo.\n\n"
                        f"👑 Admin: {obtener_username(admin_id)}"
                    ),
                    parse_mode="HTML"
                )
            except Exception as e:
                logger.error(f"❌ Error notificando a {user_id}: {e}")
        else:
            mensaje = "❌ Error al banear al usuario."

        for key in ['baneo_tipo', 'baneo_usuarios', 'baneo_usuario_id', 'baneo_motivo', 'baneo_pagina']:
            context.user_data.pop(key, None)

        keyboard = [[InlineKeyboardButton("◀️ VOLVER A BANEOS", callback_data="admin_baneos")]]

        await enviar_menu_con_foto(
            update,
            mensaje,
            keyboard,
            "HTML",
            IMAGEN_BANEO
        )

        return ConversationHandler.END
    except Exception as e:
        logger.error(f"❌ Error en ejecutar_baneo: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(update, f"❌ Error interno: {str(e)[:200]}", None, "HTML", IMAGEN_BANEO)
            except Exception:
                pass
        return ConversationHandler.END

# ================= DESBANEAR =================

async def menu_desbanear_inicio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🔓 Inicia el proceso de desbaneo."""
    try:
        query = update.callback_query
        try:
            await query.answer()
        except Exception:
            pass

        admin_id = query.from_user.id
        es_admin_principal = (admin_id == ADMIN_USER_ID)
        universo_id = get_current_universo()

        baneados_global = obtener_lista_baneados_globales() if es_admin_principal else []
        baneados_universo = obtener_lista_baneados_universo(universo_id)

        if not baneados_global and not baneados_universo:
            await enviar_menu_con_foto(
                update,
                "📭 No hay usuarios baneados actualmente.",
                [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_baneos")]],
                "HTML",
                IMAGEN_BANEO
            )
            return

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"🔓 <b>DESBANEAR USUARIO</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
        )

        keyboard = []

        if baneados_global and es_admin_principal:
            mensaje += f"🌍 <b>BANEADOS GLOBALMENTE:</b>\n"
            for b in baneados_global:
                mensaje += f"   • {b['username']} - {b['motivo'][:30]}\n"
                keyboard.append([InlineKeyboardButton(
                    f"🌍 DESBANEAR {b['username']} (GLOBAL)",
                    callback_data=f"admin_desbanear_global_{b['user_id']}"
                )])
            mensaje += "\n"

        if baneados_universo:
            mensaje += f"🌌 <b>BANEADOS EN ESTE UNIVERSO:</b>\n"
            for b in baneados_universo:
                mensaje += f"   • {b['username']} - {b['motivo'][:30]}\n"
                keyboard.append([InlineKeyboardButton(
                    f"🌌 DESBANEAR {b['username']} (ESTE UNIVERSO)",
                    callback_data=f"admin_desbanear_universo_{b['user_id']}"
                )])

        mensaje += f"\n🌀 ──────────────── 🌀"
        keyboard.append([InlineKeyboardButton("◀️ CANCELAR", callback_data="admin_baneos")])

        await enviar_menu_con_foto(
            update,
            mensaje,
            keyboard,
            "HTML",
            IMAGEN_BANEO
        )
    except Exception as e:
        logger.error(f"❌ Error en menu_desbanear_inicio: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(update, f"❌ Error interno: {str(e)[:200]}", None, "HTML", IMAGEN_BANEO)
            except Exception:
                pass

async def ejecutar_desbaneo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """✅ Ejecuta el desbaneo."""
    try:
        query = update.callback_query
        try:
            await query.answer()
        except Exception:
            pass

        data = query.data
        admin_id = query.from_user.id
        user_id = None

        if data.startswith("admin_desbanear_global_"):
            if admin_id != ADMIN_USER_ID:
                await query.answer("❌ Solo el admin principal puede desbanear globalmente", show_alert=True)
                return

            user_id = int(data.split("_")[3])
            exito = desbanear_usuario_global(user_id, admin_id)
            tipo_texto = "GLOBALMENTE"
            tipo_icono = "🌍"

        elif data.startswith("admin_desbanear_universo_"):
            user_id = int(data.split("_")[3])
            universo_id = get_current_universo()
            exito = desbanear_usuario_universo(user_id, admin_id, universo_id)
            tipo_texto = f"EN ESTE UNIVERSO"
            tipo_icono = "🌌"

        else:
            await enviar_menu_con_foto(update, "❌ Opcion no valida", None, "HTML", IMAGEN_BANEO)
            return

        username = obtener_username(user_id)

        if exito:
            mensaje = (
                f"🌀 ──────────────── 🌀\n"
                f"✅ <b>USUARIO DESBANEADO {tipo_icono}</b>\n"
                f"🌀 ──────────────── 🌀\n\n"
                f"👤 Usuario: {username}\n"
                f"🆔 ID: <code>{user_id}</code>\n"
                f"🌍 Tipo: {tipo_texto}\n"
                f"👑 Admin: {obtener_username(admin_id)}\n\n"
                f"🌀 ──────────────── 🌀"
            )

            try:
                await context.bot.send_message(
                    chat_id=user_id,
                    text=(
                        f"✅ <b>HAS SIDO DESBANEADO {tipo_icono}</b>\n\n"
                        f"🌍 Tipo: {tipo_texto}\n"
                        f"Ya puedes acceder nuevamente al bot.\n\n"
                        f"👑 Admin: {obtener_username(admin_id)}"
                    ),
                    parse_mode="HTML"
                )
            except Exception as e:
                logger.error(f"❌ Error notificando a {user_id}: {e}")
        else:
            mensaje = "❌ Error al desbanear al usuario."

        keyboard = [[InlineKeyboardButton("◀️ VOLVER A BANEOS", callback_data="admin_baneos")]]

        await enviar_menu_con_foto(
            update,
            mensaje,
            keyboard,
            "HTML",
            IMAGEN_BANEO
        )
    except Exception as e:
        logger.error(f"❌ Error en ejecutar_desbaneo: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(update, f"❌ Error interno: {str(e)[:200]}", None, "HTML", IMAGEN_BANEO)
            except Exception:
                pass

# ================= LISTA DE BANEADOS =================

async def lista_baneados_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📋 Muestra lista de usuarios baneados."""
    try:
        query = update.callback_query
        try:
            await query.answer()
        except Exception:
            pass

        admin_id = query.from_user.id
        es_admin_principal = (admin_id == ADMIN_USER_ID)
        universo_id = get_current_universo()

        baneados_global = obtener_lista_baneados_globales() if es_admin_principal else []
        baneados_universo = obtener_lista_baneados_universo(universo_id)

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"📋 <b>LISTA DE USUARIOS BANEADOS</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
        )

        if baneados_global and es_admin_principal:
            mensaje += f"🌍 <b>BANEADOS GLOBALMENTE:</b>\n"
            mensaje += f"━━━━━━━━━━━━━━━━━━━━\n"
            for b in baneados_global:
                expira = b.get("expira")
                if expira == -1:
                    expira_txt = "PERMANENTE"
                else:
                    try:
                        expira_date = datetime.fromisoformat(expira)
                        dias = (expira_date - datetime.now()).days
                        expira_txt = f"{dias} dias" if dias > 0 else "expira hoy"
                    except Exception:
                        expira_txt = "?"
                mensaje += f"• {b['username']}\n"
                mensaje += f"  📝 {b['motivo'][:50]}\n"
                mensaje += f"  ⏱️ {expira_txt} | 👑 {b['admin']}\n\n"

        if baneados_universo:
            mensaje += f"🌌 <b>BANEADOS EN ESTE UNIVERSO:</b>\n"
            mensaje += f"━━━━━━━━━━━━━━━━━━━━\n"
            for b in baneados_universo:
                expira = b.get("expira")
                if expira == -1:
                    expira_txt = "PERMANENTE"
                else:
                    try:
                        expira_date = datetime.fromisoformat(expira)
                        dias = (expira_date - datetime.now()).days
                        expira_txt = f"{dias} dias" if dias > 0 else "expira hoy"
                    except Exception:
                        expira_txt = "?"
                mensaje += f"• {b['username']}\n"
                mensaje += f"  📝 {b['motivo'][:50]}\n"
                mensaje += f"  ⏱️ {expira_txt} | 👑 {b['admin']}\n\n"

        if not baneados_global and not baneados_universo:
            mensaje += "📭 No hay usuarios baneados.\n\n"

        mensaje += f"🌀 ──────────────── 🌀"

        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_baneos")]]

        await enviar_menu_con_foto(
            update,
            mensaje,
            keyboard,
            "HTML",
            IMAGEN_BANEO
        )
    except Exception as e:
        logger.error(f"❌ Error en lista_baneados_handler: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(update, f"❌ Error interno: {str(e)[:200]}", None, "HTML", IMAGEN_BANEO)
            except Exception:
                pass

# ================= ESTADISTICAS DETALLADAS =================

async def estadisticas_baneos_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📊 Muestra estadisticas detalladas de baneos."""
    try:
        query = update.callback_query
        try:
            await query.answer()
        except Exception:
            pass

        universo_id = get_current_universo()
        estadisticas = obtener_estadisticas_baneos(universo_id)

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"📊 <b>ESTADISTICAS DE BANEOS</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌍 <b>BANEOS GLOBALES:</b>\n"
            f"   ├ Total: {estadisticas['global']['total_baneados']}\n"
            f"   ├ Permanentes: {estadisticas['global']['permanentes']}\n"
            f"   └ Temporales: {estadisticas['global']['temporales']}\n\n"
            f"🌌 <b>BANEOS EN ESTE UNIVERSO:</b>\n"
            f"   ├ Total: {estadisticas['universo']['total_baneados']}\n"
            f"   ├ Permanentes: {estadisticas['universo']['permanentes']}\n"
            f"   └ Temporales: {estadisticas['universo']['temporales']}\n\n"
            f"📊 <b>TOTAL GENERAL:</b> {estadisticas['total_general']}\n\n"
            f"🌀 ──────────────── 🌀"
        )

        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_baneos")]]

        await enviar_menu_con_foto(
            update,
            mensaje,
            keyboard,
            "HTML",
            IMAGEN_BANEO
        )
    except Exception as e:
        logger.error(f"❌ Error en estadisticas_baneos_handler: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(update, f"❌ Error interno: {str(e)[:200]}", None, "HTML", IMAGEN_BANEO)
            except Exception:
                pass

# ================= HISTORIAL =================

async def historial_baneos_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📜 Muestra historial de baneos."""
    try:
        query = update.callback_query
        try:
            await query.answer()
        except Exception:
            pass

        admin_id = query.from_user.id
        es_admin_principal = (admin_id == ADMIN_USER_ID)
        universo_id = get_current_universo()

        historial_global = obtener_historial_baneos_globales(10) if es_admin_principal else []
        historial_universo = obtener_historial_baneos_universo(universo_id, 10)

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"📜 <b>HISTORIAL DE BANEOS</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
        )

        if historial_global:
            mensaje += f"🌍 <b>HISTORIAL GLOBAL:</b>\n"
            mensaje += f"━━━━━━━━━━━━━━━━━━━━\n"
            for h in historial_global[-5:]:
                fecha = h.get("fecha", "")[:16] if h.get("fecha") else "?"
                username = h.get("username", "?")
                motivo = h.get("motivo", "?")[:30]
                admin = h.get("admin_username", "?")
                mensaje += f"📅 {fecha}\n"
                mensaje += f"   👤 {username} - {motivo}\n"
                mensaje += f"   👑 {admin}\n\n"

        if historial_universo:
            mensaje += f"🌌 <b>HISTORIAL DE ESTE UNIVERSO:</b>\n"
            mensaje += f"━━━━━━━━━━━━━━━━━━━━\n"
            for h in historial_universo[-5:]:
                fecha = h.get("fecha", "")[:16] if h.get("fecha") else "?"
                username = h.get("username", "?")
                motivo = h.get("motivo", "?")[:30]
                admin = h.get("admin_username", "?")
                mensaje += f"📅 {fecha}\n"
                mensaje += f"   👤 {username} - {motivo}\n"
                mensaje += f"   👑 {admin}\n\n"

        if not historial_global and not historial_universo:
            mensaje += "📭 No hay historial de baneos.\n\n"

        mensaje += f"🌀 ──────────────── 🌀"

        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_baneos")]]

        await enviar_menu_con_foto(
            update,
            mensaje,
            keyboard,
            "HTML",
            IMAGEN_BANEO
        )
    except Exception as e:
        logger.error(f"❌ Error en historial_baneos_handler: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(update, f"❌ Error interno: {str(e)[:200]}", None, "HTML", IMAGEN_BANEO)
            except Exception:
                pass

# ================= NAVEGACION DE PAGINAS =================

async def baneo_cambiar_pagina(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📄 Cambia de pagina en la lista de usuarios."""
    try:
        query = update.callback_query
        try:
            await query.answer()
        except Exception:
            pass
        pagina = int(query.data.split(':')[1])
        await mostrar_seleccion_usuario_baneo(update, context, pagina)
    except Exception as e:
        logger.error(f"❌ Error en baneo_cambiar_pagina: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(update, f"❌ Error interno: {str(e)[:200]}", None, "HTML", IMAGEN_BANEO)
            except Exception:
                pass

# ================= CALLBACK HANDLER PRINCIPAL =================

async def menu_baneos_callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🎯 Manejador de callbacks para el sistema de baneos."""
    query = update.callback_query
    data = query.data

    if data == "admin_baneos":
        await menu_baneos_principal(update, context)

    elif data == "admin_baneo_banear":
        return await menu_banear_inicio(update, context)

    elif data.startswith("admin_baneo_tipo_"):
        return await seleccionar_tipo_baneo(update, context)

    elif data.startswith("admin_baneo_page:"):
        return await baneo_cambiar_pagina(update, context)

    elif data.startswith("admin_baneo_user_"):
        return await seleccionar_usuario_baneo(update, context)

    elif data.startswith("admin_baneo_duracion_"):
        return await ejecutar_baneo(update, context)

    elif data == "admin_baneo_desbanear":
        await menu_desbanear_inicio(update, context)

    elif data.startswith("admin_desbanear_"):
        await ejecutar_desbaneo(update, context)

    elif data == "admin_baneo_lista":
        await lista_baneados_handler(update, context)

    elif data == "admin_baneo_historial":
        await historial_baneos_handler(update, context)

    elif data == "admin_baneo_estadisticas":
        await estadisticas_baneos_handler(update, context)

    return ConversationHandler.END

# ================= CONVERSATION HANDLERS =================

def obtener_conversation_handlers_baneo():
    """🔄 Retorna los ConversationHandlers para baneos."""

    banear_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(menu_banear_inicio, pattern="^admin_baneo_banear$")],
        states={
            SELECCIONANDO_TIPO_BANEO: [
                CallbackQueryHandler(seleccionar_tipo_baneo, pattern="^admin_baneo_tipo_")
            ],
            SELECCIONANDO_USUARIO: [
                CallbackQueryHandler(baneo_cambiar_pagina, pattern="^admin_baneo_page:"),
                CallbackQueryHandler(seleccionar_usuario_baneo, pattern="^admin_baneo_user_")
            ],
            INGRESANDO_MOTIVO: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_motivo_baneo)
            ],
            INGRESANDO_DURACION: [
                CallbackQueryHandler(ejecutar_baneo, pattern="^admin_baneo_duracion_")
            ],
        },
        fallbacks=[
            CommandHandler("cancelar", lambda u,c: ConversationHandler.END),
            CallbackQueryHandler(lambda u,c: ConversationHandler.END, pattern="^admin_baneos$")
        ],
        name="baneo_banear",
        persistent=False
    )

    return [banear_handler]

# ================= EXPORTAR =================

__all__ = [
    'menu_baneos_principal',
    'menu_baneos_callback_handler',
    'obtener_conversation_handlers_baneo',
    'esta_baneado',
    'esta_baneado_global',
    'esta_baneado_universo',
    'banear_usuario_global',
    'banear_usuario_universo',
    'desbanear_usuario_global',
    'desbanear_usuario_universo',
    'obtener_lista_baneados_globales',
    'obtener_lista_baneados_universo',
    'formatear_lista_baneados_publica',
    'inicializar_archivo_baneos_global',
    'inicializar_archivo_baneos_universo',
    'get_universe_baneos_path'
]

# Inicializar al cargar
# 🔒 FIX: envolver en try/except para no romper el import del módulo entero
try:
    inicializar_archivo_baneos_global()
except Exception as _e:
    logger.error(f"❌ No se pudo inicializar baneados_global.json: {_e}")
