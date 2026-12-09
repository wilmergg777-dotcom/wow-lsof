#!/usr/bin/env python3
# -*- coding: utf-8 -*-

# guerra.py - NUEVO SISTEMA DE GUERRA AVANZADO (independiente)
# ✅ Selector de naves con botones (+ y -)
# ✅ Selector de defensas con botones (+ y -)
# ✅ Envío combinado de naves + defensas
# ✅ Simulación de combate con rondas
# ✅ Cálculo de bajas de naves y defensas
# ✅ Devolución de sobrevivientes a cada jugador
# ✅ Informe detallado con rondas
# ✅ Menú con estadísticas mejoradas (naves + defensas por miembro)
# ✅ Coexiste con sistema_misiones (usa prefijo war_)
# ✅ Multiuniverso
# ✅ Bonificaciones de oficiales y razas
# ✅ Misiones diarias (naves destruidas, batallas ganadas)
# ✅ Verificación de temporada activa antes de mostrar el menú
# ✅ Integración con admin_guerra.py para activación/desactivación global
# ✅ CORREGIDO: Sin consumo de deuterio en envíos
# ✅ CORREGIDO: Selector de defensas permite envío solo con naves
# ✅ CORREGIDO: Menú principal muestra tiempo restante en cuenta regresiva
# ✅ CORREGIDO: Botón ENVIAR solo visible si hay guerra activa
# ✅ CORREGIDO: Botón ADMIN GUERRA solo visible para administradores
# ✅ CORREGIDO: Duración de guerra cambiada a 7 horas
# ✅ NUEVO: Notificaciones a todos los miembros al declarar guerra
# ✅ NUEVO: Notificaciones con resultado al finalizar la guerra (diferenciadas)
# ✅ NUEVO: Visualización de puntos WAR acumulados y retirables
# ✅ NUEVO: Muestra aportaciones de la última guerra en lugar del acumulado histórico
# ✅ NUEVO: Botón "VOLVER" en mensaje "No hay rivales disponibles"
# ✅ NUEVO: Botón "VER GUERRA" en notificación de guerra declarada (sin línea de comando)
# ✅ NUEVO: Resumen de guerra con puntos individuales por jugador (top 5 por bando)
# ✅ NUEVO: Puntos asignados al final de la guerra según daño infligido (máx 20)
# ✅ NUEVO: Procesamiento automático de guerras en background (scheduler)
# ✅ CORREGIDO: Almacenamiento de alianza_id en participantes para simulación correcta
# ✅ CORREGIDO: Simulación usa el alianza_id guardado, evitando errores de identificación
# ✅ CORREGIDO: Informe detallado muestra naves enviadas y pérdidas por jugador
# ✅ CORREGIDO: Puntos reducidos a escala 1-20 (basados en bajas)
# ✅ CORREGIDO: Perdedor con un solo jugador ahora recibe puntos
# ✅ NUEVO: Emparejamiento adaptativo con fallback (siempre hay rivales)
# ✅ NUEVO: Sincronización automática de WAR Points con el banco al finalizar la guerra
# ✅ NUEVO: Sistema de condiciones climáticas (22 climas con efectos en combate)
# ✅ NUEVO: Cofres de batalla (I-VII) con rareza y cantidades variables
# ✅ NUEVO: Inventario de cofres en inventario.json
# ✅ MEJORADO: Informe de batalla con paginación (4 rondas por página)
# ✅ MEJORADO: Mensajes de resultado con bajas separadas (naves / defensas)
# 📸 MODIFICADO: Menús con imágenes personalizadas
#    - guerra1.jpg: menú principal (1) y panel admin (4)
#    - guerraf.jpg: selector de naves (2)
#    - guerrad.jpg: selector de defensas (3)
#    - guerrar.jpg: ranking global (5)
#    - guerrai.jpg: informe detallado (6)
#    - guerran.jpg: notificaciones (7)
# 🔧 CORREGIDO: Separadores ajustados a 20 caracteres
# 🔒 FIX: safe_answer() + _safe_edit_guerra() para evitar crashes por query expirado/foto
# 🔒 FIX: import de defensa corregido (obtener_defensas/guardar_defensas, no _ubicacion)
# 🔒 FIX: doble query.answer() en war_ajustar_naves/war_ajustar_defensas eliminado
# 🔒 FIX: import de login con fallback + _obtener_username_seguro()
# 🔒 FIX: parseo robusto de callback war_atacar (split "_" con alianza_id que puede tener "_")
# 🔒 FIX: procesar_guerras_finalizadas dentro de try/finally para restaurar universo
# 🔒 FIX: war_admin_panel valida alianza_id None
# 🔒 FIX: simular_combate_guerra documenta el uso de user_id=0 (botín no implementado aún)
# 🔒 FIX: enviar_menu_con_foto con keyboard=[] en vez de None
# 🔒 FIX: eliminar imports innecesarios (Dict, List, Tuple)
# 🔒 FIX: import BadRequest
# 🔒 FIX CRÍTICO: eliminar backslash escapado dentro de f-strings anidados en war_menu
#    (líneas ~1809-1811). Python <3.12 no admite \" dentro de {...} de un f-string.
#    Ahora se precalculan los items fuera del f-string.

import os
import random
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.error import BadRequest
from telegram.ext import ContextTypes, CallbackQueryHandler

from log_config import setup_module_logger
logger = setup_module_logger(__name__)

# ========== 🔒 IMPORTS CON FALLBACK ==========
try:
    from login import AuthSystem, requiere_login, requiere_admin
except ImportError:
    try:
        from auth_system import requiere_login, requiere_admin
    except ImportError:
        def requiere_login(func):
            return func
        def requiere_admin(func):
            return func
    class _AuthSystemFallback:
        @staticmethod
        def obtener_username(user_id):
            try:
                from auth_system import obtener_username
                return obtener_username(user_id)
            except Exception:
                return f"@{user_id}"
    AuthSystem = _AuthSystemFallback
    logger.warning("⚠️ [guerra] login.AuthSystem no disponible, usando fallback")

from database import load_json, save_json, set_current_universo, get_current_universo, clear_current_universo
from utils import abreviar_numero, formatear_tiempo
from auth_system import enviar_menu_con_foto

# ========== RUTAS DE IMÁGENES ==========
BASE_DIR = Path(__file__).resolve().parent
IMAGEN_GUERRA1 = os.path.join(BASE_DIR, "themas", "guerra1.jpg")
IMAGEN_GUERRAF = os.path.join(BASE_DIR, "themas", "guerraf.jpg")
IMAGEN_GUERRAD = os.path.join(BASE_DIR, "themas", "guerrad.jpg")
IMAGEN_GUERRAR = os.path.join(BASE_DIR, "themas", "guerrar.jpg")
IMAGEN_GUERRAI = os.path.join(BASE_DIR, "themas", "guerrai.jpg")
IMAGEN_GUERRAN = os.path.join(BASE_DIR, "themas", "guerran.jpg")

# ================= 🔒 HELPER: safe_answer =================
async def safe_answer(query, text=None, show_alert=False):
    """Responde el callback_query de forma segura."""
    if not query:
        return False
    try:
        if text is not None:
            await query.answer(text=text, show_alert=show_alert)
        else:
            await query.answer()
        return True
    except BadRequest as e:
        s = str(e)
        if "Query is too old" in s or "query id is invalid" in s or "query is too old" in s.lower():
            logger.warning("⚠️ [guerra] Query expirado, ignorando answer()")
            return False
        elif "already answered" in s.lower() or "query is already" in s.lower():
            logger.debug("ℹ️ [guerra] Query ya respondido, ignorando answer()")
            return False
        else:
            logger.error(f"❌ [guerra] Error al responder query: {e}")
            return False
    except Exception as e:
        logger.error(f"❌ [guerra] Error inesperado al responder query: {e}")
        return False

# ================= 🔒 HELPER: edición segura =================
async def _safe_edit_guerra(query, text=None, **kwargs):
    """Edita mensaje sin fallar si tiene foto. Cae a edit_message_caption."""
    if not query:
        return None
    try:
        return await query.edit_message_text(text=text, **kwargs)
    except BadRequest as e:
        s = str(e).lower()
        if "no text in the message to edit" in s:
            cap_kwargs = {}
            for k in ("parse_mode", "reply_markup", "disable_notification"):
                if k in kwargs and kwargs[k] is not None:
                    cap_kwargs[k] = kwargs[k]
            try:
                return await query.edit_message_caption(caption=text, **cap_kwargs)
            except BadRequest as e2:
                s2 = str(e2).lower()
                if "message is not modified" in s2:
                    return None
                elif "query is too old" in s2 or "query id is invalid" in s2:
                    return None
                logger.error(f"❌ [guerra] Error editando caption: {e2}")
                return None
        elif "message is not modified" in s:
            return None
        elif "query is too old" in s or "query id is invalid" in s:
            return None
        logger.error(f"❌ [guerra] Error editando mensaje: {e}")
        return None
    except Exception as e:
        logger.error(f"❌ [guerra] Error inesperado al editar: {e}")
        return None

# ================= 🔒 HELPER: obtener username seguro =================
def _obtener_username_seguro(user_id: int) -> str:
    """Obtiene username con fallbacks."""
    try:
        if hasattr(AuthSystem, 'obtener_username'):
            u = AuthSystem.obtener_username(user_id)
            if u:
                return u
    except Exception as e:
        logger.debug(f"AuthSystem.obtener_username falló: {e}")
    try:
        from auth_system import obtener_username as auth_username
        u = auth_username(user_id)
        if u:
            return u
    except Exception as e:
        logger.debug(f"auth_system.obtener_username falló: {e}")
    return f"@{user_id}"

# ================= ADMIN GUERRA =================
try:
    from admin_guerra import temporada_activa, cargar_config_guerra
    ADMIN_GUERRA_DISPONIBLE = True
    logger.info("✅ admin_guerra importada en guerra.py")
except ImportError:
    ADMIN_GUERRA_DISPONIBLE = False
    logger.warning("⚠️ admin_guerra no disponible, la guerra siempre estará inactiva")
    def temporada_activa(universo_id):
        return False
    def cargar_config_guerra(universo_id):
        return {}

# ========== 👑 IMPORTAR OFICIALES ==========
try:
    from oficiales import calcular_bonificaciones_totales
    OFICIALES_DISPONIBLE = True
except ImportError:
    OFICIALES_DISPONIBLE = False
    def calcular_bonificaciones_totales(user_id, universo_id):
        return {}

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
    from razas_facciones import obtener_factor_ataque, obtener_factor_defensa
    RAZAS_FACCIONES_DISPONIBLE = True
except ImportError:
    RAZAS_FACCIONES_DISPONIBLE = False
    def obtener_factor_ataque(*args, **kwargs):
        return 1.0
    def obtener_factor_defensa(*args, **kwargs):
        return 1.0

# ========== 🛡️ IMPORTAR DEFENSA (🔒 FIX: nombres correctos) ==========
try:
    from defensa import obtener_defensas, guardar_defensas, CONFIG_DEFENSAS
    DEFENSA_DISPONIBLE = True
    logger.info(f"✅ [guerra] CONFIG_DEFENSAS cargado con {len(CONFIG_DEFENSAS)} defensas")
except ImportError as e:
    DEFENSA_DISPONIBLE = False
    logger.warning(f"⚠️ [guerra] defensa.py no disponible: {e}")
    def obtener_defensas(*args, **kwargs):
        return {}
    def guardar_defensas(*args, **kwargs):
        return False
    CONFIG_DEFENSAS = {}

# 🔒 HELPER: obtener bonificación de ingeniero (con fallback)
def obtener_bonificacion_ingeniero(user_id, universo_id=None):
    """Intenta importar de defensa; si no, devuelve 1.0."""
    try:
        from defensa import obtener_bonificacion_ingeniero as _obt
        return _obt(user_id, universo_id)
    except Exception:
        return 1.0

# 🔥 IMPORTACIÓN DE CONFIG_NAVES
try:
    from flota import obtener_flota, guardar_flota, CONFIG_NAVES
    FLOTA_DISPONIBLE = True
    logger.info(f"✅ CONFIG_NAVES cargado con {len(CONFIG_NAVES)} naves")
except ImportError:
    FLOTA_DISPONIBLE = False
    def obtener_flota(*args, **kwargs):
        return {}
    def guardar_flota(*args, **kwargs):
        return False
    CONFIG_NAVES = {}
    logger.warning("⚠️ CONFIG_NAVES no disponible, las naves tendrán poder 0")

# ========== 🔥 IMPORTAR FUNCIONES DEL BANCO ==========
BANCO_DISPONIBLE = False
try:
    from banco_principal import (
        obtener_usuario_banco,
        guardar_usuario_banco,
        obtener_admin_bancario,
        guardar_admin_bancario,
        es_admin_global
    )
    BANCO_DISPONIBLE = True
    logger.info("✅ Banco principal importado en guerra.py para sincronización")
except ImportError:
    def obtener_usuario_banco(user_id, universo_id):
        return {}
    def guardar_usuario_banco(user_id, data, universo_id):
        return False
    def obtener_admin_bancario(user_id, universo_id):
        return {}
    def guardar_admin_bancario(user_id, data, universo_id):
        return False
    def es_admin_global(user_id):
        return False
    logger.warning("⚠️ Banco no disponible, no se sincronizarán WAR Points con el banco")

# ================= 🏦 SINCRONIZACIÓN CON EL BANCO =================
def sincronizar_war_points_con_banco(user_id: int, puntos: int, universo_id: int) -> bool:
    if not BANCO_DISPONIBLE:
        logger.warning(f"⚠️ Banco no disponible, no se sincronizan WAR Points para usuario {user_id}")
        return False

    try:
        if es_admin_global(user_id):
            admin_data = obtener_admin_bancario(user_id, universo_id)
            if not admin_data:
                logger.warning(f"⚠️ Admin {user_id} no encontrado en admins_bancort.json")
                return False
            admin_data["war_points"] = admin_data.get("war_points", 0) + puntos
            resultado = guardar_admin_bancario(user_id, admin_data, universo_id)
            if resultado:
                logger.info(f"✅ WAR Points sincronizados (admin): +{puntos} para {user_id}")
            return resultado
        else:
            usuario_banco = obtener_usuario_banco(user_id, universo_id)
            if not usuario_banco:
                logger.warning(f"⚠️ Usuario {user_id} no encontrado en usuarios_bancort.json")
                return False
            usuario_banco["war_points"] = usuario_banco.get("war_points", 0) + puntos
            resultado = guardar_usuario_banco(user_id, usuario_banco, universo_id)
            if resultado:
                logger.info(f"✅ WAR Points sincronizados (usuario): +{puntos} para {user_id}")
            return resultado
    except Exception as e:
        logger.error(f"❌ Error al sincronizar WAR Points con el banco para {user_id}: {e}")
        return False

