#!/usr/bin/env python3
# -*- coding: utf-8 -*-

# █████╗ ███████╗████████╗██████╗  ██████╗     ██╗ ██████╗
# ██╔══██╗██╔════╝╚══██╔══╝██╔══██╗██╔═══██╗    ██║██╔═══██╗
# ███████║███████╗   ██║   ██████╔╝██║   ██║    ██║██║   ██║
# ██╔══██║╚════██║   ██║   ██╔══██╗██║   ██║    ██║██║   ██║
# ██║  ██║███████║   ██║   ██║  ██║╚██████╔╝    ██║╚██████╔╝
# ╚═╝  ╚═╝╚══════╝   ╚═╝   ╚═╝  ╚═╝ ╚═════╝     ╚═╝ ╚═════╝

# 🚀 ASTRO.IO v2.5.11 🚀
# 🛡️ defensa.py - SISTEMA DE CONSTRUCCIÓN DE DEFENSAS CON COLAS EN TIEMPO REAL
# 🛠️ Incluye ADMINISTRACIÓN: Regalar defensas (con selección de universo y usuario)
# ✅ MULTI-UNIVERSO: Cada universo tiene sus propias defensas y colas
# ✅ MISIONES DIARIAS: actualiza progreso de "defensas_construidas"
# ✅ RAZAS Y FACCIONES: aplica bonificación de defensa y escudo
# ✅ 🌙 SOPORTE PARA LUNAS: defensas propias, construcción desde la luna, recursos de la luna
# ✅ EQUILIBRIO: costos de deuterio reducidos, tiempos ajustados
# ✅ RESTRICCIÓN: cúpulas no construibles en lunas (fiel a XNOVA clásico)
# ✅ ESTADÍSTICAS ACTUALIZADAS SEGÚN CAPTURAS FINALES
# ✅ REQUISITOS DE HANGAR Y DEPENDENCIAS DE DEFENSAS
# ✅ 🔥 NUEVO: funciones para cálculo de poder y utilidades para guerra
# 📸 MODIFICADO: Todos los menús ahora muestran imágenes personalizadas
# 📐 MODIFICADO: Separadores unificados a 20 caracteres
# 🆕 FIX: Cantidad personalizada con ConversationHandler (igual que flota.py)
# 🔥 FIX: comprar_defensa_handler usa _safe_edit_defensa (evita BadRequest sin texto)

import os
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, ConversationHandler, CallbackQueryHandler, CommandHandler, MessageHandler, filters

from log_config import setup_module_logger
logger = setup_module_logger(__name__)

from login import AuthSystem, requiere_login, requiere_admin
from database import load_json, save_json, set_current_universo, get_current_universo, clear_current_universo
from utils import abreviar_numero
from edificios import obtener_nivel

# ========== 🔮 IMPORTAR FUNCIÓN DE MENÚ CON FOTO ==========
from auth_system import enviar_menu_con_foto

# ========== 🔮 IMPORTAR OFICIALES ==========
from oficiales import (
    obtener_oficiales_usuario,
    calcular_bonificaciones_totales
)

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
    from razas_facciones import obtener_factor_defensa, obtener_factor_escudo
    RAZAS_FACCIONES_DISPONIBLE = True
except ImportError:
    RAZAS_FACCIONES_DISPONIBLE = False
    def obtener_factor_defensa(*args, **kwargs):
        return 1.0
    def obtener_factor_escudo(*args, **kwargs):
        return 1.0

# ========== 🌙 IMPORTAR LUNAS (para defensas y recursos de luna) ==========
try:
    from luna import (
        obtener_defensas_luna,
        guardar_defensas_luna,
        obtener_recursos_luna,
        guardar_recursos_luna,
        obtener_luna_por_id
    )
    LUNA_DISPONIBLE = True
except ImportError:
    LUNA_DISPONIBLE = False
    def obtener_defensas_luna(*args, **kwargs):
        return {}
    def guardar_defensas_luna(*args, **kwargs):
        return False
    def obtener_recursos_luna(*args, **kwargs):
        return {"metal": 0, "cristal": 0, "deuterio": 0}
    def guardar_recursos_luna(*args, **kwargs):
        return False
    def obtener_luna_por_id(*args, **kwargs):
        return None

# ================= CONSTANTES =================
MAX_COLA_SIZE = 3
USUARIOS_POR_PAGINA = 10

# Estados para ConversationHandler de ADMIN
SELECCIONAR_UNIVERSO_ADMIN, SELECCIONAR_USUARIO_ADMIN, INGRESAR_DEFENSA_ADMIN, INGRESAR_CANTIDAD_ADMIN, ESPERANDO_BUSQUEDA_ADMIN = range(5)

# 🆕 Estado para cantidad personalizada de defensas (igual patrón que flota.py)
ESPERANDO_CANTIDAD_PERSONALIZADA = 100

# ================= 🎨 FUNCIONES VISUALES =================

def barra_progreso_3c(actual: int, total: int) -> str:
    """📊 Barra de progreso de SOLO 3 caracteres [███]"""
    if total <= 0:
        return "[░░░]"
    porcentaje = min(1.0, actual / total)
    llenos = int(porcentaje * 3)
    return "[" + "█" * llenos + "░" * (3 - llenos) + "]"

def barra_progreso_larga(actual: int, total: int, longitud: int = 10) -> str:
    """📊 Barra de progreso larga [████████░░░░]"""
    if total <= 0:
        return "[" + "░" * longitud + "]"
    porcentaje = min(1.0, actual / total)
    llenos = int(porcentaje * longitud)
    return "[" + "█" * llenos + "░" * (longitud - llenos) + "]"

def formatear_tiempo_corto(segundos: int) -> str:
    """⏱️ Formatea tiempo en formato corto: 45s, 23m, 2h, 1h 30m"""
    if segundos < 60:
        return f"{segundos}s"
    elif segundos < 3600:
        minutos = segundos // 60
        return f"{minutos}m"
    else:
        horas = segundos // 3600
        minutos = (segundos % 3600) // 60
        if minutos == 0:
            return f"{horas}h"
        else:
            return f"{horas}h {minutos}m"

# ========== 🔒 HELPER: edición segura (foto O texto) — arregla bug defensa ==========
async def _safe_edit_defensa(query, text=None, **kwargs):
    """Edita mensaje sin fallar si tiene foto. Cae a edit_message_caption."""
    try:
        return await query.edit_message_text(text=text, **kwargs)
    except Exception as e:
        if "no text in the message to edit" in str(e).lower():
            cap_kwargs = {}
            for k in ("parse_mode", "reply_markup", "disable_notification"):
                if k in kwargs and kwargs[k] is not None:
                    cap_kwargs[k] = kwargs[k]
            return await query.edit_message_caption(caption=text, **cap_kwargs)
        raise

# ========== 🔮 FUNCION PARA OBTENER BONIFICACIÓN DEL INGENIERO ==========
def obtener_bonificacion_ingeniero(user_id: int, universo_id: int = None) -> float:
    """
    ⚙️ Obtiene el multiplicador de pérdidas de defensa del Ingeniero
    """
    if universo_id is None:
        universo_id = get_current_universo()

    oficiales_data = obtener_oficiales_usuario(user_id, universo_id)
    bonificaciones = calcular_bonificaciones_totales(oficiales_data)
    bonus = bonificaciones.get("defensa", 0)
    if bonus < 0:
        return 1.0 + (bonus / 100)
    return 1.0

# ========== 🌍 FUNCIONES DE FACTOR DE DEFENSA Y ESCUDO ==========
def obtener_factor_defensa_raza(user_id: int, universo_id: int = None) -> float:
    """
    🌍 Obtiene el factor de defensa de la raza/facción (si existe)
    Retorna 1.0 si no hay bonus de defensa.
    """
    if not RAZAS_FACCIONES_DISPONIBLE:
        return 1.0
    if universo_id is None:
        universo_id = get_current_universo()
    return obtener_factor_defensa(user_id, universo_id)

def obtener_factor_escudo_raza(user_id: int, universo_id: int = None) -> float:
    """
    🌍 Obtiene el factor de escudo de la raza/facción (si existe)
    Retorna 1.0 si no hay bonus de escudo.
    """
    if not RAZAS_FACCIONES_DISPONIBLE:
        return 1.0
    if universo_id is None:
        universo_id = get_current_universo()
    return obtener_factor_escudo(user_id, universo_id)

