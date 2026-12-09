#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
👥 SISTEMA DE REFERIDOS - GLOBAL (SOLO CODIGO DE 8 DIGITOS)
- Registro con codigo de referido (global, no por universo)
- Codigo unico de 8 caracteres alfanumericos (ej: 3F2A8B1C)
- Enlace directo: /start ref_CODIGO (para clic automatico, pero no se muestra)
- El usuario solo ve y comparte el codigo de 8 digitos.
- Recompensas de materia oscura (globales)
📸 TODOS LOS MENÚS CON IMAGEN (referidos.jpg)
🔧 SEPARADORES UNIFICADOS (20 caracteres)
🔒 FIX: safe_answer envuelve query.answer() para evitar crash por "Query is too old"
🔒 FIX: validar callback_query y getattr(from_user, 'first_name') con fallback
🔒 FIX: int(uid) con try/except en obtener_usuario_por_codigo
🔒 FIX: generar_codigo_referido con límite de intentos
🔒 FIX: validar data[user_id_str] sea dict
"""

import os
import json
import secrets
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, CallbackQueryHandler
from telegram.error import BadRequest

from database import load_json, save_json
from utils import abreviar_numero
from auth_system import enviar_menu_con_foto

# Logger
import logging
logger = logging.getLogger(__name__)

# Archivos globales (sin universo)
DATA_DIR = "data"
REFERIDOS_GLOBAL_FILE = os.path.join(DATA_DIR, "referidos_global.json")

# Recompensas
RECOMPENSA_REFERIDO = 1.0      # El que refiere gana 1 MO
RECOMPENSA_NUEVO = 0.45        # El nuevo usuario gana 0.45 MO


# ================= HELPER SEGURO PARA ANSWER =================

async def safe_answer(query, text=None, show_alert=False):
    """Responde el callback_query de forma segura (evita crash por 'Query is too old').
    🔒 FIX: envuelve query.answer() en try/except para capturar BadRequest
    cuando el query ya expiró o ya fue respondido previamente."""
    if not query:
        return False
    try:
        await query.answer(text, show_alert=show_alert)
        return True
    except BadRequest as e:
        s = str(e)
        if "Query is too old" in s or "query id is invalid" in s or "query is too old" in s.lower():
            logger.warning("⚠️ [referidos] Query expirado, ignorando answer()")
            return False
        elif "already answered" in s.lower() or "query is already" in s.lower():
            logger.debug("ℹ️ [referidos] Query ya respondido, ignorando answer()")
            return False
        else:
            logger.error(f"❌ [referidos] Error al responder query: {e}")
            return False
    except Exception as e:
        logger.error(f"❌ [referidos] Error inesperado al responder query: {e}")
        return False


# ================= FUNCIONES DE INICIALIZACION =================

def inicializar_referidos():
    """Inicializa el archivo de referidos global si no existe"""
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(REFERIDOS_GLOBAL_FILE):
        with open(REFERIDOS_GLOBAL_FILE, 'w', encoding='utf-8') as f:
            json.dump({}, f, indent=2)
        logger.info("✅ Archivo de referidos global inicializado")


def obtener_referidos_data() -> dict:
    """Obtiene los datos de referidos globales"""
    inicializar_referidos()
    data = load_json(REFERIDOS_GLOBAL_FILE, {})
    if not isinstance(data, dict):
        return {}
    return data


def guardar_referidos_data(data: dict) -> bool:
    """Guarda los datos de referidos globales"""
    return save_json(REFERIDOS_GLOBAL_FILE, data)


def generar_codigo_referido(user_id: int) -> str:
    """Genera un codigo unico global de 8 caracteres para un usuario (si no tiene, lo crea)"""
    data = obtener_referidos_data()
    user_id_str = str(user_id)
    
    # Si ya tiene codigo, devolverlo
    # 🔒 FIX: validar que data[user_id_str] sea dict antes de subscript
    if user_id_str in data and isinstance(data[user_id_str], dict) and "codigo" in data[user_id_str]:
        return data[user_id_str]["codigo"]
    
    # Generar codigo unico (8 caracteres alfanumericos)
    codigos_existentes = [
        info.get("codigo")
        for info in data.values()
        if isinstance(info, dict) and info.get("codigo")
    ]
    
    # 🔒 FIX: límite de intentos para evitar while infinito teórico
    max_intentos = 1000
    intentos = 0
    while intentos < max_intentos:
        codigo = secrets.token_hex(4).upper()  # 8 caracteres
        if codigo not in codigos_existentes:
            if user_id_str not in data or not isinstance(data[user_id_str], dict):
                data[user_id_str] = {}
            data[user_id_str]["codigo"] = codigo
            guardar_referidos_data(data)
            return codigo
        intentos += 1
    
    # Fallback: usar el user_id como base (muy improbable llegar aquí)
    codigo_fallback = f"{user_id:08d}"[-8:].upper()
    if user_id_str not in data or not isinstance(data[user_id_str], dict):
        data[user_id_str] = {}
    data[user_id_str]["codigo"] = codigo_fallback
    guardar_referidos_data(data)
    logger.error(f"⚠️ Fallback de código de referido usado para {user_id}: {codigo_fallback}")
    return codigo_fallback


def obtener_codigo_referido(user_id: int) -> str:
    """Devuelve solo el codigo de referido (8 caracteres)"""
    return generar_codigo_referido(user_id)


def obtener_usuario_por_codigo(codigo: str) -> int:
    """Obtiene el user_id a partir de un codigo de referido global.
    🔒 FIX: int(uid) con try/except para ignorar entradas con clave no numérica."""
    data = obtener_referidos_data()
    for uid, info in data.items():
        if not isinstance(info, dict):
            continue
        if info.get("codigo") == codigo:
            try:
                return int(uid)
            except (ValueError, TypeError):
                logger.warning(f"⚠️ UID no numérico en referidos: {uid}")
                continue
    return None


def obtener_referido_por(user_id: int) -> int:
    """Obtiene quien refirio a este usuario (global)"""
    data = obtener_referidos_data()
    user_data = data.get(str(user_id), {})
    if not isinstance(user_data, dict):
        return None
    return user_data.get("referido_por")


def obtener_referidos_directos(user_id: int) -> list:
    """Obtiene la lista de referidos directos de un usuario (global)"""
    data = obtener_referidos_data()
    user_data = data.get(str(user_id), {})
    if not isinstance(user_data, dict):
        return []
    refs = user_data.get("referidos_directos", [])
    return refs if isinstance(refs, list) else []


def registrar_referido(nuevo_user_id: int, codigo_referido: str, username: str) -> tuple:
    """
    Registra un nuevo usuario con codigo de referido (global)
    Retorna: (exito, mensaje, recompensa_otorgada)
    """
    # Codigo 0 = sin referido
    if codigo_referido == "0":
        data = obtener_referidos_data()
        uid_str = str(nuevo_user_id)
        if uid_str not in data or not isinstance(data[uid_str], dict):
            data[uid_str] = {}
        data[uid_str]["referido_por"] = None
        data[uid_str]["referidos_directos"] = []
        data[uid_str]["fecha"] = datetime.now().isoformat()
        data[uid_str]["mo_ganada"] = 0
        guardar_referidos_data(data)
        return True, "✅ Registro completado.", False
    
    # Buscar el usuario que tiene ese codigo
    referido_por = obtener_usuario_por_codigo(codigo_referido)
    
    if not referido_por:
        return False, "❌ Codigo de referido invalido.", False
    
    if referido_por == nuevo_user_id:
        return False, "❌ No puedes referirte a ti mismo.", False
    
    # Verificar si ya esta registrado
    data = obtener_referidos_data()
    uid_str = str(nuevo_user_id)
    if uid_str in data and isinstance(data[uid_str], dict) and data[uid_str].get("referido_por"):
        return False, "❌ Ya tienes un referido registrado.", False
    
    # Registrar la relacion
    if uid_str not in data or not isinstance(data[uid_str], dict):
        data[uid_str] = {}
    
    data[uid_str]["referido_por"] = referido_por
    data[uid_str]["referidos_directos"] = []
    data[uid_str]["fecha"] = datetime.now().isoformat()
    data[uid_str]["mo_ganada"] = 0
    
    # Agregar a la lista de referidos directos del que refiere
    ref_por_str = str(referido_por)
    if ref_por_str not in data or not isinstance(data[ref_por_str], dict):
        data[ref_por_str] = {}
    if "referidos_directos" not in data[ref_por_str] or not isinstance(data[ref_por_str]["referidos_directos"], list):
        data[ref_por_str]["referidos_directos"] = []
    
    if nuevo_user_id not in data[ref_por_str]["referidos_directos"]:
        data[ref_por_str]["referidos_directos"].append(nuevo_user_id)
    
    guardar_referidos_data(data)
    
    # Otorgar recompensas de materia oscura (global, en el universo actual del usuario nuevo)
    recompensa_otorgada = False
    try:
        from recursos import obtener_recursos_usuario, guardar_recursos_usuario
        from auth_system import obtener_sesion
        
        sesion = obtener_sesion(nuevo_user_id)
        universo_id = sesion.get("universo_id") if sesion else 1
        
        # Recompensa para el que refiere (1 MO)
        recursos_referente = obtener_recursos_usuario(referido_por, universo_id)
        recursos_referente["materia_oscura"] = recursos_referente.get("materia_oscura", 0) + RECOMPENSA_REFERIDO
        guardar_recursos_usuario(referido_por, recursos_referente, universo_id)
        
        # Recompensa para el nuevo usuario (0.45 MO)
        recursos_nuevo = obtener_recursos_usuario(nuevo_user_id, universo_id)
        recursos_nuevo["materia_oscura"] = recursos_nuevo.get("materia_oscura", 0) + RECOMPENSA_NUEVO
        guardar_recursos_usuario(nuevo_user_id, recursos_nuevo, universo_id)
        
        recompensa_otorgada = True
        logger.info(f"✅ Recompensas otorgadas: {referido_por} +{RECOMPENSA_REFERIDO} MO, {nuevo_user_id} +{RECOMPENSA_NUEVO} MO (universo {universo_id})")
        
    except Exception as e:
        logger.error(f"❌ Error otorgando recompensas: {e}")
    
    return True, "✅ Registro completado.", recompensa_otorgada


def obtener_arbol_referidos(user_id: int, nivel: int = 1, max_nivel: int = 2, offset: int = 0, limite: int = 10) -> tuple:
    """
    Obtiene el arbol de referidos global con paginacion
    Retorna: (lista_referidos, total, tiene_mas)
    """
    data = obtener_referidos_data()
    user_data = data.get(str(user_id), {})
    if not isinstance(user_data, dict):
        user_data = {}
    referidos_directos = user_data.get("referidos_directos", [])
    if not isinstance(referidos_directos, list):
        referidos_directos = []
    
    total = len(referidos_directos)
    tiene_mas = total > offset + limite
    referidos_pagina = referidos_directos[offset:offset + limite]
    
    resultado = []
    for ref_id in referidos_pagina:
        # Obtener username
        username = f"Usuario_{ref_id}"
        try:
            from auth_system import obtener_usuario_global
            usuario = obtener_usuario_global(ref_id)
            username = usuario.get("username", f"Usuario_{ref_id}")
        except:
            pass
        
        # Obtener referidos de nivel 2 de este referido
        nivel2 = []
        if nivel < max_nivel:
            ref_data = data.get(str(ref_id), {})
            if isinstance(ref_data, dict):
                refs_n2 = ref_data.get("referidos_directos", [])
                if isinstance(refs_n2, list):
                    for ref2_id in refs_n2[:3]:
                        ref2_username = f"Usuario_{ref2_id}"
                        try:
                            from auth_system import obtener_usuario_global
                            usuario2 = obtener_usuario_global(ref2_id)
                            ref2_username = usuario2.get("username", f"Usuario_{ref2_id}")
                        except:
                            pass
                        nivel2.append((ref2_id, ref2_username))
        
        resultado.append((ref_id, username, nivel2))
    
    return resultado, total, tiene_mas


def obtener_enlace_referido(user_id: int) -> str:
    """Obtiene el enlace de invitacion para compartir (solo el codigo, no el comando)"""
    codigo = generar_codigo_referido(user_id)
    return codigo  # Solo el codigo de 8 digitos


def obtener_mo_ganada_por_referidos(user_id: int) -> float:
    """Obtiene la cantidad de MO ganada por referidos (global)"""
    data = obtener_referidos_data()
    user_data = data.get(str(user_id), {})
    if not isinstance(user_data, dict):
        return 0.0
    referidos_directos = user_data.get("referidos_directos", [])
    if not isinstance(referidos_directos, list):
        return 0.0
    return len(referidos_directos) * RECOMPENSA_REFERIDO


# ================= HANDLERS DE TELEGRAM =================

async def menu_referidos_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📊 Muestra el menu de referidos (global, solo codigo de 8 digitos)"""
    query = update.callback_query
    await safe_answer(query)
    
    user_id = query.from_user.id
    # 🔒 FIX: getattr con fallback por si from_user no tiene first_name
    username = getattr(query.from_user, 'first_name', None) or "Comandante"
    
    # Obtener pagina actual (para paginacion)
    pagina = context.user_data.get('referidos_pagina', 0)
    
    # Obtener datos globales
    codigo = obtener_codigo_referido(user_id)  # Solo el codigo
    referidos, total_referidos, tiene_mas = obtener_arbol_referidos(user_id, 1, 2, pagina * 5, 5)
    mo_ganada = obtener_mo_ganada_por_referidos(user_id)
    
    # Obtener materia oscura total (del universo actual del usuario)
    materia_oscura = 0
    try:
        from auth_system import obtener_sesion
        from recursos import obtener_recursos_usuario
        sesion = obtener_sesion(user_id)
        universo_id = sesion.get("universo_id") if sesion else 1
        recursos = obtener_recursos_usuario(user_id, universo_id)
        materia_oscura = recursos.get("materia_oscura", 0)
    except:
        pass
    
    # Obtener quien lo refirio (si tiene)
    referido_por = obtener_referido_por(user_id)
    referido_por_nombre = None
    if referido_por:
        try:
            from auth_system import obtener_usuario_global
            usuario_ref = obtener_usuario_global(referido_por)
            referido_por_nombre = usuario_ref.get("username", f"Usuario_{referido_por}")
        except:
            referido_por_nombre = f"Usuario_{referido_por}"
    
    # Construir mensaje
    total_paginas = (total_referidos + 4) // 5 if total_referidos > 0 else 1
    pagina_actual = pagina + 1
    
    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"👥 <b>SISTEMA DE REFERIDOS (GLOBAL)</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"👤 {username}\n"
        f"🌑 Materia Oscura: {abreviar_numero(materia_oscura)}\n\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"🔗 <b>TU CODIGO DE REFERIDO</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"<code>{codigo}</code>\n\n"
        f"⚠️ Comparte este codigo con tus amigos.\n"
        f"💰 Cada amigo que se registre te da +1 MO (Materia Oscura).\n\n"
    )
    
    # Mostrar quien lo refirio
    if referido_por_nombre:
        mensaje += (
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"🔗 <b>FUISTE REFERIDO POR</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"👤 {referido_por_nombre}\n\n"
        )
    
    # Mostrar arbol de referidos
    if referidos:
        mensaje += (
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"🌳 <b>ARBOL DE REFERIDOS (GLOBAL)</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"👑 {username}\n"
        )
        
        for idx, (ref_id, ref_nombre, nivel2) in enumerate(referidos, 1):
            mensaje += f" │\n ├── {idx}. 👤 {ref_nombre}\n"
            if nivel2:
                for ref2_id, ref2_nombre in nivel2:
                    mensaje += f" │    └── 👤 {ref2_nombre}\n"
        
        if total_referidos > 5:
            mensaje += f"\n📊 Mostrando {len(referidos)} de {total_referidos} referidos\n"
    else:
        mensaje += (
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"🌳 <b>ARBOL DE REFERIDOS</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"👑 {username}\n\n"
            f"📭 Aun no tienes referidos.\n"
            f"Comparte tu codigo para ganar MO.\n"
        )
    
    mensaje += (
        f"\n━━━━━━━━━━━━━━━━━━━━\n"
        f"📊 <b>ESTADISTICAS GLOBALES</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"👥 Referidos Nivel 1: {total_referidos}\n"
        f"💰 MO ganado por referidos: {mo_ganada:.2f}\n\n"
        f"🌀 ──────────────── 🌀"
    )
    
    # Construir teclado
    keyboard = []
    
    # Botones de paginacion (solo si hay mas de 5 referidos)
    if total_referidos > 5:
        fila_paginacion = []
        if pagina > 0:
            fila_paginacion.append(InlineKeyboardButton("◀️ ANTERIOR", callback_data="referidos_pagina_anterior"))
        fila_paginacion.append(InlineKeyboardButton(f"📄 PAG {pagina_actual}/{total_paginas}", callback_data="noop"))
        if tiene_mas:
            fila_paginacion.append(InlineKeyboardButton("SIGUIENTE ▶️", callback_data="referidos_pagina_siguiente"))
        keyboard.append(fila_paginacion)
    
    keyboard.append([InlineKeyboardButton("🔄 ACTUALIZAR", callback_data="menu_referidos")])
    keyboard.append([InlineKeyboardButton("◀️ VOLVER A MI CUENTA", callback_data="cuenta_menu")])
    
    # Usar enviar_menu_con_foto con imagen
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/referidos.jpg")