# ================= CONSTANTES =================
DURACION_GUERRA_HORAS = 7
RANGO_EMPAREJAMIENTO = 0.05
MAX_FACTOR = 1.0
STEP_FACTOR = 0.05
MINIMO_MIEMBROS_ALIANZA = 3
MAX_PUNTOS_POR_GUERRA = 20

PESOS_NAVES = {
    "cazador_ligero": 30,
    "cazador_pesado": 60,
    "crucero": 120,
    "nave_batalla": 240,
    "acorazado": 360,
    "destructor": 480,
    "ejecutor": 1500,
    "eclipse": 2500,
    "vengador": 3500,
    "leviatan": 5000,
    "aniquilador": 7000,
    "estrella_muerte": 12000,
    "abantar": 35000,
    "nave_carga_pequena": 18,
    "nave_carga_grande": 36,
    "reciclador": 48,
    "sonda_espionaje": 6,
    "satelite_solar": 12
}

PESOS_DEFENSAS = {
    "lanza_misiles": 80,
    "laser_ligero": 100,
    "laser_pesado": 250,
    "canion_ionico": 150,
    "canion_gauss": 1100,
    "canion_plasma": 3000,
    "canion_lepton": 3500,
    "canion_fotonico": 12000,
    "canion_hidrogeno": 80000,
    "canion_neutronico": 8000,
    "canion_gravitacional": 18000,
    "canion_dimension": 35000,
    "escudo_pequeno": 1,
    "escudo_grande": 1,
    "escudo_artificial": 1,
    "cupula_planetaria": 1,
    "misil_interceptor": 1,
    "misil_interplanetario": 12000
}

# ================= 🌦️ CONDICIONES CLIMÁTICAS =================
CLIMA_CONFIG = {
    "niebla_densa": {
        "nombre": "Niebla Densísima",
        "emoji": "🌫️",
        "factor_ataque": 0.70,
        "factor_defensa": 1.00,
        "factor_bajas": 1.00,
        "factor_botin": 1.00,
        "descripcion": "Una niebla impenetrable envuelve el campo de batalla, los sensores apenas funcionan.",
        "peso": 10
    },
    "tormenta_polvo": {
        "nombre": "Tormenta de Polvo Electrostático",
        "emoji": "🌪️",
        "factor_ataque": 0.75,
        "factor_defensa": 0.90,
        "factor_bajas": 1.00,
        "factor_botin": 1.00,
        "descripcion": "Partículas cargadas oscurecen la visión y desestabilizan los escudos.",
        "peso": 8
    },
    "lluvia_particulas": {
        "nombre": "Lluvia de Partículas Cargadas",
        "emoji": "🌧️",
        "factor_ataque": 0.80,
        "factor_defensa": 1.00,
        "factor_bajas": 1.00,
        "factor_botin": 1.00,
        "descripcion": "Una lluvia de iones distorsiona los sistemas de seguimiento.",
        "peso": 7
    },
    "nube_gas": {
        "nombre": "Nube de Gas Ionizado",
        "emoji": "🌌",
        "factor_ataque": 0.65,
        "factor_defensa": 1.00,
        "factor_bajas": 1.00,
        "factor_botin": 1.00,
        "descripcion": "El gas interestelar dispersa los disparos a larga distancia.",
        "peso": 5
    },
    "tormenta_solar": {
        "nombre": "Tormenta Solar",
        "emoji": "⚡",
        "factor_ataque": 1.00,
        "factor_defensa": 0.70,
        "factor_bajas": 1.00,
        "factor_botin": 1.00,
        "descripcion": "Oleadas de plasma solar desestabilizan los generadores de escudo.",
        "peso": 10
    },
    "erupcion_estelar": {
        "nombre": "Erupción Estelar",
        "emoji": "☀️",
        "factor_ataque": 1.00,
        "factor_defensa": 0.65,
        "factor_bajas": 1.00,
        "factor_botin": 1.00,
        "descripcion": "La estrella expulsa una llamarada que debilita las defensas fijas.",
        "peso": 6
    },
    "onda_gravitatoria": {
        "nombre": "Onda de Choque Gravitatoria",
        "emoji": "🌊",
        "factor_ataque": 1.00,
        "factor_defensa": 0.75,
        "factor_bajas": 1.00,
        "factor_botin": 1.00,
        "descripcion": "Distorsiones gravitatorias abren brechas en los escudos.",
        "peso": 7
    },
    "campo_magnetico": {
        "nombre": "Campo Magnético Inestable",
        "emoji": "🌀",
        "factor_ataque": 1.00,
        "factor_defensa": 0.80,
        "factor_bajas": 1.00,
        "factor_botin": 1.00,
        "descripcion": "Los campos magnéticos erráticos desvían los proyectiles defensivos.",
        "peso": 8
    },
    "lluvia_meteoros": {
        "nombre": "Lluvia de Meteoros",
        "emoji": "☄️",
        "factor_ataque": 1.00,
        "factor_defensa": 1.00,
        "factor_bajas": 1.30,
        "factor_botin": 1.00,
        "descripcion": "Meteoros cruzan el campo de batalla, sembrando caos entre ambas flotas.",
        "peso": 8
    },
    "tormenta_fragmentos": {
        "nombre": "Tormenta de Fragmentos",
        "emoji": "🌠",
        "factor_ataque": 1.00,
        "factor_defensa": 1.00,
        "factor_bajas": 1.25,
        "factor_botin": 1.00,
        "descripcion": "Una nube de restos metálicos perfora cascos sin distinción.",
        "peso": 6
    },
    "explosiones_nova": {
        "nombre": "Explosiones de Nova",
        "emoji": "💥",
        "factor_ataque": 1.00,
        "factor_defensa": 1.00,
        "factor_bajas": 1.20,
        "factor_botin": 1.00,
        "descripcion": "La energía liberada por una estrella moribunda sacude la zona.",
        "peso": 5
    },
    "viento_cosmico": {
        "nombre": "Viento Cósmico Extremo",
        "emoji": "🌪️",
        "factor_ataque": 1.00,
        "factor_defensa": 1.00,
        "factor_bajas": 1.35,
        "factor_botin": 1.00,
        "descripcion": "Ráfagas de viento estelar empujan las naves unas contra otras.",
        "peso": 4
    },
    "nebulosa_mineral": {
        "nombre": "Nebulosa Rica en Minerales",
        "emoji": "💰",
        "factor_ataque": 1.00,
        "factor_defensa": 1.00,
        "factor_bajas": 1.00,
        "factor_botin": 1.50,
        "descripcion": "La nebulosa está llena de vetas de mineral, el botín es más jugoso.",
        "peso": 6
    },
    "vortice_energia": {
        "nombre": "Vórtice de Energía",
        "emoji": "🌀",
        "factor_ataque": 1.00,
        "factor_defensa": 1.00,
        "factor_bajas": 1.00,
        "factor_botin": 1.00,
        "descripcion": "El vórtice drena energía de las naves, necesitarás más deuterio.",
        "peso": 4
    },
    "campo_cristal": {
        "nombre": "Campo de Asteroides de Cristal",
        "emoji": "🌟",
        "factor_ataque": 1.00,
        "factor_defensa": 1.00,
        "factor_bajas": 1.00,
        "factor_botin": 1.30,
        "descripcion": "Los asteroides están compuestos de cristal puro, fácil de recolectar.",
        "peso": 5
    },
    "campo_asteroides": {
        "nombre": "Campo de Asteroides Densos",
        "emoji": "🌿",
        "factor_ataque": 0.85,
        "factor_defensa": 1.20,
        "factor_bajas": 1.00,
        "factor_botin": 1.00,
        "descripcion": "Los asteroides ofrecen refugio, pero dificultan los disparos.",
        "peso": 8
    },
    "nube_plasma": {
        "nombre": "Nube de Plasma",
        "emoji": "🌌",
        "factor_ataque": 1.20,
        "factor_defensa": 0.80,
        "factor_bajas": 1.00,
        "factor_botin": 1.00,
        "descripcion": "El plasma ionizado potencia los rayos, pero desgasta los escudos.",
        "peso": 7
    },
    "eclipse_sol": {
        "nombre": "Eclipse de Sol",
        "emoji": "🌓",
        "factor_ataque": 1.15,
        "factor_defensa": 0.90,
        "factor_bajas": 1.00,
        "factor_botin": 1.00,
        "descripcion": "La oscuridad permite maniobras furtivas, pero la defensa se resiente.",
        "peso": 6
    },
    "lluvia_estrellas": {
        "nombre": "Lluvia de Estrellas Fugaces",
        "emoji": "🌠",
        "factor_ataque": 1.10,
        "factor_defensa": 0.90,
        "factor_bajas": 1.00,
        "factor_botin": 1.00,
        "descripcion": "Un espectáculo celestial inspira a los atacantes, pero desconcentra a los defensores.",
        "peso": 7
    },
    "agujero_gusano": {
        "nombre": "Agujero de Gusano Temporal",
        "emoji": "🌀",
        "factor_ataque": 1.00,
        "factor_defensa": 1.00,
        "factor_bajas": 1.50,
        "factor_botin": 1.00,
        "descripcion": "Un agujero de gusano inestable transporta naves fuera de la batalla.",
        "peso": 2
    },
    "singularidad": {
        "nombre": "Singularidad Cercana",
        "emoji": "⚫",
        "factor_ataque": 0.50,
        "factor_defensa": 0.50,
        "factor_bajas": 2.00,
        "factor_botin": 1.00,
        "descripcion": "La cercanía de un agujero negro afecta a todo, es un caos total.",
        "peso": 1
    },
    "aurora_cosmica": {
        "nombre": "Aurora Cósmica",
        "emoji": "🌈",
        "factor_ataque": 1.20,
        "factor_defensa": 1.20,
        "factor_bajas": 1.00,
        "factor_botin": 1.00,
        "descripcion": "La aurora permite una sincronización perfecta, todas las naves luchan mejor.",
        "peso": 3
    }
}

def obtener_clima_aleatorio() -> str:
    climas = list(CLIMA_CONFIG.keys())
    pesos = [CLIMA_CONFIG[c]["peso"] for c in climas]
    return random.choices(climas, weights=pesos, k=1)[0]

# ================= 📦 INVENTARIO DE COFRES =================
EMOJI_COFRE = "📦"
ORDEN_COFRES = ["VII", "VI", "V", "IV", "III", "II", "I"]

def obtener_inventario_usuario(user_id: int, universo_id: int = None) -> dict:
    if universo_id is None:
        universo_id = get_current_universo()
    inventario = load_json("inventario.json", {}, universo_id=universo_id)
    if not isinstance(inventario, dict):
        return {}
    uid = str(user_id)
    entrada = inventario.get(uid, {})
    if not isinstance(entrada, dict):
        return {}
    cofres = entrada.get("cofres", {})
    return cofres if isinstance(cofres, dict) else {}

def guardar_cofre_usuario(user_id: int, cofre: str, cantidad: int = 1, universo_id: int = None) -> bool:
    if universo_id is None:
        universo_id = get_current_universo()
    try:
        inventario = load_json("inventario.json", {}, universo_id=universo_id)
        if not isinstance(inventario, dict):
            inventario = {}
        uid = str(user_id)
        if uid not in inventario or not isinstance(inventario[uid], dict):
            inventario[uid] = {"cofres": {}}
        cofres = inventario[uid].get("cofres", {})
        if not isinstance(cofres, dict):
            cofres = {}
        clave = f"Cofre {cofre}"
        cofres[clave] = cofres.get(clave, 0) + cantidad
        inventario[uid]["cofres"] = cofres
        return save_json("inventario.json", inventario, universo_id=universo_id)
    except Exception as e:
        logger.error(f"❌ Error guardando cofre para {user_id}: {e}")
        return False

def formatear_inventario(cofres: dict) -> str:
    if not cofres or not isinstance(cofres, dict):
        return "Sin cofres"
    partes = []
    for tipo in ORDEN_COFRES:
        clave = f"Cofre {tipo}"
        if clave in cofres and cofres[clave] > 0:
            partes.append(f"{clave}: {cofres[clave]}")
    return " | ".join(partes) if partes else "Sin cofres"

# ================= 🏅 LÓGICA DE COFRES POR PUNTOS =================
def cantidad_cofres_aleatoria(es_rarro: bool = False) -> int:
    if es_rarro:
        return random.randint(1, 2)
    else:
        return random.randint(2, 5)

def calcular_cofre_por_puntos(puntos: int) -> str:
    if puntos <= 2:
        return "I"
    elif puntos <= 5:
        return "II"
    elif puntos <= 8:
        return "III"
    elif puntos <= 11:
        return "IV"
    elif puntos <= 14:
        return "V"
    elif puntos <= 17:
        return "VI"
    else:
        return "VII"

def obtener_cofre_final(puntos: int) -> tuple:
    objetivo = calcular_cofre_por_puntos(puntos)
    if objetivo in ["I", "II", "III", "IV"]:
        return objetivo, False
    if objetivo == "V":
        if random.random() < 0.50:
            return "V", True
        else:
            return "IV", False
    elif objetivo == "VI":
        if random.random() < 0.30:
            return "VI", True
        else:
            return "V", True
    elif objetivo == "VII":
        if random.random() < 0.10:
            return "VII", True
        else:
            return "VI", True
    return objetivo, False

# ================= FUNCIONES DE ALIANZA =================

def obtener_alianza_usuario(user_id: int, universo_id: int = None) -> tuple:
    if universo_id is None:
        universo_id = get_current_universo()
    miembros_data = load_json("alianza_miembros.json", {}, universo_id=universo_id)
    if not isinstance(miembros_data, dict):
        return None, None
    for alianza_id, miembros in miembros_data.items():
        if str(user_id) in miembros:
            datos = load_json("alianza_datos.json", {}, universo_id=universo_id)
            return alianza_id, datos.get(alianza_id, {})
    return None, None

def obtener_miembros_alianza(alianza_id: str, universo_id: int = None) -> dict:
    if universo_id is None:
        universo_id = get_current_universo()
    miembros_data = load_json("alianza_miembros.json", {}, universo_id=universo_id)
    return miembros_data.get(alianza_id, {})

def es_admin_alianza(user_id: int, alianza_id: str, universo_id: int = None) -> bool:
    if universo_id is None:
        universo_id = get_current_universo()
    if not alianza_id:
        return False
    datos = load_json("alianza_datos.json", {}, universo_id=universo_id)
    if datos.get(alianza_id, {}).get("fundador") == user_id:
        return True
    miembros = obtener_miembros_alianza(alianza_id, universo_id)
    return miembros.get(str(user_id), {}).get("rango") == "admin"

# ================= FUNCIONES DE TEMPORADA Y PUNTOS =================

def inicializar_puntos_guerra(universo_id: int = None):
    if universo_id is None:
        universo_id = get_current_universo()
    data = load_json("puntos_guerra.json", {}, universo_id=universo_id)
    if not data:
        save_json("puntos_guerra.json", {
            "temporada_actual": None,
            "nombre_temporada": None,
            "fecha_inicio": None,
            "fecha_fin": None,
            "usuarios": {},
            "historial": []
        }, universo_id=universo_id)

