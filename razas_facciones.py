#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
🌍 SISTEMA DE RAZAS Y FACCIONES - ULTIMATE XNOVA v2.0 (REBALANCEADO)
- Primera seleccion GRATIS
- Cambios con MATERIA OSCURA o NXT-20 (precios ajustados)
- 6 razas y 6 facciones (una por raza)
- Bonus aplicables a produccion, combate, investigacion, etc.
- ✅ REBALANCEADO: Todos los bonus estan equilibrados
- ✅ BONUS INUTILES ELIMINADOS (energia, colonizacion)
- ✅ VERIFICACION DE RECURSOS CON DETALLE
- ✅ MULTI-UNIVERSO
📸 TODOS LOS MENÚS CON IMAGEN PERSONALIZADA (razas.jpg, facciones.jpg, raza_*.jpg, faccion_*.jpg)
🔧 SEPARADORES UNIFICADOS (20 caracteres)
🔒 FIX: safe_answer envuelve query.answer() para evitar crash por "Query is too old"
🔒 FIX: 13 await query.answer() → await safe_answer(query) en todos los handlers
🔒 FIX: 14 query.edit_message_text sobre mensajes con foto → enviar_menu_con_foto
🔒 FIX: FakeQuery con effective_user y answer(text, show_alert) para /raza y /faccion
🔒 FIX: razas_facciones_callback_handler valida callback_query
"""

import os
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, CallbackQueryHandler, CommandHandler
from telegram.error import BadRequest

from log_config import setup_module_logger
logger = setup_module_logger(__name__)

from auth_system import requiere_login, obtener_username, obtener_sesion, enviar_menu_con_foto
from database import load_json, save_json, get_current_universo, set_current_universo, clear_current_universo
from utils import abreviar_numero

# ================= CONSTANTES =================
RAZAS_FILE = "razas.json"
FACCIONES_FILE = "facciones.json"
MATERIA_OSCURA_FILE = "materia_oscura.json"

# ========== PRECIOS AJUSTADOS ==========
COSTO_CAMBIO_RAZA_MO = 200
COSTO_CAMBIO_RAZA_NXT = 20
COSTO_CAMBIO_FACCION_MO = 100
COSTO_CAMBIO_FACCION_NXT = 10

# ================= DATOS REBALANCEADOS =================

RAZAS = {
    "humano": {
        "nombre": "Humanos",
        "icono": "👨‍🚀",
        "descripcion": "La raza humana es versatil y resiliente. Se adaptan a cualquier situacion.",
        "bonus": {
            "produccion": 1.10,
            "defensa": 1.10,
            "investigacion": 1.05
        },
        "malus": {
            "ataque": 0.95
        },
        "color": "#3498db",
        "orden": 1
    },
    "xenomorfo": {
        "nombre": "Xenomorfos",
        "icono": "👾",
        "descripcion": "Seres agresivos y adaptables. Perfectos para la guerra.",
        "bonus": {
            "ataque": 1.15,
            "velocidad_naves": 1.10
        },
        "malus": {
            "produccion": 0.90,
            "investigacion": 0.95
        },
        "color": "#e74c3c",
        "orden": 2
    },
    "cibernetico": {
        "nombre": "Ciberneticos",
        "icono": "🤖",
        "descripcion": "Maquinas vivientes, obsesionados con la tecnologia y la eficiencia.",
        "bonus": {
            "investigacion": 1.20,
            "ahorro_costes": 0.90
        },
        "malus": {
            "defensa": 0.95,
            "produccion": 0.95
        },
        "color": "#2ecc71",
        "orden": 3
    },
    "ethereal": {
        "nombre": "Ethereals",
        "icono": "👻",
        "descripcion": "Seres de energia pura. Dominan la defensa y la proteccion.",
        "bonus": {
            "defensa": 1.20,
            "escudo": 1.15
        },
        "malus": {
            "produccion": 0.90,
            "ataque": 0.95
        },
        "color": "#9b59b6",
        "orden": 4
    },
    "reptiliano": {
        "nombre": "Reptilianos",
        "icono": "🐉",
        "descripcion": "Guerreros ancestrales. Su imperio se basa en la fuerza bruta.",
        "bonus": {
            "ataque": 1.15,
            "defensa": 1.10
        },
        "malus": {
            "investigacion": 0.85,
            "produccion": 0.95
        },
        "color": "#f39c12",
        "orden": 5
    },
    "insectoide": {
        "nombre": "Insectoides",
        "icono": "🐝",
        "descripcion": "Enjambres incansables. Su fuerza esta en los numeros.",
        "bonus": {
            "produccion": 1.15,
            "defensa": 1.10
        },
        "malus": {
            "ataque": 0.95
        },
        "color": "#27ae60",
        "orden": 6
    }
}

# ================= FACCIONES REBALANCEADAS (UNA POR RAZA) =================
FACCIONES = {
    # === Humanos ===
    "federacion": {
        "nombre": "Federacion",
        "icono": "🛡️",
        "raza": "humano",
        "descripcion": "Defensores de la paz. Especialistas en proteccion.",
        "bonus": {"defensa": 1.05},
        "poder": "Escudo Protector: Reduce dano en un 20% por 1h."
    },
    "imperio": {
        "nombre": "Imperio",
        "icono": "⚔️",
        "raza": "humano",
        "descripcion": "Expansionistas. Creen en el poder de la fuerza.",
        "bonus": {"ataque": 1.10},
        "poder": "Ataque Coordinado: +30% dano en el proximo ataque."
    },
    # === Xenomorfos ===
    "colmena": {
        "nombre": "Colmena",
        "icono": "🐜",
        "raza": "xenomorfo",
        "descripcion": "Una mente colectiva. Su coordinacion es impecable.",
        "bonus": {"velocidad_naves": 1.10},
        "poder": "Infestacion: Convierte 10% de la flota enemiga en propia."
    },
    "enjambre": {
        "nombre": "Enjambre",
        "icono": "🦟",
        "raza": "xenomorfo",
        "descripcion": "Devastadores. Dejan un rastro de destruccion.",
        "bonus": {"produccion": 1.10},
        "poder": "Cosecha: Roba 20% de los recursos del enemigo."
    },
    # === Ciberneticos ===
    "sindicato": {
        "nombre": "Sindicato",
        "icono": "🔧",
        "raza": "cibernetico",
        "descripcion": "La eficiencia es su dios. Optimizan cada proceso.",
        "bonus": {"investigacion": 1.15},
        "poder": "Overclock: -50% tiempo de investigacion por 2h."
    },
    "colectivo": {
        "nombre": "Colectivo",
        "icono": "♻️",
        "raza": "cibernetico",
        "descripcion": "Todo es recursos. Nada se desperdicia.",
        "bonus": {"ahorro_costes": 0.95},
        "poder": "Reciclaje: Recupera 30% de los recursos gastados."
    },
    # === Ethereals ===
    "orden_eterea": {
        "nombre": "Orden Eterea",
        "icono": "✨",
        "raza": "ethereal",
        "descripcion": "Guardianes del equilibrio energetico.",
        "bonus": {"defensa": 1.10, "escudo": 1.10},
        "poder": "Campo de Energia: +40% defensa por 1h."
    },
    "consejo_etereo": {
        "nombre": "Consejo Etereo",
        "icono": "🌀",
        "raza": "ethereal",
        "descripcion": "Sabios que dominan el conocimiento ancestral.",
        "bonus": {"investigacion": 1.10, "defensa": 1.05},
        "poder": "Vision Eterea: Revela 50% mas informacion en espionaje."
    },
    # === Reptilianos ===
    "imperio_reptil": {
        "nombre": "Imperio Reptil",
        "icono": "🐲",
        "raza": "reptiliano",
        "descripcion": "El poder del dragon. Fuerza bruta y dominio.",
        "bonus": {"ataque": 1.15, "defensa": 1.05},
        "poder": "Furia Reptil: +50% ataque en la proxima batalla."
    },
    "casta_reptil": {
        "nombre": "Casta Reptil",
        "icono": "🦎",
        "raza": "reptiliano",
        "descripcion": "Guerreros ancestrales con tacticas letales.",
        "bonus": {"ataque": 1.10, "velocidad_naves": 1.05},
        "poder": "Emboscada: Primer ataque hace +30% dano."
    },
    # === Insectoides ===
    "colonia_insecto": {
        "nombre": "Colonia Insecto",
        "icono": "🐝",
        "raza": "insectoide",
        "descripcion": "La fuerza del enjambre. Numeros imbatibles.",
        "bonus": {"produccion": 1.15, "defensa": 1.05},
        "poder": "Enjambre: Duplica la produccion de recursos por 2h."
    },
    "enjambre_insecto": {
        "nombre": "Enjambre Insecto",
        "icono": "🦗",
        "raza": "insectoide",
        "descripcion": "Devastadores. Dejan un rastro de destruccion.",
        "bonus": {"ataque": 1.10, "velocidad_naves": 1.05},
        "poder": "Plaga: Reduce la produccion enemiga un 20% por 2h."
    }
}

# ================= FUNCIONES MATERIA OSCURA =================

def inicializar_db_materia_oscura(universo_id: int) -> dict:
    estructura = {"usuarios": {}}
    data = load_json(MATERIA_OSCURA_FILE, {}, universo_id=universo_id)
    if not data:
        save_json(MATERIA_OSCURA_FILE, estructura, universo_id=universo_id)
        return estructura
    return data

def obtener_materia_oscura(user_id: int, universo_id: int = None) -> int:
    if universo_id is None:
        universo_id = get_current_universo()
    data = inicializar_db_materia_oscura(universo_id)
    return data["usuarios"].get(str(user_id), {}).get("cantidad", 0)

def guardar_materia_oscura(user_id: int, cantidad: int, universo_id: int = None) -> bool:
    if universo_id is None:
        universo_id = get_current_universo()
    data = inicializar_db_materia_oscura(universo_id)
    if str(user_id) not in data["usuarios"]:
        data["usuarios"][str(user_id)] = {}
    data["usuarios"][str(user_id)]["cantidad"] = max(0, cantidad)
    return save_json(MATERIA_OSCURA_FILE, data, universo_id=universo_id)

def sumar_materia_oscura(user_id: int, cantidad: int, universo_id: int = None) -> int:
    actual = obtener_materia_oscura(user_id, universo_id)
    nuevo = actual + cantidad
    guardar_materia_oscura(user_id, nuevo, universo_id)
    return nuevo

# ================= FUNCIONES NXT-20 (INTEGRACION CON RECURSOS) =================

def obtener_saldo_nxt20(user_id: int, universo_id: int = None) -> int:
    try:
        from recursos import obtener_recursos_usuario
        recursos = obtener_recursos_usuario(user_id, universo_id)
        return recursos.get("nxt20", 0)
    except Exception as e:
        logger.error(f"Error obteniendo NXT-20: {e}")
        return 0

def gastar_nxt20(user_id: int, cantidad: int, universo_id: int = None) -> bool:
    try:
        from recursos import obtener_recursos_usuario, guardar_recursos_usuario
        recursos = obtener_recursos_usuario(user_id, universo_id)
        if recursos.get("nxt20", 0) >= cantidad:
            recursos["nxt20"] -= cantidad
            guardar_recursos_usuario(user_id, recursos, universo_id)
            return True
        return False
    except Exception as e:
        logger.error(f"Error gastando NXT-20: {e}")
        return False

# ================= FUNCIONES RAZAS =================

def inicializar_db_razas(universo_id: int) -> dict:
    estructura = {"usuarios": {}}
    data = load_json(RAZAS_FILE, {}, universo_id=universo_id)
    if not data:
        save_json(RAZAS_FILE, estructura, universo_id=universo_id)
        return estructura
    return data

def obtener_raza_usuario(user_id: int, universo_id: int = None) -> str:
    if universo_id is None:
        universo_id = get_current_universo()
    data = inicializar_db_razas(universo_id)
    return data["usuarios"].get(str(user_id), {}).get("raza")

def guardar_raza_usuario(user_id: int, raza: str, universo_id: int = None) -> bool:
    if universo_id is None:
        universo_id = get_current_universo()
    data = inicializar_db_razas(universo_id)
    if str(user_id) not in data["usuarios"]:
        data["usuarios"][str(user_id)] = {}
    data["usuarios"][str(user_id)]["raza"] = raza
    return save_json(RAZAS_FILE, data, universo_id=universo_id)

def ha_seleccionado_raza(user_id: int, universo_id: int = None) -> bool:
    return obtener_raza_usuario(user_id, universo_id) is not None

# ================= FUNCIONES FACCIONES =================

def inicializar_db_facciones(universo_id: int) -> dict:
    estructura = {"usuarios": {}}
    data = load_json(FACCIONES_FILE, {}, universo_id=universo_id)
    if not data:
        save_json(FACCIONES_FILE, estructura, universo_id=universo_id)
        return estructura
    return data

def obtener_faccion_usuario(user_id: int, universo_id: int = None) -> str:
    if universo_id is None:
        universo_id = get_current_universo()
    data = inicializar_db_facciones(universo_id)
    return data["usuarios"].get(str(user_id), {}).get("faccion")

def guardar_faccion_usuario(user_id: int, faccion: str, universo_id: int = None) -> bool:
    if universo_id is None:
        universo_id = get_current_universo()
    data = inicializar_db_facciones(universo_id)
    if str(user_id) not in data["usuarios"]:
        data["usuarios"][str(user_id)] = {}
    data["usuarios"][str(user_id)]["faccion"] = faccion
    return save_json(FACCIONES_FILE, data, universo_id=universo_id)

def ha_seleccionado_faccion(user_id: int, universo_id: int = None) -> bool:
    return obtener_faccion_usuario(user_id, universo_id) is not None

# ================= FUNCIONES DE VERIFICACION =================

def tiene_raza_seleccionada(user_id: int, universo_id: int = None) -> bool:
    return obtener_raza_usuario(user_id, universo_id) is not None

def tiene_faccion_seleccionada(user_id: int, universo_id: int = None) -> bool:
    return obtener_faccion_usuario(user_id, universo_id) is not None

def primera_seleccion_gratis(user_id: int, tipo: str, universo_id: int = None) -> bool:
    """Verifica si el usuario puede seleccionar gratis (primera vez)"""
    if tipo == "raza":
        return not tiene_raza_seleccionada(user_id, universo_id)
    else:  # faccion
        return not tiene_faccion_seleccionada(user_id, universo_id)

# ================= FUNCIONES DE BONUS (NUEVAS) =================

def obtener_factor_produccion(user_id: int, universo_id: int = None) -> float:
    """
    🌍 Obtiene el factor de produccion de la raza/faccion (si existe)
    Retorna 1.0 si no hay bonus.
    """
    raza_nombre = obtener_raza_usuario(user_id, universo_id)
    if not raza_nombre or raza_nombre not in RAZAS:
        return 1.0
    
    raza_data = RAZAS[raza_nombre]
    factor = raza_data.get("bonus", {}).get("produccion", 1.0)
    # Aplicar malus de produccion si existe
    factor *= raza_data.get("malus", {}).get("produccion", 1.0)
    
    faccion_nombre = obtener_faccion_usuario(user_id, universo_id)
    if faccion_nombre and faccion_nombre in FACCIONES:
        factor *= FACCIONES[faccion_nombre].get("bonus", {}).get("produccion", 1.0)
    
    return factor

def obtener_factor_ataque(user_id: int, universo_id: int = None) -> float:
    """
    🌍 Obtiene el factor de ataque de la raza/faccion (si existe)
    Retorna 1.0 si no hay bonus.
    """
    raza_nombre = obtener_raza_usuario(user_id, universo_id)
    if not raza_nombre or raza_nombre not in RAZAS:
        return 1.0
    
    raza_data = RAZAS[raza_nombre]
    factor = raza_data.get("bonus", {}).get("ataque", 1.0)
    factor *= raza_data.get("malus", {}).get("ataque", 1.0)
    
    faccion_nombre = obtener_faccion_usuario(user_id, universo_id)
    if faccion_nombre and faccion_nombre in FACCIONES:
        factor *= FACCIONES[faccion_nombre].get("bonus", {}).get("ataque", 1.0)
    
    return factor

def obtener_factor_defensa(user_id: int, universo_id: int = None) -> float:
    """
    🌍 Obtiene el factor de defensa de la raza/faccion (si existe)
    Retorna 1.0 si no hay bonus.
    """
    raza_nombre = obtener_raza_usuario(user_id, universo_id)
    if not raza_nombre or raza_nombre not in RAZAS:
        return 1.0
    
    raza_data = RAZAS[raza_nombre]
    factor = raza_data.get("bonus", {}).get("defensa", 1.0)
    factor *= raza_data.get("malus", {}).get("defensa", 1.0)
    
    faccion_nombre = obtener_faccion_usuario(user_id, universo_id)
    if faccion_nombre and faccion_nombre in FACCIONES:
        factor *= FACCIONES[faccion_nombre].get("bonus", {}).get("defensa", 1.0)
    
    return factor

def obtener_factor_investigacion(user_id: int, universo_id: int = None) -> float:
    """
    🌍 Obtiene el factor de investigacion de la raza/faccion (si existe)
    Retorna 1.0 si no hay bonus.
    """
    raza_nombre = obtener_raza_usuario(user_id, universo_id)
    if not raza_nombre or raza_nombre not in RAZAS:
        return 1.0
    
    raza_data = RAZAS[raza_nombre]
    factor = raza_data.get("bonus", {}).get("investigacion", 1.0)
    factor *= raza_data.get("malus", {}).get("investigacion", 1.0)
    
    faccion_nombre = obtener_faccion_usuario(user_id, universo_id)
    if faccion_nombre and faccion_nombre in FACCIONES:
        factor *= FACCIONES[faccion_nombre].get("bonus", {}).get("investigacion", 1.0)
    
    return factor

def obtener_factor_velocidad(user_id: int, universo_id: int = None) -> float:
    """
    🌍 Obtiene el factor de velocidad de naves de la raza/faccion (si existe)
    Retorna 1.0 si no hay bonus.
    """
    raza_nombre = obtener_raza_usuario(user_id, universo_id)
    if not raza_nombre or raza_nombre not in RAZAS:
        return 1.0
    
    raza_data = RAZAS[raza_nombre]
    factor = raza_data.get("bonus", {}).get("velocidad_naves", 1.0)
    factor *= raza_data.get("malus", {}).get("velocidad_naves", 1.0)
    
    faccion_nombre = obtener_faccion_usuario(user_id, universo_id)
    if faccion_nombre and faccion_nombre in FACCIONES:
        factor *= FACCIONES[faccion_nombre].get("bonus", {}).get("velocidad_naves", 1.0)
    
    return factor

def obtener_factor_escudo(user_id: int, universo_id: int = None) -> float:
    """
    🌍 Obtiene el factor de escudo de la raza/faccion (si existe)
    Retorna 1.0 si no hay bonus.
    """
    raza_nombre = obtener_raza_usuario(user_id, universo_id)
    if not raza_nombre or raza_nombre not in RAZAS:
        return 1.0
    
    raza_data = RAZAS[raza_nombre]
    factor = raza_data.get("bonus", {}).get("escudo", 1.0)
    factor *= raza_data.get("malus", {}).get("escudo", 1.0)
    
    faccion_nombre = obtener_faccion_usuario(user_id, universo_id)
    if faccion_nombre and faccion_nombre in FACCIONES:
        factor *= FACCIONES[faccion_nombre].get("bonus", {}).get("escudo", 1.0)
    
    return factor

def obtener_bonificaciones_completas(user_id: int, universo_id: int = None) -> dict:
    """
    🌍 Obtiene TODAS las bonificaciones de la raza/faccion en un diccionario
    """
    return {
        "produccion": obtener_factor_produccion(user_id, universo_id),
        "ataque": obtener_factor_ataque(user_id, universo_id),
        "defensa": obtener_factor_defensa(user_id, universo_id),
        "investigacion": obtener_factor_investigacion(user_id, universo_id),
        "velocidad_naves": obtener_factor_velocidad(user_id, universo_id),
        "escudo": obtener_factor_escudo(user_id, universo_id),
        "ahorro_costes": 1.0  # Por defecto, se aplica desde las facciones
    }

# ================= FUNCIONES DE VERIFICACION DE PAGO (MEJORADAS) =================

def cobrar_cambio(user_id: int, tipo: str, metodo: str, universo_id: int = None) -> tuple:
    """
    Cobra el cambio usando el metodo especificado ('materia_oscura' o 'nxt20').
    Retorna (exito, mensaje).
    """
    if tipo == "raza":
        # Verificar si ya tiene raza seleccionada
        if not tiene_raza_seleccionada(user_id, universo_id):
            return False, "❌ No tienes raza seleccionada. La primera seleccion es GRATIS."
        costo_mo = COSTO_CAMBIO_RAZA_MO
        costo_nxt = COSTO_CAMBIO_RAZA_NXT
        nombre = "raza"
    else:
        # Verificar si ya tiene faccion seleccionada
        if not tiene_faccion_seleccionada(user_id, universo_id):
            return False, "❌ No tienes faccion seleccionada. La primera seleccion es GRATIS."
        costo_mo = COSTO_CAMBIO_FACCION_MO
        costo_nxt = COSTO_CAMBIO_FACCION_NXT
        nombre = "faccion"

    if metodo == "materia_oscura":
        mo_actual = obtener_materia_oscura(user_id, universo_id)
        if mo_actual >= costo_mo:
            guardar_materia_oscura(user_id, mo_actual - costo_mo, universo_id)
            return True, f"✅ Pagaste {costo_mo} de Materia Oscura para cambiar de {nombre}."
        else:
            faltante = costo_mo - mo_actual
            return False, (
                f"❌ No tienes suficiente Materia Oscura.\n\n"
                f"🌑 Tienes: {mo_actual}\n"
                f"🌑 Necesitas: {costo_mo}\n"
                f"💡 Te faltan: {faltante} MO"
            )
    elif metodo == "nxt20":
        nxt_actual = obtener_saldo_nxt20(user_id, universo_id)
        if nxt_actual >= costo_nxt:
            if gastar_nxt20(user_id, costo_nxt, universo_id):
                return True, f"✅ Pagaste {costo_nxt} de NXT-20 para cambiar de {nombre}."
            else:
                return False, "❌ Error al procesar el pago con NXT-20."
        else:
            faltante = costo_nxt - nxt_actual
            return False, (
                f"❌ No tienes suficiente NXT-20.\n\n"
                f"🪙 Tienes: {nxt_actual}\n"
                f"🪙 Necesitas: {costo_nxt}\n"
                f"💡 Te faltan: {faltante} NXT-20"
            )
    else:
        return False, "❌ Metodo de pago no valido."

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
            logger.warning("⚠️ [razas_facciones] Query expirado, ignorando answer()")
            return False
        elif "already answered" in s.lower() or "query is already" in s.lower():
            logger.debug("ℹ️ [razas_facciones] Query ya respondido, ignorando answer()")
            return False
        else:
            logger.error(f"❌ [razas_facciones] Error al responder query: {e}")
            return False
    except Exception as e:
        logger.error(f"❌ [razas_facciones] Error inesperado al responder query: {e}")
        return False


async def enviar_error_razas(update: Update, context: ContextTypes.DEFAULT_TYPE, mensaje: str, callback_volver: str = "menu_principal"):
    """🔒 FIX: helper para enviar errores usando enviar_menu_con_foto
    (antes se usaba query.edit_message_text sobre mensajes con foto → crash)."""
    keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data=callback_volver)]]
    try:
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/razas.jpg")
    except Exception as e:
        logger.error(f"❌ [razas_facciones] Error enviando mensaje de error: {e}")


async def enviar_error_facciones(update: Update, context: ContextTypes.DEFAULT_TYPE, mensaje: str, callback_volver: str = "menu_principal"):
    """🔒 FIX: helper para errores de facciones con imagen facciones.jpg."""
    keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data=callback_volver)]]
    try:
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/facciones.jpg")
    except Exception as e:
        logger.error(f"❌ [razas_facciones] Error enviando mensaje de error: {e}")


# ================= HANDLERS RAZAS =================

@requiere_login
async def menu_razas(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id')
    if not universo_id:
        # 🔒 FIX: usar enviar_menu_con_foto
        await enviar_error_razas(update, context, "❌ No se pudo determinar el universo.", "menu_principal")
        return
    old_universo = get_current_universo()
    set_current_universo(universo_id)
    try:
        raza_actual = obtener_raza_usuario(user_id, universo_id)
        ya_tiene_raza = raza_actual is not None
        mensaje = "🌀 ──────────────── 🌀\n🌍 <b>SISTEMA DE RAZAS</b>\n🌀 ──────────────── 🌀\n\n"
        if not ya_tiene_raza:
            mensaje += "🎉 <b>¡PRIMERA SELECCION GRATIS!</b>\nElige tu raza. Esta decision es <b>permanente</b> (a menos que pagues por cambiarla).\n\n"
        else:
            raza_data = RAZAS.get(raza_actual, {})
            mensaje += f"✅ <b>Tu raza actual:</b> {raza_data.get('icono', '')} {raza_data.get('nombre', 'Desconocida')}\n"
            mensaje += f"🌑 <b>Materia Oscura:</b> {obtener_materia_oscura(user_id, universo_id)}\n"
            mensaje += f"🪙 <b>NXT-20:</b> {obtener_saldo_nxt20(user_id, universo_id)}\n\n"
            mensaje += f"⚠️ <b>Cambiar de raza cuesta:</b>\n"
            mensaje += f"   • {COSTO_CAMBIO_RAZA_MO} de Materia Oscura\n"
            mensaje += f"   • O {COSTO_CAMBIO_RAZA_NXT} de NXT-20 (si no tienes MO)\n\n"
        mensaje += "<b>RAZAS DISPONIBLES:</b>\n\n"
        mensaje += f"🌀 ──────────────── 🌀"
        keyboard = []
        for key, data in RAZAS.items():
            nombre = data['nombre']
            icono = data['icono']
            estado = " ✅ (Actual)" if key == raza_actual else ""
            texto_boton = f"{icono} {nombre}{estado}"
            keyboard.append([InlineKeyboardButton(texto_boton, callback_data=f"raza_ver_{key}")])
        keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal")])
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/razas.jpg")
    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()

@requiere_login
async def ver_raza_detalle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    user_id = query.from_user.id
    raza_key = query.data.replace("raza_ver_", "")
    universo_id = get_current_universo() or context.user_data.get('universo_id')
    if not universo_id:
        # 🔒 FIX
        await enviar_error_razas(update, context, "❌ No se pudo determinar el universo.", "menu_razas")
        return
    old_universo = get_current_universo()
    set_current_universo(universo_id)
    try:
        raza_data = RAZAS.get(raza_key)
        if not raza_data:
            # 🔒 FIX
            await enviar_error_razas(update, context, "❌ Raza no encontrada.", "menu_razas")
            return
        raza_actual = obtener_raza_usuario(user_id, universo_id)
        ya_seleccionada = (raza_actual == raza_key)
        tiene_raza = raza_actual is not None
        mensaje = f"{raza_data['icono']} <b>{raza_data['nombre']}</b>\n<i>{raza_data['descripcion']}</i>\n\n"
        mensaje += "🔹 <b>BONIFICACIONES:</b>\n"
        for key, value in raza_data.get("bonus", {}).items():
            if value > 1:
                mensaje += f"   ✅ {key.capitalize()}: +{int((value - 1) * 100)}%\n"
        for key, value in raza_data.get("malus", {}).items():
            if value < 1:
                mensaje += f"   ❌ {key.capitalize()}: {int((value - 1) * 100)}% (penalizacion)\n"
        mensaje += "\n🔹 <b>FACCIONES DISPONIBLES:</b>\n"
        facciones_disponibles = [f for f in FACCIONES.values() if f['raza'] == raza_key]
        for f in facciones_disponibles:
            mensaje += f"   {f['icono']} {f['nombre']}: {f['descripcion'][:40]}...\n"
        mensaje += f"\n🌀 ──────────────── 🌀"
        keyboard = []
        if not ya_seleccionada:
            if not tiene_raza:
                keyboard.append([InlineKeyboardButton("🎉 SELECCIONAR GRATIS", callback_data=f"raza_seleccionar_{raza_key}")])
            else:
                mo_actual = obtener_materia_oscura(user_id, universo_id)
                nxt_actual = obtener_saldo_nxt20(user_id, universo_id)
                if mo_actual >= COSTO_CAMBIO_RAZA_MO:
                    keyboard.append([InlineKeyboardButton(f"🔄 CAMBIAR ({COSTO_CAMBIO_RAZA_MO} MO)", callback_data=f"raza_cambiar_mo_{raza_key}")])
                elif nxt_actual >= COSTO_CAMBIO_RAZA_NXT:
                    keyboard.append([InlineKeyboardButton(f"🔄 CAMBIAR ({COSTO_CAMBIO_RAZA_NXT} NXT)", callback_data=f"raza_confirmar_nxt_{raza_key}")])
                else:
                    keyboard.append([InlineKeyboardButton("❌ SIN RECURSOS SUFICIENTES", callback_data="noop")])
        else:
            keyboard.append([InlineKeyboardButton("✅ RAZA ACTUAL", callback_data="noop")])
        keyboard.append([InlineKeyboardButton("◀️ VOLVER A RAZAS", callback_data="menu_razas")])
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=f"themas/raza_{raza_key}.jpg")
    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()

@requiere_login
async def seleccionar_raza(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    user_id = query.from_user.id
    raza_key = query.data.replace("raza_seleccionar_", "")
    universo_id = get_current_universo() or context.user_data.get('universo_id')
    if not universo_id:
        # 🔒 FIX
        await enviar_error_razas(update, context, "❌ No se pudo determinar el universo.", "menu_razas")
        return
    old_universo = get_current_universo()
    set_current_universo(universo_id)
    try:
        raza_data = RAZAS.get(raza_key)
        if not raza_data:
            # 🔒 FIX
            await enviar_error_razas(update, context, "❌ Raza no encontrada.", "menu_razas")
            return
        if obtener_raza_usuario(user_id, universo_id) is not None:
            mensaje = "❌ Ya tienes una raza seleccionada.\nUsa la opcion de cambio (con coste) si quieres cambiar."
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_razas")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=f"themas/raza_{raza_key}.jpg")
            return
        if guardar_raza_usuario(user_id, raza_key, universo_id):
            logger.info(f"✅ Usuario {user_id} selecciono la raza {raza_key} GRATIS en universo {universo_id}")
            mensaje = f"🎉 <b>¡RAZA SELECCIONADA GRATIS!</b>\n\n{raza_data['icono']} <b>{raza_data['nombre']}</b>\nTu imperio ahora seguira este camino. ¡Buena suerte, comandante! 🚀"
            keyboard = [[InlineKeyboardButton("🏠 IR AL MENU", callback_data="menu_principal")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=f"themas/raza_{raza_key}.jpg")
        else:
            # 🔒 FIX
            await enviar_error_razas(update, context, "❌ Error al guardar la raza.", "menu_razas")
    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()

@requiere_login
async def cambiar_raza_mo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    user_id = query.from_user.id
    raza_key = query.data.replace("raza_cambiar_mo_", "")
    universo_id = get_current_universo() or context.user_data.get('universo_id')
    if not universo_id:
        # 🔒 FIX
        await enviar_error_razas(update, context, "❌ No se pudo determinar el universo.", "menu_razas")
        return
    old_universo = get_current_universo()
    set_current_universo(universo_id)
    try:
        raza_data = RAZAS.get(raza_key)
        if not raza_data:
            # 🔒 FIX
            await enviar_error_razas(update, context, "❌ Raza no encontrada.", "menu_razas")
            return
        exito, mensaje = cobrar_cambio(user_id, "raza", "materia_oscura", universo_id)
        if not exito:
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data=f"raza_ver_{raza_key}")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=f"themas/raza_{raza_key}.jpg")
            return
        if guardar_raza_usuario(user_id, raza_key, universo_id):
            logger.info(f"✅ Usuario {user_id} cambio a la raza {raza_key} en universo {universo_id} (pago con MO)")
            mensaje_final = f"✅ <b>¡RAZA CAMBIADA!</b>\n\n{raza_data['icono']} <b>{raza_data['nombre']}</b>\n{mensaje}\n\n¡Que tu nueva raza te guie hacia la victoria! 🚀"
            keyboard = [[InlineKeyboardButton("🏠 IR AL MENU", callback_data="menu_principal")]]
            await enviar_menu_con_foto(update, mensaje_final, keyboard, "HTML", imagen=f"themas/raza_{raza_key}.jpg")
        else:
            logger.error(f"❌ Error guardando raza {raza_key} para usuario {user_id} despues de cobrar")
            mensaje_error = "❌ Error al guardar la raza. Contacta con un administrador."
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_razas")]]
            await enviar_menu_con_foto(update, mensaje_error, keyboard, "HTML", imagen=f"themas/raza_{raza_key}.jpg")
    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()

@requiere_login
async def confirmar_cambio_raza_nxt(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    user_id = query.from_user.id
    raza_key = query.data.replace("raza_confirmar_nxt_", "")
    universo_id = get_current_universo() or context.user_data.get('universo_id')
    if not universo_id:
        # 🔒 FIX
        await enviar_error_razas(update, context, "❌ No se pudo determinar el universo.", "menu_razas")
        return
    old_universo = get_current_universo()
    set_current_universo(universo_id)
    try:
        raza_data = RAZAS.get(raza_key)
        if not raza_data:
            # 🔒 FIX
            await enviar_error_razas(update, context, "❌ Raza no encontrada.", "menu_razas")
            return
        nxt_actual = obtener_saldo_nxt20(user_id, universo_id)
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"⚠️ <b>CONFIRMACION DE PAGO CON NXT-20</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"Vas a cambiar a la raza <b>{raza_data['nombre']}</b>.\n"
            f"Coste: <b>{COSTO_CAMBIO_RAZA_NXT} NXT-20</b>\n"
            f"Saldo actual: <b>{nxt_actual} NXT-20</b>\n\n"
            f"¿Estas seguro de que deseas gastar {COSTO_CAMBIO_RAZA_NXT} NXT-20 para cambiar de raza?\n\n"
            f"<i>Esta accion es irreversible.</i>\n\n"
            f"🌀 ──────────────── 🌀"
        )
        keyboard = [
            [InlineKeyboardButton("✅ SÍ, PAGAR CON NXT-20", callback_data=f"raza_cambiar_nxt_{raza_key}")],
            [InlineKeyboardButton("❌ CANCELAR", callback_data=f"raza_ver_{raza_key}")]
        ]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=f"themas/raza_{raza_key}.jpg")
    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()

@requiere_login
async def cambiar_raza_nxt(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    user_id = query.from_user.id
    raza_key = query.data.replace("raza_cambiar_nxt_", "")
    universo_id = get_current_universo() or context.user_data.get('universo_id')
    if not universo_id:
        # 🔒 FIX
        await enviar_error_razas(update, context, "❌ No se pudo determinar el universo.", "menu_razas")
        return
    old_universo = get_current_universo()
    set_current_universo(universo_id)
    try:
        raza_data = RAZAS.get(raza_key)
        if not raza_data:
            # 🔒 FIX
            await enviar_error_razas(update, context, "❌ Raza no encontrada.", "menu_razas")
            return
        exito, mensaje = cobrar_cambio(user_id, "raza", "nxt20", universo_id)
        if not exito:
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data=f"raza_ver_{raza_key}")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=f"themas/raza_{raza_key}.jpg")
            return
        if guardar_raza_usuario(user_id, raza_key, universo_id):
            logger.info(f"✅ Usuario {user_id} cambio a la raza {raza_key} en universo {universo_id} (pago con NXT-20)")
            mensaje_final = f"✅ <b>¡RAZA CAMBIADA!</b>\n\n{raza_data['icono']} <b>{raza_data['nombre']}</b>\n{mensaje}\n\n¡Que tu nueva raza te guie hacia la victoria! 🚀"
            keyboard = [[InlineKeyboardButton("🏠 IR AL MENU", callback_data="menu_principal")]]
            await enviar_menu_con_foto(update, mensaje_final, keyboard, "HTML", imagen=f"themas/raza_{raza_key}.jpg")
        else:
            logger.error(f"❌ Error guardando raza {raza_key} para usuario {user_id} despues de cobrar")
            mensaje_error = "❌ Error al guardar la raza. Contacta con un administrador."
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_razas")]]
            await enviar_menu_con_foto(update, mensaje_error, keyboard, "HTML", imagen=f"themas/raza_{raza_key}.jpg")
    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()

# ================= HANDLERS FACCIONES =================

@requiere_login
async def menu_facciones(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id')
    if not universo_id:
        # 🔒 FIX
        await enviar_error_facciones(update, context, "❌ No se pudo determinar el universo.", "menu_principal")
        return
    old_universo = get_current_universo()
    set_current_universo(universo_id)
    try:
        raza_actual = obtener_raza_usuario(user_id, universo_id)
        faccion_actual = obtener_faccion_usuario(user_id, universo_id)
        if not raza_actual:
            mensaje = "❌ <b>Debes seleccionar una raza primero.</b>\n\nVe al menu de Razas para elegir una."
            keyboard = [
                [InlineKeyboardButton("🌍 VER RAZAS", callback_data="menu_razas")],
                [InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal")]
            ]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/facciones.jpg")
            return
        mensaje = "🌀 ──────────────── 🌀\n⚔️ <b>SISTEMA DE FACCIONES</b>\n🌀 ──────────────── 🌀\n\n"
        raza_data = RAZAS.get(raza_actual, {})
        mensaje += f"🔹 <b>Tu raza:</b> {raza_data.get('icono', '')} {raza_data.get('nombre', 'Desconocida')}\n"
        mensaje += f"🌑 <b>Materia Oscura:</b> {obtener_materia_oscura(user_id, universo_id)}\n"
        mensaje += f"🪙 <b>NXT-20:</b> {obtener_saldo_nxt20(user_id, universo_id)}\n\n"
        if faccion_actual:
            faccion_data = FACCIONES.get(faccion_actual, {})
            mensaje += f"✅ <b>Tu faccion actual:</b> {faccion_data.get('icono', '')} {faccion_data.get('nombre', 'Desconocida')}\n\n"
        else:
            mensaje += "⚠️ <b>No tienes faccion seleccionada.</b> (Seleccionar faccion es GRATIS)\n\n"
        mensaje += f"⚠️ <b>Cambiar de faccion cuesta:</b>\n   • {COSTO_CAMBIO_FACCION_MO} de Materia Oscura\n   • O {COSTO_CAMBIO_FACCION_NXT} de NXT-20 (si no tienes MO)\n\n"
        mensaje += "🔹 <b>FACCIONES DISPONIBLES para tu raza:</b>\n\n"
        mensaje += f"🌀 ──────────────── 🌀"
        keyboard = []
        for key, data in FACCIONES.items():
            if data['raza'] == raza_actual:
                nombre = data['nombre']
                icono = data['icono']
                estado = " ✅ (Actual)" if key == faccion_actual else ""
                texto_boton = f"{icono} {nombre}{estado}"
                keyboard.append([InlineKeyboardButton(texto_boton, callback_data=f"faccion_ver_{key}")])
        keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal")])
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/facciones.jpg")
    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()

@requiere_login
async def ver_faccion_detalle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    user_id = query.from_user.id
    faccion_key = query.data.replace("faccion_ver_", "")
    universo_id = get_current_universo() or context.user_data.get('universo_id')
    if not universo_id:
        # 🔒 FIX
        await enviar_error_facciones(update, context, "❌ No se pudo determinar el universo.", "menu_facciones")
        return
    old_universo = get_current_universo()
    set_current_universo(universo_id)
    try:
        faccion_data = FACCIONES.get(faccion_key)
        if not faccion_data:
            # 🔒 FIX
            await enviar_error_facciones(update, context, "❌ Faccion no encontrada.", "menu_facciones")
            return
        faccion_actual = obtener_faccion_usuario(user_id, universo_id)
        ya_seleccionada = (faccion_actual == faccion_key)
        mensaje = f"{faccion_data['icono']} <b>{faccion_data['nombre']}</b>\n<i>{faccion_data['descripcion']}</i>\n\n"
        mensaje += "🔹 <b>BONIFICACIONES:</b>\n"
        for key, value in faccion_data.get("bonus", {}).items():
            if value > 1:
                mensaje += f"   ✅ {key.capitalize()}: +{int((value - 1) * 100)}%\n"
            else:
                mensaje += f"   ✅ {key.capitalize()}: {int((1 - value) * 100)}% de ahorro\n"
        mensaje += f"\n🔹 <b>PODER ESPECIAL:</b>\n   ⚡ {faccion_data.get('poder', 'No disponible')}\n"
        mensaje += f"\n🌀 ──────────────── 🌀"
        keyboard = []
        if not ya_seleccionada:
            if faccion_actual is None:
                keyboard.append([InlineKeyboardButton("🎉 SELECCIONAR GRATIS", callback_data=f"faccion_seleccionar_{faccion_key}")])
            else:
                mo_actual = obtener_materia_oscura(user_id, universo_id)
                nxt_actual = obtener_saldo_nxt20(user_id, universo_id)
                if mo_actual >= COSTO_CAMBIO_FACCION_MO:
                    keyboard.append([InlineKeyboardButton(f"🔄 CAMBIAR ({COSTO_CAMBIO_FACCION_MO} MO)", callback_data=f"faccion_cambiar_mo_{faccion_key}")])
                elif nxt_actual >= COSTO_CAMBIO_FACCION_NXT:
                    keyboard.append([InlineKeyboardButton(f"🔄 CAMBIAR ({COSTO_CAMBIO_FACCION_NXT} NXT)", callback_data=f"faccion_confirmar_nxt_{faccion_key}")])
                else:
                    keyboard.append([InlineKeyboardButton("❌ SIN RECURSOS SUFICIENTES", callback_data="noop")])
        else:
            keyboard.append([InlineKeyboardButton("✅ FACCION ACTUAL", callback_data="noop")])
        keyboard.append([InlineKeyboardButton("◀️ VOLVER A FACCIONES", callback_data="menu_facciones")])
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=f"themas/faccion_{faccion_key}.jpg")
    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()

@requiere_login
async def seleccionar_faccion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    user_id = query.from_user.id
    faccion_key = query.data.replace("faccion_seleccionar_", "")
    universo_id = get_current_universo() or context.user_data.get('universo_id')
    if not universo_id:
        # 🔒 FIX
        await enviar_error_facciones(update, context, "❌ No se pudo determinar el universo.", "menu_facciones")
        return
    old_universo = get_current_universo()
    set_current_universo(universo_id)
    try:
        faccion_data = FACCIONES.get(faccion_key)
        if not faccion_data:
            # 🔒 FIX
            await enviar_error_facciones(update, context, "❌ Faccion no encontrada.", "menu_facciones")
            return
        if obtener_faccion_usuario(user_id, universo_id) is not None:
            mensaje = "❌ Ya tienes una faccion seleccionada.\nUsa la opcion de cambio (con coste) si quieres cambiar."
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_facciones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=f"themas/faccion_{faccion_key}.jpg")
            return
        if guardar_faccion_usuario(user_id, faccion_key, universo_id):
            logger.info(f"✅ Usuario {user_id} selecciono la faccion {faccion_key} GRATIS en universo {universo_id}")
            mensaje = f"🎉 <b>¡FACCION SELECCIONADA GRATIS!</b>\n\n{faccion_data['icono']} <b>{faccion_data['nombre']}</b>\n¡Tu faccion te ayudara a alcanzar la gloria! 🚀"
            keyboard = [[InlineKeyboardButton("🏠 IR AL MENU", callback_data="menu_principal")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=f"themas/faccion_{faccion_key}.jpg")
        else:
            # 🔒 FIX
            await enviar_error_facciones(update, context, "❌ Error al guardar la faccion.", "menu_facciones")
    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()

@requiere_login
async def cambiar_faccion_mo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    user_id = query.from_user.id
    faccion_key = query.data.replace("faccion_cambiar_mo_", "")
    universo_id = get_current_universo() or context.user_data.get('universo_id')
    if not universo_id:
        # 🔒 FIX
        await enviar_error_facciones(update, context, "❌ No se pudo determinar el universo.", "menu_facciones")
        return
    old_universo = get_current_universo()
    set_current_universo(universo_id)
    try:
        faccion_data = FACCIONES.get(faccion_key)
        if not faccion_data:
            # 🔒 FIX
            await enviar_error_facciones(update, context, "❌ Faccion no encontrada.", "menu_facciones")
            return
        exito, mensaje = cobrar_cambio(user_id, "faccion", "materia_oscura", universo_id)
        if not exito:
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data=f"faccion_ver_{faccion_key}")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=f"themas/faccion_{faccion_key}.jpg")
            return
        if guardar_faccion_usuario(user_id, faccion_key, universo_id):
            logger.info(f"✅ Usuario {user_id} cambio a la faccion {faccion_key} en universo {universo_id} (pago con MO)")
            mensaje_final = f"✅ <b>¡FACCION CAMBIADA!</b>\n\n{faccion_data['icono']} <b>{faccion_data['nombre']}</b>\n{mensaje}\n\n¡Que tu nueva faccion te guie hacia la victoria! 🚀"
            keyboard = [[InlineKeyboardButton("🏠 IR AL MENU", callback_data="menu_principal")]]
            await enviar_menu_con_foto(update, mensaje_final, keyboard, "HTML", imagen=f"themas/faccion_{faccion_key}.jpg")
        else:
            logger.error(f"❌ Error guardando faccion {faccion_key} para usuario {user_id} despues de cobrar")
            mensaje_error = "❌ Error al guardar la faccion. Contacta con un administrador."
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_facciones")]]
            await enviar_menu_con_foto(update, mensaje_error, keyboard, "HTML", imagen=f"themas/faccion_{faccion_key}.jpg")
    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()

@requiere_login
async def confirmar_cambio_faccion_nxt(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    user_id = query.from_user.id
    faccion_key = query.data.replace("faccion_confirmar_nxt_", "")
    universo_id = get_current_universo() or context.user_data.get('universo_id')
    if not universo_id:
        # 🔒 FIX
        await enviar_error_facciones(update, context, "❌ No se pudo determinar el universo.", "menu_facciones")
        return
    old_universo = get_current_universo()
    set_current_universo(universo_id)
    try:
        faccion_data = FACCIONES.get(faccion_key)
        if not faccion_data:
            # 🔒 FIX
            await enviar_error_facciones(update, context, "❌ Faccion no encontrada.", "menu_facciones")
            return
        nxt_actual = obtener_saldo_nxt20(user_id, universo_id)
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"⚠️ <b>CONFIRMACION DE PAGO CON NXT-20</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"Vas a cambiar a la faccion <b>{faccion_data['nombre']}</b>.\n"
            f"Coste: <b>{COSTO_CAMBIO_FACCION_NXT} NXT-20</b>\n"
            f"Saldo actual: <b>{nxt_actual} NXT-20</b>\n\n"
            f"¿Estas seguro de que deseas gastar {COSTO_CAMBIO_FACCION_NXT} NXT-20 para cambiar de faccion?\n\n"
            f"<i>Esta accion es irreversible.</i>\n\n"
            f"🌀 ──────────────── 🌀"
        )
        keyboard = [
            [InlineKeyboardButton("✅ SÍ, PAGAR CON NXT-20", callback_data=f"faccion_cambiar_nxt_{faccion_key}")],
            [InlineKeyboardButton("❌ CANCELAR", callback_data=f"faccion_ver_{faccion_key}")]
        ]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=f"themas/faccion_{faccion_key}.jpg")
    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()

@requiere_login
async def cambiar_faccion_nxt(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    user_id = query.from_user.id
    faccion_key = query.data.replace("faccion_cambiar_nxt_", "")
    universo_id = get_current_universo() or context.user_data.get('universo_id')
    if not universo_id:
        # 🔒 FIX
        await enviar_error_facciones(update, context, "❌ No se pudo determinar el universo.", "menu_facciones")
        return
    old_universo = get_current_universo()
    set_current_universo(universo_id)
    try:
        faccion_data = FACCIONES.get(faccion_key)
        if not faccion_data:
            # 🔒 FIX
            await enviar_error_facciones(update, context, "❌ Faccion no encontrada.", "menu_facciones")
            return
        exito, mensaje = cobrar_cambio(user_id, "faccion", "nxt20", universo_id)
        if not exito:
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data=f"faccion_ver_{faccion_key}")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=f"themas/faccion_{faccion_key}.jpg")
            return
        if guardar_faccion_usuario(user_id, faccion_key, universo_id):
            logger.info(f"✅ Usuario {user_id} cambio a la faccion {faccion_key} en universo {universo_id} (pago con NXT-20)")
            mensaje_final = f"✅ <b>¡FACCION CAMBIADA!</b>\n\n{faccion_data['icono']} <b>{faccion_data['nombre']}</b>\n{mensaje}\n\n¡Que tu nueva faccion te guie hacia la victoria! 🚀"
            keyboard = [[InlineKeyboardButton("🏠 IR AL MENU", callback_data="menu_principal")]]
            await enviar_menu_con_foto(update, mensaje_final, keyboard, "HTML", imagen=f"themas/faccion_{faccion_key}.jpg")
        else:
            logger.error(f"❌ Error guardando faccion {faccion_key} para usuario {user_id} despues de cobrar")
            mensaje_error = "❌ Error al guardar la faccion. Contacta con un administrador."
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_facciones")]]
            await enviar_menu_con_foto(update, mensaje_error, keyboard, "HTML", imagen=f"themas/faccion_{faccion_key}.jpg")
    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()

# ================= COMANDOS RAPIDOS =================

async def comando_raza(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    sesion = obtener_sesion(user_id)
    if not sesion:
        await update.message.reply_text("❌ Debes iniciar sesion primero. Usa /start.")
        return

    class FakeQuery:
        """🔒 FIX: FakeQuery con effective_user (para @requiere_login) y
        answer() que acepta text/show_alert (para safe_answer)."""
        def __init__(self, message, from_user):
            self.message = message
            self.from_user = from_user
            self.effective_user = from_user   # 🔒 FIX
        async def answer(self, text=None, show_alert=False):   # 🔒 FIX
            pass
        async def edit_message_text(self, text, reply_markup=None, parse_mode=None):
            await self.message.reply_text(text, reply_markup=reply_markup, parse_mode=parse_mode)

    fake_query = FakeQuery(update.message, update.effective_user)
    # Pasar update con callback_query = fake_query
    update.callback_query = fake_query
    await menu_razas(update, context)

async def comando_faccion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    sesion = obtener_sesion(user_id)
    if not sesion:
        await update.message.reply_text("❌ Debes iniciar sesion primero. Usa /start.")
        return

    class FakeQuery:
        """🔒 FIX: FakeQuery con effective_user (para @requiere_login) y
        answer() que acepta text/show_alert (para safe_answer)."""
        def __init__(self, message, from_user):
            self.message = message
            self.from_user = from_user
            self.effective_user = from_user   # 🔒 FIX
        async def answer(self, text=None, show_alert=False):   # 🔒 FIX
            pass
        async def edit_message_text(self, text, reply_markup=None, parse_mode=None):
            await self.message.reply_text(text, reply_markup=reply_markup, parse_mode=parse_mode)

    fake_query = FakeQuery(update.message, update.effective_user)
    update.callback_query = fake_query
    await menu_facciones(update, context)

# ================= CALLBACK HANDLER PRINCIPAL =================

async def razas_facciones_callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # 🔒 FIX: validar callback_query antes de acceder a .data
    if not update.callback_query:
        return
    query = update.callback_query
    data = query.data
    if data == "menu_razas":
        await menu_razas(update, context)
    elif data == "menu_facciones":
        await menu_facciones(update, context)
    elif data.startswith("raza_ver_"):
        await ver_raza_detalle(update, context)
    elif data.startswith("raza_seleccionar_"):
        await seleccionar_raza(update, context)
    elif data.startswith("raza_cambiar_mo_"):
        await cambiar_raza_mo(update, context)
    elif data.startswith("raza_confirmar_nxt_"):
        await confirmar_cambio_raza_nxt(update, context)
    elif data.startswith("raza_cambiar_nxt_"):
        await cambiar_raza_nxt(update, context)
    elif data.startswith("faccion_ver_"):
        await ver_faccion_detalle(update, context)
    elif data.startswith("faccion_seleccionar_"):
        await seleccionar_faccion(update, context)
    elif data.startswith("faccion_cambiar_mo_"):
        await cambiar_faccion_mo(update, context)
    elif data.startswith("faccion_confirmar_nxt_"):
        await confirmar_cambio_faccion_nxt(update, context)
    elif data.startswith("faccion_cambiar_nxt_"):
        await cambiar_faccion_nxt(update, context)
    else:
        await safe_answer(query, "Opcion no valida", show_alert=True)

# ================= FUNCION PARA REGISTRAR HANDLERS =================

def registrar_handlers_razas_facciones(application):
    """Registra los handlers del sistema de razas y facciones."""
    application.add_handler(CallbackQueryHandler(razas_facciones_callback_handler, pattern='^menu_razas$|^menu_facciones$|^raza_|^faccion_'))
    application.add_handler(CommandHandler("raza", comando_raza))
    application.add_handler(CommandHandler("faccion", comando_faccion))

# ================= EXPORTAR =================

__all__ = [
    'menu_razas',
    'menu_facciones',
    'razas_facciones_callback_handler',
    'obtener_bonificaciones_completas',
    'obtener_factor_produccion',
    'obtener_factor_ataque',
    'obtener_factor_defensa',
    'obtener_factor_investigacion',
    'obtener_factor_velocidad',
    'obtener_factor_escudo',
    'comando_raza',
    'comando_faccion',
    'registrar_handlers_razas_facciones',
    'tiene_raza_seleccionada',
    'tiene_faccion_seleccionada',
    'primera_seleccion_gratis',
    'safe_answer',
]