async def referidos_pagina_handler(update: Update, context: ContextTypes.DEFAULT_TYPE, direccion: str):
    """Maneja la paginacion de referidos"""
    pagina_actual = context.user_data.get('referidos_pagina', 0)
    
    if direccion == "siguiente":
        context.user_data['referidos_pagina'] = pagina_actual + 1
    elif direccion == "anterior" and pagina_actual > 0:
        context.user_data['referidos_pagina'] = pagina_actual - 1
    
    await menu_referidos_handler(update, context)


async def referidos_callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Manejador de callbacks para referidos"""
    # 🔒 FIX: validar callback_query antes de acceder a .data
    if not update.callback_query:
        return
    query = update.callback_query
    data = query.data
    
    if data == "menu_referidos":
        await menu_referidos_handler(update, context)
    elif data == "referidos_pagina_siguiente":
        await referidos_pagina_handler(update, context, "siguiente")
    elif data == "referidos_pagina_anterior":
        await referidos_pagina_handler(update, context, "anterior")
    elif data == "noop":
        # 🔒 FIX: responder el noop con safe_answer para no dejar el callback colgado
        await safe_answer(query)
    else:
        # 🔒 FIX: responder callbacks no reconocidos
        await safe_answer(query, "⚠️ Opción no disponible", show_alert=True)
    
    return


# ================= EXPORTAR =================

__all__ = [
    'inicializar_referidos',
    'generar_codigo_referido',
    'obtener_codigo_referido',
    'registrar_referido',
    'obtener_referido_por',
    'obtener_arbol_referidos',
    'obtener_enlace_referido',
    'menu_referidos_handler',
    'referidos_callback_handler',
    'safe_answer',
]