# ================= CONFIGURACIÓN DE DEFENSAS (ACTUALIZADA SEGÚN CAPTURAS) =================
CONFIG_DEFENSAS = {
    # ================= DEFENSAS LIGERAS =================
    "lanza_misiles": {
        "nombre": "Lanzamisiles",
        "tipo": "ligera",
        "icono": "🚀",
        "icono_corto": "🚀",
        "descripcion": "Defensa básica y económica. Ideal para protección inicial.",
        "costo": {"metal": 2000, "cristal": 0},
        "ataque": 80,
        "escudo": 20,
        "estructura": 2000,
        "tiempo_base": 30,
        "requisitos": {"hangar": 1}
    },
    "laser_ligero": {
        "nombre": "Láser",
        "tipo": "ligera",
        "icono": "🔫",
        "icono_corto": "🔫",
        "descripcion": "Cañón láser de baja potencia. Eficaz contra naves ligeras.",
        "costo": {"metal": 1500, "cristal": 500},
        "ataque": 100,
        "escudo": 25,
        "estructura": 2000,
        "tiempo_base": 45,
        "requisitos": {"hangar": 2}
    },
    "laser_pesado": {
        "nombre": "Láser Pesado",
        "tipo": "ligera",
        "icono": "🔫🔫",
        "icono_corto": "🔫🔫",
        "descripcion": "Cañón láser mejorado con mayor poder de penetración.",
        "costo": {"metal": 6000, "cristal": 2000},
        "ataque": 250,
        "escudo": 100,
        "estructura": 8000,
        "tiempo_base": 90,
        "requisitos": {"hangar": 4}
    },

    # ================= DEFENSAS MEDIAS =================
    "canion_ionico": {
        "nombre": "Cañón Iónico",
        "tipo": "media",
        "icono": "⚡",
        "icono_corto": "⚡",
        "descripcion": "Ataque de iones. Muy efectivo contra escudos enemigos.",
        "costo": {"metal": 2000, "cristal": 6000},
        "ataque": 150,
        "escudo": 500,
        "estructura": 8000,
        "tiempo_base": 180,
        "requisitos": {"hangar": 4}
    },
    "canion_gauss": {
        "nombre": "Cañón Gauss",
        "tipo": "media",
        "icono": "🧲",
        "icono_corto": "🧲",
        "descripcion": "Cañón electromagnético de alta penetración.",
        "costo": {"metal": 20000, "cristal": 15000, "deuterio": 1600},
        "ataque": 1100,
        "escudo": 200,
        "estructura": 35000,
        "tiempo_base": 300,
        "requisitos": {"hangar": 6}
    },

    # ================= DEFENSAS PESADAS =================
    "canion_plasma": {
        "nombre": "Cañón de Plasma",
        "tipo": "pesada",
        "icono": "☢️",
        "icono_corto": "☢️",
        "descripcion": "Defensa pesada de plasma. Devastadora contra naves medianas.",
        "costo": {"metal": 50000, "cristal": 50000, "deuterio": 24000},
        "ataque": 3000,
        "escudo": 300,
        "estructura": 100000,
        "tiempo_base": 600,
        "requisitos": {"hangar": 8}
    },
    "canion_lepton": {
        "nombre": "Cañón Lepton",
        "tipo": "pesada",
        "icono": "⚛️",
        "icono_corto": "⚛️",
        "descripcion": "Cañón de partículas cargadas. Destruye blindajes enemigos.",
        "costo": {"metal": 120000, "cristal": 90000, "deuterio": 32000},
        "ataque": 3500,
        "escudo": 1500,
        "estructura": 175000,
        "tiempo_base": 1200,
        "requisitos": {"hangar": 13}
    },
    "canion_fotonico": {
        "nombre": "Cañón Fotónico",
        "tipo": "pesada",
        "icono": "✨",
        "icono_corto": "✨",
        "descripcion": "Dispara fotones de alta energía a la velocidad de la luz. Defensa avanzada.",
        "costo": {"metal": 500000, "cristal": 400000, "deuterio": 160000},
        "ataque": 12000,
        "escudo": 8000,
        "estructura": 1200000,
        "tiempo_base": 2700,
        "requisitos": {"hangar": 15}
    },
    "canion_hidrogeno": {
        "nombre": "Cañón de Hidrógeno",
        "tipo": "pesada",
        "icono": "🔥",
        "icono_corto": "🔥",
        "descripcion": "Utiliza deuterio como proyectil. El arma defensiva más poderosa.",
        "costo": {"metal": 1000000, "cristal": 800000, "deuterio": 400000},
        "ataque": 80000,
        "escudo": 120000,
        "estructura": 7000000,
        "tiempo_base": 3600,
        "requisitos": {"hangar": 17}
    },

    # ================= DEFENSAS ADICIONALES =================
    "canion_neutronico": {
        "nombre": "Cañón Neutrónico",
        "tipo": "pesada",
        "icono": "🌌",
        "icono_corto": "🌌",
        "descripcion": "Dispara partículas neutrónicas que penetran cualquier escudo.",
        "costo": {"metal": 250000, "cristal": 200000, "deuterio": 80000},
        "ataque": 8000,
        "escudo": 600,
        "estructura": 600000,
        "tiempo_base": 1800,
        "requisitos": {"hangar": 14, "canion_plasma": 1}
    },
    "canion_gravitacional": {
        "nombre": "Cañón Gravitacional",
        "tipo": "pesada",
        "icono": "🌌",
        "icono_corto": "🌌",
        "descripcion": "Manipula la gravedad para aplastar naves enemigas.",
        "costo": {"metal": 500000, "cristal": 400000, "deuterio": 160000},
        "ataque": 18000,
        "escudo": 1200,
        "estructura": 2000000,
        "tiempo_base": 2400,
        "requisitos": {"hangar": 16, "canion_neutronico": 1}
    },
    "canion_dimension": {
        "nombre": "Cañón Dimensional",
        "tipo": "pesada",
        "icono": "🌌",
        "icono_corto": "🌌",
        "descripcion": "Distorsiona el espacio-tiempo. El arma defensiva definitiva.",
        "costo": {"metal": 1500000, "cristal": 1200000, "deuterio": 600000},
        "ataque": 35000,
        "escudo": 2500,
        "estructura": 5000000,
        "tiempo_base": 3000,
        "requisitos": {"hangar": 18, "canion_gravitacional": 1}
    },

    # ================= ESCUDOS =================
    "escudo_pequeno": {
        "nombre": "Cúpula de Escudo Pequeña",
        "tipo": "escudo",
        "icono": "🛡️",
        "icono_corto": "🛡️",
        "descripcion": "Genera un campo de fuerza protector básico.",
        "costo": {"metal": 10000, "cristal": 10000},
        "ataque": 1,
        "escudo": 2000,
        "estructura": 20000,
        "tiempo_base": 300,
        "requisitos": {"hangar": 3}
    },
    "escudo_grande": {
        "nombre": "Cúpula de Escudo Grande",
        "tipo": "escudo",
        "icono": "🛡️🛡️",
        "icono_corto": "🛡️🛡️",
        "descripcion": "Escudo planetario avanzado. Resistente a ataques masivos.",
        "costo": {"metal": 50000, "cristal": 50000},
        "ataque": 1,
        "escudo": 500000,
        "estructura": 15000000,
        "tiempo_base": 900,
        "requisitos": {"hangar": 6, "escudo_pequeno": 1}
    },
    "escudo_artificial": {
        "nombre": "Escudo Artificial",
        "tipo": "escudo",
        "icono": "🪐",
        "icono_corto": "🪐",
        "descripcion": "Escudo generado por un planeta artificial. Protección avanzada.",
        "costo": {"metal": 250000, "cristal": 200000, "deuterio": 80000},
        "ataque": 1,
        "escudo": 1500000,
        "estructura": 50000000,
        "tiempo_base": 1800,
        "requisitos": {"hangar": 10, "escudo_grande": 1}
    },
    "cupula_planetaria": {
        "nombre": "Cúpula Planetaria",
        "tipo": "escudo",
        "icono": "🌍",
        "icono_corto": "🌍",
        "descripcion": "Cúpula de energía que cubre todo el planeta. La defensa definitiva.",
        "costo": {"metal": 1000000, "cristal": 800000, "deuterio": 400000},
        "ataque": 1,
        "escudo": 5000000,
        "estructura": 100000000,
        "tiempo_base": 5400,
        "requisitos": {"hangar": 14, "escudo_artificial": 1}
    },

    # ================= MISILES =================
    "misil_interceptor": {
        "nombre": "Misil Interceptor",
        "tipo": "misil",
        "icono": "🎯",
        "icono_corto": "🎯",
        "descripcion": "Destruye misiles interplanetarios enemigos.",
        "costo": {"metal": 8000, "deuterio": 2000},
        "ataque": 1,
        "escudo": 1,
        "estructura": 1,
        "tiempo_base": 30,
        "requisitos": {"hangar": 2}
    },
    "misil_interplanetario": {
        "nombre": "Misil Interplanetario",
        "tipo": "misil",
        "icono": "🔥",
        "icono_corto": "🔥",
        "descripcion": "Ataca planetas enemigos. Causa daño a defensas.",
        "costo": {"metal": 12500, "cristal": 2500, "deuterio": 8000},
        "ataque": 12000,
        "escudo": 1,
        "estructura": 1,
        "tiempo_base": 600,
        "requisitos": {"hangar": 4}
    }
}

# ================= FUNCIONES DE LECTURA (CON MULTI-UNIVERSO Y SOPORTE PARA LUNAS) =================

def obtener_defensas_ubicacion(user_id: int, universo_id: int = None, luna_id: str = None) -> dict:
    """
    🛡️ Obtiene las defensas de la ubicación (planeta o luna).
    Si se proporciona luna_id, usa defensa_luna.json.
    Si no, usa defensa_usuario.json.
    """
    if universo_id is None:
        universo_id = get_current_universo()

    if luna_id and LUNA_DISPONIBLE:
        return obtener_defensas_luna(luna_id, universo_id)
    else:
        user_id_str = str(user_id)
        data = load_json("defensa_usuario.json", {}, universo_id=universo_id)
        return data.get(user_id_str, {})

def guardar_defensas_ubicacion(user_id: int, defensas: dict, universo_id: int = None, luna_id: str = None) -> bool:
    """
    💾 Guarda las defensas de la ubicación (planeta o luna).
    Si se proporciona luna_id, guarda en defensa_luna.json.
    Si no, guarda en defensa_usuario.json.
    """
    if universo_id is None:
        universo_id = get_current_universo()

    if luna_id and LUNA_DISPONIBLE:
        return guardar_defensas_luna(luna_id, defensas, universo_id)
    else:
        user_id_str = str(user_id)
        data = load_json("defensa_usuario.json", {}, universo_id=universo_id)
        data[user_id_str] = defensas
        return save_json("defensa_usuario.json", data, universo_id=universo_id)

def obtener_recursos_ubicacion(user_id: int, universo_id: int = None, luna_id: str = None) -> dict:
    """
    💰 Obtiene los recursos de la ubicación (planeta o luna).
    """
    if universo_id is None:
        universo_id = get_current_universo()

    if luna_id and LUNA_DISPONIBLE:
        return obtener_recursos_luna(luna_id, universo_id)
    else:
        user_id_str = str(user_id)
        data = load_json("recursos.json", {}, universo_id=universo_id)
        return data.get(user_id_str, {})

def guardar_recursos_ubicacion(user_id: int, recursos: dict, universo_id: int = None, luna_id: str = None) -> bool:
    """
    💾 Guarda los recursos de la ubicación (planeta o luna).
    """
    if universo_id is None:
        universo_id = get_current_universo()

    if luna_id and LUNA_DISPONIBLE:
        return guardar_recursos_luna(luna_id, recursos, universo_id)
    else:
        user_id_str = str(user_id)
        data = load_json("recursos.json", {}, universo_id=universo_id)
        data[user_id_str] = recursos
        return save_json("recursos.json", data, universo_id=universo_id)

def obtener_cantidad_defensa(user_id: int, tipo_defensa: str, universo_id: int = None, luna_id: str = None) -> int:
    """
    🔢 Obtiene la cantidad de un tipo de defensa específico en la ubicación.
    """
    defensas = obtener_defensas_ubicacion(user_id, universo_id, luna_id)
    return defensas.get(tipo_defensa, 0)

# ================= 🔍 VERIFICACIÓN DE REQUISITOS =================
def verificar_requisitos(user_id: int, tipo_defensa: str, universo_id: int = None, luna_id: str = None) -> tuple:
    """🔍 Verifica requisitos de defensa con mensaje detallado"""
    if universo_id is None:
        universo_id = get_current_universo()

    if tipo_defensa not in CONFIG_DEFENSAS:
        return False, "❌ Defensa no válida"

    config = CONFIG_DEFENSAS[tipo_defensa]
    requisitos = config.get("requisitos", {})

    if not requisitos:
        return True, "✅ Sin requisitos previos"

    cumplidos = []
    faltantes = []

    for req_tipo, req_valor in requisitos.items():
        if req_tipo == "hangar":
            nivel_actual = obtener_nivel(user_id, "hangar", universo_id)
            req_nombre = "🏗️ Hangar Espacial"
            if nivel_actual >= req_valor:
                cumplidos.append(f"✅ {req_nombre}: nivel {req_valor} (tienes: {nivel_actual})")
            else:
                faltantes.append(f"❌ {req_nombre}: nivel {req_valor} (tienes: {nivel_actual})")
        else:
            cantidad_actual = obtener_cantidad_defensa(user_id, req_tipo, universo_id, luna_id)
            req_nombre = CONFIG_DEFENSAS.get(req_tipo, {}).get("nombre", req_tipo)
            req_icono = CONFIG_DEFENSAS.get(req_tipo, {}).get("icono", "🛡️")
            if cantidad_actual >= req_valor:
                cumplidos.append(f"✅ {req_icono} {req_nombre}: {req_valor} unidad(es) (tienes: {cantidad_actual})")
            else:
                faltantes.append(f"❌ {req_icono} {req_nombre}: {req_valor} unidad(es) (tienes: {cantidad_actual})")

    if faltantes:
        mensaje = "🔒 **REQUISITOS NO CUMPLIDOS**\n\n"
        if cumplidos:
            mensaje += "**✅ LO QUE TIENES:**\n" + "\n".join(cumplidos) + "\n\n"
        mensaje += "**🚫 TE FALTA:**\n" + "\n".join(faltantes)
        return False, mensaje

    mensaje = "✅ **REQUISITOS CUMPLIDOS**\n\n" + "\n".join(cumplidos)
    return True, mensaje