def obtener_estado_temporada(universo_id: int = None) -> dict:
    if universo_id is None:
        universo_id = get_current_universo()
    data = load_json("puntos_guerra.json", {}, universo_id=universo_id)
    return {
        "activa": data.get("temporada_actual") is not None,
        "nombre": data.get("nombre_temporada", ""),
        "fecha_fin": data.get("fecha_fin"),
        "tiempo_restante": _calcular_restante(data.get("fecha_fin"))
    }

def _calcular_restante(fecha_fin_str):
    if not fecha_fin_str:
        return None
    try:
        fin = datetime.fromisoformat(fecha_fin_str)
        seg = max(0, int((fin - datetime.now()).total_seconds()))
        return seg
    except Exception:
        return None

def obtener_puntos_usuario(user_id: int, universo_id: int = None) -> dict:
    if universo_id is None:
        universo_id = get_current_universo()
    data = load_json("puntos_guerra.json", {}, universo_id=universo_id)
    uid = str(user_id)
    if uid not in data.get("usuarios", {}):
        data.setdefault("usuarios", {})[uid] = {
            "puntos": 0,
            "nombre": _obtener_username_seguro(user_id),
            "naves_enviadas": {},
            "defensas_enviadas": {}
        }
        save_json("puntos_guerra.json", data, universo_id=universo_id)
    return data["usuarios"][uid]

def obtener_todos_puntos_alianza(alianza_id: str, universo_id: int = None) -> list:
    if universo_id is None:
        universo_id = get_current_universo()
    miembros = obtener_miembros_alianza(alianza_id, universo_id)
    data = load_json("puntos_guerra.json", {}, universo_id=universo_id)
    usuarios_data = data.get("usuarios", {})
    resultados = []
    for uid_str in miembros:
        info = usuarios_data.get(uid_str, {"puntos": 0, "nombre": f"@{uid_str}"})
        resultados.append({
            "user_id": int(uid_str),
            "nombre": info.get("nombre", f"@{uid_str}"),
            "puntos": info.get("puntos", 0)
        })
    resultados.sort(key=lambda x: x["puntos"], reverse=True)
    return resultados

def obtener_ranking_global(universo_id: int = None) -> list:
    if universo_id is None:
        universo_id = get_current_universo()
    data = load_json("puntos_guerra.json", {}, universo_id=universo_id)
    usuarios_data = data.get("usuarios", {})
    ranking = []
    for uid_str, info in usuarios_data.items():
        alianza_nombre = "Sin alianza"
        alianza_id, _ = obtener_alianza_usuario(int(uid_str), universo_id)
        if alianza_id:
            alianza_data = load_json("alianza_datos.json", {}, universo_id=universo_id)
            alianza_nombre = alianza_data.get(alianza_id, {}).get("nombre", alianza_id)
        ranking.append({
            "user_id": int(uid_str),
            "nombre": info.get("nombre", f"@{uid_str}"),
            "puntos": info.get("puntos", 0),
            "alianza": alianza_nombre
        })
    ranking.sort(key=lambda x: x["puntos"], reverse=True)
    return ranking

def registrar_envio_guerra(user_id: int, naves: dict, defensas: dict, universo_id: int = None):
    if universo_id is None:
        universo_id = get_current_universo()
    data = load_json("puntos_guerra.json", {}, universo_id=universo_id)
    uid = str(user_id)
    if "usuarios" not in data:
        data["usuarios"] = {}
    if uid not in data["usuarios"]:
        data["usuarios"][uid] = {
            "puntos": 0,
            "nombre": _obtener_username_seguro(user_id),
            "naves_enviadas": {},
            "defensas_enviadas": {}
        }
    naves_enviadas = data["usuarios"][uid].get("naves_enviadas", {})
    for nave, cant in naves.items():
        if cant > 0:
            naves_enviadas[nave] = naves_enviadas.get(nave, 0) + cant
    data["usuarios"][uid]["naves_enviadas"] = naves_enviadas
    defensas_enviadas = data["usuarios"][uid].get("defensas_enviadas", {})
    for def_id, cant in defensas.items():
        if cant > 0:
            defensas_enviadas[def_id] = defensas_enviadas.get(def_id, 0) + cant
    data["usuarios"][uid]["defensas_enviadas"] = defensas_enviadas
    save_json("puntos_guerra.json", data, universo_id=universo_id)

def actualizar_puntos_usuario(user_id: int, puntos: int, universo_id: int = None):
    if universo_id is None:
        universo_id = get_current_universo()
    data = load_json("puntos_guerra.json", {}, universo_id=universo_id)
    uid = str(user_id)
    if uid not in data.get("usuarios", {}):
        return
    data["usuarios"][uid]["puntos"] = data["usuarios"][uid].get("puntos", 0) + puntos
    save_json("puntos_guerra.json", data, universo_id=universo_id)

# ================= FUNCIONES DE RECURSOS =================

def calcular_consumo_deuterio(naves: dict) -> int:
    consumo = 0
    for nave_id, cant in naves.items():
        if nave_id in CONFIG_NAVES:
            consumo += CONFIG_NAVES[nave_id].get("consumo", 20) * cant
    return consumo

def descontar_recursos_guerra(user_id: int, naves: dict, universo_id: int = None) -> bool:
    if universo_id is None:
        universo_id = get_current_universo()
    recursos_data = load_json("recursos.json", {}, universo_id=universo_id)
    recursos = recursos_data.get(str(user_id), {})
    deuterio_necesario = calcular_consumo_deuterio(naves)
    if recursos.get("deuterio", 0) < deuterio_necesario:
        return False
    recursos["deuterio"] = recursos.get("deuterio", 0) - deuterio_necesario
    recursos_data[str(user_id)] = recursos
    return save_json("recursos.json", recursos_data, universo_id=universo_id)

def obtener_recursos_usuario(user_id: int, universo_id: int = None) -> dict:
    if universo_id is None:
        universo_id = get_current_universo()
    recursos_data = load_json("recursos.json", {}, universo_id=universo_id)
    return recursos_data.get(str(user_id), {})

def guardar_recursos_usuario(user_id: int, recursos: dict, universo_id: int = None) -> bool:
    if universo_id is None:
        universo_id = get_current_universo()
    recursos_data = load_json("recursos.json", {}, universo_id=universo_id)
    recursos_data[str(user_id)] = recursos
    return save_json("recursos.json", recursos_data, universo_id=universo_id)

# ================= 🌍 BONIFICACIONES =================

def obtener_factor_ataque_raza(user_id: int, universo_id: int = None) -> float:
    if not RAZAS_FACCIONES_DISPONIBLE:
        return 1.0
    if universo_id is None:
        universo_id = get_current_universo()
    return obtener_factor_ataque(user_id, universo_id)

def obtener_factor_defensa_raza(user_id: int, universo_id: int = None) -> float:
    if not RAZAS_FACCIONES_DISPONIBLE:
        return 1.0
    if universo_id is None:
        universo_id = get_current_universo()
    return obtener_factor_defensa(user_id, universo_id)

# ================= ⚔️ CÁLCULO DE PODER =================

def calcular_poder_naves(naves: dict) -> int:
    poder = 0
    for nave, cant in naves.items():
        if nave in CONFIG_NAVES:
            poder += CONFIG_NAVES[nave].get("ataque", 0) * cant
    return poder

def calcular_poder_defensas(defensas: dict) -> int:
    poder = 0
    for def_id, cant in defensas.items():
        if def_id in CONFIG_DEFENSAS:
            poder += CONFIG_DEFENSAS[def_id].get("ataque", 0) * cant
    return poder

def calcular_poder_total(naves: dict, defensas: dict) -> int:
    return calcular_poder_naves(naves) + calcular_poder_defensas(defensas)

# ================= ⚔️ SIMULACIÓN DE COMBATE =================

def simular_combate_guerra(
    naves_atacante: dict,
    defensas_atacante: dict,
    naves_defensor: dict,
    defensas_defensor: dict,
    universo_id: int = None,
    guerra_id: str = None
) -> dict:
    """
    Simula un combate entre dos jugadores/alianzas con rondas.
    🔒 NOTA: el botín actualmente NO se aplica (user_id=0 no tiene recursos).
    Se deja como placeholder para futura implementación.
    """
    logger.info("⚔️ Iniciando simulación...")

    clima_factores = {"factor_ataque": 1.0, "factor_defensa": 1.0, "factor_bajas": 1.0, "factor_botin": 1.0}
    clima_key = None
    if guerra_id:
        guerras = load_json("guerras.json", {}, universo_id=universo_id)
        guerra = guerras.get(guerra_id)
        if guerra:
            clima_key = guerra.get("clima")
            if clima_key and clima_key in CLIMA_CONFIG:
                cfg = CLIMA_CONFIG[clima_key]
                clima_factores["factor_ataque"] = cfg.get("factor_ataque", 1.0)
                clima_factores["factor_defensa"] = cfg.get("factor_defensa", 1.0)
                clima_factores["factor_bajas"] = cfg.get("factor_bajas", 1.0)
                clima_factores["factor_botin"] = cfg.get("factor_botin", 1.0)
                logger.info(f"🌦️ Clima aplicado: {cfg['nombre']}")

    naves_a = naves_atacante.copy()
    defensas_a = defensas_atacante.copy()
    naves_d = naves_defensor.copy()
    defensas_d = defensas_defensor.copy()

    factor_ataque_a = obtener_factor_ataque_raza(0, universo_id)
    factor_defensa_d = obtener_factor_defensa_raza(0, universo_id)

    rondas = []
    max_rondas = 10
    ronda = 1
    resultado = "empate"

    while ronda <= max_rondas:
        poder_a = int(calcular_poder_total(naves_a, defensas_a) * factor_ataque_a * clima_factores["factor_ataque"])
        poder_d = int(calcular_poder_total(naves_d, defensas_d) * factor_defensa_d * clima_factores["factor_defensa"])

        total_unidades_a = sum(naves_a.values()) + sum(defensas_a.values())
        total_unidades_d = sum(naves_d.values()) + sum(defensas_d.values())

        if total_unidades_a == 0 and total_unidades_d == 0:
            break

        poder_total = poder_a + poder_d
        if poder_total == 0:
            break

        diff = abs(poder_a - poder_d) / poder_total
        perdida_perdedor = 0.10 + diff * 0.50
        perdida_ganador = perdida_perdedor * 0.30

        perdida_perdedor *= clima_factores["factor_bajas"]
        perdida_ganador *= clima_factores["factor_bajas"]

        if poder_a > poder_d:
            bajas_a = int(round(perdida_ganador * total_unidades_a))
            bajas_d = int(round(perdida_perdedor * total_unidades_d))
        elif poder_d > poder_a:
            bajas_a = int(round(perdida_perdedor * total_unidades_a))
            bajas_d = int(round(perdida_ganador * total_unidades_d))
        else:
            bajas_a = int(round(0.10 * total_unidades_a * clima_factores["factor_bajas"]))
            bajas_d = int(round(0.10 * total_unidades_d * clima_factores["factor_bajas"]))

        bajas_a = min(bajas_a, total_unidades_a)
        bajas_d = min(bajas_d, total_unidades_d)

        if total_unidades_a > 0 and bajas_a == 0 and poder_d > 0:
            bajas_a = 1
        if total_unidades_d > 0 and bajas_d == 0 and poder_a > 0:
            bajas_d = 1

        proporcion_a = bajas_a / total_unidades_a if total_unidades_a > 0 else 0
        proporcion_d = bajas_d / total_unidades_d if total_unidades_d > 0 else 0
        bajas_a_naves, bajas_a_def = distribuir_bajas(naves_a, defensas_a, proporcion_a)
        bajas_d_naves, bajas_d_def = distribuir_bajas(naves_d, defensas_d, proporcion_d)

        rondas.append({
            "ronda": ronda,
            "poder_atacante": poder_a,
            "poder_defensor": poder_d,
            "bajas_atacante": {**bajas_a_naves, **bajas_a_def},
            "bajas_defensor": {**bajas_d_naves, **bajas_d_def}
        })

        for nave, cant in bajas_a_naves.items():
            naves_a[nave] = max(0, naves_a.get(nave, 0) - cant)
        for def_id, cant in bajas_a_def.items():
            defensas_a[def_id] = max(0, defensas_a.get(def_id, 0) - cant)
        for nave, cant in bajas_d_naves.items():
            naves_d[nave] = max(0, naves_d.get(nave, 0) - cant)
        for def_id, cant in bajas_d_def.items():
            defensas_d[def_id] = max(0, defensas_d.get(def_id, 0) - cant)

        if calcular_poder_total(naves_a, defensas_a) == 0 and calcular_poder_total(naves_d, defensas_d) == 0:
            resultado = "empate"
            break
        if calcular_poder_total(naves_a, defensas_a) == 0:
            resultado = "victoria_defensor"
            break
        if calcular_poder_total(naves_d, defensas_d) == 0:
            resultado = "victoria_atacante"
            break

        ronda += 1
    else:
        poder_a_final = calcular_poder_total(naves_a, defensas_a)
        poder_d_final = calcular_poder_total(naves_d, defensas_d)
        if poder_a_final > poder_d_final:
            resultado = "victoria_atacante"
        elif poder_d_final > poder_a_final:
            resultado = "victoria_defensor"
        else:
            resultado = "empate"

    bajas_totales_a = {}
    for nave in naves_atacante:
        if nave in naves_a:
            bajas_totales_a[nave] = naves_atacante[nave] - naves_a.get(nave, 0)
    for def_id in defensas_atacante:
        if def_id in defensas_a:
            bajas_totales_a[def_id] = defensas_atacante[def_id] - defensas_a.get(def_id, 0)

    bajas_totales_d = {}
    for nave in naves_defensor:
        if nave in naves_d:
            bajas_totales_d[nave] = naves_defensor[nave] - naves_d.get(nave, 0)
    for def_id in defensas_defensor:
        if def_id in defensas_d:
            bajas_totales_d[def_id] = defensas_defensor[def_id] - defensas_d.get(def_id, 0)

    # 🔒 Botín: actualmente no se aplica (requiere user_id del defensor real)
    botin = {}

    return {
        "rondas": rondas,
        "resultado": resultado,
        "bajas_totales_atacante": bajas_totales_a,
        "bajas_totales_defensor": bajas_totales_d,
        "supervivientes_atacante": {**naves_a, **defensas_a},
        "supervivientes_defensor": {**naves_d, **defensas_d},
        "botin": botin,
        "clima_factores": clima_factores,
        "clima_key": clima_key
    }