def verificar_recursos_suficientes(user_id: int, tipo_defensa: str, cantidad: int, universo_id: int = None, luna_id: str = None) -> tuple:
    """
    💰 Verifica recursos suficientes en la ubicación correcta.
    """
    if universo_id is None:
        universo_id = get_current_universo()

    recursos = obtener_recursos_ubicacion(user_id, universo_id, luna_id)
    config = CONFIG_DEFENSAS[tipo_defensa]

    faltantes = []
    total_faltante = 0

    for recurso, costo_unitario in config["costo"].items():
        if costo_unitario > 0:
            necesario = costo_unitario * cantidad
            disponible = recursos.get(recurso, 0)
            if disponible < necesario:
                icono = "🔩" if recurso == "metal" else "💎" if recurso == "cristal" else "🧪"
                faltantes.append(f"{icono} {recurso.capitalize()}: {abreviar_numero(disponible)}/{abreviar_numero(necesario)}")
                total_faltante += necesario - disponible

    if faltantes:
        return False, "❌ Recursos insuficientes:\n" + "\n".join(faltantes), total_faltante
    return True, "✅ Recursos suficientes", 0

def calcular_tiempo_construccion(user_id: int, tipo_defensa: str, cantidad: int = 1, universo_id: int = None) -> int:
    """⏱️ Calcula el tiempo de construcción con bonificación de hangar"""
    if universo_id is None:
        universo_id = get_current_universo()

    config = CONFIG_DEFENSAS[tipo_defensa]
    tiempo_base = config["tiempo_base"]
    nivel_hangar = obtener_nivel(user_id, "hangar", universo_id)
    factor = 1 + (nivel_hangar * 0.05)
    tiempo_unitario = int(tiempo_base / factor)
    return max(5, tiempo_unitario) * cantidad

def calcular_tiempo_base(tipo_defensa: str, nivel_hangar: int) -> int:
    """⏱️ Calcula tiempo base sin bonificaciones de hangar"""
    config = CONFIG_DEFENSAS[tipo_defensa]
    return max(5, config["tiempo_base"])

def calcular_tiempo_total_cola(cola: list) -> int:
    """⏱️ Calcula el tiempo total restante de la cola"""
    if not cola:
        return 0
    return int(sum(item.get("tiempo_restante", item.get("tiempo_total", 0)) for item in cola))

def calcular_costo_total_cola(cola: list) -> dict:
    """💰 Calcula el costo total comprometido en la cola"""
    costo_total = {"metal": 0, "cristal": 0, "deuterio": 0}
    for item in cola:
        for recurso, cantidad in item.get("costo", {}).items():
            if recurso in costo_total:
                costo_total[recurso] += cantidad
    return costo_total

# ================= 📋 FUNCIONES DE COLA =================

def obtener_cola(user_id: int, universo_id: int = None) -> list:
    """📋 Obtiene la cola de construcción del usuario en el universo especificado"""
    if universo_id is None:
        universo_id = get_current_universo()

    user_id_str = str(user_id)
    data = load_json("colas_defensa.json", {}, universo_id=universo_id)
    return data.get(user_id_str, [])

def guardar_cola(user_id: int, cola: list, universo_id: int = None) -> bool:
    """💾 Guarda la cola de construcción del usuario en el universo especificado"""
    if universo_id is None:
        universo_id = get_current_universo()

    user_id_str = str(user_id)
    data = load_json("colas_defensa.json", {}, universo_id=universo_id)
    data[user_id_str] = cola
    return save_json("colas_defensa.json", data, universo_id=universo_id)

def agregar_a_cola(user_id: int, tipo_defensa: str, cantidad: int, costo: dict, tiempo: int, universo_id: int = None, luna_id: str = None) -> tuple:
    """➕ Agrega una construcción a la cola"""
    if universo_id is None:
        universo_id = get_current_universo()

    cola = obtener_cola(user_id, universo_id)
    if len(cola) >= MAX_COLA_SIZE:
        return False, f"❌ Límite de {MAX_COLA_SIZE} construcciones alcanzado"

    ahora = datetime.now()
    fin = ahora + timedelta(seconds=tiempo)

    nueva = {
        "tipo": "defensa",
        "defensa": tipo_defensa,
        "cantidad": cantidad,
        "inicio": ahora.strftime("%Y-%m-%d %H:%M:%S"),
        "fin": fin.strftime("%Y-%m-%d %H:%M:%S"),
        "tiempo_total": tiempo,
        "tiempo_restante": tiempo,
        "progreso": 0,
        "costo": costo,
        "luna_id": luna_id
    }

    cola.append(nueva)
    guardar_cola(user_id, cola, universo_id)
    return True, f"✅ Construcción añadida a la cola"

def procesar_cola(user_id: int, universo_id: int = None) -> list:
    """⚙️ Procesa la cola de construcción y completa las defensas terminadas"""
    if universo_id is None:
        universo_id = get_current_universo()

    cola = obtener_cola(user_id, universo_id)
    if not cola:
        return []

    ahora = datetime.now()
    completadas = []
    cola_restante = []

    for item in cola:
        try:
            if item.get("tipo") != "defensa":
                cola_restante.append(item)
                continue

            fin = datetime.strptime(item["fin"], "%Y-%m-%d %H:%M:%S")
            if ahora >= fin:
                tipo_defensa = item["defensa"]
                cantidad = item["cantidad"]
                luna_id = item.get("luna_id")

                defensas = obtener_defensas_ubicacion(user_id, universo_id, luna_id)
                defensas[tipo_defensa] = defensas.get(tipo_defensa, 0) + cantidad
                guardar_defensas_ubicacion(user_id, defensas, universo_id, luna_id)

                if MISIONES_DIARIAS_DISPONIBLE:
                    actualizar_progreso_por_accion(user_id, "defensas_construidas", cantidad, universo_id)
                    logger.info(f"📋 Misión diaria: +{cantidad} defensas construidas para usuario {user_id}")

                completadas.append(item)
                logger.info(f"✅ Construcción completada: {cantidad}x {tipo_defensa} en {'luna' if luna_id else 'planeta'} {universo_id}")
            else:
                item["tiempo_restante"] = max(0, (fin - ahora).total_seconds())
                item["progreso"] = item["tiempo_total"] - item["tiempo_restante"]
                cola_restante.append(item)
        except Exception as e:
            logger.error(f"❌ Error: {e}")
            cola_restante.append(item)

    guardar_cola(user_id, cola_restante, universo_id)
    return completadas

def cancelar_construccion(user_id: int, posicion: int, universo_id: int = None) -> tuple:
    """❌ Cancela una construcción en la cola"""
    if universo_id is None:
        universo_id = get_current_universo()

    cola = obtener_cola(user_id, universo_id)
    if posicion < 0 or posicion >= len(cola):
        return False, "❌ Posición inválida", {}

    item = cola.pop(posicion)
    luna_id = item.get("luna_id")
    reembolso = {}
    for recurso, cantidad in item.get("costo", {}).items():
        reembolso[recurso] = int(cantidad * 0.5)

    if reembolso:
        recursos = obtener_recursos_ubicacion(user_id, universo_id, luna_id)
        for recurso, cantidad in reembolso.items():
            recursos[recurso] = recursos.get(recurso, 0) + cantidad
        guardar_recursos_ubicacion(user_id, recursos, universo_id, luna_id)

    guardar_cola(user_id, cola, universo_id)
    return True, f"✅ Construcción cancelada. 50% reembolsado.", reembolso

# ================= 🛡️ INICIAR CONSTRUCCIÓN =================

def construir_defensas(user_id: int, tipo_defensa: str, cantidad: int = 1, universo_id: int = None, luna_id: str = None) -> tuple:
    """
    🏗️ Inicia la construcción de defensas.
    Si se proporciona luna_id, usa los recursos de la luna y guarda las defensas en la luna.
    """
    if universo_id is None:
        universo_id = get_current_universo()

    if tipo_defensa not in CONFIG_DEFENSAS:
        return False, "❌ Defensa no válida"
    if cantidad <= 0 or cantidad > 10000:
        return False, "❌ Cantidad debe ser entre 1 y 10.000"

    if luna_id and tipo_defensa in ['escudo_pequeno', 'escudo_grande', 'escudo_artificial', 'cupula_planetaria']:
        return False, "❌ Las cúpulas no se pueden construir en lunas."

    config = CONFIG_DEFENSAS[tipo_defensa]

    cumple_req, msg_req = verificar_requisitos(user_id, tipo_defensa, universo_id, luna_id)
    if not cumple_req:
        return False, msg_req

    cumple_rec, msg_rec, _ = verificar_recursos_suficientes(user_id, tipo_defensa, cantidad, universo_id, luna_id)
    if not cumple_rec:
        return False, msg_rec

    cola = obtener_cola(user_id, universo_id)
    if len(cola) >= MAX_COLA_SIZE:
        return False, f"❌ Límite de {MAX_COLA_SIZE} construcciones alcanzado"

    costo_total = {}
    for recurso, valor in config["costo"].items():
        if valor > 0:
            costo_total[recurso] = valor * cantidad

    tiempo = calcular_tiempo_construccion(user_id, tipo_defensa, cantidad, universo_id)
    tiempo_base = calcular_tiempo_base(tipo_defensa, obtener_nivel(user_id, "hangar", universo_id)) * cantidad

    recursos = obtener_recursos_ubicacion(user_id, universo_id, luna_id)
    for recurso, cantidad_req in costo_total.items():
        recursos[recurso] = recursos.get(recurso, 0) - cantidad_req
    guardar_recursos_ubicacion(user_id, recursos, universo_id, luna_id)

    exito, msg_cola = agregar_a_cola(user_id, tipo_defensa, cantidad, costo_total, tiempo, universo_id, luna_id)
    if not exito:
        for recurso, cantidad_req in costo_total.items():
            recursos[recurso] = recursos.get(recurso, 0) + cantidad_req
        guardar_recursos_ubicacion(user_id, recursos, universo_id, luna_id)
        return False, msg_cola

    username = AuthSystem.obtener_username(user_id)
    logger.info(f"🛡️ {username} inició construcción de {cantidad}x {config['nombre']} en {'luna' if luna_id else 'planeta'} {universo_id}")

    tiempo_str = formatear_tiempo_corto(tiempo)
    cola = obtener_cola(user_id, universo_id)

    mensaje = (
        f"🌠 ──────────────── 🌠\n"
        f"🛡️ <b>CONSTRUCCIÓN INICIADA</b>\n"
        f"🌠 ──────────────── 🌠\n\n"
        f"{config['icono']} {config['nombre']}\n"
        f"├ Cantidad: {cantidad}\n"
        f"├ Tiempo: {tiempo_str}\n"
    )

    if tiempo_base > tiempo:
        ahorro = tiempo_base - tiempo
        mensaje += f"├ Ahorro por hangar: -{formatear_tiempo_corto(ahorro)}\n"

    mensaje += f"└ Posición en cola: {len(cola)}\n\n"
    mensaje += f"💰 Recursos descontados correctamente.\n\n"
    mensaje += f"🌠 ──────────────── 🌠"

    return True, mensaje

# ================= 🛡️ HANDLERS PARA JUGADORES =================

@requiere_login
async def menu_defensa_principal(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🛡️ Menú principal de defensas (planeta o luna).
    Tolerante a update sin callback_query (para llamadas desde cantidad personalizada)."""
    query = update.callback_query
    if query:
        try:
            await query.answer()
        except Exception:
            pass  # Ya respondido, ignorar
        user_id = query.from_user.id
    elif update.message:
        # 🆕 NUEVO: soporta llamada desde mensaje (cantidad personalizada)
        user_id = update.message.from_user.id
    else:
        logger.error("❌ menu_defensa_principal sin update válido")
        return

    universo_id = get_current_universo()
    if not universo_id:
        universo_id = context.user_data.get('universo_id')

    luna_id = context.user_data.get('luna_actual')

    old_universo = get_current_universo()
    set_current_universo(universo_id)

    try:
        procesar_cola(user_id, universo_id)

        bonus_ingeniero = obtener_bonificacion_ingeniero(user_id, universo_id)
        factor_defensa_raza = obtener_factor_defensa_raza(user_id, universo_id)
        factor_escudo_raza = obtener_factor_escudo_raza(user_id, universo_id)
        recursos = obtener_recursos_ubicacion(user_id, universo_id, luna_id)
        defensas = obtener_defensas_ubicacion(user_id, universo_id, luna_id)
        cola = obtener_cola(user_id, universo_id)
        username_tag = AuthSystem.obtener_username(user_id)
        total_defensas = sum(defensas.values())
        tiempo_total_cola = formatear_tiempo_corto(calcular_tiempo_total_cola(cola))
        costo_total_cola = calcular_costo_total_cola(cola)

        titulo = "🌙 COMANDO DE DEFENSAS (LUNA)" if luna_id else "🛡️ COMANDO DE DEFENSAS"

        mensaje = (
            f"🌠 ──────────────── 🌠\n"
            f"{titulo} - {username_tag}\n"
            f"🌠 ──────────────── 🌠\n\n"
            f"💰 <b>RECURSOS {'DE LA LUNA' if luna_id else ''}:</b>\n"
            f"🔩 Metal: {abreviar_numero(recursos.get('metal', 0))}\n"
            f"💎 Cristal: {abreviar_numero(recursos.get('cristal', 0))}\n"
            f"🧪 Deuterio: {abreviar_numero(recursos.get('deuterio', 0))}\n\n"
            f"📋 <b>COLA:</b> {len(cola)}/{MAX_COLA_SIZE}\n"
            f"⏱️ <b>Tiempo cola:</b> {tiempo_total_cola}\n"
        )

        if any(costo_total_cola.values()):
            mensaje += f"💰 <b>Recursos en cola:</b>\n"
            if costo_total_cola.get("metal", 0) > 0:
                mensaje += f"   🔩 Metal: {abreviar_numero(costo_total_cola['metal'])}\n"
            if costo_total_cola.get("cristal", 0) > 0:
                mensaje += f"   💎 Cristal: {abreviar_numero(costo_total_cola['cristal'])}\n"
            if costo_total_cola.get("deuterio", 0) > 0:
                mensaje += f"   🧪 Deuterio: {abreviar_numero(costo_total_cola['deuterio'])}\n"

        mensaje += f"\n📊 <b>DEFENSAS TOTALES:</b> {abreviar_numero(total_defensas)} unidades\n\n"

        if bonus_ingeniero < 1.0:
            porcentaje = int((1 - bonus_ingeniero) * 100)
            mensaje += f"⚙️ <b>Ingeniero:</b> -{porcentaje}% pérdidas en batalla\n"

        if RAZAS_FACCIONES_DISPONIBLE:
            if factor_defensa_raza != 1.0:
                if factor_defensa_raza > 1.0:
                    porcentaje = int((factor_defensa_raza - 1) * 100)
                    mensaje += f"🌍 <b>Raza/Facción (Defensa):</b> +{porcentaje}%\n"
                else:
                    porcentaje = int((1 - factor_defensa_raza) * 100)
                    mensaje += f"🌍 <b>Raza/Facción (Defensa):</b> -{porcentaje}% (malus)\n"
            if factor_escudo_raza != 1.0:
                if factor_escudo_raza > 1.0:
                    porcentaje = int((factor_escudo_raza - 1) * 100)
                    mensaje += f"🌍 <b>Raza/Facción (Escudo):</b> +{porcentaje}%\n"
                else:
                    porcentaje = int((1 - factor_escudo_raza) * 100)
                    mensaje += f"🌍 <b>Raza/Facción (Escudo):</b> -{porcentaje}% (malus)\n"

        mensaje += "\n"

        if cola:
            mensaje += f"⏳ <b>EN CONSTRUCCIÓN:</b>\n"
            ahora = datetime.now()
            for idx, item in enumerate(cola[:3], 1):
                fin = datetime.strptime(item["fin"], "%Y-%m-%d %H:%M:%S")
                segundos = max(0, (fin - ahora).total_seconds())
                tiempo = formatear_tiempo_corto(int(segundos))
                progreso = item["tiempo_total"] - item["tiempo_restante"]
                barra = barra_progreso_3c(progreso, item["tiempo_total"])
                config = CONFIG_DEFENSAS.get(item["defensa"], {})
                icono = config.get("icono", "🛡️")
                nombre = config.get("nombre", item["defensa"])
                cantidad = item["cantidad"]
                mensaje += f"   {idx}. {icono} {nombre} x{cantidad}\n"
                mensaje += f"      {barra} {tiempo}\n"
            mensaje += "\n"

        defensas_activas = {k: v for k, v in defensas.items() if v > 0}
        if defensas_activas:
            mensaje += f"<b>TUS DEFENSAS:</b>\n"
            for def_id, cantidad in list(defensas_activas.items())[:8]:
                config = CONFIG_DEFENSAS.get(def_id, {})
                icono = config.get("icono", "🛡️")
                nombre = config.get("nombre", def_id)
                mensaje += f"   {icono} {nombre}: {abreviar_numero(cantidad)}\n"
            if len(defensas_activas) > 8:
                mensaje += f"   ... y {len(defensas_activas) - 8} tipos más\n"
            mensaje += "\n"

        mensaje += f"🌠 ──────────────── 🌠\n"
        mensaje += f"<i>Selecciona una defensa:</i>"

        keyboard = [
            [InlineKeyboardButton("🚀 DEFENSAS LIGERAS", callback_data="noop")],
            [InlineKeyboardButton("🚀 Lanzamisiles", callback_data="defensa_lanza_misiles"), InlineKeyboardButton("🔫 Láser", callback_data="defensa_laser_ligero")],
            [InlineKeyboardButton("🔫🔫 Láser Pesado", callback_data="defensa_laser_pesado")],
            [InlineKeyboardButton("⚡ DEFENSAS MEDIAS", callback_data="noop")],
            [InlineKeyboardButton("⚡ Cañón Iónico", callback_data="defensa_canion_ionico"), InlineKeyboardButton("🧲 Cañón Gauss", callback_data="defensa_canion_gauss")],
            [InlineKeyboardButton("☢️ DEFENSAS PESADAS", callback_data="noop")],
            [InlineKeyboardButton("☢️ Cañón de Plasma", callback_data="defensa_canion_plasma")],
            [InlineKeyboardButton("⚛️ Cañón Lepton", callback_data="defensa_canion_lepton")],
            [InlineKeyboardButton("✨ Cañón Fotónico", callback_data="defensa_canion_fotonico")],
            [InlineKeyboardButton("🔥 Cañón de Hidrógeno", callback_data="defensa_canion_hidrogeno")],
            [InlineKeyboardButton("🌌 DEFENSAS AVANZADAS", callback_data="noop")],
            [InlineKeyboardButton("🌌 Cañón Neutrónico", callback_data="defensa_canion_neutronico"), InlineKeyboardButton("🌌 Gravitacional", callback_data="defensa_canion_gravitacional")],
            [InlineKeyboardButton("🌌 Dimensional", callback_data="defensa_canion_dimension")],
            [InlineKeyboardButton("🛡️ ESCUDOS", callback_data="noop")],
            [InlineKeyboardButton("🛡️ Cúpula Pequeña", callback_data="defensa_escudo_pequeno"), InlineKeyboardButton("🛡️🛡️ Cúpula Grande", callback_data="defensa_escudo_grande")],
            [InlineKeyboardButton("🪐 Escudo Artificial", callback_data="defensa_escudo_artificial"), InlineKeyboardButton("🌍 Cúpula Planetaria", callback_data="defensa_cupula_planetaria")],
            [InlineKeyboardButton("🎯 MISILES", callback_data="noop")],
            [InlineKeyboardButton("🎯 Interceptor", callback_data="defensa_misil_interceptor"), InlineKeyboardButton("🔥 Interplanetario", callback_data="defensa_misil_interplanetario")],
            [InlineKeyboardButton("📋 VER COLA", callback_data="defensa_cola")],
            [InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal" if not luna_id else f"luna_volver_{luna_id}")]
        ]

        if cola:
            cancel_fila = []
            for i in range(1, min(len(cola) + 1, 4)):
                cancel_fila.append(InlineKeyboardButton(f"❌ Cancelar {i}", callback_data=f"defensa_cancelar_{i-1}"))
            keyboard.insert(-2, cancel_fila)

        # 📸 Enviar con imagen
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", "themas/defensa.jpg")

    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()

@requiere_login
async def submenu_defensa(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🔍 Submenú de defensa con REQUISITOS DETALLADOS y bonificaciones"""
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id
    tipo_defensa = query.data.replace("defensa_", "")

    universo_id = get_current_universo()
    if not universo_id:
        universo_id = context.user_data.get('universo_id')

    luna_id = context.user_data.get('luna_actual')

    old_universo = get_current_universo()
    set_current_universo(universo_id)

    try:
        if tipo_defensa not in CONFIG_DEFENSAS:
            await enviar_menu_con_foto(update, "❌ Defensa no encontrada", [], "HTML", f"themas/{tipo_defensa}.jpg")
            return

        config = CONFIG_DEFENSAS[tipo_defensa]
        recursos = obtener_recursos_ubicacion(user_id, universo_id, luna_id)
        defensas = obtener_defensas_ubicacion(user_id, universo_id, luna_id)
        cola = obtener_cola(user_id, universo_id)
        cantidad_actual = defensas.get(tipo_defensa, 0)
        nivel_hangar = obtener_nivel(user_id, "hangar", universo_id)
        username_tag = AuthSystem.obtener_username(user_id)

        factor_defensa_raza = obtener_factor_defensa_raza(user_id, universo_id)
        factor_escudo_raza = obtener_factor_escudo_raza(user_id, universo_id)
        texto_defensa_raza = ""
        if RAZAS_FACCIONES_DISPONIBLE:
            if factor_defensa_raza != 1.0:
                if factor_defensa_raza > 1.0:
                    pct = int((factor_defensa_raza - 1) * 100)
                    texto_defensa_raza += f"🌍 Defensa: +{pct}% "
                else:
                    pct = int((1 - factor_defensa_raza) * 100)
                    texto_defensa_raza += f"🌍 Defensa: -{pct}% (malus) "
            if factor_escudo_raza != 1.0:
                if factor_escudo_raza > 1.0:
                    pct = int((factor_escudo_raza - 1) * 100)
                    texto_defensa_raza += f"| Escudo: +{pct}%"
                else:
                    pct = int((1 - factor_escudo_raza) * 100)
                    texto_defensa_raza += f"| Escudo: -{pct}% (malus)"

        tiempo_unitario = calcular_tiempo_construccion(user_id, tipo_defensa, 1, universo_id)
        tiempo_10 = tiempo_unitario * 10
        tiempo_base_unitario = calcular_tiempo_base(tipo_defensa, nivel_hangar)

        cumple_requisitos, msg_req = verificar_requisitos(user_id, tipo_defensa, universo_id, luna_id)
        puede_1, _, _ = verificar_recursos_suficientes(user_id, tipo_defensa, 1, universo_id, luna_id) if cumple_requisitos else (False, "", 0)
        tiene_slot = len(cola) < MAX_COLA_SIZE

        es_cupula = tipo_defensa in ['escudo_pequeno', 'escudo_grande', 'escudo_artificial', 'cupula_planetaria']
        if luna_id and es_cupula:
            cumple_requisitos = False
            msg_req = "❌ Las cúpulas no se pueden construir en lunas."

        tiempo_str = formatear_tiempo_corto(tiempo_unitario)
        tiempo_10_str = formatear_tiempo_corto(tiempo_10)

        mensaje = (
            f"🌠 ──────────────── 🌠\n"
            f"{config['icono']} <b>{config['nombre']}</b> - {username_tag}\n"
            f"🌠 ──────────────── 🌠\n\n"
            f"💰 <b>TUS RECURSOS {'DE LA LUNA' if luna_id else ''}:</b>\n"
            f"🔩 Metal: {abreviar_numero(recursos.get('metal', 0))}\n"
            f"💎 Cristal: {abreviar_numero(recursos.get('cristal', 0))}\n"
            f"🧪 Deuterio: {abreviar_numero(recursos.get('deuterio', 0))}\n\n"
            f"📊 <b>CANTIDAD ACTUAL:</b> {abreviar_numero(cantidad_actual)}\n"
            f"📋 <b>COLA:</b> {len(cola)}/{MAX_COLA_SIZE}\n\n"
            f"⚔️ <b>ESPECIFICACIONES:</b>\n"
            f"├ ⚔️ Ataque: {config['ataque']}\n"
            f"├ 🛡️ Escudo: {config['escudo']}\n"
            f"├ 🛡️ Estructura: {abreviar_numero(config['estructura'])}\n"
            f"└ 🏷️ Tipo: {config['tipo'].capitalize()}\n\n"
            f"💰 <b>COSTO POR UNIDAD:</b>\n"
        )

        for recurso, costo in config["costo"].items():
            if costo > 0:
                icono = "🔩" if recurso == "metal" else "💎" if recurso == "cristal" else "🧪"
                mensaje += f"   {icono} {recurso.capitalize()}: {abreviar_numero(costo)}\n"

        mensaje += f"\n⏱️ <b>TIEMPO:</b>\n"
        mensaje += f"   ├ 1 unidad: {tiempo_str}\n"
        if tiempo_base_unitario > tiempo_unitario:
            ahorro = tiempo_base_unitario - tiempo_unitario
            mensaje += f"   │  ⚡ Ahorro por hangar: -{formatear_tiempo_corto(ahorro)}\n"
        mensaje += f"   └ 10 unidades: {tiempo_10_str}\n\n"

        if texto_defensa_raza:
            mensaje += f"{texto_defensa_raza}\n\n"

        mensaje += f"🔒 <b>REQUISITOS:</b>\n"
        requisitos = config.get("requisitos", {})

        if not requisitos:
            mensaje += f"   ✅ Sin requisitos previos\n"
        else:
            for req_tipo, req_valor in requisitos.items():
                if req_tipo == "hangar":
                    nivel_actual = obtener_nivel(user_id, "hangar", universo_id)
                    req_nombre = "🏗️ Hangar Espacial"
                    if nivel_actual >= req_valor:
                        mensaje += f"   ✅ {req_nombre}: nivel {req_valor} (tienes: {nivel_actual})\n"
                    else:
                        mensaje += f"   ❌ {req_nombre}: nivel {req_valor} (tienes: {nivel_actual})\n"
                else:
                    cant_actual = obtener_cantidad_defensa(user_id, req_tipo, universo_id, luna_id)
                    req_nombre = CONFIG_DEFENSAS.get(req_tipo, {}).get("nombre", req_tipo)
                    req_icono = CONFIG_DEFENSAS.get(req_tipo, {}).get("icono", "🛡️")
                    if cant_actual >= req_valor:
                        mensaje += f"   ✅ {req_icono} {req_nombre}: {req_valor} unidad(es) (tienes: {cant_actual})\n"
                    else:
                        mensaje += f"   ❌ {req_icono} {req_nombre}: {req_valor} unidad(es) (tienes: {cant_actual})\n"

        mensaje += f"\n📖 <b>DESCRIPCIÓN:</b>\n{config['descripcion']}\n"
        mensaje += f"\n🌠 ──────────────── 🌠"

        if not cumple_requisitos:
            mensaje += f"\n\n❌ {msg_req}"
        elif not tiene_slot:
            mensaje += f"\n\n❌ Cola llena ({len(cola)}/{MAX_COLA_SIZE})"

        keyboard = []
        if cumple_requisitos and tiene_slot:
            fila_botones = []
            if puede_1:
                fila_botones.append(InlineKeyboardButton("1️⃣ 1", callback_data=f"confirmar_defensa_{tipo_defensa}_1"))
            else:
                fila_botones.append(InlineKeyboardButton("1️⃣ 🔒", callback_data="noop"))
            fila_botones.append(InlineKeyboardButton("5️⃣ 5", callback_data=f"confirmar_defensa_{tipo_defensa}_5"))
            fila_botones.append(InlineKeyboardButton("🔟 10", callback_data=f"confirmar_defensa_{tipo_defensa}_10"))
            keyboard.append(fila_botones)
            keyboard.append([InlineKeyboardButton("✏️ CANTIDAD PERSONALIZADA", callback_data=f"personalizar_defensa_{tipo_defensa}")])
        else:
            razones = []
            if not cumple_requisitos:
                razones.append("REQUISITOS")
            if not tiene_slot:
                razones.append("COLA LLENA")
            keyboard.append([InlineKeyboardButton(f"🔒 {', '.join(razones)}", callback_data="noop")])

        if luna_id:
            keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data=f"luna_defensas_{luna_id}"), InlineKeyboardButton("🏠 MENU", callback_data="menu_principal")])
        else:
            keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="menu_defensa"), InlineKeyboardButton("🏠 MENU", callback_data="menu_principal")])

        # 📸 Enviar con imagen personalizada de la defensa
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", f"themas/{tipo_defensa}.jpg")

    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()