def distribuir_bajas(naves: dict, defensas: dict, proporcion: float) -> tuple:
    total_naves = sum(naves.values())
    total_defensas = sum(defensas.values())
    total = total_naves + total_defensas
    if total == 0:
        return {}, {}

    bajas_naves = int(total_naves * proporcion)
    bajas_defensas = int(total_defensas * proporcion)

    bajas_naves_dict = {}
    if total_naves > 0:
        for nave, cant in naves.items():
            if cant > 0:
                perdidas = int(cant * (bajas_naves / total_naves))
                if perdidas > 0:
                    bajas_naves_dict[nave] = min(perdidas, cant)

    bajas_defensas_dict = {}
    if total_defensas > 0:
        for def_id, cant in defensas.items():
            if cant > 0:
                perdidas = int(cant * (bajas_defensas / total_defensas))
                if perdidas > 0:
                    bajas_defensas_dict[def_id] = min(perdidas, cant)

    if total > 0 and proporcion > 0:
        if sum(bajas_naves_dict.values()) == 0 and sum(bajas_defensas_dict.values()) == 0:
            if naves:
                primera = list(naves.keys())[0]
                if naves[primera] > 0:
                    bajas_naves_dict[primera] = 1
            elif defensas:
                primera = list(defensas.keys())[0]
                if defensas[primera] > 0:
                    bajas_defensas_dict[primera] = 1

    return bajas_naves_dict, bajas_defensas_dict

# ================= FUNCIONES DE GESTIÓN DE GUERRAS =================

def iniciar_batalla(alianza_atacante_id: str, alianza_defensora_id: str, universo_id: int = None) -> dict:
    if universo_id is None:
        universo_id = get_current_universo()
    alianzas = load_json("alianza_datos.json", {}, universo_id=universo_id)
    atacante = alianzas.get(alianza_atacante_id, {})
    defensor = alianzas.get(alianza_defensora_id, {})
    batalla_id = f"war_{int(datetime.now().timestamp())}"
    fin = datetime.now() + timedelta(hours=DURACION_GUERRA_HORAS)

    clima_key = obtener_clima_aleatorio()
    clima_info = CLIMA_CONFIG.get(clima_key, {})

    batalla = {
        "id": batalla_id,
        "universo_id": universo_id,
        "atacante_id": alianza_atacante_id,
        "atacante_nombre": atacante.get("nombre", "Desconocida"),
        "defensor_id": alianza_defensora_id,
        "defensor_nombre": defensor.get("nombre", "Desconocida"),
        "inicio": datetime.now().isoformat(),
        "fin": fin.isoformat(),
        "estado": "en_curso",
        "participantes": {},
        "resultado_final": None,
        "devoluciones": {},
        "clima": clima_key,
        "clima_nombre": clima_info.get("nombre", ""),
        "clima_emoji": clima_info.get("emoji", ""),
        "clima_descripcion": clima_info.get("descripcion", "")
    }
    guerras = load_json("guerras.json", {}, universo_id=universo_id)
    guerras[batalla_id] = batalla
    save_json("guerras.json", guerras, universo_id=universo_id)
    return batalla

def obtener_batallas_alianza(alianza_id: str, universo_id: int = None) -> list:
    if universo_id is None:
        universo_id = get_current_universo()
    guerras = load_json("guerras.json", {}, universo_id=universo_id)
    return [g for g in guerras.values() if g["atacante_id"] == alianza_id or g["defensor_id"] == alianza_id]

def calcular_dano_total_alianza(alianza_id: str, universo_id: int = None) -> int:
    puntos = obtener_todos_puntos_alianza(alianza_id, universo_id)
    total = 0
    for m in puntos:
        total += m["puntos"]
    return total

def seleccionar_rivales(alianza_id: str, universo_id: int = None) -> list:
    if universo_id is None:
        universo_id = get_current_universo()

    alianzas = load_json("alianza_datos.json", {}, universo_id=universo_id)
    dano_actual = calcular_dano_total_alianza(alianza_id, universo_id)

    if len(alianzas) <= 1:
        return []

    factor = RANGO_EMPAREJAMIENTO
    max_factor = MAX_FACTOR
    step = STEP_FACTOR
    posibles = []

    while factor <= max_factor:
        rango_min = dano_actual * (1 - factor)
        rango_max = dano_actual * (1 + factor)
        if rango_min < 0:
            rango_min = 0

        temp = []
        for aid, info in alianzas.items():
            if aid == alianza_id:
                continue
            dano = calcular_dano_total_alianza(aid, universo_id)
            if rango_min <= dano <= rango_max:
                temp.append((aid, info.get("nombre", aid), dano))

        if temp:
            posibles = temp
            break

        factor += step

    if not posibles:
        for aid, info in alianzas.items():
            if aid == alianza_id:
                continue
            dano = calcular_dano_total_alianza(aid, universo_id)
            posibles.append((aid, info.get("nombre", aid), dano))

    if not posibles:
        return []

    posibles.sort(key=lambda x: abs(x[2] - dano_actual))
    return posibles[:4]

def hay_guerra_activa(universo_id: int) -> bool:
    try:
        guerras = load_json("guerras.json", {}, universo_id=universo_id)
        for guerra in guerras.values():
            if guerra.get("estado") == "en_curso":
                return True
        return False
    except Exception:
        return False

# ================= 📋 REGISTRO DE ENVÍO EN GUERRA =================

def registrar_participante_guerra(guerra_id: str, user_id: int, naves: dict, defensas: dict, universo_id: int = None):
    if universo_id is None:
        universo_id = get_current_universo()
    guerras = load_json("guerras.json", {}, universo_id=universo_id)
    if guerra_id not in guerras:
        return False
    if "participantes" not in guerras[guerra_id]:
        guerras[guerra_id]["participantes"] = {}

    alianza_id, _ = obtener_alianza_usuario(user_id, universo_id)

    guerras[guerra_id]["participantes"][str(user_id)] = {
        "naves": naves,
        "defensas": defensas,
        "fecha_envio": datetime.now().isoformat(),
        "alianza_id": alianza_id
    }
    save_json("guerras.json", guerras, universo_id=universo_id)
    return True

# ================= 🚀 SELECTOR DE NAVES =================