# ================= ✅ CONFIRMAR CONSTRUCCIÓN =================

@requiere_login
async def confirmar_construccion_defensa_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """✅ Muestra confirmación antes de construir defensas (con ubicación)"""
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id
    partes = query.data.split("_")
    tipo_defensa = "_".join(partes[2:-1])
    cantidad = int(partes[-1])

    universo_id = get_current_universo() or context.user_data.get('universo_id')
    luna_id = context.user_data.get('luna_actual')

    old_universo = get_current_universo()
    set_current_universo(universo_id)

    try:
        if tipo_defensa not in CONFIG_DEFENSAS:
            await enviar_menu_con_foto(update, "❌ Defensa no encontrada", [], "HTML", f"themas/{tipo_defensa}.jpg")
            return

        if luna_id and tipo_defensa in ['escudo_pequeno', 'escudo_grande', 'escudo_artificial', 'cupula_planetaria']:
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data=f"defensa_{tipo_defensa}")]]
            await enviar_menu_con_foto(update, "❌ Las cúpulas no se pueden construir en lunas.", keyboard, "HTML", f"themas/{tipo_defensa}.jpg")
            return

        config = CONFIG_DEFENSAS[tipo_defensa]
        cola = obtener_cola(user_id, universo_id)

        cumple_req, msg_req = verificar_requisitos(user_id, tipo_defensa, universo_id, luna_id)
        if not cumple_req:
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data=f"defensa_{tipo_defensa}")]]
            await enviar_menu_con_foto(update, f"❌ {msg_req}", keyboard, "HTML", f"themas/{tipo_defensa}.jpg")
            return

        if len(cola) >= MAX_COLA_SIZE:
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data=f"defensa_{tipo_defensa}")]]
            await enviar_menu_con_foto(update, f"❌ Cola llena ({len(cola)}/{MAX_COLA_SIZE})", keyboard, "HTML", f"themas/{tipo_defensa}.jpg")
            return

        cumple_rec, msg_rec, total_faltante = verificar_recursos_suficientes(user_id, tipo_defensa, cantidad, universo_id, luna_id)
        tiempo = calcular_tiempo_construccion(user_id, tipo_defensa, cantidad, universo_id)
        tiempo_base = calcular_tiempo_base(tipo_defensa, obtener_nivel(user_id, "hangar", universo_id)) * cantidad

        costo_total = {}
        for recurso, valor in config["costo"].items():
            if valor > 0:
                costo_total[recurso] = valor * cantidad

        tiempo_str = formatear_tiempo_corto(tiempo)
        recursos = obtener_recursos_ubicacion(user_id, universo_id, luna_id)

        mensaje = (
            f"🌠 ──────────────── 🌠\n"
            f"🔨 <b>CONFIRMAR CONSTRUCCIÓN</b> - {AuthSystem.obtener_username(user_id)}\n"
            f"🌠 ──────────────── 🌠\n\n"
            f"{config['icono']} {config['nombre']}\n"
            f"Cantidad: <b>{cantidad}</b>\n\n"
            f"💰 <b>COSTO TOTAL:</b>\n"
        )

        for recurso, total in costo_total.items():
            icono = "🔩" if recurso == "metal" else "💎" if recurso == "cristal" else "🧪"
            disponible = recursos.get(recurso, 0)
            mensaje += f"   {icono} {recurso.capitalize()}: {abreviar_numero(total)} (tienes {abreviar_numero(disponible)})\n"

        if not cumple_rec and total_faltante > 0:
            mensaje += f"\n💰 <b>TE FALTAN:</b> {abreviar_numero(total_faltante)} recursos\n"

        mensaje += f"\n⏱️ <b>TIEMPO TOTAL:</b> {tiempo_str}\n"

        if tiempo_base > tiempo:
            ahorro = tiempo_base - tiempo
            mensaje += f"⚡ Ahorro por hangar: -{formatear_tiempo_corto(ahorro)}\n"

        mensaje += f"📋 <b>COLA:</b> {len(cola)}/{MAX_COLA_SIZE}\n\n"
        mensaje += f"🌠 ──────────────── 🌠"

        keyboard = []
        if cumple_rec:
            keyboard.append([InlineKeyboardButton(f"✅ CONFIRMAR {cantidad}", callback_data=f"comprar_defensa_{tipo_defensa}_{cantidad}")])
        keyboard.append([InlineKeyboardButton("◀️ CAMBIAR CANTIDAD", callback_data=f"defensa_{tipo_defensa}")])

        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", f"themas/{tipo_defensa}.jpg")

    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()

@requiere_login
async def comprar_defensa_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🛡️ Ejecuta la construcción de defensas (con ubicación)"""
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id
    partes = query.data.split("_")
    tipo_defensa = "_".join(partes[2:-1])
    cantidad = int(partes[-1])

    universo_id = get_current_universo() or context.user_data.get('universo_id')
    luna_id = context.user_data.get('luna_actual')

    old_universo = get_current_universo()
    set_current_universo(universo_id)

    try:
        exito, mensaje = construir_defensas(user_id, tipo_defensa, cantidad, universo_id, luna_id)

        if exito:
            if luna_id:
                keyboard = [
                    [InlineKeyboardButton("📋 VER COLA", callback_data="menu_defensa")],
                    [InlineKeyboardButton("➕ CONSTRUIR MÁS", callback_data=f"defensa_{tipo_defensa}")],
                    [InlineKeyboardButton("🌙 VOLVER A LUNA", callback_data=f"luna_defensas_{luna_id}")]
                ]
            else:
                keyboard = [
                    [InlineKeyboardButton("📋 VER COLA", callback_data="menu_defensa")],
                    [InlineKeyboardButton("➕ CONSTRUIR MÁS", callback_data=f"defensa_{tipo_defensa}")],
                    [InlineKeyboardButton("🏠 MENU PRINCIPAL", callback_data="menu_principal")]
                ]
            # 🔥 FIX: usar edición segura porque el mensaje tiene FOTO
            await _safe_edit_defensa(
                query,
                text=mensaje,
                reply_markup=InlineKeyboardMarkup(keyboard),
                parse_mode="HTML"
            )
        else:
            keyboard = [
                [InlineKeyboardButton("🔄 REINTENTAR", callback_data=f"defensa_{tipo_defensa}")],
                [InlineKeyboardButton("🛡️ VOLVER A DEFENSAS", callback_data="menu_defensa")]
            ]
            await enviar_menu_con_foto(update, f"❌ <b>ERROR</b>\n\n{mensaje}", keyboard, "HTML", f"themas/{tipo_defensa}.jpg")
    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()

# ================= 📋 VER COLA =================

@requiere_login
async def ver_cola_defensa_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📋 Muestra la cola de construcción de defensas (con ubicación)"""
    query = update.callback_query
    try:
        await query.answer()
    except Exception:
        pass

    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id')
    luna_id = context.user_data.get('luna_actual')

    old_universo = get_current_universo()
    set_current_universo(universo_id)

    try:
        username_tag = AuthSystem.obtener_username(user_id)

        procesar_cola(user_id, universo_id)
        cola = obtener_cola(user_id, universo_id)
        tiempo_total = calcular_tiempo_total_cola(cola)
        costo_total = calcular_costo_total_cola(cola)

        titulo = "🌙 COLA DE DEFENSAS (LUNA)" if luna_id else "📋 COLA DE DEFENSAS"

        if not cola:
            mensaje = (
                f"🌠 ──────────────── 🌠\n"
                f"{titulo} - {username_tag}\n"
                f"🌠 ──────────────── 🌠\n\n"
                f"📭 No hay construcciones en cola.\n\n"
                f"🌠 ──────────────── 🌠"
            )
            keyboard = [
                [InlineKeyboardButton("🛡️ CONSTRUIR", callback_data="menu_defensa")],
                [InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal" if not luna_id else f"luna_defensas_{luna_id}")]
            ]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", "themas/defensa_cola.jpg")
        else:
            ahora = datetime.now()
            mensaje = (
                f"🌠 ──────────────── 🌠\n"
                f"{titulo} - {username_tag}\n"
                f"🌠 ──────────────── 🌠\n"
                f"📊 {len(cola)}/{MAX_COLA_SIZE} construcciones\n"
                f"⏱️ Tiempo total: {formatear_tiempo_corto(tiempo_total)}\n\n"
            )

            for idx, item in enumerate(cola, 1):
                fin = datetime.strptime(item["fin"], "%Y-%m-%d %H:%M:%S")
                segundos = max(0, (fin - ahora).total_seconds())
                tiempo = formatear_tiempo_corto(int(segundos))
                progreso = item["tiempo_total"] - item["tiempo_restante"]
                barra = barra_progreso_3c(progreso, item["tiempo_total"])
                config = CONFIG_DEFENSAS.get(item["defensa"], {})
                icono = config.get("icono", "🛡️")
                nombre = config.get("nombre", item["defensa"])
                cantidad = item["cantidad"]
                mensaje += f"{idx}. {icono} <b>{nombre}</b> x{cantidad}\n"
                mensaje += f"   └ {barra} {tiempo}\n\n"

            if any(costo_total.values()):
                mensaje += f"💰 Recursos comprometidos:\n"
                if costo_total.get("metal", 0) > 0:
                    mensaje += f"   🔩 Metal: {abreviar_numero(costo_total['metal'])}\n"
                if costo_total.get("cristal", 0) > 0:
                    mensaje += f"   💎 Cristal: {abreviar_numero(costo_total['cristal'])}\n"
                if costo_total.get("deuterio", 0) > 0:
                    mensaje += f"   🧪 Deuterio: {abreviar_numero(costo_total['deuterio'])}\n"
                mensaje += "\n"

            mensaje += f"🌠 ──────────────── 🌠"

            keyboard = [
                [InlineKeyboardButton("🔄 ACTUALIZAR", callback_data="defensa_cola")],
                [InlineKeyboardButton("🛡️ CONSTRUIR", callback_data="menu_defensa")],
                [InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal" if not luna_id else f"luna_defensas_{luna_id}")]
            ]
            cancel_fila = []
            for i in range(1, min(len(cola) + 1, 4)):
                cancel_fila.append(InlineKeyboardButton(f"❌ Cancelar {i}", callback_data=f"defensa_cancelar_{i-1}"))
            if cancel_fila:
                keyboard.insert(0, cancel_fila)

            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", "themas/defensa_cola.jpg")

    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()

@requiere_login
async def cancelar_construccion_defensa_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """❌ Cancela una construcción de defensa"""
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id
    posicion = int(query.data.split("_")[2])
    universo_id = get_current_universo() or context.user_data.get('universo_id')
    luna_id = context.user_data.get('luna_actual')

    old_universo = get_current_universo()
    set_current_universo(universo_id)

    try:
        exito, mensaje, reembolso = cancelar_construccion(user_id, posicion, universo_id)

        if exito:
            texto = (
                f"🌠 ──────────────── 🌠\n"
                f"✅ <b>CONSTRUCCIÓN CANCELADA</b>\n"
                f"🌠 ──────────────── 🌠\n\n"
                f"{mensaje}"
            )
            if reembolso:
                texto += f"\n\n💰 <b>REEMBOLSO (50%):</b>\n"
                for recurso, cantidad in reembolso.items():
                    icono = "🔩" if recurso == "metal" else "💎" if recurso == "cristal" else "🧪"
                    texto += f"{icono} {recurso.capitalize()}: {abreviar_numero(cantidad)}\n"
            texto += f"\n🌠 ──────────────── 🌠"

            keyboard = [
                [InlineKeyboardButton("📋 VER COLA", callback_data="defensa_cola")],
                [InlineKeyboardButton("🛡️ CONSTRUIR", callback_data="menu_defensa")],
                [InlineKeyboardButton("🏠 MENU", callback_data="menu_principal")]
            ]
            await _safe_edit_defensa(query, text=texto, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")
        else:
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="defensa_cola")]]
            await enviar_menu_con_foto(update, f"❌ <b>ERROR</b>\n\n{mensaje}", keyboard, "HTML", "themas/defensa_cola.jpg")
    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()

# ================= ✏️ CANTIDAD PERSONALIZADA (FIX) =================

@requiere_login
async def personalizar_cantidad_defensa_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """✏️ Solicita cantidad personalizada de defensas. Retorna estado para capturar el mensaje."""
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id
    tipo_defensa = query.data.replace("personalizar_defensa_", "")

    # 🛡️ Validar defensa antes de guardar estado
    config = CONFIG_DEFENSAS.get(tipo_defensa)
    if config is None:
        try:
            await query.answer("❌ Defensa no válida", show_alert=True)
        except Exception:
            pass
        return ConversationHandler.END

    context.user_data['esperando_cantidad_defensa'] = tipo_defensa

    mensaje = (
        f"🌠 ──────────────── 🌠\n"
        f"✏️ <b>CANTIDAD PERSONALIZADA</b> - {AuthSystem.obtener_username(user_id)}\n"
        f"🌠 ──────────────── 🌠\n\n"
        f"{config['icono']} {config['nombre']}\n\n"
        f"💰 Costo por unidad:\n"
    )

    for recurso, costo in config["costo"].items():
        if costo > 0:
            icono = "🔩" if recurso == "metal" else "💎" if recurso == "cristal" else "🧪"
            mensaje += f"   {icono} {recurso.capitalize()}: {abreviar_numero(costo)}\n"

    mensaje += f"\n<b>Escribe la cantidad (1-10.000):</b>\n\n"
    mensaje += f"🌠 ──────────────── 🌠"

    keyboard = [[InlineKeyboardButton("◀️ CANCELAR", callback_data=f"defensa_{tipo_defensa}")]]

    # 👇 Usamos edición segura porque el mensaje viene con foto
    await _safe_edit_defensa(query, text=mensaje, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")

    # 🆕 FIX: retornar estado para que el ConversationHandler capture el mensaje
    return ESPERANDO_CANTIDAD_PERSONALIZADA

@requiere_login
async def recibir_cantidad_personalizada_defensa(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📥 Recibe cantidad personalizada, construye y refresca el menú de defensas."""
    user_id = update.effective_user.id

    if 'esperando_cantidad_defensa' not in context.user_data:
        return ConversationHandler.END

    tipo_defensa = context.user_data.pop('esperando_cantidad_defensa')
    texto = update.message.text.strip()

    try:
        cantidad = int(texto)
    except ValueError:
        await update.message.reply_text("❌ Por favor, ingresa un número válido.")
        return ConversationHandler.END

    if cantidad <= 0 or cantidad > 10000:
        await update.message.reply_text("❌ La cantidad debe ser entre 1 y 10.000.")
        return ConversationHandler.END

    universo_id = get_current_universo() or context.user_data.get('universo_id')
    luna_id = context.user_data.get('luna_actual')

    old_universo = get_current_universo()
    set_current_universo(universo_id)

    try:
        if luna_id and tipo_defensa in ['escudo_pequeno', 'escudo_grande', 'escudo_artificial', 'cupula_planetaria']:
            await update.message.reply_text("❌ Las cúpulas no se pueden construir en lunas.")
            return ConversationHandler.END

        cumple_req, msg_req = verificar_requisitos(user_id, tipo_defensa, universo_id, luna_id)
        if not cumple_req:
            await update.message.reply_text(f"❌ {msg_req}")
            return ConversationHandler.END

        cola = obtener_cola(user_id, universo_id)
        if len(cola) >= MAX_COLA_SIZE:
            await update.message.reply_text(f"❌ Cola llena ({len(cola)}/{MAX_COLA_SIZE})")
            return ConversationHandler.END

        cumple_rec, msg_rec, _ = verificar_recursos_suficientes(user_id, tipo_defensa, cantidad, universo_id, luna_id)
        if not cumple_rec:
            await update.message.reply_text(f"❌ {msg_rec}")
            return ConversationHandler.END

        exito, mensaje = construir_defensas(user_id, tipo_defensa, cantidad, universo_id, luna_id)
        if exito:
            config = CONFIG_DEFENSAS.get(tipo_defensa, {})
            await update.message.reply_text(
                f"✅ <b>{cantidad}x {config.get('icono', '🛡️')} {config.get('nombre', tipo_defensa)}</b> añadido a la cola.",
                parse_mode="HTML"
            )
            # 🆕 NUEVO: refrescar el menú de defensas directamente (ya tolera update.message)
            await menu_defensa_principal(update, context)
        else:
            await update.message.reply_text(f"❌ {mensaje}")
    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()

    return ConversationHandler.END

# ================= 🛠️ HANDLERS DE ADMINISTRACIÓN (REGALAR DEFENSAS) =================

def obtener_universos_activos() -> list:
    """🌍 Obtiene lista de universos activos"""
    try:
        from auth_system import obtener_universos
        universos = obtener_universos()
        return [u for u in universos if u.get("activo", True)]
    except Exception:
        return []

def obtener_lista_usuarios_por_universo(universo_id: int) -> list:
    """👥 Obtiene lista de usuarios registrados en un universo específico"""
    from database import UNIVERSOS_DIR
    usuarios_file = os.path.join(UNIVERSOS_DIR, f"universo_{universo_id}", "data", "usuarios.json")
    usuarios_data = load_json(usuarios_file, {})
    resultado = []
    for uid_str, data in usuarios_data.items():
        uid = int(uid_str)
        username = data.get("username", f"Usuario {uid}")
        resultado.append((uid, username))
    return resultado

def obtener_todos_usuarios_por_universo(universo_id: int) -> list:
    """👥 Obtiene lista de IDs de usuarios registrados en un universo específico"""
    from database import UNIVERSOS_DIR
    usuarios_file = os.path.join(UNIVERSOS_DIR, f"universo_{universo_id}", "data", "usuarios.json")
    usuarios_data = load_json(usuarios_file, {})
    return [int(uid) for uid in usuarios_data.keys()]

def buscar_usuarios_por_nombre(usuarios: list, termino: str) -> list:
    """🔍 Busca usuarios por nombre (insensible a mayúsculas)"""
    termino = termino.lower().strip()
    resultados = []
    for uid, nombre in usuarios:
        if termino in nombre.lower() or termino in str(uid):
            resultados.append((uid, nombre))
    return resultados

def obtener_username_display(user_id: int) -> str:
    """Obtiene username formateado para mostrar"""
    from auth_system import obtener_usuario_global
    usuario = obtener_usuario_global(user_id)
    username = usuario.get("username", f"Usuario {user_id}")
    if not username.startswith('@'):
        return f"@{username}"
    return username

@requiere_admin
async def admin_regalar_defensa_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🛡️ Menú principal para regalar defensas (ADMIN) - PRIMERO SELECCIONAR UNIVERSO"""
    query = update.callback_query
    await query.answer()

    universos = obtener_universos_activos()

    if not universos:
        await enviar_menu_con_foto(
            update,
            "❌ <b>No hay universos activos</b>\n\nPrimero crea un universo en el panel de administración global.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")]],
            "HTML",
            "themas/admin_defensa.jpg"
        )
        return

    mensaje = (
        f"🌠 ──────────────── 🌠\n"
        f"🛡️ <b>REGALAR DEFENSAS</b>\n"
        f"🌠 ──────────────── 🌠\n\n"
        f"🌍 <b>SELECCIONA EL UNIVERSO</b>\n\n"
        f"Selecciona a que universo quieres regalar las defensas:\n"
    )

    keyboard = []
    for universo in universos:
        universo_id = universo.get("id")
        nombre = universo.get("nombre", f"Universo {universo_id}")
        keyboard.append([InlineKeyboardButton(
            f"🌍 {nombre}",
            callback_data=f"admin_defensa_universo_{universo_id}"
        )])

    keyboard.append([InlineKeyboardButton("◀️ CANCELAR", callback_data="panel_admin")])

    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", "themas/admin_defensa.jpg")

    return SELECCIONAR_UNIVERSO_ADMIN