async def war_mostrar_menu_naves(update: Update, context: ContextTypes.DEFAULT_TYPE, message=None):
    query = update.callback_query if update.callback_query else None
    if query:
        user_id = query.from_user.id
        await safe_answer(query)
        message = query.message
    else:
        user_id = update.effective_user.id

    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
    old_universo = get_current_universo()
    set_current_universo(universo_id)

    try:
        if not temporada_activa(universo_id):
            if query:
                await enviar_menu_con_foto(
                    update,
                    "❌ <b>NO HAY GUERRA ACTIVA</b>\n\n"
                    "No puedes enviar flotas porque no hay una temporada de guerra activa.",
                    [[InlineKeyboardButton("◀️ VOLVER", callback_data="war_menu")]],
                    "HTML",
                    IMAGEN_GUERRAF
                )
            else:
                await update.message.reply_text(
                    "❌ <b>NO HAY GUERRA ACTIVA</b>\n\n"
                    "No puedes enviar flotas porque no hay una temporada de guerra activa.",
                    reply_markup=InlineKeyboardMarkup([[
                        InlineKeyboardButton("◀️ VOLVER", callback_data="war_menu")
                    ]]),
                    parse_mode="HTML"
                )
            return

        flota = obtener_flota(user_id, universo_id)
        naves_disponibles = {k: v for k, v in flota.items() if v > 0 and k in CONFIG_NAVES}
        if not naves_disponibles:
            texto = "❌ No tienes naves disponibles para enviar a la guerra."
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="war_menu")]]
            if query:
                await enviar_menu_con_foto(update, texto, keyboard, "HTML", IMAGEN_GUERRAF)
            else:
                await update.message.reply_text(texto, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")
            return

        if 'war_seleccion_naves' not in context.user_data:
            context.user_data['war_seleccion_naves'] = {}
        for nave in naves_disponibles:
            if nave not in context.user_data['war_seleccion_naves']:
                context.user_data['war_seleccion_naves'][nave] = 0

        seleccion = context.user_data['war_seleccion_naves']

        texto = (
            f"🌀 ──────────────── 🌀\n"
            f"🚀 SELECCIÓN DE NAVES PARA GUERRA\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"📦 NAVES disponibles para enviar a la guerra:\n\n"
        )

        keyboard = []
        for nave, max_cant in naves_disponibles.items():
            config = CONFIG_NAVES.get(nave, {"nombre": nave, "icono": "🚀"})
            icono = config.get("icono", "🚀")
            nombre = config.get("nombre", nave)
            cant_sel = seleccion.get(nave, 0)
            texto += f"{icono} {nombre} | Seleccionadas: {cant_sel} / {max_cant}\n"

            fila = []
            if cant_sel > 0:
                if cant_sel >= 10:
                    fila.append(InlineKeyboardButton("-10", callback_data=f"war_sel2:nave:{nave}:-10"))
                if cant_sel >= 50:
                    fila.append(InlineKeyboardButton("-50", callback_data=f"war_sel2:nave:{nave}:-50"))
                fila.append(InlineKeyboardButton("-1", callback_data=f"war_sel2:nave:{nave}:-1"))
            restante = max_cant - cant_sel
            if restante > 0:
                if restante >= 10:
                    fila.append(InlineKeyboardButton("+10", callback_data=f"war_sel2:nave:{nave}:+10"))
                if restante >= 50:
                    fila.append(InlineKeyboardButton("+50", callback_data=f"war_sel2:nave:{nave}:+50"))
                fila.append(InlineKeyboardButton("+1", callback_data=f"war_sel2:nave:{nave}:+1"))
                if restante >= 100:
                    fila.append(InlineKeyboardButton("MAX", callback_data=f"war_sel2:nave:{nave}:+{restante}"))
            if fila:
                keyboard.append(fila)

        total_naves_sel = sum(seleccion.values())
        consumo = calcular_consumo_deuterio(seleccion)
        texto += f"\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        texto += f"📊 Total naves seleccionadas: {total_naves_sel}\n"
        texto += f"⚡ Consumo deuterio: {abreviar_numero(consumo)}\n"
        texto += f"\n🌀 ──────────────── 🌀"

        keyboard.append([
            InlineKeyboardButton("➡️ SIGUIENTE (DEFENSAS)", callback_data="war_ir_a_defensas"),
            InlineKeyboardButton("❌ CANCELAR", callback_data="war_menu")
        ])

        if query:
            await enviar_menu_con_foto(update, texto, keyboard, "HTML", IMAGEN_GUERRAF)
        else:
            await update.message.reply_text(texto, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")

    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()

async def war_ajustar_naves(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    🔒 FIX: NO responde la query aquí. Se delega a war_mostrar_menu_naves.
    """
    query = update.callback_query
    data = query.data
    partes = data.split(':')
    if len(partes) != 4:
        return
    _, _, nave_id, cambio_str = partes
    try:
        cambio = int(cambio_str)
    except ValueError:
        return

    seleccion = context.user_data.get('war_seleccion_naves', {})
    actual = seleccion.get(nave_id, 0)
    nuevo = actual + cambio
    if nuevo < 0:
        nuevo = 0
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
    flota = obtener_flota(query.from_user.id, universo_id)
    max_disponible = flota.get(nave_id, 0)
    if nuevo > max_disponible:
        nuevo = max_disponible
    seleccion[nave_id] = nuevo
    context.user_data['war_seleccion_naves'] = seleccion

    await war_mostrar_menu_naves(update, context)

# ================= 🛡️ SELECTOR DE DEFENSAS =================

async def war_mostrar_menu_defensas(update: Update, context: ContextTypes.DEFAULT_TYPE, message=None):
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)
    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
    old_universo = get_current_universo()
    set_current_universo(universo_id)

    try:
        if not temporada_activa(universo_id):
            await enviar_menu_con_foto(
                update,
                "❌ <b>NO HAY GUERRA ACTIVA</b>\n\n"
                "No puedes enviar defensas porque no hay una temporada de guerra activa.",
                [[InlineKeyboardButton("◀️ VOLVER", callback_data="war_menu")]],
                "HTML",
                IMAGEN_GUERRAD
            )
            return

        defensas = obtener_defensas(user_id, universo_id)
        defensas_disponibles = {k: v for k, v in defensas.items() if v > 0 and k in CONFIG_DEFENSAS}

        if not defensas_disponibles:
            naves_sel = context.user_data.get('war_seleccion_naves', {})
            total_naves = sum(naves_sel.values())

            if total_naves == 0:
                texto = "❌ No has seleccionado naves ni defensas. Selecciona algo para enviar."
                keyboard = [[InlineKeyboardButton("⬅️ VOLVER A NAVES", callback_data="war_volver_a_naves")]]
                await enviar_menu_con_foto(update, texto, keyboard, "HTML", IMAGEN_GUERRAD)
                return

            texto = (
                f"🌀 ──────────────── 🌀\n"
                f"📋 RESUMEN DE ENVÍO\n"
                f"🌀 ──────────────── 🌀\n\n"
                f"✅ No tienes defensas disponibles.\n"
                f"📦 Enviarás {total_naves} naves a la guerra.\n\n"
                f"¿Confirmas el envío?\n\n"
                f"🌀 ──────────────── 🌀"
            )
            keyboard = [
                [InlineKeyboardButton("✅ CONFIRMAR ENVÍO (SOLO NAVES)", callback_data="war_confirmar_envio")],
                [InlineKeyboardButton("⬅️ VOLVER A NAVES", callback_data="war_volver_a_naves")],
                [InlineKeyboardButton("❌ CANCELAR", callback_data="war_menu")]
            ]
            await enviar_menu_con_foto(update, texto, keyboard, "HTML", IMAGEN_GUERRAD)
            return

        if 'war_seleccion_defensas' not in context.user_data:
            context.user_data['war_seleccion_defensas'] = {}
        for def_id in defensas_disponibles:
            if def_id not in context.user_data['war_seleccion_defensas']:
                context.user_data['war_seleccion_defensas'][def_id] = 0

        seleccion = context.user_data['war_seleccion_defensas']

        texto = (
            f"🌀 ──────────────── 🌀\n"
            f"🛡️ SELECCIÓN DE DEFENSAS PARA GUERRA\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"📦 DEFENSAS disponibles para enviar a la guerra:\n\n"
        )

        keyboard = []
        for def_id, max_cant in defensas_disponibles.items():
            config = CONFIG_DEFENSAS.get(def_id, {"nombre": def_id, "icono": "🛡️"})
            icono = config.get("icono", "🛡️")
            nombre = config.get("nombre", def_id)
            cant_sel = seleccion.get(def_id, 0)
            texto += f"{icono} {nombre} | Seleccionadas: {cant_sel} / {max_cant}\n"

            fila = []
            if cant_sel > 0:
                if cant_sel >= 10:
                    fila.append(InlineKeyboardButton("-10", callback_data=f"war_defensa_sel2:{def_id}:-10"))
                if cant_sel >= 50:
                    fila.append(InlineKeyboardButton("-50", callback_data=f"war_defensa_sel2:{def_id}:-50"))
                fila.append(InlineKeyboardButton("-1", callback_data=f"war_defensa_sel2:{def_id}:-1"))
            restante = max_cant - cant_sel
            if restante > 0:
                if restante >= 10:
                    fila.append(InlineKeyboardButton("+10", callback_data=f"war_defensa_sel2:{def_id}:+10"))
                if restante >= 50:
                    fila.append(InlineKeyboardButton("+50", callback_data=f"war_defensa_sel2:{def_id}:+50"))
                fila.append(InlineKeyboardButton("+1", callback_data=f"war_defensa_sel2:{def_id}:+1"))
                if restante >= 100:
                    fila.append(InlineKeyboardButton("MAX", callback_data=f"war_defensa_sel2:{def_id}:+{restante}"))
            if fila:
                keyboard.append(fila)

        total_def_sel = sum(seleccion.values())
        texto += f"\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        texto += f"📊 Total defensas seleccionadas: {total_def_sel}\n"
        texto += f"\n🌀 ──────────────── 🌀"

        keyboard.append([
            InlineKeyboardButton("⬅️ VOLVER A NAVES", callback_data="war_volver_a_naves"),
            InlineKeyboardButton("✅ CONFIRMAR ENVÍO", callback_data="war_confirmar_envio"),
            InlineKeyboardButton("❌ CANCELAR", callback_data="war_menu")
        ])

        await enviar_menu_con_foto(update, texto, keyboard, "HTML", IMAGEN_GUERRAD)

    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()

async def war_ajustar_defensas(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    🔒 FIX: NO responde la query aquí. Se delega a war_mostrar_menu_defensas.
    """
    query = update.callback_query
    data = query.data
    partes = data.split(':')
    if len(partes) != 3:
        return
    _, def_id, cambio_str = partes
    try:
        cambio = int(cambio_str)
    except ValueError:
        return

    seleccion = context.user_data.get('war_seleccion_defensas', {})
    actual = seleccion.get(def_id, 0)
    nuevo = actual + cambio
    if nuevo < 0:
        nuevo = 0
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
    defensas = obtener_defensas(query.from_user.id, universo_id)
    max_disponible = defensas.get(def_id, 0)
    if nuevo > max_disponible:
        nuevo = max_disponible
    seleccion[def_id] = nuevo
    context.user_data['war_seleccion_defensas'] = seleccion

    await war_mostrar_menu_defensas(update, context)

# ================= ✅ CONFIRMAR ENVÍO =================

async def war_confirmar_envio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)
    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
    old_universo = get_current_universo()
    set_current_universo(universo_id)

    try:
        if not temporada_activa(universo_id):
            await enviar_menu_con_foto(
                update,
                "❌ <b>NO HAY GUERRA ACTIVA</b>\n\n"
                "No puedes enviar flotas porque no hay una temporada de guerra activa.",
                [[InlineKeyboardButton("◀️ VOLVER", callback_data="war_menu")]],
                "HTML",
                IMAGEN_GUERRA1
            )
            return

        naves_sel = context.user_data.get('war_seleccion_naves', {})
        defensas_sel = context.user_data.get('war_seleccion_defensas', {})
        naves_enviar = {k: v for k, v in naves_sel.items() if v > 0}
        defensas_enviar = {k: v for k, v in defensas_sel.items() if v > 0}

        if not naves_enviar and not defensas_enviar:
            await enviar_menu_con_foto(
                update,
                "❌ No has seleccionado nada para enviar.",
                [],
                "HTML",
                IMAGEN_GUERRA1
            )
            return

        alianza_id, alianza = obtener_alianza_usuario(user_id, universo_id)
        if not alianza_id:
            await enviar_menu_con_foto(
                update,
                "❌ No estás en una alianza.",
                [],
                "HTML",
                IMAGEN_GUERRA1
            )
            return

        guerras = load_json("guerras.json", {}, universo_id=universo_id)
        guerra_activa = None
        for gid, g in guerras.items():
            if g.get("estado") == "en_curso" and (g.get("atacante_id") == alianza_id or g.get("defensor_id") == alianza_id):
                guerra_activa = g
                break

        if not guerra_activa:
            await enviar_menu_con_foto(
                update,
                "❌ Tu alianza no tiene una guerra activa en este momento.",
                [],
                "HTML",
                IMAGEN_GUERRA1
            )
            return

        registrar_participante_guerra(guerra_activa["id"], user_id, naves_enviar, defensas_enviar, universo_id)
        registrar_envio_guerra(user_id, naves_enviar, defensas_enviar, universo_id)

        texto = f"✅ ¡ENVÍO A LA GUERRA CONFIRMADO!\n\nHas enviado tus flotas y defensas a la guerra.\n\n"
        texto += "📦 Naves enviadas:\n"
        for nave, cant in naves_enviar.items():
            config = CONFIG_NAVES.get(nave, {"nombre": nave, "icono": "🚀"})
            texto += f"   {config.get('icono', '🚀')} {config.get('nombre', nave)}: {cant}\n"
        if defensas_enviar:
            texto += "\n🛡️ Defensas enviadas:\n"
            for def_id, cant in defensas_enviar.items():
                config = CONFIG_DEFENSAS.get(def_id, {"nombre": def_id, "icono": "🛡️"})
                texto += f"   {config.get('icono', '🛡️')} {config.get('nombre', def_id)}: {cant}\n"
        texto += f"\n🏅 Los puntos de guerra se asignarán al finalizar la guerra según tu rendimiento."

        keyboard = [[InlineKeyboardButton("⚔️ VOLVER A GUERRA", callback_data="war_menu")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", IMAGEN_GUERRA1)

        context.user_data.pop('war_seleccion_naves', None)
        context.user_data.pop('war_seleccion_defensas', None)

    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()

# ================= 📊 MENÚ PRINCIPAL DE GUERRA =================

@requiere_login
async def war_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)
    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
    old_universo = get_current_universo()
    set_current_universo(universo_id)

    try:
        # 🔒 FIX: procesar_guerras_finalizadas dentro del try/finally
        try:
            await procesar_guerras_finalizadas(universo_id, context)
        except Exception as e:
            logger.error(f"❌ Error procesando guerras finalizadas: {e}")

        if not temporada_activa(universo_id):
            await enviar_menu_con_foto(
                update,
                "❌ <b>NO HAY GUERRA ACTIVA</b>\n\n"
                "En este momento no hay una temporada de guerra activa.\n"
                "Los administradores activarán la guerra próximamente.\n\n"
                "¡Mantente atento a los anuncios!",
                [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal")]],
                "HTML",
                IMAGEN_GUERRA1
            )
            return

        alianza_id, alianza = obtener_alianza_usuario(user_id, universo_id)
        if not alianza_id:
            await enviar_menu_con_foto(
                update,
                "❌ No perteneces a ninguna alianza.\nDebes crear o unirte a una alianza para poder participar en las guerras de war.",
                [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal")]],
                "HTML",
                IMAGEN_GUERRA1
            )
            return

        # ===== DATOS DE LA ALIANZA =====
        miembros = obtener_miembros_alianza(alianza_id, universo_id)
        data_puntos = load_json("puntos_guerra.json", {}, universo_id=universo_id)
        usuarios_data = data_puntos.get("usuarios", {})

        puntos_alianza = []
        for uid_str in miembros:
            info = usuarios_data.get(uid_str, {"puntos": 0, "nombre": f"@{uid_str}", "naves_enviadas": {}, "defensas_enviadas": {}})
            puntos_alianza.append({
                "user_id": int(uid_str),
                "nombre": info.get("nombre", f"@{uid_str}"),
                "puntos": info.get("puntos", 0),
                "naves": info.get("naves_enviadas", {}),
                "defensas": info.get("defensas_enviadas", {})
            })
        puntos_alianza.sort(key=lambda x: x["puntos"], reverse=True)
        total_puntos = sum(p["puntos"] for p in puntos_alianza)
        mi_puntos = next((p["puntos"] for p in puntos_alianza if p["user_id"] == user_id), 0)
        mi_pos = next((i+1 for i, p in enumerate(puntos_alianza) if p["user_id"] == user_id), 0)

        # ===== GUERRAS ACTIVAS =====
        batallas = obtener_batallas_alianza(alianza_id, universo_id)
        activas = [b for b in batallas if b.get("estado") == "en_curso"]

        # 🌦️ CLIMA
        texto_clima = ""
        if activas:
            guerra_activa = activas[0]
            clima_key = guerra_activa.get("clima")
            if clima_key and clima_key in CLIMA_CONFIG:
                cfg = CLIMA_CONFIG[clima_key]
                ataque = int((cfg['factor_ataque'] - 1) * 100)
                defensa = int((cfg['factor_defensa'] - 1) * 100)
                ataque_str = f"+{ataque}%" if ataque >= 0 else f"{ataque}%"
                defensa_str = f"+{defensa}%" if defensa >= 0 else f"{defensa}%"
                texto_clima = (
                    f"\n🌦️ <b>CLIMA ACTIVO:</b> {cfg['emoji']} {cfg['nombre']}\n"
                    f"   📉 Ataque {ataque_str} | Defensa {defensa_str}\n"
                    f"   <i>\"{cfg['descripcion']}\"</i>\n\n"
                )

        # ===== APORTACIONES =====
        ultima_guerra = obtener_ultima_guerra_alianza(alianza_id, universo_id)
        puntos_mostrar = []
        titulo_aportaciones = ""

        if ultima_guerra:
            participantes = ultima_guerra.get("participantes", {})
            for uid_str, data in participantes.items():
                user_id_int = int(uid_str)
                nombre = _obtener_username_seguro(user_id_int)
                puntos = calcular_puntos_participante_guerra(data)
                naves = data.get("naves", {})
                defensas = data.get("defensas", {})
                puntos_mostrar.append({
                    "user_id": user_id_int,
                    "nombre": nombre,
                    "puntos": puntos,
                    "naves": naves,
                    "defensas": defensas
                })
            puntos_mostrar.sort(key=lambda x: x["puntos"], reverse=True)
            titulo_aportaciones = f"📊 APORTACIONES EN LA ÚLTIMA GUERRA ({ultima_guerra.get('atacante_nombre')} vs {ultima_guerra.get('defensor_nombre')})"
        else:
            puntos_mostrar = puntos_alianza
            titulo_aportaciones = "📊 APORTACIONES ACUMULADAS EN TEMPORADA"

        # ===== CONSTRUIR TEXTO =====
        texto = (
            f"🌀 ──────────────── 🌀\n"
            f"⚔️ GUERRA AVANZADA DE ALIANZAS\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🏰 {alianza.get('nombre', alianza_id)}\n"
            f"👥 Miembros: {len(puntos_alianza)}\n"
            f"💥 Daño total acumulado en temporada: {abreviar_numero(total_puntos)}\n"
        )

        if texto_clima:
            texto += texto_clima

        if not activas:
            texto += "⏸️ <b>ESTADO:</b> Tu alianza no está en guerra actualmente.\n"
            texto += "   Los administradores pueden declarar guerra desde 'ADMIN GUERRA'.\n\n"
        else:
            texto += f"⚔️ <b>BATALLAS ACTIVAS:</b> {len(activas)}\n\n"
            for b in activas[:2]:
                if b["atacante_id"] == alianza_id:
                    texto += f"   ⚔️ {alianza.get('nombre', alianza_id)} vs {b['defensor_nombre']}\n"
                else:
                    texto += f"   ⚔️ {b['atacante_nombre']} vs {alianza.get('nombre', alianza_id)}\n"
                if b.get("fin"):
                    try:
                        fin = datetime.fromisoformat(b["fin"])
                        seg = max(0, int((fin - datetime.now()).total_seconds()))
                        if seg > 0:
                            texto += f"      ⏱️ <b>Tiempo restante: {formatear_tiempo(seg)}</b>\n"
                        else:
                            texto += f"      ⏱️ <b>FINALIZANDO...</b>\n"
                    except Exception:
                        pass
                texto += "\n"

        texto += f"{titulo_aportaciones}\n"
        total_puntos_mostrar = sum(p["puntos"] for p in puntos_mostrar) if puntos_mostrar else 1
        for i, p in enumerate(puntos_mostrar[:8], 1):
            medalla = "🥇" if i==1 else "🥈" if i==2 else "🥉" if i==3 else f"{i}."
            texto += f"{medalla} {p['nombre']}"
            if p["user_id"] == user_id:
                texto += " ← TU"
            texto += "\n"
            total_naves = sum(p["naves"].values())
            total_defensas = sum(p["defensas"].values())
            texto += f"   🚀 Naves: {abreviar_numero(total_naves)} | 🛡️ Defensas: {abreviar_numero(total_defensas)}\n"

            # 🔒 FIX CRÍTICO: precalcular items FUERA del f-string para evitar
            # el error "SyntaxError: unexpected character after line continuation character"
            # (Python <3.12 no admite \" dentro de {...} de un f-string).
            if total_naves > 0:
                naves_mostrar = list(p["naves"].items())[:3]
                items_naves = []
                for n, c in naves_mostrar:
                    icono = CONFIG_NAVES.get(n, {}).get("icono", "🚀")
                    items_naves.append(f"{icono} {n}: {c}")
                texto += f"      {', '.join(items_naves)}\n"
            if total_defensas > 0:
                def_mostrar = list(p["defensas"].items())[:3]
                items_def = []
                for d, c in def_mostrar:
                    icono = CONFIG_DEFENSAS.get(d, {}).get("icono", "🛡️")
                    items_def.append(f"{icono} {d}: {c}")
                texto += f"      {', '.join(items_def)}\n"

            texto += f"   💥 Daño: {abreviar_numero(p['puntos'])} pts ({int(p['puntos']/total_puntos_mostrar*100) if total_puntos_mostrar>0 else 0}%)\n"

        if len(puntos_mostrar) > 8:
            texto += f"... y {len(puntos_mostrar)-8} mas\n"

        texto += f"━━━━━━━━━━━━━━━━━━━\n"
        texto += f"📋 Total alianza: {abreviar_numero(total_puntos)} pts (acumulado temporada)\n"
        texto += f"📍 Tu puesto: #{mi_pos} ({abreviar_numero(mi_puntos)} pts)\n"

        cofres_usuario = obtener_inventario_usuario(user_id, universo_id)
        if cofres_usuario:
            inventario_str = formatear_inventario(cofres_usuario)
            texto += f"🎁 Cofres en inventario: {inventario_str}\n"

        config_guerra = cargar_config_guerra(universo_id)
        retiros_habilitados = config_guerra.get("retiros_habilitados", False)
        if retiros_habilitados:
            texto += f"💎 Puntos WAR disponibles para retirar: {abreviar_numero(mi_puntos)} pts\n"
            texto += "   Usa /banco para retirar tus puntos.\n"
        else:
            texto += f"💎 Tus puntos WAR acumulados: {abreviar_numero(mi_puntos)} pts\n"
            texto += "   (podrás retirarlos al finalizar la temporada)\n"

        texto += f"<i>Al finalizar la guerra, tus naves y defensas sobrevivientes regresarán automáticamente.</i>\n\n"
        texto += f"🌀 ──────────────── 🌀"

        # ===== TECLADO =====
        keyboard = []
        if activas:
            keyboard.append([InlineKeyboardButton("🚀 ENVIAR FLOTAS/DEFENSAS", callback_data="war_enviar")])

        keyboard.append([InlineKeyboardButton("🌍 RANKING GLOBAL", callback_data="war_ranking")])

        if not activas and es_admin_alianza(user_id, alianza_id, universo_id):
            keyboard.append([InlineKeyboardButton("📋 ADMIN GUERRA", callback_data="war_admin")])

        keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal")])

        await enviar_menu_con_foto(update, texto, keyboard, "HTML", IMAGEN_GUERRA1)

    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()

# ================= 📋 ADMIN GUERRA =================

async def war_admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
    old_universo = get_current_universo()
    set_current_universo(universo_id)

    try:
        alianza_id, _ = obtener_alianza_usuario(query.from_user.id, universo_id)

        # 🔒 FIX: validar alianza_id None
        if not alianza_id:
            await enviar_menu_con_foto(
                update,
                "❌ No perteneces a ninguna alianza.",
                [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal")]],
                "HTML",
                IMAGEN_GUERRA1
            )
            return

        if not es_admin_alianza(query.from_user.id, alianza_id, universo_id):
            await enviar_menu_con_foto(
                update,
                "❌ No eres administrador de la alianza.",
                [],
                "HTML",
                IMAGEN_GUERRA1
            )
            return

        rivales = seleccionar_rivales(alianza_id, universo_id)
        if not rivales:
            await enviar_menu_con_foto(
                update,
                "❌ No hay rivales disponibles en este momento.",
                [[InlineKeyboardButton("◀️ VOLVER", callback_data="war_menu")]],
                "HTML",
                IMAGEN_GUERRA1
            )
            return

        texto = "⚔️ <b>SELECCIONA UN RIVAL</b>\n\n"
        buttons = []
        for aid, nombre, dano in rivales:
            texto += f"🏰 {nombre} - Daño: {abreviar_numero(dano)}\n"
            buttons.append([InlineKeyboardButton(f"⚔️ ATACAR A {nombre}", callback_data=f"war_atacar_{aid}")])

        buttons.append([InlineKeyboardButton("◀️ VOLVER", callback_data="war_menu")])
        await enviar_menu_con_foto(update, texto, buttons, "HTML", IMAGEN_GUERRA1)

    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()

# ================= ⚔️ DECLARAR GUERRA =================

async def war_atacar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)

    # 🔒 FIX: parseo robusto — data = "war_atacar_<alianza_id>"
    prefix = "war_atacar_"
    if not query.data.startswith(prefix):
        return
    alianza_defensora = query.data[len(prefix):]
    if not alianza_defensora:
        logger.error(f"❌ war_atacar: alianza_defensora vacía, data={query.data}")
        return

    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
    old_universo = get_current_universo()
    set_current_universo(universo_id)

    try:
        alianza_atacante, _ = obtener_alianza_usuario(user_id, universo_id)
        if not alianza_atacante:
            await enviar_menu_con_foto(
                update,
                "No estás en una alianza.",
                [],
                "HTML",
                IMAGEN_GUERRA1
            )
            return

        batalla = iniciar_batalla(alianza_atacante, alianza_defensora, universo_id)

        clima_key = batalla.get("clima")
        clima_info = CLIMA_CONFIG.get(clima_key, {})
        clima_texto = ""
        if clima_info:
            ataque = int((clima_info['factor_ataque'] - 1) * 100)
            defensa = int((clima_info['factor_defensa'] - 1) * 100)
            ataque_str = f"+{ataque}%" if ataque >= 0 else f"{ataque}%"
            defensa_str = f"+{defensa}%" if defensa >= 0 else f"{defensa}%"
            clima_texto = (
                f"\n🌦️ <b>CLIMA:</b> {clima_info['emoji']} {clima_info['nombre']}\n"
                f"   {clima_info['descripcion']}\n"
                f"   Ataque {ataque_str} | Defensa {defensa_str}\n"
            )

        alianzas = load_json("alianza_datos.json", {}, universo_id=universo_id)
        nombre_atacante = alianzas.get(alianza_atacante, {}).get("nombre", "Desconocida")
        nombre_defensor = alianzas.get(alianza_defensora, {}).get("nombre", "Desconocida")

        mensaje_inicio = (
            f"⚔️ <b>¡GUERRA DECLARADA!</b>\n\n"
            f"🏰 {nombre_atacante} vs 🏰 {nombre_defensor}\n"
            f"⏱️ La batalla durará {DURACION_GUERRA_HORAS} horas.\n"
            f"{clima_texto}"
            f"🔥 ¡Envía tus flotas y defensas para apoyar a tu alianza!"
        )

        boton_ver_guerra = InlineKeyboardMarkup([[
            InlineKeyboardButton("⚔️ VER GUERRA", callback_data="war_menu")
        ]])

        await notificar_alianza(alianza_atacante, mensaje_inicio, parse_mode="HTML", universo_id=universo_id, context=context, reply_markup=boton_ver_guerra)
        await notificar_alianza(alianza_defensora, mensaje_inicio, parse_mode="HTML", universo_id=universo_id, context=context, reply_markup=boton_ver_guerra)

        await enviar_menu_con_foto(
            update,
            f"⚔️ <b>¡GUERRA DECLARADA!</b>\n\n"
            f"🏰 {batalla['atacante_nombre']} vs 🏰 {batalla['defensor_nombre']}\n"
            f"⏱️ La batalla durará {DURACION_GUERRA_HORAS} horas.\n"
            f"{clima_texto}"
            f"🔥 ¡Envía tus flotas y defensas para apoyar a tu alianza!",
            [[InlineKeyboardButton("⚔️ VER GUERRA", callback_data="war_menu")]],
            "HTML",
            IMAGEN_GUERRA1
        )

    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()

# ================= ⏰ PROCESAR GUERRAS FINALIZADAS =================

async def procesar_guerras_finalizadas(universo_id: int = None, context: ContextTypes.DEFAULT_TYPE = None) -> list:
    if universo_id is None:
        universo_id = get_current_universo()
    guerras = load_json("guerras.json", {}, universo_id=universo_id)
    ahora = datetime.now()
    procesadas = []

    for guerra_id, guerra in list(guerras.items()):
        if guerra.get("estado") != "en_curso":
            continue
        try:
            fin = datetime.fromisoformat(guerra["fin"])
            if ahora >= fin:
                resultado = simular_guerra_completa(guerra, universo_id)
                aplicar_devoluciones(guerra_id, resultado, universo_id)
                guerras[guerra_id]["estado"] = "finalizada"
                guerras[guerra_id]["resultado_final"] = resultado
                save_json("guerras.json", guerras, universo_id=universo_id)
                procesadas.append((guerra_id, resultado))

                if context and context.bot:
                    await enviar_resultado_guerra(guerra, resultado, universo_id, context)
                else:
                    logger.warning(f"Context no disponible, no se enviaron notificaciones para guerra {guerra_id}")

                logger.info(f"✅ Guerra {guerra_id} finalizada.")
        except Exception as e:
            logger.error(f"Error procesando guerra {guerra_id}: {e}")

    return procesadas

# ================= ⚔️ SIMULACIÓN DE GUERRA COMPLETA =================

def simular_guerra_completa(guerra: dict, universo_id: int) -> dict:
    participantes = guerra.get("participantes", {})
    atacante_id = guerra["atacante_id"]
    defensor_id = guerra["defensor_id"]

    naves_atacante = {}
    defensas_atacante = {}
    naves_defensor = {}
    defensas_defensor = {}
    naves_por_jugador = {}
    defensas_por_jugador = {}

    for uid_str, data in participantes.items():
        user_id = int(uid_str)
        alianza_usuario = data.get("alianza_id")
        if not alianza_usuario:
            alianza_usuario, _ = obtener_alianza_usuario(user_id, universo_id)
            if not alianza_usuario:
                logger.warning(f"⚠️ Usuario {uid_str} sin alianza, ignorando participacion")
                continue

        naves_por_jugador[uid_str] = data.get("naves", {})
        defensas_por_jugador[uid_str] = data.get("defensas", {})

        if alianza_usuario == atacante_id:
            for nave, cant in data.get("naves", {}).items():
                naves_atacante[nave] = naves_atacante.get(nave, 0) + cant
            for def_id, cant in data.get("defensas", {}).items():
                defensas_atacante[def_id] = defensas_atacante.get(def_id, 0) + cant
        elif alianza_usuario == defensor_id:
            for nave, cant in data.get("naves", {}).items():
                naves_defensor[nave] = naves_defensor.get(nave, 0) + cant
            for def_id, cant in data.get("defensas", {}).items():
                defensas_defensor[def_id] = defensas_defensor.get(def_id, 0) + cant
        else:
            logger.warning(f"⚠️ Usuario {uid_str} no pertenece a ninguna alianza de la guerra, ignorando")

    resultado = simular_combate_guerra(
        naves_atacante, defensas_atacante,
        naves_defensor, defensas_defensor,
        universo_id,
        guerra_id=guerra["id"]
    )

    resultado["naves_por_jugador"] = naves_por_jugador
    resultado["defensas_por_jugador"] = defensas_por_jugador
    resultado["participantes"] = participantes
    return resultado

def aplicar_devoluciones(guerra_id: str, resultado: dict, universo_id: int):
    participantes = resultado.get("participantes", {})

    for uid_str, data in participantes.items():
        user_id = int(uid_str)
        naves_enviadas = data.get("naves", {})
        defensas_enviadas = data.get("defensas", {})

        alianza_usuario, _ = obtener_alianza_usuario(user_id, universo_id)
        if alianza_usuario == resultado.get("atacante_id"):
            supervivientes_totales = resultado.get("supervivientes_atacante", {})
        else:
            supervivientes_totales = resultado.get("supervivientes_defensor", {})

        total_enviado = sum(naves_enviadas.values()) + sum(defensas_enviadas.values())
        total_supervivientes = sum(supervivientes_totales.values())
        factor = 1.0
        if total_enviado > 0 and total_supervivientes > 0:
            factor = total_supervivientes / total_enviado

        naves_devueltas = {}
        defensas_devueltas = {}
        for nave, cant in naves_enviadas.items():
            naves_devueltas[nave] = int(cant * factor)
        for def_id, cant in defensas_enviadas.items():
            defensas_devueltas[def_id] = int(cant * factor)

        flota = obtener_flota(user_id, universo_id)
        for nave, cant in naves_devueltas.items():
            if cant > 0:
                flota[nave] = flota.get(nave, 0) + cant
        guardar_flota(user_id, flota, universo_id)

        defensas = obtener_defensas(user_id, universo_id)
        for def_id, cant in defensas_devueltas.items():
            if cant > 0:
                defensas[def_id] = defensas.get(def_id, 0) + cant
        guardar_defensas(user_id, defensas, universo_id)

        guerras = load_json("guerras.json", {}, universo_id=universo_id)
        if guerra_id in guerras:
            if "devoluciones" not in guerras[guerra_id]:
                guerras[guerra_id]["devoluciones"] = {}
            guerras[guerra_id]["devoluciones"][uid_str] = {
                "naves": naves_devueltas,
                "defensas": defensas_devueltas
            }
            save_json("guerras.json", guerras, universo_id=universo_id)

        logger.info(f"📦 Devolución a {user_id}: {sum(naves_devueltas.values())} naves, {sum(defensas_devueltas.values())} defensas")

# ================= 📋 INFORME DETALLADO =================

@requiere_login
async def war_informe_detallado(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)

    data = query.data
    partes = data.split(':')
    guerra_id = partes[1]
    page = 0
    if len(partes) >= 4 and partes[2] == "page":
        try:
            page = int(partes[3])
        except ValueError:
            page = 0
    if page < 0:
        page = 0

    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
    old_universo = get_current_universo()
    set_current_universo(universo_id)

    try:
        guerras = load_json("guerras.json", {}, universo_id=universo_id)
        guerra = guerras.get(guerra_id)
        if not guerra:
            await enviar_menu_con_foto(
                update,
                "❌ Guerra no encontrada.",
                [],
                "HTML",
                IMAGEN_GUERRAI
            )
            return

        resultado = guerra.get("resultado_final", {})
        if not resultado:
            await enviar_menu_con_foto(
                update,
                "❌ La guerra aún no ha finalizado.",
                [],
                "HTML",
                IMAGEN_GUERRAI
            )
            return

        rondas = resultado.get("rondas", [])
        participantes = resultado.get("participantes", {})
        devoluciones = guerra.get("devoluciones", {})

        RONDAS_POR_PAGINA = 4
        total_rondas = len(rondas)
        total_paginas = max(1, (total_rondas + RONDAS_POR_PAGINA - 1) // RONDAS_POR_PAGINA)
        if page >= total_paginas:
            page = total_paginas - 1
        inicio = page * RONDAS_POR_PAGINA
        fin = min(inicio + RONDAS_POR_PAGINA, total_rondas)
        rondas_pagina = rondas[inicio:fin]

        atacante_nombre = guerra.get('atacante_nombre', 'Desconocido')
        defensor_nombre = guerra.get('defensor_nombre', 'Desconocido')

        texto = ""

        if page == 0:
            texto += (
                f"🌀 ──────────────── 🌀\n"
                f"📋 <b>INFORME DE ENFRENTAMIENTO</b>\n"
                f"🌀 ──────────────── 🌀\n\n"
                f"👤 <b>ATACANTE:</b> {atacante_nombre}\n"
                f"👤 <b>DEFENSOR:</b> {defensor_nombre}\n\n"
            )
            clima_key = guerra.get("clima")
            clima_info = CLIMA_CONFIG.get(clima_key, {})
            if clima_info:
                ataque = int((clima_info['factor_ataque'] - 1) * 100)
                defensa = int((clima_info['factor_defensa'] - 1) * 100)
                ataque_str = f"+{ataque}%" if ataque >= 0 else f"{ataque}%"
                defensa_str = f"+{defensa}%" if defensa >= 0 else f"{defensa}%"
                texto += f"🌦️ <b>CLIMA:</b> {clima_info['emoji']} {clima_info['nombre']}\n"
                texto += f"   {clima_info['descripcion']}\n"
                texto += f"   Ataque {ataque_str} | Defensa {defensa_str}\n\n"

        if rondas_pagina:
            for ronda in rondas_pagina:
                num = ronda.get("ronda", 1)
                texto += f"─────────────────────────\n"
                texto += f"<b>📊 RONDA {num}</b>\n"
                texto += f"─────────────────────────\n"

                texto += f"🚀 <b>ATACANTE</b> (poder: {ronda.get('poder_atacante', 0)})\n"
                bajas_a = ronda.get("bajas_atacante", {})
                if bajas_a:
                    for unidad, cant in bajas_a.items():
                        if cant > 0:
                            if unidad in CONFIG_NAVES:
                                icono = CONFIG_NAVES[unidad].get("icono", "🚀")
                                nombre = CONFIG_NAVES[unidad].get("nombre", unidad)
                                texto += f"   {icono} {nombre}: pierde {cant}\n"
                            elif unidad in CONFIG_DEFENSAS:
                                icono = CONFIG_DEFENSAS[unidad].get("icono", "🛡️")
                                nombre = CONFIG_DEFENSAS[unidad].get("nombre", unidad)
                                texto += f"   {icono} {nombre}: pierde {cant}\n"
                else:
                    texto += "   Ninguna baja\n"

                texto += f"\n🛡️ <b>DEFENSOR</b> (poder: {ronda.get('poder_defensor', 0)})\n"
                bajas_d = ronda.get("bajas_defensor", {})
                if bajas_d:
                    for unidad, cant in bajas_d.items():
                        if cant > 0:
                            if unidad in CONFIG_NAVES:
                                icono = CONFIG_NAVES[unidad].get("icono", "🚀")
                                nombre = CONFIG_NAVES[unidad].get("nombre", unidad)
                                texto += f"   {icono} {nombre}: pierde {cant}\n"
                            elif unidad in CONFIG_DEFENSAS:
                                icono = CONFIG_DEFENSAS[unidad].get("icono", "🛡️")
                                nombre = CONFIG_DEFENSAS[unidad].get("nombre", unidad)
                                texto += f"   {icono} {nombre}: pierde {cant}\n"
                else:
                    texto += "   Ninguna baja\n"

                poder_a = ronda.get("poder_atacante", 0)
                poder_d = ronda.get("poder_defensor", 0)
                texto += f"\n💥 <b>DAÑO INFLIGIDO</b>\n"
                texto += f"   Atacante: {poder_a}\n"
                texto += f"   Defensor: {poder_d}\n\n"

            texto += f"─────────────────────────\n"
            texto += f"<i>Página {page+1} de {total_paginas}</i>\n"
            texto += f"─────────────────────────\n\n"
        else:
            texto += "No hay rondas registradas.\n\n"

        if page == total_paginas - 1:
            resultado_str = resultado.get("resultado", "Desconocido").upper()
            texto += f"─────────────────────────\n"
            texto += f"<b>🏆 RESULTADO FINAL</b>\n"
            texto += f"─────────────────────────\n"
            texto += f"⚔️ <b>{resultado_str.replace('_', ' ')}</b>\n\n"

            bajas_totales_a = resultado.get("bajas_totales_atacante", {})
            bajas_totales_d = resultado.get("bajas_totales_defensor", {})
            total_naves_a = sum(c for u, c in bajas_totales_a.items() if u in CONFIG_NAVES)
            total_def_a = sum(c for u, c in bajas_totales_a.items() if u in CONFIG_DEFENSAS)
            total_naves_d = sum(c for u, c in bajas_totales_d.items() if u in CONFIG_NAVES)
            total_def_d = sum(c for u, c in bajas_totales_d.items() if u in CONFIG_DEFENSAS)

            texto += f"─────────────────────────\n"
            texto += f"💀 <b>BAJAS TOTALES</b>\n"
            texto += f"─────────────────────────\n"
            texto += f"<b>🚀 Naves</b>\n"
            texto += f"   Atacante: {total_naves_a}\n"
            texto += f"   Defensor: {total_naves_d}\n"
            texto += f"<b>🛡️ Defensas</b>\n"
            texto += f"   Atacante: {total_def_a}\n"
            texto += f"   Defensor: {total_def_d}\n\n"

            naves_por_jugador = resultado.get("naves_por_jugador", {})
            defensas_por_jugador = resultado.get("defensas_por_jugador", {})
            if naves_por_jugador or defensas_por_jugador:
                texto += f"─────────────────────────\n"
                texto += f"📦 <b>NAVES Y DEFENSAS ENVIADAS POR JUGADOR</b>\n"
                texto += f"─────────────────────────\n"
                for uid_str, naves in naves_por_jugador.items():
                    defensas = defensas_por_jugador.get(uid_str, {})
                    nombre = _obtener_username_seguro(int(uid_str))
                    if any(naves.values()) or any(defensas.values()):
                        partes_unidades = []
                        for n, c in naves.items():
                            if c > 0:
                                icono = CONFIG_NAVES.get(n, {}).get("icono", "🚀")
                                partes_unidades.append(f"{icono}{n}: {c}")
                        for d, c in defensas.items():
                            if c > 0:
                                icono = CONFIG_DEFENSAS.get(d, {}).get("icono", "🛡️")
                                partes_unidades.append(f"{icono}{d}: {c}")
                        texto += f"   👤 {nombre}: {', '.join(partes_unidades)}\n"
                    else:
                        texto += f"   👤 {nombre}: (sin unidades)\n"
                texto += "\n"

            texto += f"─────────────────────────\n"
            texto += f"💥 <b>PÉRDIDAS POR JUGADOR</b>\n"
            texto += f"─────────────────────────\n"
            for uid_str, data in participantes.items():
                nombre = _obtener_username_seguro(int(uid_str))
                naves_enviadas = data.get("naves", {})
                defensas_enviadas = data.get("defensas", {})
                naves_devueltas = devoluciones.get(uid_str, {}).get("naves", {})
                defensas_devueltas = devoluciones.get(uid_str, {}).get("defensas", {})

                perdidas_naves = {}
                for n, c in naves_enviadas.items():
                    perdidas_naves[n] = c - naves_devueltas.get(n, 0)
                perdidas_defensas = {}
                for d, c in defensas_enviadas.items():
                    perdidas_defensas[d] = c - defensas_devueltas.get(d, 0)

                partes_perdidas = []
                for n, c in perdidas_naves.items():
                    if c > 0:
                        icono = CONFIG_NAVES.get(n, {}).get("icono", "🚀")
                        partes_perdidas.append(f"{icono}{n}: {c}")
                for d, c in perdidas_defensas.items():
                    if c > 0:
                        icono = CONFIG_DEFENSAS.get(d, {}).get("icono", "🛡️")
                        partes_perdidas.append(f"{icono}{d}: {c}")

                if partes_perdidas:
                    texto += f"   👤 {nombre}: {', '.join(partes_perdidas)}\n"
                else:
                    texto += f"   👤 {nombre}: 0 pérdidas\n"

            botin = resultado.get("botin", {})
            if botin and sum(botin.values()) > 0:
                texto += f"\n─────────────────────────\n"
                texto += f"💰 <b>BOTÍN OBTENIDO</b>\n"
                texto += f"─────────────────────────\n"
                for recurso, cant in botin.items():
                    if cant > 0:
                        icono = "🔩" if recurso == "metal" else "💎" if recurso == "cristal" else "🧪"
                        texto += f"   {icono} {recurso.capitalize()}: +{abreviar_numero(cant)}\n"
                texto += "\n"

            escombros = resultado.get("escombros_generados", {})
            if escombros and sum(escombros.values()) > 0:
                texto += f"─────────────────────────\n"
                texto += f"🌑 <b>ESCOMBROS GENERADOS</b>\n"
                texto += f"─────────────────────────\n"
                texto += f"   🔩 Metal: {abreviar_numero(escombros.get('metal', 0))}\n"
                texto += f"   💎 Cristal: {abreviar_numero(escombros.get('cristal', 0))}\n"
                texto += f"   <i>Acumulados en la órbita del defensor</i>\n\n"

            prob_luna = resultado.get("probabilidad_luna", 0)
            if prob_luna > 0:
                luna_creada = resultado.get("luna_creada", False)
                texto += f"─────────────────────────\n"
                texto += f"🌙 <b>PROBABILIDAD DE LUNA</b>: {prob_luna*100:.1f}%\n"
                texto += f"   (Mínimo 20% para crear luna)\n"
                texto += f"   {'✅ ¡Se ha creado una luna!' if luna_creada else '❌ No se formó luna'}\n\n"

        texto += f"🌀 ──────────────── 🌀"

        keyboard = []
        nav_row = []
        if page > 0:
            nav_row.append(InlineKeyboardButton("⏪ Anterior", callback_data=f"war_informe:{guerra_id}:page:{page-1}"))
        if page < total_paginas - 1:
            nav_row.append(InlineKeyboardButton("Siguiente ⏩", callback_data=f"war_informe:{guerra_id}:page:{page+1}"))
        if nav_row:
            keyboard.append(nav_row)
        keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="war_menu")])

        await enviar_menu_con_foto(update, texto, keyboard, "HTML", IMAGEN_GUERRAI)

    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()

# ================= 🌍 RANKING GLOBAL =================

@requiere_login
async def war_ranking_global(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query:
        return
    await safe_answer(query)
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
    old_universo = get_current_universo()
    set_current_universo(universo_id)

    try:
        ranking = obtener_ranking_global(universo_id)
        texto = "🌀 ──────────────── 🌀\n🌍 <b>RANKING GLOBAL DE GUERRA</b>\n🌀 ──────────────── 🌀\n\n"
        for i, r in enumerate(ranking[:20], 1):
            texto += f"{i}. {r['nombre']} - {abreviar_numero(r['puntos'])} pts [{r['alianza']}]\n"
        if not ranking:
            texto += "Aún no hay puntos registrados.\n"
        texto += f"\n🌀 ──────────────── 🌀"
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="war_menu")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", IMAGEN_GUERRAR)
    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()

# ================= FUNCIONES AUXILIARES =================

def obtener_ultima_guerra_alianza(alianza_id: str, universo_id: int = None) -> Optional[dict]:
    if universo_id is None:
        universo_id = get_current_universo()
    guerras = load_json("guerras.json", {}, universo_id=universo_id)
    guerras_alianza = []
    for g in guerras.values():
        if g.get("atacante_id") == alianza_id or g.get("defensor_id") == alianza_id:
            guerras_alianza.append(g)
    if not guerras_alianza:
        return None
    guerras_alianza.sort(key=lambda x: x.get("inicio", ""), reverse=True)
    return guerras_alianza[0]

def calcular_puntos_participante_guerra(participante_data: dict) -> int:
    puntos = 0
    naves = participante_data.get("naves", {})
    defensas = participante_data.get("defensas", {})
    for nave, cant in naves.items():
        puntos += PESOS_NAVES.get(nave, 0) * cant
    for def_id, cant in defensas.items():
        puntos += PESOS_DEFENSAS.get(def_id, 0) * cant
    return puntos

# ================= NOTIFICACIONES MASIVAS =================

async def notificar_alianza(alianza_id: str, texto: str, parse_mode: str = "HTML", universo_id: int = None, context: ContextTypes.DEFAULT_TYPE = None, reply_markup=None):
    if not context or not context.bot:
        logger.error("Context o bot no disponible para notificar")
        return

    if not alianza_id:
        logger.warning("⚠️ notificar_alianza: alianza_id vacío")
        return

    if universo_id is None:
        universo_id = get_current_universo()

    miembros = obtener_miembros_alianza(alianza_id, universo_id)
    for uid_str in miembros:
        try:
            user_id = int(uid_str)
        except (ValueError, TypeError):
            continue
        try:
            await context.bot.send_message(chat_id=user_id, text=texto, parse_mode=parse_mode, reply_markup=reply_markup)
        except Exception as e:
            logger.error(f"Error al notificar a {user_id}: {e}")

# ================= 🆕 NOTIFICAR EMPATE =================

async def notificar_empate(guerra: dict, resultado: dict, universo_id: int, context: ContextTypes.DEFAULT_TYPE):
    atacante_id = guerra["atacante_id"]
    defensor_id = guerra["defensor_id"]
    nombre_atacante = guerra.get("atacante_nombre", "Atacante")
    nombre_defensor = guerra.get("defensor_nombre", "Defensor")

    bajas_a = resultado.get("bajas_totales_atacante", {})
    bajas_d = resultado.get("bajas_totales_defensor", {})
    total_naves_a = sum(v for k, v in bajas_a.items() if k in CONFIG_NAVES)
    total_def_a = sum(v for k, v in bajas_a.items() if k in CONFIG_DEFENSAS)
    total_naves_d = sum(v for k, v in bajas_d.items() if k in CONFIG_NAVES)
    total_def_d = sum(v for k, v in bajas_d.items() if k in CONFIG_DEFENSAS)

    def calcular_puntos_por_bajas(bajas: dict) -> int:
        pts = 0
        for unidad, cantidad in bajas.items():
            if unidad in PESOS_NAVES:
                pts += PESOS_NAVES[unidad] * cantidad
            elif unidad in PESOS_DEFENSAS:
                pts += PESOS_DEFENSAS[unidad] * cantidad
        return min(pts, MAX_PUNTOS_POR_GUERRA)

    pts_atacante_total = calcular_puntos_por_bajas(bajas_d)
    pts_defensor_total = calcular_puntos_por_bajas(bajas_a)

    participantes = guerra.get("participantes", {})
    datos_atacante = []
    datos_defensor = []

    for uid_str, data in participantes.items():
        user_id = int(uid_str)
        alianza_usuario, _ = obtener_alianza_usuario(user_id, universo_id)
        poder = 0
        for nave, cant in data.get("naves", {}).items():
            poder += CONFIG_NAVES.get(nave, {}).get("ataque", 0) * cant
        for def_id, cant in data.get("defensas", {}).items():
            poder += CONFIG_DEFENSAS.get(def_id, {}).get("ataque", 0) * cant
        nombre = _obtener_username_seguro(user_id)
        info = {"user_id": user_id, "nombre": nombre, "poder": poder}
        if alianza_usuario == atacante_id:
            datos_atacante.append(info)
        else:
            datos_defensor.append(info)

    datos_atacante.sort(key=lambda x: x["poder"], reverse=True)
    datos_defensor.sort(key=lambda x: x["poder"], reverse=True)

    puntos_atacante = []
    num_atacantes = min(2, len(datos_atacante))
    if num_atacantes > 0:
        pts_por_atacante = pts_atacante_total // num_atacantes
        for d in datos_atacante[:2]:
            pts = min(pts_por_atacante, MAX_PUNTOS_POR_GUERRA)
            cofre_final, es_rarro = obtener_cofre_final(pts)
            cantidad = cantidad_cofres_aleatoria(es_rarro)
            guardar_cofre_usuario(d["user_id"], cofre_final, cantidad, universo_id)
            puntos_atacante.append({
                "user_id": d["user_id"],
                "nombre": d["nombre"],
                "puntos": pts,
                "cofre": cofre_final,
                "rarro": es_rarro,
                "cantidad": cantidad
            })
            actualizar_puntos_usuario(d["user_id"], pts, universo_id)

    puntos_defensor = []
    num_defensores = min(2, len(datos_defensor))
    if num_defensores > 0:
        pts_por_defensor = pts_defensor_total // num_defensores
        for d in datos_defensor[:2]:
            pts = min(pts_por_defensor, MAX_PUNTOS_POR_GUERRA)
            cofre_final, es_rarro = obtener_cofre_final(pts)
            cantidad = cantidad_cofres_aleatoria(es_rarro)
            guardar_cofre_usuario(d["user_id"], cofre_final, cantidad, universo_id)
            puntos_defensor.append({
                "user_id": d["user_id"],
                "nombre": d["nombre"],
                "puntos": pts,
                "cofre": cofre_final,
                "rarro": es_rarro,
                "cantidad": cantidad
            })
            actualizar_puntos_usuario(d["user_id"], pts, universo_id)

    def formatear_puntos_empate(puntos_list, titulo):
        if not puntos_list:
            return f"   <i>Sin participantes destacados</i>\n"
        texto = ""
        medallas = ["🥇", "🥈"]
        for i, p in enumerate(puntos_list[:2]):
            raro_texto = " 🔥RARO🔥" if p.get("rarro", False) and p.get("cofre") in ["V", "VI", "VII"] else ""
            texto += f"   {medallas[i]} {p['nombre']}: +{p['puntos']} pts + {p.get('cantidad', 1)}x {EMOJI_COFRE} Cofre {p.get('cofre', 'I')}{raro_texto}\n"
        total = sum(p["puntos"] for p in puntos_list)
        texto += f"   <b>Total {titulo}:</b> +{total} pts\n"
        return texto

    texto_bajas = (
        f"─────────────────────────\n"
        f"💀 <b>BAJAS TOTALES</b>\n"
        f"─────────────────────────\n"
        f"<b>🚀 Naves</b>\n"
        f"   {nombre_atacante}: {total_naves_a}\n"
        f"   {nombre_defensor}: {total_naves_d}\n"
        f"<b>🛡️ Defensas</b>\n"
        f"   {nombre_atacante}: {total_def_a}\n"
        f"   {nombre_defensor}: {total_def_d}\n\n"
    )

    mensaje_empate = (
        f"🌀 ──────────────── 🌀\n"
        f"🤝 <b>EMPATE EN LA GUERRA</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"🏰 <b>{nombre_atacante}</b> vs 🏰 <b>{nombre_defensor}</b>\n\n"
        f"📊 <b>RESULTADO:</b> 🤝 EMPATE\n\n"
        f"{texto_bajas}"
        f"─────────────────────────\n"
        f"⭐ <b>PUNTOS DE GUERRA POR EMPATE</b>\n"
        f"(Solo los 2 mejores de cada bando reciben puntos, máx {MAX_PUNTOS_POR_GUERRA} c/u)\n"
        f"─────────────────────────\n"
        f"{formatear_puntos_empate(puntos_atacante, nombre_atacante)}\n"
        f"{formatear_puntos_empate(puntos_defensor, nombre_defensor)}\n"
        f"📋 <i>Pulsa el botón para ver el informe completo con todas las rondas.</i>\n\n"
        f"🌀 ──────────────── 🌀"
    )

    boton_informe = InlineKeyboardMarkup([
        [InlineKeyboardButton("📋 INFORME DE BATALLA", callback_data=f"war_informe:{guerra['id']}")],
        [InlineKeyboardButton("◀️ VOLVER", callback_data="war_menu")]
    ])

    await notificar_alianza(atacante_id, mensaje_empate, parse_mode="HTML", universo_id=universo_id, context=context, reply_markup=boton_informe)
    await notificar_alianza(defensor_id, mensaje_empate, parse_mode="HTML", universo_id=universo_id, context=context, reply_markup=boton_informe)

# ================= 🏆 ENVIAR RESULTADO =================

async def enviar_resultado_guerra(guerra: dict, resultado: dict, universo_id: int, context: ContextTypes.DEFAULT_TYPE):
    atacante_id = guerra["atacante_id"]
    defensor_id = guerra["defensor_id"]
    nombre_atacante = guerra.get("atacante_nombre", "Atacante")
    nombre_defensor = guerra.get("defensor_nombre", "Defensor")
    resultado_texto = resultado.get("resultado", "empate").upper()

    if resultado_texto == "VICTORIA_ATACANTE":
        ganador_id = atacante_id
        perdedor_id = defensor_id
        ganador_nombre = nombre_atacante
        perdedor_nombre = nombre_defensor
        es_victoria_atacante = True
    elif resultado_texto == "VICTORIA_DEFENSOR":
        ganador_id = defensor_id
        perdedor_id = atacante_id
        ganador_nombre = nombre_defensor
        perdedor_nombre = nombre_atacante
        es_victoria_atacante = False
    else:
        await notificar_empate(guerra, resultado, universo_id, context)
        return

    def calcular_puntos_por_bajas_con_bonus(bajas_infligidas: dict, es_ganador: bool) -> int:
        pts = 0
        for unidad, cantidad in bajas_infligidas.items():
            if unidad in PESOS_NAVES:
                pts += PESOS_NAVES[unidad] * cantidad
            elif unidad in PESOS_DEFENSAS:
                pts += PESOS_DEFENSAS[unidad] * cantidad
        if es_ganador:
            pts += 5
        return min(pts, MAX_PUNTOS_POR_GUERRA)

    bajas_a = resultado.get("bajas_totales_atacante", {})
    bajas_d = resultado.get("bajas_totales_defensor", {})

    pts_atacante_total = calcular_puntos_por_bajas_con_bonus(bajas_d, es_victoria_atacante)
    pts_defensor_total = calcular_puntos_por_bajas_con_bonus(bajas_a, not es_victoria_atacante)

    participantes = guerra.get("participantes", {})
    datos_ganadores = []
    datos_perdedores = []

    for uid_str, data in participantes.items():
        user_id = int(uid_str)
        alianza_usuario, _ = obtener_alianza_usuario(user_id, universo_id)
        poder = 0
        for nave, cant in data.get("naves", {}).items():
            poder += CONFIG_NAVES.get(nave, {}).get("ataque", 0) * cant
        for def_id, cant in data.get("defensas", {}).items():
            poder += CONFIG_DEFENSAS.get(def_id, {}).get("ataque", 0) * cant
        nombre = _obtener_username_seguro(user_id)
        info = {"user_id": user_id, "nombre": nombre, "poder": poder}
        if alianza_usuario == ganador_id:
            datos_ganadores.append(info)
        else:
            datos_perdedores.append(info)

    datos_ganadores.sort(key=lambda x: x["poder"], reverse=True)
    datos_perdedores.sort(key=lambda x: x["poder"], reverse=True)

    puntos_ganadores = []
    num_ganadores = len(datos_ganadores)
    if num_ganadores > 0:
        pts_por_ganador = pts_atacante_total // num_ganadores if es_victoria_atacante else pts_defensor_total // num_ganadores
        for d in datos_ganadores:
            pts = min(pts_por_ganador, MAX_PUNTOS_POR_GUERRA)
            cofre_final, es_rarro = obtener_cofre_final(pts)
            cantidad = cantidad_cofres_aleatoria(es_rarro)
            guardar_cofre_usuario(d["user_id"], cofre_final, cantidad, universo_id)
            puntos_ganadores.append({
                "user_id": d["user_id"],
                "nombre": d["nombre"],
                "puntos": pts,
                "cofre": cofre_final,
                "rarro": es_rarro,
                "cantidad": cantidad
            })
            actualizar_puntos_usuario(d["user_id"], pts, universo_id)
            sincronizar_war_points_con_banco(d["user_id"], pts, universo_id)

    puntos_perdedores = []
    num_perdedores = min(2, len(datos_perdedores))
    if num_perdedores > 0:
        pts_por_perdedor = pts_defensor_total // num_perdedores if es_victoria_atacante else pts_atacante_total // num_perdedores
        for d in datos_perdedores[:2]:
            pts = min(pts_por_perdedor, MAX_PUNTOS_POR_GUERRA)
            cofre_final, es_rarro = obtener_cofre_final(pts)
            cantidad = cantidad_cofres_aleatoria(es_rarro)
            guardar_cofre_usuario(d["user_id"], cofre_final, cantidad, universo_id)
            puntos_perdedores.append({
                "user_id": d["user_id"],
                "nombre": d["nombre"],
                "puntos": pts,
                "cofre": cofre_final,
                "rarro": es_rarro,
                "cantidad": cantidad
            })
            actualizar_puntos_usuario(d["user_id"], pts, universo_id)
            sincronizar_war_points_con_banco(d["user_id"], pts, universo_id)

    total_naves_a = sum(v for k, v in bajas_a.items() if k in CONFIG_NAVES)
    total_def_a = sum(v for k, v in bajas_a.items() if k in CONFIG_DEFENSAS)
    total_naves_d = sum(v for k, v in bajas_d.items() if k in CONFIG_NAVES)
    total_def_d = sum(v for k, v in bajas_d.items() if k in CONFIG_DEFENSAS)

    def formatear_puntos(puntos_list, titulo, total_puntos_alianza):
        if not puntos_list:
            return f"   <i>Sin participantes</i>\n"
        texto = ""
        medallas = ["🥇", "🥈", "🥉"]
        for i, p in enumerate(puntos_list[:5]):
            raro_texto = " 🔥RARO🔥" if p.get("rarro", False) and p.get("cofre") in ["V", "VI", "VII"] else ""
            if i < 3:
                texto += f"   {medallas[i]} {p['nombre']}: +{p['puntos']} pts + {p.get('cantidad', 1)}x {EMOJI_COFRE} Cofre {p.get('cofre', 'I')}{raro_texto}\n"
            else:
                texto += f"   {i+1}. {p['nombre']}: +{p['puntos']} pts + {p.get('cantidad', 1)}x {EMOJI_COFRE} Cofre {p.get('cofre', 'I')}{raro_texto}\n"
        if len(puntos_list) > 5:
            texto += f"   ... y {len(puntos_list)-5} más\n"
        texto += f"   <b>Total {titulo}:</b> +{total_puntos_alianza} pts\n"
        return texto

    texto_bajas = (
        f"─────────────────────────\n"
        f"💀 <b>BAJAS TOTALES</b>\n"
        f"─────────────────────────\n"
        f"<b>🚀 Naves</b>\n"
        f"   Nuestras bajas: {total_naves_a if es_victoria_atacante else total_naves_d}\n"
        f"   Bajas enemigas: {total_naves_d if es_victoria_atacante else total_naves_a}\n"
        f"<b>🛡️ Defensas</b>\n"
        f"   Nuestras bajas: {total_def_a if es_victoria_atacante else total_def_d}\n"
        f"   Bajas enemigas: {total_def_d if es_victoria_atacante else total_def_a}\n\n"
    )

    boton_informe = InlineKeyboardMarkup([
        [InlineKeyboardButton("📋 INFORME DE BATALLA", callback_data=f"war_informe:{guerra['id']}")],
        [InlineKeyboardButton("◀️ VOLVER", callback_data="war_menu")]
    ])

    mensaje_ganador = (
        f"🌀 ──────────────── 🌀\n"
        f"🏆 <b>¡VICTORIA EN LA GUERRA!</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"🏰 <b>{ganador_nombre}</b> ha derrotado a 🏰 <b>{perdedor_nombre}</b>\n\n"
        f"📊 <b>RESULTADO:</b> 🏆 VICTORIA DE {ganador_nombre}\n\n"
        f"{texto_bajas}"
        f"─────────────────────────\n"
        f"⭐ <b>PUNTOS DE GUERRA OBTENIDOS</b> (máx {MAX_PUNTOS_POR_GUERRA} c/u)\n"
        f"─────────────────────────\n"
        f"{formatear_puntos(puntos_ganadores, ganador_nombre, sum(p['puntos'] for p in puntos_ganadores))}\n"
        f"📋 <i>Pulsa el botón para ver el informe completo con todas las rondas.</i>\n\n"
        f"🌀 ──────────────── 🌀"
    )

    mensaje_perdedor = (
        f"🌀 ──────────────── 🌀\n"
        f"💔 <b>DERROTA EN LA GUERRA</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"🏰 <b>{perdedor_nombre}</b> ha sido derrotado por 🏰 <b>{ganador_nombre}</b>\n\n"
        f"📊 <b>RESULTADO:</b> 💔 DERROTA DE {perdedor_nombre}\n\n"
        f"{texto_bajas}"
        f"─────────────────────────\n"
        f"⭐ <b>PUNTOS DE GUERRA OBTENIDOS</b> (máx {MAX_PUNTOS_POR_GUERRA} c/u)\n"
        f"─────────────────────────\n"
    )
    if puntos_perdedores:
        mensaje_perdedor += formatear_puntos(puntos_perdedores, perdedor_nombre, sum(p['puntos'] for p in puntos_perdedores))
    else:
        mensaje_perdedor += f"   <i>No hay participantes para obtener puntos.</i>\n"
    mensaje_perdedor += (
        f"\n📋 <i>Pulsa el botón para ver el informe completo con todas las rondas.</i>\n\n"
        f"🌀 ──────────────── 🌀"
    )

    await notificar_alianza(ganador_id, mensaje_ganador, parse_mode="HTML", universo_id=universo_id, context=context, reply_markup=boton_informe)
    await notificar_alianza(perdedor_id, mensaje_perdedor, parse_mode="HTML", universo_id=universo_id, context=context, reply_markup=boton_informe)

# ================= 🧩 CALLBACK HANDLER =================

async def war_callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query:
        return
    data = query.data

    logger.info(f"📥 Callback de guerra avanzada: {data}")

    if data == "war_menu":
        await war_menu(update, context)
    elif data == "war_enviar":
        await war_mostrar_menu_naves(update, context)
    elif data == "war_ranking":
        await war_ranking_global(update, context)
    elif data == "war_admin":
        await war_admin_panel(update, context)
    elif data.startswith("war_atacar_"):
        await war_atacar(update, context)
    elif data == "war_ir_a_defensas":
        await war_mostrar_menu_defensas(update, context)
    elif data == "war_volver_a_naves":
        await war_mostrar_menu_naves(update, context)
    elif data == "war_confirmar_envio":
        await war_confirmar_envio(update, context)
    elif data.startswith("war_sel2:nave:"):
        await war_ajustar_naves(update, context)
    elif data.startswith("war_defensa_sel2:"):
        await war_ajustar_defensas(update, context)
    elif data.startswith("war_informe:"):
        await war_informe_detallado(update, context)
    else:
        logger.warning(f"⚠️ Callback no manejado: {data}")

# ================= 🆕 PROCESAMIENTO EN BACKGROUND =================

async def procesar_guerras_background(context: ContextTypes.DEFAULT_TYPE):
    logger.info("🔄 Procesando guerras finalizadas (background)...")
    try:
        from auth_system import obtener_universos
        universos = obtener_universos()
    except Exception as e:
        logger.error(f"Error obteniendo universos: {e}")
        return

    for u in universos:
        universo_id = u.get("id")
        if universo_id and u.get("activo", True):
            try:
                procesadas = await procesar_guerras_finalizadas(universo_id, context)
                if procesadas:
                    logger.info(f"Universo {universo_id}: {len(procesadas)} guerra(s) procesada(s)")
            except Exception as e:
                logger.error(f"Error procesando guerras en universo {universo_id}: {e}")

    logger.info("✅ Guerras procesadas en background")

# ================= 📦 EXPORTAR =================

__all__ = [
    'war_menu',
    'war_callback_handler',
    'hay_guerra_activa',
    'procesar_guerras_finalizadas',
    'procesar_guerras_background',
    'safe_answer',
    '_safe_edit_guerra',
]