@requiere_admin
async def admin_seleccionar_universo_defensa(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🌍 Selecciona el universo y muestra lista de usuarios"""
    query = update.callback_query
    await query.answer()

    universo_id = int(query.data.split("_")[3])
    context.user_data['admin_defensa_universo'] = universo_id

    usuarios = obtener_lista_usuarios_por_universo(universo_id)
    if not usuarios:
        await enviar_menu_con_foto(
            update,
            f"❌ No hay usuarios registrados en el universo {universo_id}.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_regalar_defensa")]],
            "HTML",
            "themas/admin_defensa.jpg"
        )
        return

    context.user_data['admin_defensa_usuarios'] = usuarios
    context.user_data['admin_defensa_pagina'] = 0

    return await admin_mostrar_seleccion_usuario_defensa(update, context, 0)

async def admin_mostrar_seleccion_usuario_defensa(update: Update, context: ContextTypes.DEFAULT_TYPE, pagina: int):
    """👥 Muestra lista paginada de usuarios"""
    query = update.callback_query
    usuarios = context.user_data.get('admin_defensa_usuarios', [])
    total = len(usuarios)
    por_pagina = USUARIOS_POR_PAGINA
    total_paginas = max(1, (total + por_pagina - 1) // por_pagina)
    pagina = max(0, min(pagina, total_paginas - 1))
    inicio = pagina * por_pagina
    fin = min(inicio + por_pagina, total)

    texto = (
        f"🌠 ──────────────── 🌠\n"
        f"👥 <b>SELECCIONAR USUARIO</b> (pag {pagina+1}/{total_paginas})\n"
        f"🌠 ──────────────── 🌠\n\n"
    )

    keyboard = []
    for uid, nombre in usuarios[inicio:fin]:
        texto += f"👤 {nombre}\n"
        keyboard.append([InlineKeyboardButton(
            f"👤 {nombre[:20]}",
            callback_data=f"admin_defensa_user_{uid}"
        )])

    nav = []
    if pagina > 0:
        nav.append(InlineKeyboardButton("⬅️ ANTERIOR", callback_data=f"admin_defensa_page:{pagina-1}"))
    if pagina < total_paginas - 1:
        nav.append(InlineKeyboardButton("➡️ SIGUIENTE", callback_data=f"admin_defensa_page:{pagina+1}"))
    if nav:
        keyboard.append(nav)

    keyboard.append([InlineKeyboardButton("📋 TODOS", callback_data="admin_defensa_todos")])
    keyboard.append([InlineKeyboardButton("🔍 BUSCAR", callback_data="admin_defensa_buscar")])
    keyboard.append([InlineKeyboardButton("◀️ CANCELAR", callback_data="panel_admin")])

    await enviar_menu_con_foto(update, texto, keyboard, "HTML", "themas/admin_defensa.jpg")

    return SELECCIONAR_USUARIO_ADMIN

async def admin_cambiar_pagina_defensa(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📄 Cambia de página en la lista de usuarios"""
    query = update.callback_query
    await query.answer()
    pagina = int(query.data.split(":")[1])
    await admin_mostrar_seleccion_usuario_defensa(update, context, pagina)

async def admin_iniciar_busqueda_defensa(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🔍 Inicia búsqueda de usuario"""
    query = update.callback_query
    await query.answer()
    # Prompt: sin imagen
    await query.edit_message_text(
        "🔍 Escribe el nombre o ID del usuario a buscar:\n\n"
        "<i>Escribe /cancelar para volver</i>",
        parse_mode="HTML"
    )
    return ESPERANDO_BUSQUEDA_ADMIN

async def admin_procesar_busqueda_defensa(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📝 Procesa búsqueda de usuario"""
    termino = update.message.text.strip()
    usuarios = context.user_data.get('admin_defensa_usuarios', [])
    filtrados = buscar_usuarios_por_nombre(usuarios, termino)

    if not filtrados:
        await update.message.reply_text(
            f"❌ No se encontraron usuarios con '{termino}'.",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("🔍 INTENTAR DE NUEVO", callback_data="admin_defensa_buscar"),
                InlineKeyboardButton("◀️ CANCELAR", callback_data="panel_admin")
            ]])
        )
        return ESPERANDO_BUSQUEDA_ADMIN

    context.user_data['admin_defensa_usuarios'] = filtrados
    context.user_data['admin_defensa_pagina'] = 0

    class FakeQuery:
        def __init__(self, message, from_user):
            self.message = message
            self.from_user = from_user
        async def answer(self): pass
        async def edit_message_text(self, text, reply_markup, parse_mode):
            await self.message.reply_text(text, reply_markup=reply_markup, parse_mode=parse_mode)

    fake_query = FakeQuery(update.message, update.effective_user)
    update.callback_query = fake_query
    await admin_mostrar_seleccion_usuario_defensa(update, context, 0)
    return SELECCIONAR_USUARIO_ADMIN

async def admin_limpiar_busqueda_defensa(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🧹 Limpia búsqueda y muestra todos"""
    query = update.callback_query
    await query.answer()
    universo_id = context.user_data.get('admin_defensa_universo')
    usuarios = obtener_lista_usuarios_por_universo(universo_id)
    context.user_data['admin_defensa_usuarios'] = usuarios
    context.user_data['admin_defensa_pagina'] = 0
    await admin_mostrar_seleccion_usuario_defensa(update, context, 0)

async def admin_seleccionar_usuario_defensa(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """👤 Selecciona usuario para regalar defensas"""
    query = update.callback_query
    await query.answer()

    if query.data == "admin_defensa_todos":
        context.user_data['admin_defensa_todos'] = True
        texto_usuario = "A TODOS los usuarios del universo"
    else:
        user_id = int(query.data.split("_")[3])
        context.user_data['admin_defensa_user'] = user_id
        context.user_data['admin_defensa_todos'] = False
        texto_usuario = f"@{obtener_username_display(user_id)}"

    mensaje = (
        f"🌠 ──────────────── 🌠\n"
        f"🛡️ <b>REGALAR DEFENSAS</b>\n"
        f"🌠 ──────────────── 🌠\n\n"
        f"👤 Usuario: {texto_usuario}\n\n"
        f"Selecciona el tipo de defensa:\n\n"
    )

    keyboard = []
    for def_id, config in CONFIG_DEFENSAS.items():
        keyboard.append([InlineKeyboardButton(
            f"{config['icono']} {config['nombre']}",
            callback_data=f"admin_defensa_tipo_{def_id}"
        )])

    keyboard.append([InlineKeyboardButton("◀️ CANCELAR", callback_data="panel_admin")])

    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", "themas/admin_defensa.jpg")

    return INGRESAR_DEFENSA_ADMIN

async def admin_seleccionar_tipo_defensa(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🛡️ Selecciona el tipo de defensa a regalar"""
    query = update.callback_query
    await query.answer()

    def_id = query.data.replace("admin_defensa_tipo_", "")
    context.user_data['admin_defensa_tipo'] = def_id

    config = CONFIG_DEFENSAS[def_id]
    # Prompt: sin imagen
    await query.edit_message_text(
        f"🌠 ──────────────── 🌠\n"
        f"🛡️ <b>REGALAR {config['nombre']}</b>\n"
        f"🌠 ──────────────── 🌠\n\n"
        f"Escribe la <b>CANTIDAD</b> de defensas a regalar:\n\n"
        f"<i>Ejemplo: 100</i>\n\n"
        f"🌠 ──────────────── 🌠",
        parse_mode="HTML"
    )
    return INGRESAR_CANTIDAD_ADMIN

async def admin_ingresar_cantidad_defensa(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📥 Recibe cantidad y ejecuta el regalo"""
    try:
        cantidad = int(update.message.text.strip())
    except ValueError:
        await update.message.reply_text("❌ Por favor, ingresa un número válido.")
        return INGRESAR_CANTIDAD_ADMIN

    if cantidad <= 0 or cantidad > 1000000:
        await update.message.reply_text("❌ La cantidad debe ser entre 1 y 1,000,000.")
        return INGRESAR_CANTIDAD_ADMIN

    user_id = update.effective_user.id
    admin_username = AuthSystem.obtener_username(user_id)
    universo_id = context.user_data.get('admin_defensa_universo')
    def_id = context.user_data.get('admin_defensa_tipo')
    target_user = context.user_data.get('admin_defensa_user')
    es_todos = context.user_data.get('admin_defensa_todos', False)

    if es_todos:
        usuarios = obtener_todos_usuarios_por_universo(universo_id)
        procesados = 0
        for uid in usuarios:
            try:
                defensas = obtener_defensas_ubicacion(uid, universo_id)
                defensas[def_id] = defensas.get(def_id, 0) + cantidad
                guardar_defensas_ubicacion(uid, defensas, universo_id)
                procesados += 1
                try:
                    await context.bot.send_message(
                        chat_id=uid,
                        text=(
                            f"🎁 <b>¡HAS RECIBIDO DEFENSAS!</b>\n\n"
                            f"🛡️ {CONFIG_DEFENSAS[def_id]['icono']} {CONFIG_DEFENSAS[def_id]['nombre']} x{cantidad}\n"
                            f"👑 Admin: {admin_username}\n\n"
                            f"🌍 Universo: {universo_id}"
                        ),
                        parse_mode="HTML"
                    )
                except Exception as e:
                    logger.error(f"Error notificando a {uid}: {e}")
            except Exception as e:
                logger.error(f"Error regalando defensa a {uid}: {e}")

        mensaje = (
            f"✅ <b>DEFENSAS REGALADAS A TODOS</b>\n\n"
            f"🛡️ {CONFIG_DEFENSAS[def_id]['icono']} {CONFIG_DEFENSAS[def_id]['nombre']} x{cantidad}\n"
            f"👥 Usuarios afectados: {procesados}\n"
            f"👑 Admin: {admin_username}\n"
            f"🌍 Universo: {universo_id}"
        )
    else:
        defensas = obtener_defensas_ubicacion(target_user, universo_id)
        defensas[def_id] = defensas.get(def_id, 0) + cantidad
        guardar_defensas_ubicacion(target_user, defensas, universo_id)

        try:
            await context.bot.send_message(
                chat_id=target_user,
                text=(
                    f"🎁 <b>¡HAS RECIBIDO DEFENSAS!</b>\n\n"
                    f"🛡️ {CONFIG_DEFENSAS[def_id]['icono']} {CONFIG_DEFENSAS[def_id]['nombre']} x{cantidad}\n"
                    f"👑 Admin: {admin_username}\n\n"
                    f"🌍 Universo: {universo_id}"
                ),
                parse_mode="HTML"
            )
        except Exception as e:
            logger.error(f"Error notificando a {target_user}: {e}")

        mensaje = (
            f"✅ <b>DEFENSAS REGALADAS</b>\n\n"
            f"🛡️ {CONFIG_DEFENSAS[def_id]['icono']} {CONFIG_DEFENSAS[def_id]['nombre']} x{cantidad}\n"
            f"👤 Usuario: @{obtener_username_display(target_user)}\n"
            f"👑 Admin: {admin_username}\n"
            f"🌍 Universo: {universo_id}"
        )

    keyboard = [
        [InlineKeyboardButton("🛡️ SEGUIR REGALANDO", callback_data="admin_regalar_defensa")],
        [InlineKeyboardButton("◀️ VOLVER AL PANEL", callback_data="panel_admin")]
    ]
    # Resultado: sin imagen
    await update.message.reply_text(mensaje, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")

    for key in ['admin_defensa_user', 'admin_defensa_todos', 'admin_defensa_tipo', 'admin_defensa_usuarios', 'admin_defensa_pagina']:
        context.user_data.pop(key, None)

    return ConversationHandler.END

# ================= 🔔 TAREA PROGRAMADA =================

async def procesar_colas_background(context: ContextTypes.DEFAULT_TYPE):
    """🔄 Procesa colas de defensa de todos los usuarios en todos los universos"""
    logger.info("🔄 Procesando colas de defensa...")

    try:
        from auth_system import obtener_universos
        universos = obtener_universos()
    except Exception as e:
        logger.warning(f"⚠️ No se pudo listar universos: {e}")
        return

    for universo in universos:
        universo_id = universo.get("id")
        if universo_id and universo.get("activo", True):
            logger.info(f"🌍 Procesando defensas en universo {universo_id}...")
            colas_data = load_json("colas_defensa.json", {}, universo_id=universo_id)
            for user_id_str in colas_data.keys():
                try:
                    user_id = int(user_id_str)
                    procesar_cola(user_id, universo_id)
                except Exception as e:
                    logger.error(f"❌ Error procesando cola de {user_id_str} en universo {universo_id}: {e}")

    logger.info("✅ Colas de defensa procesadas")

# ================= FUNCIONES DE COMPATIBILIDAD PARA RIFAS =================
def obtener_defensas(user_id: int, universo_id: int = None) -> dict:
    """
    🔄 Retorna las defensas del usuario en el planeta (sin luna).
    Compatibilidad con rifas.py
    """
    return obtener_defensas_ubicacion(user_id, universo_id, luna_id=None)

def guardar_defensas(user_id: int, defensas: dict, universo_id: int = None) -> bool:
    """
    🔄 Guarda las defensas del usuario en el planeta (sin luna).
    Compatibilidad con rifas.py
    """
    return guardar_defensas_ubicacion(user_id, defensas, universo_id, luna_id=None)

# ================= CONVERSATION HANDLER DE ADMIN =================

def obtener_conversation_handler_admin_defensas():
    """🛠️ Retorna el ConversationHandler para regalar defensas"""

    admin_conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(admin_regalar_defensa_menu, pattern="^admin_regalar_defensa$")],
        states={
            SELECCIONAR_UNIVERSO_ADMIN: [
                CallbackQueryHandler(admin_seleccionar_universo_defensa, pattern="^admin_defensa_universo_")
            ],
            SELECCIONAR_USUARIO_ADMIN: [
                CallbackQueryHandler(admin_cambiar_pagina_defensa, pattern="^admin_defensa_page:"),
                CallbackQueryHandler(admin_iniciar_busqueda_defensa, pattern="^admin_defensa_buscar$"),
                CallbackQueryHandler(admin_limpiar_busqueda_defensa, pattern="^admin_defensa_limpiar_busqueda$"),
                CallbackQueryHandler(admin_seleccionar_usuario_defensa, pattern="^admin_defensa_user_"),
                CallbackQueryHandler(admin_seleccionar_usuario_defensa, pattern="^admin_defensa_todos$"),
            ],
            ESPERANDO_BUSQUEDA_ADMIN: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, admin_procesar_busqueda_defensa),
                CommandHandler("cancelar", lambda u,c: ConversationHandler.END)
            ],
            INGRESAR_DEFENSA_ADMIN: [
                CallbackQueryHandler(admin_seleccionar_tipo_defensa, pattern="^admin_defensa_tipo_")
            ],
            INGRESAR_CANTIDAD_ADMIN: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, admin_ingresar_cantidad_defensa)
            ],
        },
        fallbacks=[
            CommandHandler("cancelar", lambda u,c: ConversationHandler.END),
            CallbackQueryHandler(lambda u,c: ConversationHandler.END, pattern="^panel_admin$")
        ],
        name="admin_defensas",
        persistent=False
    )

    return admin_conv

# ================= 🆕 CONVERSATION HANDLER PARA CANTIDAD PERSONALIZADA =================

def obtener_conversation_handler_personalizar_defensa():
    """🛠️ ConversationHandler que captura la cantidad personalizada de defensas.
    Espejo del de flota.py: mismo patrón, mismo comportamiento."""
    return ConversationHandler(
        entry_points=[
            CallbackQueryHandler(
                personalizar_cantidad_defensa_handler,
                pattern=r"^personalizar_defensa_"   # 👈 Solo captura callbacks de defensas
            )
        ],
        states={
            ESPERANDO_CANTIDAD_PERSONALIZADA: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_cantidad_personalizada_defensa),
                CommandHandler("cancelar", lambda u,c: ConversationHandler.END),
            ],
        },
        fallbacks=[
            CommandHandler("cancelar", lambda u,c: ConversationHandler.END),
        ],
        name="defensa_personalizar",
        persistent=False,
        allow_reentry=True,
    )

# ================= 🔥 FUNCIONES PARA GUERRA Y UTILIDADES =================

def calcular_poder_defensas(defensas: dict) -> int:
    """
    ⚔️ Calcula el poder de ataque total de un conjunto de defensas.
    Útil para guerra.py y simulaciones de combate.
    """
    poder = 0
    for def_id, cant in defensas.items():
        if cant > 0 and def_id in CONFIG_DEFENSAS:
            poder += CONFIG_DEFENSAS[def_id].get("ataque", 0) * cant
    return poder

def calcular_poder_total_defensas(defensas: dict) -> int:
    """⚔️ Alias de calcular_poder_defensas()."""
    return calcular_poder_defensas(defensas)

def obtener_total_defensas(defensas: dict) -> int:
    """📊 Cuenta el número total de defensas."""
    return sum(defensas.values())

def filtrar_defensas_combate(defensas: dict) -> dict:
    """⚔️ Filtra solo las defensas con ataque > 0."""
    return {def_id: cant for def_id, cant in defensas.items()
            if cant > 0 and def_id in CONFIG_DEFENSAS and CONFIG_DEFENSAS[def_id].get("ataque", 0) > 0}

def es_defensa_combate(def_id: str) -> bool:
    """⚔️ Verifica si una defensa tiene ataque > 0."""
    return def_id in CONFIG_DEFENSAS and CONFIG_DEFENSAS[def_id].get("ataque", 0) > 0

def obtener_icono_defensa(def_id: str) -> str:
    """🎨 Obtiene el icono de una defensa."""
    return CONFIG_DEFENSAS.get(def_id, {}).get("icono", "🛡️")

def obtener_nombre_defensa(def_id: str) -> str:
    """📖 Obtiene el nombre de una defensa."""
    return CONFIG_DEFENSAS.get(def_id, {}).get("nombre", def_id)

# ================= EXPORTAR =================

__all__ = [
    # Jugadores
    'menu_defensa_principal',
    'submenu_defensa',
    'confirmar_construccion_defensa_handler',
    'comprar_defensa_handler',
    'ver_cola_defensa_handler',
    'cancelar_construccion_defensa_handler',
    'personalizar_cantidad_defensa_handler',
    'recibir_cantidad_personalizada_defensa',
    'procesar_colas_background',
    # Administración
    'admin_regalar_defensa_menu',
    'obtener_conversation_handler_admin_defensas',
    # 🆕 Cantidad personalizada
    'obtener_conversation_handler_personalizar_defensa',
    # Datos
    'CONFIG_DEFENSAS',
    'obtener_defensas_ubicacion',
    'guardar_defensas_ubicacion',
    'obtener_recursos_ubicacion',
    'guardar_recursos_ubicacion',
    'obtener_bonificacion_ingeniero',
    'obtener_factor_defensa_raza',
    'obtener_factor_escudo_raza',
    # Compatibilidad para rifas
    'obtener_defensas',
    'guardar_defensas',
    # 🔥 NUEVAS FUNCIONES PARA GUERRA
    'calcular_poder_defensas',
    'calcular_poder_total_defensas',
    'obtener_total_defensas',
    'filtrar_defensas_combate',
    'es_defensa_combate',
    'obtener_icono_defensa',
    'obtener_nombre_defensa'
]
