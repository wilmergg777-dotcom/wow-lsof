#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
🏆 puntuacion.py - SISTEMA DE PUNTUACION Y RANKING MULTI-UNIVERSO
✅ Cada universo tiene su propio ranking y puntuacion.
✅ Pesos balanceados para edificios, investigaciones, flota, defensas, oficiales y recursos.
✅ Calculo en tiempo real leyendo los archivos JSON especificos del universo.
✅ Muestra correctamente la alianza de cada jugador en el ranking.
✅ Muestra icono 👑 para usuarios VIP.
✅ Muestra coordenadas del planeta principal de cada jugador (para ataques/transporte).
✅ 🌙 INCLUYE ACTIVOS DE LUNAS: edificios, flota y defensas de todas las lunas del usuario.
✅ 🆕 INCLUYE PESOS PARA LAS NUEVAS NAVES: Ifrit, Segador, X-Wing, Mega Reciclador, Sonda Avanzada, Extractor MO
✅ 🔄 CACHÉ POR UNIVERSO: se actualiza cada 35 minutos (borra y recrea)
✅ 🏛️ SALÓN ESTRUCTURA: rankings por tipo específico (edificios, naves, etc.)
📸 FIX IMAGEN: TODOS los menús se muestran con enviar_menu_con_foto (loging.jpg)
🔒 FIX: safe_answer en TODAS las query.answer() (evita "Query is too old")
🔒 FIX: safe_edit con soporte de foto (evita "There is no text in the message to edit")
🔒 FIX: fallback a enviar_menu_con_foto si el edit falla
"""

import os
import asyncio
import time
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from telegram.error import BadRequest

from log_config import setup_module_logger
logger = setup_module_logger(__name__)

from auth_system import obtener_username, requiere_login, obtener_universos, enviar_menu_con_foto
from database import (
    load_json, save_json, 
    set_current_universo, get_current_universo, clear_current_universo,
    UNIVERSOS_DIR
)
from utils import abreviar_numero

# ========== 👑 IMPORTAR OFICIALES Y VIP ==========
from oficiales import (
    obtener_oficiales_usuario,
    calcular_costo_oficial
)
from vip import es_vip_activo, obtener_nivel_vip

# ========== 🌌 IMPORTAR GALAXIA PARA COORDENADAS ==========
from galaxia import obtener_planeta_principal

# ========== 🌙 IMPORTAR LUNAS ==========
try:
    from luna import (
        obtener_lunas_usuario,
        obtener_flota_luna,
        obtener_defensas_luna,
        obtener_edificios_luna
    )
    LUNA_DISPONIBLE = True
except ImportError:
    LUNA_DISPONIBLE = False
    def obtener_lunas_usuario(*args, **kwargs):
        return []
    def obtener_flota_luna(*args, **kwargs):
        return {}
    def obtener_defensas_luna(*args, **kwargs):
        return {}
    def obtener_edificios_luna(*args, **kwargs):
        return {"base_lunar": 0, "phalanx": 0, "salto_cuantico": 0}

# ========== RUTA DE LA IMAGEN ==========
BASE_DIR = Path(__file__).resolve().parent
IMAGEN_LOGING = os.path.join(BASE_DIR, "themas", "puntuacion.jpg")

# ================= CONSTANTES =================
DATA_DIR = "data"
ITEMS_POR_PAGINA = 20  # Mostrar 20 usuarios por pagina
ITEMS_ESTRUCTURA_POR_PAGINA = 5  # Mostrar 5 tipos por pagina

# Archivos de juego (nombres base, se usaran con universo_id)
MINAS_FILE = "minas.json"
EDIFICIOS_USUARIO_FILE = "edificios_usuario.json"
FLOTA_USUARIO_FILE = "flota_usuario.json"
DEFENSA_USUARIO_FILE = "defensa_usuario.json"
INVESTIGACIONES_USUARIO_FILE = "investigaciones.json"
RECURSOS_FILE = "recursos.json"
ALIANZA_MIEMBROS_FILE = "alianza_miembros.json"
ALIANZA_DATOS_FILE = "alianza_datos.json"
PUNTUACION_CACHE_FILE = "puntuacion_cache.json"

# ================= HELPER SEGURO PARA QUERY =================

async def safe_answer(query, text=None, show_alert=False):
    """🛡️ Responde el callback_query de forma segura (evita 'Query is too old')."""
    if not query:
        return False
    try:
        if text:
            await query.answer(text, show_alert=show_alert)
        else:
            await query.answer()
        return True
    except BadRequest as e:
        s = str(e)
        if "Query is too old" in s or "query id is invalid" in s or "already answered" in s.lower():
            logger.warning(f"⚠️ Query expirado/ya respondido (ignorado): {s}")
            return False
        logger.error(f"❌ BadRequest al responder query: {e}")
        return False
    except Exception as e:
        logger.error(f"❌ Error inesperado al responder query: {e}")
        return False

# ================= PESOS DE PUNTUACION (AJUSTADOS) =================

PESOS = {
    # ========== EDIFICIOS ==========
    "edificios": {
        "energia": 15,           # Planta de Energia
        "fusion": 25,            # Planta de Fusion
        "laboratorio": 30,       # Laboratorio
        "hangar": 45,            # Hangar
        "terraformer": 120,      # Terraformer
        "nano_bot": 150,         # Nano Bot
        "red_investigaciones": 150  # Red de Investigaciones
    },
    
    # ========== EDIFICIOS DE LUNA ==========
    "edificios_luna": {
        "base_lunar": 30,        # Base Lunar (da campos)
        "phalanx": 50,           # Sensor Phalanx (espionaje)
        "salto_cuantico": 100    # Salto Cuántico (teletransporte)
    },
    
    # ========== INVESTIGACIONES ==========
    "investigaciones": {
        "base": 60               # Cada nivel de investigacion
    },
    
    # ========== FLOTA ==========
    "flota": {
        # ===== NAVES DE COMBATE EXISTENTES =====
        "cazador_ligero": 30,
        "cazador_pesado": 60,
        "crucero": 120,
        "nave_batalla": 240,
        "acorazado": 360,
        "destructor": 480,
        "ejecutor": 800,
        "eclipse": 1200,
        "vengador": 1800,
        "leviatan": 2500,
        "aniquilador": 3500,
        "estrella_muerte": 5000,
        "abantar": 10000,
        
        # ===== NAVES CIVILES EXISTENTES =====
        "nave_carga_pequena": 18,
        "nave_carga_grande": 36,
        "reciclador": 48,
        "sonda_espionaje": 6,
        "satelite_solar": 12,
        
        # ===== 🆕 NUEVAS NAVES DE BATALLA =====
        "ifrit": 450,            # Ifrit (850 ataque, 180 escudo) - Comparable al Destructor
        "segador": 600,          # Segador (1100 ataque, 80 escudo) - Entre Destructor y Ejecutor
        "xwing": 350,            # X-Wing (600 ataque, 200 escudo) - Similar al Acorazado
        
        # ===== 🆕 NUEVA NAVE DE RECICLAJE =====
        "mega_reciclador": 120,  # Mega Reciclador (5x capacidad) - 2.5x el Reciclador normal
        
        # ===== 🆕 NUEVA SONDA DE ESPIONAJE =====
        "sonda_espionaje_avanzada": 20,  # Sonda Avanzada - 3x la Sonda normal
        
        # ===== 🆕 NUEVO EXTRACTOR DE MO =====
        "extractor_mo": 200      # Extractor de MO - Similar al Crucero
    },
    
    # ========== DEFENSA ==========
    "defensa": {
        "lanza_misiles": 12,
        "laser_ligero": 15,
        "laser_pesado": 30,
        "canion_ionico": 48,
        "canion_gauss": 90,
        "canion_plasma": 180,
        "escudo_pequeno": 60,
        "escudo_grande": 240,
        "misil_interceptor": 18,
        "misil_interplanetario": 300
    },
    
    # ========== PUNTOS DE OFICIALES ==========
    "oficiales": {
        "base": 200,             # Puntos base por cada nivel de oficial
        "protector_bonus": 10000 # Bonus por desbloquear Protector
    },
    
    # ========== RECURSOS (BONUS) ==========
    "recursos": {
        "metal": 0.0005,         # 5000 metal = 2.5 puntos
        "cristal": 0.0008,       # 5000 cristal = 4 puntos
        "deuterio": 0.001,       # 3000 deuterio = 3 puntos
        "materia_oscura": 5      # 1 MO = 5 puntos
    }
}

# ================= FUNCIONES DE CALCULO (CON MULTI-UNIVERSO) =================

def obtener_nivel_edificio(user_id: int, edificio: str, universo_id: int = None) -> int:
    """Obtiene nivel de edificio en el universo especificado"""
    if universo_id is None:
        universo_id = get_current_universo()
    
    user_id_str = str(user_id)
    data = load_json(EDIFICIOS_USUARIO_FILE, {}, universo_id=universo_id)
    usuario = data.get(user_id_str, {})
    
    nivel_data = usuario.get(edificio, 0)
    if isinstance(nivel_data, dict):
        return nivel_data.get("nivel", 0)
    return int(nivel_data) if isinstance(nivel_data, (int, float)) else 0

def obtener_cantidad_flota(user_id: int, nave: str, universo_id: int = None) -> int:
    """Obtiene cantidad de naves en el universo especificado (planeta)"""
    if universo_id is None:
        universo_id = get_current_universo()
    
    user_id_str = str(user_id)
    data = load_json(FLOTA_USUARIO_FILE, {}, universo_id=universo_id)
    usuario = data.get(user_id_str, {})
    cantidad = usuario.get(nave, 0)
    
    # Asegurar que la cantidad sea positiva
    if cantidad < 0:
        cantidad = 0
        logger.warning(f"⚠️ Cantidad negativa para {nave} del usuario {user_id}, corregida a 0")
    
    return cantidad

def obtener_cantidad_defensa(user_id: int, defensa: str, universo_id: int = None) -> int:
    """Obtiene cantidad de defensas en el universo especificado (planeta)"""
    if universo_id is None:
        universo_id = get_current_universo()
    
    user_id_str = str(user_id)
    data = load_json(DEFENSA_USUARIO_FILE, {}, universo_id=universo_id)
    usuario = data.get(user_id_str, {})
    cantidad = usuario.get(defensa, 0)
    
    # Asegurar que la cantidad sea positiva
    if cantidad < 0:
        cantidad = 0
        logger.warning(f"⚠️ Cantidad negativa para {defensa} del usuario {user_id}, corregida a 0")
    
    return cantidad

def obtener_nivel_investigacion(user_id: int, universo_id: int = None) -> int:
    """Obtiene nivel total de investigaciones en el universo especificado"""
    if universo_id is None:
        universo_id = get_current_universo()
    
    user_id_str = str(user_id)
    data = load_json(INVESTIGACIONES_USUARIO_FILE, {}, universo_id=universo_id)
    
    if isinstance(data, dict):
        usuario = data.get("usuarios", {}).get(user_id_str, {})
        if usuario:
            total = 0
            for nivel in usuario.values():
                if isinstance(nivel, dict):
                    total += nivel.get("nivel", 0)
                elif isinstance(nivel, (int, float)):
                    total += int(nivel)
            return total
        
        usuario = data.get(user_id_str, {})
        total = 0
        for nivel in usuario.values():
            if isinstance(nivel, dict):
                total += nivel.get("nivel", 0)
            elif isinstance(nivel, (int, float)):
                total += int(nivel)
        return total
    
    return 0

def calcular_puntos_oficiales(user_id: int, universo_id: int = None) -> dict:
    """Calcula los puntos aportados por los oficiales en el universo especificado"""
    if universo_id is None:
        universo_id = get_current_universo()
    
    oficiales_data = obtener_oficiales_usuario(user_id, universo_id)
    puntos = {
        "total": 0,
        "desglose": {},
        "niveles_totales": 0
    }
    
    niveles_normales = 0
    
    for oficial, data in oficiales_data.items():
        if oficial in ["ultima_actualizacion"]:
            continue
        
        if isinstance(data, dict):
            nivel = data.get("nivel", 0)
            
            if oficial == "protector":
                if nivel >= 1:
                    puntos["desglose"]["protector"] = PESOS["oficiales"]["protector_bonus"]
                    puntos["total"] += PESOS["oficiales"]["protector_bonus"]
            else:
                puntos_oficial = nivel * PESOS["oficiales"]["base"]
                puntos["desglose"][oficial] = puntos_oficial
                puntos["total"] += puntos_oficial
                niveles_normales += nivel
    
    puntos["niveles_totales"] = niveles_normales
    return puntos

def obtener_recursos(user_id: int, universo_id: int = None) -> dict:
    """Obtiene recursos del usuario en el universo especificado"""
    if universo_id is None:
        universo_id = get_current_universo()
    
    user_id_str = str(user_id)
    data = load_json(RECURSOS_FILE, {}, universo_id=universo_id)
    return data.get(user_id_str, {
        "metal": 0,
        "cristal": 0,
        "deuterio": 0,
        "materia_oscura": 0
    })

def obtener_alianza_usuario(user_id: int, universo_id: int = None) -> str:
    """
    Obtiene el nombre de la alianza del usuario en el universo especificado.
    Retorna "Sin alianza" si no pertenece a ninguna o si hay error.
    """
    if universo_id is None:
        universo_id = get_current_universo()
    
    user_id_str = str(user_id)
    
    try:
        # Cargar miembros de alianzas del universo
        miembros = load_json(ALIANZA_MIEMBROS_FILE, {}, universo_id=universo_id)
        if not isinstance(miembros, dict):
            logger.warning(f"ALIANZA_MIEMBROS_FILE no es un dict en universo {universo_id}")
            return "Sin alianza"
        
        # Buscar en que alianza esta el usuario
        for alianza_id, miembros_alianza in miembros.items():
            if isinstance(miembros_alianza, dict) and user_id_str in miembros_alianza:
                # Cargar datos de la alianza para obtener el nombre
                datos_alianza = load_json(ALIANZA_DATOS_FILE, {}, universo_id=universo_id)
                if isinstance(datos_alianza, dict):
                    alianza = datos_alianza.get(alianza_id, {})
                    nombre = alianza.get("nombre", "Sin nombre")
                    return nombre
                else:
                    return "Sin nombre"
        
        return "Sin alianza"
    except Exception as e:
        logger.error(f"Error obteniendo alianza para usuario {user_id} en universo {universo_id}: {e}")
        return "Sin alianza"

# ================= PUNTUACION DE LUNAS =================

def calcular_puntuacion_lunas(user_id: int, universo_id: int = None) -> dict:
    """
    🌙 Calcula los puntos aportados por todas las lunas del usuario en el universo.
    Incluye edificios de luna, flota y defensas.
    Retorna un dict con los puntos y desglose.
    """
    if universo_id is None:
        universo_id = get_current_universo()
    
    if not LUNA_DISPONIBLE:
        return {"total": 0, "desglose": {}, "lunas_contadas": 0}
    
    lunas = obtener_lunas_usuario(user_id, universo_id)
    if not lunas:
        return {"total": 0, "desglose": {}, "lunas_contadas": 0}
    
    total_luna = 0
    desglose_luna = {}
    lunas_contadas = 0
    
    for luna in lunas:
        luna_id = luna.get("id")
        if not luna_id:
            continue
        
        # 1. Edificios de la luna
        edificios = obtener_edificios_luna(luna_id, universo_id)
        for edif, nivel in edificios.items():
            peso = PESOS["edificios_luna"].get(edif, 0)
            if peso > 0 and nivel > 0:
                pts = nivel * peso
                total_luna += pts
                clave = f"luna_{luna_id}_{edif}"
                desglose_luna[clave] = pts
        
        # 2. Flota de la luna
        flota = obtener_flota_luna(luna_id, universo_id)
        for nave, cantidad in flota.items():
            peso = PESOS["flota"].get(nave, 0)
            if peso > 0 and cantidad > 0:
                pts = cantidad * peso
                total_luna += pts
                clave = f"luna_{luna_id}_flt_{nave}"
                desglose_luna[clave] = pts
        
        # 3. Defensas de la luna
        defensas = obtener_defensas_luna(luna_id, universo_id)
        for def_id, cantidad in defensas.items():
            peso = PESOS["defensa"].get(def_id, 0)
            if peso > 0 and cantidad > 0:
                pts = cantidad * peso
                total_luna += pts
                clave = f"luna_{luna_id}_def_{def_id}"
                desglose_luna[clave] = pts
        
        lunas_contadas += 1
    
    return {"total": total_luna, "desglose": desglose_luna, "lunas_contadas": lunas_contadas}

# ================= CALCULAR PUNTUACION TOTAL (CON MULTI-UNIVERSO Y LUNAS) =================

def calcular_puntuacion_total(user_id: int, universo_id: int = None) -> dict:
    """
    CALCULA LA PUNTUACION EN TIEMPO REAL para el universo especificado
    Lee TODOS los JSON y aplica los pesos, incluyendo activos de lunas.
    """
    if universo_id is None:
        universo_id = get_current_universo()
        if universo_id is None:
            universo_id = 1
            logger.warning(f"⚠️ universo_id era None en calcular_puntuacion_total, usando por defecto: {universo_id}")
    
    try:
        universo_id = int(universo_id)
    except (ValueError, TypeError):
        universo_id = 1
        logger.warning(f"⚠️ universo_id inválido en calcular_puntuacion_total, usando por defecto: {universo_id}")
    
    puntos = {
        "total": 0,
        "edificios": 0,
        "investigacion": 0,
        "flota": 0,
        "defensa": 0,
        "oficiales": 0,
        "recursos": 0,
        "lunas": 0,
        "desglose": {}
    }
    
    # 1. EDIFICIOS
    for edificio, peso in PESOS["edificios"].items():
        nivel = obtener_nivel_edificio(user_id, edificio, universo_id)
        puntos_edificio = nivel * peso
        puntos["edificios"] += puntos_edificio
        if nivel > 0:
            puntos["desglose"][f"edf_{edificio}"] = puntos_edificio
    
    # 2. INVESTIGACIONES
    nivel_total_inv = obtener_nivel_investigacion(user_id, universo_id)
    puntos["investigacion"] = nivel_total_inv * PESOS["investigaciones"]["base"]
    puntos["desglose"]["investigacion"] = puntos["investigacion"]
    
    # 3. FLOTA (planeta)
    for nave, peso in PESOS["flota"].items():
        cantidad = obtener_cantidad_flota(user_id, nave, universo_id)
        puntos_nave = cantidad * peso
        puntos["flota"] += puntos_nave
        if cantidad > 0:
            puntos["desglose"][f"flt_{nave}"] = puntos_nave
    
    # 4. DEFENSA (planeta)
    for defensa, peso in PESOS["defensa"].items():
        cantidad = obtener_cantidad_defensa(user_id, defensa, universo_id)
        puntos_defensa = cantidad * peso
        puntos["defensa"] += puntos_defensa
        if cantidad > 0:
            puntos["desglose"][f"def_{defensa}"] = puntos_defensa
    
    # 5. OFICIALES
    puntos_oficiales = calcular_puntos_oficiales(user_id, universo_id)
    puntos["oficiales"] = puntos_oficiales["total"]
    puntos["desglose"]["oficiales"] = puntos_oficiales["desglose"]
    
    # 6. RECURSOS (BONUS)
    recursos = obtener_recursos(user_id, universo_id)
    puntos["recursos"] += int(recursos.get("metal", 0) * PESOS["recursos"]["metal"])
    puntos["recursos"] += int(recursos.get("cristal", 0) * PESOS["recursos"]["cristal"])
    puntos["recursos"] += int(recursos.get("deuterio", 0) * PESOS["recursos"]["deuterio"])
    puntos["recursos"] += int(recursos.get("materia_oscura", 0) * PESOS["recursos"]["materia_oscura"])
    puntos["desglose"]["recursos"] = puntos["recursos"]
    
    # 7. LUNAS
    if LUNA_DISPONIBLE:
        puntos_lunas = calcular_puntuacion_lunas(user_id, universo_id)
        puntos["lunas"] = puntos_lunas["total"]
        puntos["lunas_contadas"] = puntos_lunas.get("lunas_contadas", 0)
        for clave, pts in puntos_lunas.get("desglose", {}).items():
            puntos["desglose"][clave] = pts
    else:
        puntos["lunas"] = 0
        puntos["lunas_contadas"] = 0
    
    # 8. TOTAL
    puntos["total"] = (puntos["edificios"] + 
                      puntos["investigacion"] + 
                      puntos["flota"] + 
                      puntos["defensa"] + 
                      puntos["oficiales"] + 
                      puntos["recursos"] + 
                      puntos["lunas"])
    
    return puntos

# ================= OBTENER RANKING COMPLETO =================

def obtener_ranking(universo_id: int = None) -> list:
    """
    Obtiene ranking de TODOS los usuarios registrados en el universo especificado
    Incluye coordenadas del planeta principal de cada usuario.
    """
    if universo_id is None:
        universo_id = get_current_universo()
        if universo_id is None:
            universo_id = 1
            logger.warning(f"⚠️ universo_id era None en obtener_ranking, usando por defecto: {universo_id}")
    
    try:
        universo_id = int(universo_id)
    except (ValueError, TypeError):
        universo_id = 1
        logger.warning(f"⚠️ universo_id inválido en obtener_ranking, usando por defecto: {universo_id}")
    
    ranking = []
    usuarios_data = load_json("usuarios.json", {}, universo_id=universo_id)
    logger.info(f"📊 Cargando usuarios del universo {universo_id}: {len(usuarios_data)} usuarios encontrados")
    
    for user_id_str, user_data in usuarios_data.items():
        try:
            user_id = int(user_id_str)
            
            puntos = calcular_puntuacion_total(user_id, universo_id)
            
            username = obtener_username(user_id)
            if username.startswith('@'):
                username = username[1:]
            
            alianza = obtener_alianza_usuario(user_id, universo_id)
            
            planeta = obtener_planeta_principal(user_id, universo_id)
            if planeta and "coordenadas" in planeta:
                coords = planeta["coordenadas"]
                coords_str = f"{coords['galaxia']}:{coords['sistema']}:{coords['orbita']}"
            else:
                coords_str = "❌ Sin coordenadas"
            
            ranking.append({
                "user_id": user_id,
                "nombre": username,
                "usuario": username,
                "alianza": alianza,
                "coordenadas": coords_str,
                "puntos": puntos["total"],
                "edificios": puntos["edificios"],
                "investigacion": puntos["investigacion"],
                "flota": puntos["flota"],
                "defensa": puntos["defensa"],
                "oficiales": puntos["oficiales"],
                "recursos": puntos["recursos"],
                "lunas": puntos.get("lunas", 0),
                "lunas_contadas": puntos.get("lunas_contadas", 0),
                "vip": es_vip_activo(user_id, universo_id)
            })
        except Exception as e:
            logger.error(f"Error calculando ranking para {user_id} en universo {universo_id}: {e}")
            continue
    
    ranking.sort(key=lambda x: x["puntos"], reverse=True)
    logger.info(f"📊 Ranking completado para universo {universo_id}: {len(ranking)} usuarios")
    return ranking

# ================= 🆕 SISTEMA DE CACHÉ (POR UNIVERSO) =================

def actualizar_cache_puntuacion(universo_id: int):
    """
    Actualiza el caché de puntuación para un universo específico.
    BORRA el caché antiguo y lo RECREA con los datos más recientes.
    Se ejecuta cada 35 minutos desde la Job Queue.
    """
    try:
        old_universo = get_current_universo()
        set_current_universo(universo_id)
        
        logger.info(f"🔄 Actualizando caché de puntuación para universo {universo_id}...")
        
        # ===== PASO 1: BORRAR CACHÉ ANTIGUO =====
        ruta_cache = os.path.join(UNIVERSOS_DIR, f"universo_{universo_id}", "data", PUNTUACION_CACHE_FILE)
        if os.path.exists(ruta_cache):
            os.remove(ruta_cache)
            logger.info(f"🗑️ Caché antiguo eliminado para universo {universo_id}")
        
        # ===== PASO 2: LEER DATOS ACTUALES =====
        ranking = obtener_ranking(universo_id)
        
        if not ranking:
            logger.warning(f"⚠️ No hay usuarios en universo {universo_id}, caché vacío")
            data_vacio = {
                "ultima_actualizacion": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "usuarios": {}
            }
            save_json(PUNTUACION_CACHE_FILE, data_vacio, universo_id=universo_id)
            if old_universo is not None:
                set_current_universo(old_universo)
            else:
                clear_current_universo()
            return
        
        # ===== PASO 3: CREAR NUEVO CACHÉ =====
        data = {
            "ultima_actualizacion": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "usuarios": {}
        }
        
        for jugador in ranking:
            uid = str(jugador["user_id"])
            data["usuarios"][uid] = {
                "nombre": jugador["nombre"],
                "puntos": jugador["puntos"],
                "edificios": jugador.get("edificios", 0),
                "investigacion": jugador.get("investigacion", 0),
                "flota": jugador.get("flota", 0),
                "defensa": jugador.get("defensa", 0),
                "oficiales": jugador.get("oficiales", 0),
                "recursos": jugador.get("recursos", 0),
                "lunas": jugador.get("lunas", 0),
                "alianza": jugador["alianza"],
                "coordenadas": jugador["coordenadas"],
                "vip": jugador.get("vip", False)
            }
        
        save_json(PUNTUACION_CACHE_FILE, data, universo_id=universo_id)
        
        logger.info(f"✅ Caché de puntuación ACTUALIZADO para universo {universo_id} - {len(ranking)} usuarios - {datetime.now().strftime('%H:%M:%S')}")
        
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()
        
    except Exception as e:
        logger.error(f"❌ Error actualizando caché de puntuación para universo {universo_id}: {e}")
        clear_current_universo()


def obtener_ranking_cache(universo_id: int) -> tuple:
    """
    Obtiene el ranking desde el caché del universo (SOLO LECTURA, MUY RÁPIDO).
    Retorna: (ranking_list, ultima_actualizacion)
    """
    data = load_json(PUNTUACION_CACHE_FILE, {}, universo_id=universo_id)
    ultima_actualizacion = data.get("ultima_actualizacion", "Nunca")
    usuarios = data.get("usuarios", {})
    
    ranking = []
    for uid, info in usuarios.items():
        ranking.append({
            "user_id": int(uid),
            "nombre": info.get("nombre", f"Usuario {uid}"),
            "puntos": info.get("puntos", 0),
            "alianza": info.get("alianza", "Sin alianza"),
            "coordenadas": info.get("coordenadas", "?:?:?"),
            "vip": info.get("vip", False),
            "edificios": info.get("edificios", 0),
            "investigacion": info.get("investigacion", 0),
            "flota": info.get("flota", 0),
            "defensa": info.get("defensa", 0),
            "oficiales": info.get("oficiales", 0),
            "recursos": info.get("recursos", 0),
            "lunas": info.get("lunas", 0)
        })
    
    ranking.sort(key=lambda x: x["puntos"], reverse=True)
    return ranking, ultima_actualizacion


def obtener_estadisticas_usuario_cache(user_id: int, universo_id: int) -> dict:
    """
    Obtiene las estadísticas de un usuario desde el caché (MUY RÁPIDO).
    """
    data = load_json(PUNTUACION_CACHE_FILE, {}, universo_id=universo_id)
    usuarios = data.get("usuarios", {})
    uid = str(user_id)
    
    if uid not in usuarios:
        return {
            "nombre": "Desconocido",
            "puntos": 0,
            "edificios": 0,
            "investigacion": 0,
            "flota": 0,
            "defensa": 0,
            "oficiales": 0,
            "recursos": 0,
            "lunas": 0,
            "alianza": "Sin alianza",
            "coordenadas": "?:?:?",
            "vip": False
        }
    
    info = usuarios[uid]
    return {
        "nombre": info.get("nombre", "Desconocido"),
        "puntos": info.get("puntos", 0),
        "edificios": info.get("edificios", 0),
        "investigacion": info.get("investigacion", 0),
        "flota": info.get("flota", 0),
        "defensa": info.get("defensa", 0),
        "oficiales": info.get("oficiales", 0),
        "recursos": info.get("recursos", 0),
        "lunas": info.get("lunas", 0),
        "alianza": info.get("alianza", "Sin alianza"),
        "coordenadas": info.get("coordenadas", "?:?:?"),
        "vip": info.get("vip", False)
    }


# ================= FUNCION PARA FORMATEAR EL RANKING =================

def formatear_ranking(ranking: list, pagina: int = 1, universo_id: int = None, ultima_actualizacion: str = None) -> tuple:
    """
    Formatea el ranking para mostrarlo en Telegram
    Incluye icono 👑 para usuarios VIP y coordenadas del planeta principal.
    Retorna: (mensaje, total_paginas)
    """
    total_usuarios = len(ranking)
    total_paginas = (total_usuarios + ITEMS_POR_PAGINA - 1) // ITEMS_POR_PAGINA if total_usuarios > 0 else 1
    pagina = max(1, min(pagina, total_paginas if total_paginas > 0 else 1))
    
    inicio = (pagina - 1) * ITEMS_POR_PAGINA
    fin = inicio + ITEMS_POR_PAGINA
    usuarios_pagina = ranking[inicio:fin]
    
    if not usuarios_pagina:
        mensaje = (
            f"🌀 ───────────────────── 🌀\n"
            f"🏆 <b>RANKING GLOBAL</b>\n"
            f"🌀 ───────────────────── 🌀\n\n"
            f"❌ No hay jugadores registrados en este universo.\n\n"
            f"🌀 ───────────────────── 🌀"
        )
        return mensaje, total_paginas
    
    # Construir mensaje
    mensaje = (
        f"🌀 ━━━━━━━━━━━━━━━━━━━ 🌀\n"
        f"🏆 <b>RANKING GLOBAL DE COMANDANTES</b>\n"
        f"🌀 ━━━━━━━━━━━━━━━━━━━ 🌀\n"
        f"📊 Pagina {pagina}/{total_paginas if total_paginas > 0 else 1} · Total: {total_usuarios} jugadores\n"
    )
    
    if ultima_actualizacion:
        mensaje += f"🔄 Actualizado: {ultima_actualizacion}\n"
    
    mensaje += "\n"
    
    for i, jugador in enumerate(usuarios_pagina, inicio + 1):
        if i == 1:
            puesto = "🥇"
        elif i == 2:
            puesto = "🥈"
        elif i == 3:
            puesto = "🥉"
        else:
            puesto = f"{i}️⃣"
        
        vip_icono = "👑 " if jugador.get("vip", False) else ""
        
        nombre = jugador['nombre']
        if len(nombre) > 15:
            nombre = nombre[:12] + "..."
        
        alianza = jugador['alianza']
        if alianza != "Sin alianza" and len(alianza) > 12:
            alianza = alianza[:10] + "..."
        
        coords = jugador['coordenadas']
        puntos = abreviar_numero(jugador['puntos'])
        
        mensaje += f"{puesto} {vip_icono}@{nombre} • {alianza} • [{coords}] • {puntos} pts\n"
    
    mensaje += f"\n🌀 ━━━━━━━━━━━━━━━━━━━ 🌀"
    
    return mensaje, total_paginas

# ================= 🏛️ SALÓN ESTRUCTURA (RANKING POR TIPO ESPECÍFICO) =================

def obtener_tipos_estructura(universo_id: int) -> dict:
    """
    Obtiene todos los tipos de edificios, investigaciones, naves y defensas
    para mostrar en el Salón Estructura.
    """
    # Obtener todos los usuarios del universo
    usuarios_data = load_json("usuarios.json", {}, universo_id=universo_id)
    
    tipos = {
        "edificios": {},
        "investigaciones": {},
        "naves": {},
        "defensas": {}
    }
    
    # Edificios
    for edificio in PESOS["edificios"].keys():
        tipos["edificios"][edificio] = []
    
    # Investigaciones (se muestran como categorías generales)
    tipos["investigaciones"]["total"] = []
    
    # Naves
    for nave in PESOS["flota"].keys():
        tipos["naves"][nave] = []
    
    # Defensas
    for defensa in PESOS["defensa"].keys():
        tipos["defensas"][defensa] = []
    
    # Recorrer usuarios para obtener datos
    for user_id_str in usuarios_data.keys():
        try:
            user_id = int(user_id_str)
            
            # Obtener niveles de edificios
            for edificio in tipos["edificios"].keys():
                nivel = obtener_nivel_edificio(user_id, edificio, universo_id)
                if nivel > 0:
                    tipos["edificios"][edificio].append({
                        "user_id": user_id,
                        "nombre": obtener_username(user_id),
                        "nivel": nivel
                    })
            
            # Obtener investigaciones
            nivel_total = obtener_nivel_investigacion(user_id, universo_id)
            if nivel_total > 0:
                tipos["investigaciones"]["total"].append({
                    "user_id": user_id,
                    "nombre": obtener_username(user_id),
                    "nivel": nivel_total
                })
            
            # Obtener naves
            for nave in tipos["naves"].keys():
                cantidad = obtener_cantidad_flota(user_id, nave, universo_id)
                if cantidad > 0:
                    tipos["naves"][nave].append({
                        "user_id": user_id,
                        "nombre": obtener_username(user_id),
                        "cantidad": cantidad
                    })
            
            # Obtener defensas
            for defensa in tipos["defensas"].keys():
                cantidad = obtener_cantidad_defensa(user_id, defensa, universo_id)
                if cantidad > 0:
                    tipos["defensas"][defensa].append({
                        "user_id": user_id,
                        "nombre": obtener_username(user_id),
                        "cantidad": cantidad
                    })
                    
        except Exception as e:
            logger.error(f"Error obteniendo datos para usuario {user_id_str}: {e}")
            continue
    
    # Ordenar cada lista por nivel/cantidad (mayor a menor)
    for categoria in tipos.values():
        for key, lista in categoria.items():
            if key == "total":
                lista.sort(key=lambda x: x.get("nivel", 0), reverse=True)
            else:
                lista.sort(key=lambda x: x.get("nivel", x.get("cantidad", 0)), reverse=True)
    
    return tipos


# ================= 🏛️ FORMATEAR RANKING ESTRUCTURA =================

def formatear_ranking_estructura(tipos: dict, categoria: str, pagina: int = 1) -> tuple:
    """
    Formatea el ranking de una categoría específica del Salón Estructura.
    Retorna: (mensaje, total_paginas)
    - EDIFICIOS: muestra el nivel (Nv. X)
    - INVESTIGACIONES: muestra el nivel (Nv. X)
    - NAVES: solo muestra el nombre del jugador (sin cantidad)
    - DEFENSAS: solo muestra el nombre del jugador (sin cantidad)
    """
    if categoria not in tipos:
        return "❌ Categoría no encontrada.", 1
    
    items = list(tipos[categoria].items())
    total_items = len(items)
    total_paginas = (total_items + ITEMS_ESTRUCTURA_POR_PAGINA - 1) // ITEMS_ESTRUCTURA_POR_PAGINA if total_items > 0 else 1
    pagina = max(1, min(pagina, total_paginas if total_paginas > 0 else 1))
    
    inicio = (pagina - 1) * ITEMS_ESTRUCTURA_POR_PAGINA
    fin = inicio + ITEMS_ESTRUCTURA_POR_PAGINA
    items_pagina = items[inicio:fin]
    
    if not items_pagina:
        return "📭 No hay datos en esta categoría.", 1
    
    # Nombres de los tipos
    nombres_tipos = {
        # Edificios
        "energia": "⚡ PLANTA DE ENERGÍA",
        "fusion": "☢️ PLANTA DE FUSIÓN",
        "laboratorio": "🔬 LABORATORIO",
        "hangar": "🏗️ HANGAR",
        "terraformer": "🌍 TERRAFORMER",
        "nano_bot": "🤖 NANO BOT",
        "red_investigaciones": "🌐 RED INVESTIGACIONES",
        # Naves
        "cazador_ligero": "🚀 CAZADOR LIGERO",
        "cazador_pesado": "⚔️ CAZADOR PESADO",
        "crucero": "⚓ CRUCERO",
        "nave_batalla": "💥 NAVE DE BATALLA",
        "acorazado": "🛡️ ACORAZADO",
        "destructor": "💀 DESTRUCTOR",
        "ejecutor": "⚡ EJECUTOR",
        "eclipse": "🌑 ECLIPSE",
        "vengador": "🔥 VENGADOR",
        "leviatan": "🐉 LEVIATÁN",
        "aniquilador": "💢 ANIQUILADOR",
        "estrella_muerte": "🪐 ESTRELLA MUERTE",
        "abantar": "🌀 ABANTAR",
        "nave_carga_pequena": "📦 NAVE CARGA PEQUEÑA",
        "nave_carga_grande": "📦 NAVE CARGA GRANDE",
        "reciclador": "♻️ RECICLADOR",
        "sonda_espionaje": "🕵️ SONDA ESPIONAJE",
        "satelite_solar": "☀️ SATÉLITE SOLAR",
        "ifrit": "🔥 IFRIT",
        "segador": "⚔️ SEGADOR",
        "xwing": "✈️ X-WING",
        "mega_reciclador": "♻️ MEGA RECICLADOR",
        "sonda_espionaje_avanzada": "🕵️ SONDA AVANZADA",
        "extractor_mo": "🌑 EXTRACTOR MO",
        # Defensas
        "lanza_misiles": "🚀 LANZA MISILES",
        "laser_ligero": "🔫 LÁSER LIGERO",
        "laser_pesado": "🔫 LÁSER PESADO",
        "canion_ionico": "⚡ CAÑÓN IÓNICO",
        "canion_gauss": "💥 CAÑÓN GAUSS",
        "canion_plasma": "🔥 CAÑÓN PLASMA",
        "escudo_pequeno": "🛡️ ESCUDO PEQUEÑO",
        "escudo_grande": "🛡️ ESCUDO GRANDE",
        "misil_interceptor": "💣 MISIL INTERCEPTOR",
        "misil_interplanetario": "💥 MISIL INTERPLANETARIO",
        # Investigaciones
        "total": "🔬 INVESTIGACIÓN TOTAL"
    }
    
    mensaje = f"🌀 ━━━━━━━━━━━━━━━━━━━ 🌀\n"
    
    if categoria == "edificios":
        mensaje += f"🏗️ <b>RANKING DE EDIFICIOS</b>\n"
    elif categoria == "investigaciones":
        mensaje += f"🔬 <b>RANKING DE INVESTIGACIONES</b>\n"
    elif categoria == "naves":
        mensaje += f"🚀 <b>RANKING DE NAVES</b>\n"
    elif categoria == "defensas":
        mensaje += f"🛡️ <b>RANKING DE DEFENSAS</b>\n"
    
    mensaje += f"🌀 ━━━━━━━━━━━━━━━━━━━ 🌀\n"
    mensaje += f"📊 Página {pagina}/{total_paginas}\n\n"
    
    for key, lista in items_pagina:
        nombre = nombres_tipos.get(key, key.upper().replace("_", " "))
        mensaje += f"{nombre}\n"
        
        # Mostrar top 3 de este tipo
        for i, item in enumerate(lista[:3], 1):
            if i == 1:
                emoji = "🥇"
            elif i == 2:
                emoji = "🥈"
            elif i == 3:
                emoji = "🥉"
            else:
                emoji = f"{i}️⃣"
            
            nombre_usuario = item.get("nombre", "Desconocido")
            if len(nombre_usuario) > 15:
                nombre_usuario = nombre_usuario[:12] + "..."
            
            # ============================================================
            # 🔥 NAVES Y DEFENSAS: SOLO NOMBRE (SIN CANTIDAD)
            # ============================================================
            if categoria in ["naves", "defensas"]:
                # ✅ SOLO MUESTRA EL NOMBRE DEL JUGADOR, SIN CANTIDAD
                mensaje += f"   {emoji} @{nombre_usuario}\n"
            else:
                # ✅ EDIFICIOS E INVESTIGACIONES: MUESTRA EL NIVEL
                if "nivel" in item:
                    valor = item['nivel']
                    valor_str = f"Nv. {valor}"
                else:
                    cantidad = item.get('cantidad', 0)
                    if cantidad < 0:
                        cantidad = abs(cantidad)
                    valor_str = f"{cantidad}"
                mensaje += f"   {emoji} @{nombre_usuario} - {valor_str}\n"
        
        mensaje += "\n"
    
    mensaje += f"🌀 ━━━━━━━━━━━━━━━━━━━ 🌀"
    
    return mensaje, total_paginas

# ================= MENU PRINCIPAL DE PUNTUACION =================

@requiere_login
async def menu_puntuacion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🏠 Menu principal de puntuacion (con imagen)"""
    try:
        query = update.callback_query
        if not query:
            logger.error("❌ menu_puntuacion sin callback_query")
            return
        
        await safe_answer(query)
        user_id = query.from_user.id
        
        universo_id = get_current_universo()
        if not universo_id:
            universo_id = context.user_data.get('universo_id')
        if not universo_id:
            try:
                from auth_system import obtener_sesion
                sesion = obtener_sesion(user_id)
                if sesion:
                    universo_id = sesion.get('universo_id')
                    context.user_data['universo_id'] = universo_id
                    set_current_universo(universo_id)
            except Exception as e:
                logger.error(f"Error obteniendo sesión: {e}")
        if not universo_id:
            universo_id = 1
            logger.warning(f"⚠️ No se pudo determinar universo, usando por defecto: {universo_id}")
        
        old_universo = get_current_universo()
        set_current_universo(universo_id)
        
        try:
            username_tag = obtener_username(user_id)
            
            planeta = obtener_planeta_principal(user_id, universo_id)
            if planeta and "coordenadas" in planeta:
                coords = planeta["coordenadas"]
                coords_str = f"{coords['galaxia']}:{coords['sistema']}:{coords['orbita']}"
            else:
                coords_str = "❌ Sin coordenadas"
            
            lunas_count = 0
            if LUNA_DISPONIBLE:
                lunas = obtener_lunas_usuario(user_id, universo_id)
                lunas_count = len(lunas)
            
            # Obtener última actualización del caché
            data = load_json(PUNTUACION_CACHE_FILE, {}, universo_id=universo_id)
            ultima_actualizacion = data.get("ultima_actualizacion", "Nunca")
            
            mensaje = (
                f"🌀 ━━━━━━━━━━━━━━━━━━━ 🌀\n"
                f"🏆 <b>SISTEMA DE PUNTUACIÓN</b> - {username_tag}\n"
                f"🌀 ━━━━━━━━━━━━━━━━━━━ 🌀\n"
                f"🌌 Universo: {universo_id}\n"
                f"📍 Tu coordenada: {coords_str}\n"
                f"🌙 Lunas: {lunas_count}\n"
                f"🔄 Última actualización: {ultima_actualizacion}\n\n"
                f"Selecciona una opción:\n\n"
                f"📊 <b>MIS ESTADÍSTICAS</b> - Ver tu puntuación detallada\n"
                f"🏆 <b>RANKING GLOBAL</b> - Compara tu progreso con otros comandantes\n"
                f"🏛️ <b>SALÓN ESTRUCTURA</b> - Ranking por tipo específico\n\n"
                f"🌀 ━━━━━━━━━━━━━━━━━━━ 🌀"
            )
            
            keyboard = [
                [
                    InlineKeyboardButton("📊 MIS ESTADÍSTICAS", callback_data="puntuacion_mis_estadisticas"),
                    InlineKeyboardButton("🏆 RANKING GLOBAL", callback_data="ranking_1")
                ],
                [InlineKeyboardButton("🏛️ SALÓN ESTRUCTURA", callback_data="puntuacion_salon_estructura")],
                [InlineKeyboardButton("◀️ VOLVER AL MENÚ PRINCIPAL", callback_data="menu_principal")]
            ]
            
            # ✅ FIX: enviar_menu_con_foto en lugar de edit_message_text
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LOGING)
        finally:
            if old_universo is not None:
                set_current_universo(old_universo)
            else:
                clear_current_universo()
    except Exception as e:
        logger.error(f"❌ Error en menu_puntuacion: {e}", exc_info=True)
        if update.callback_query:
            try:
                # ✅ FIX: fallback con enviar_menu_con_foto (soporta foto)
                await enviar_menu_con_foto(
                    update,
                    f"❌ Error interno: {str(e)[:200]}",
                    [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal")]],
                    "HTML",
                    IMAGEN_LOGING
                )
            except Exception as e2:
                logger.error(f"❌ Fallback de menu_puntuacion también falló: {e2}")

# ================= 📊 MIS ESTADISTICAS (DESDE CACHÉ) =================

@requiere_login
async def mis_estadisticas(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📊 Muestra estadisticas detalladas del usuario desde el caché (con imagen)"""
    try:
        query = update.callback_query
        await safe_answer(query)
        
        user_id = query.from_user.id
        
        universo_id = get_current_universo()
        if not universo_id:
            universo_id = context.user_data.get('universo_id')
        if not universo_id:
            try:
                from auth_system import obtener_sesion
                sesion = obtener_sesion(user_id)
                if sesion:
                    universo_id = sesion.get('universo_id')
                    context.user_data['universo_id'] = universo_id
                    set_current_universo(universo_id)
            except Exception as e:
                logger.error(f"Error obteniendo sesión: {e}")
        if not universo_id:
            universo_id = 1
            logger.warning(f"⚠️ No se pudo determinar universo en mis_estadisticas, usando por defecto: {universo_id}")
        
        old_universo = get_current_universo()
        set_current_universo(universo_id)
        
        try:
            username_tag = obtener_username(user_id)
            
            # Obtener estadísticas desde el caché (MUY RÁPIDO)
            stats = obtener_estadisticas_usuario_cache(user_id, universo_id)
            
            # Obtener posicion en el ranking
            ranking, _ = obtener_ranking_cache(universo_id)
            posicion = 1
            for i, jugador in enumerate(ranking, 1):
                if jugador["user_id"] == user_id:
                    posicion = i
                    break
            
            mensaje = (
                f"🌀 ━━━━━━━━━━━━━━━━━━━ 🌀\n"
                f"📊 <b>ESTADÍSTICAS DE {username_tag}</b>\n"
                f"🌀 ━━━━━━━━━━━━━━━━━━━ 🌀\n"
                f"🌌 Universo: {universo_id}\n"
                f"📍 Coordenadas: {stats.get('coordenadas', '?:?:?')}\n\n"
                f"🌍 Alianza: {stats.get('alianza', 'Sin alianza')}\n"
                f"🏆 Posición: #{posicion} de {len(ranking)}\n"
                f"⭐ Puntuación total: <b>{abreviar_numero(stats.get('puntos', 0))}</b>\n\n"
                f"📋 <b>DESGLOSE POR CATEGORIAS:</b>\n"
                f"🏢 Edificios: {abreviar_numero(stats.get('edificios', 0))}\n"
                f"🔬 Investigación: {abreviar_numero(stats.get('investigacion', 0))}\n"
                f"🚀 Flota: {abreviar_numero(stats.get('flota', 0))}\n"
                f"🛡️ Defensa: {abreviar_numero(stats.get('defensa', 0))}\n"
                f"👑 Oficiales: {abreviar_numero(stats.get('oficiales', 0))}\n"
                f"💰 Bonus recursos: +{abreviar_numero(stats.get('recursos', 0))}\n"
                f"🌙 Activos de lunas: +{abreviar_numero(stats.get('lunas', 0))}\n"
                f"👑 VIP: {'✅ Activo' if stats.get('vip', False) else '❌ Inactivo'}\n\n"
                f"🌀 ━━━━━━━━━━━━━━━━━━━ 🌀"
            )
            
            keyboard = [
                [
                    InlineKeyboardButton("🔄 ACTUALIZAR", callback_data="puntuacion_mis_estadisticas"),
                    InlineKeyboardButton("🏆 RANKING", callback_data="ranking_1")
                ],
                [InlineKeyboardButton("◀️ VOLVER", callback_data="menu_puntuacion")]
            ]
            
            # ✅ FIX: usar enviar_menu_con_foto
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LOGING)
                    
        finally:
            if old_universo is not None:
                set_current_universo(old_universo)
            else:
                clear_current_universo()
    except Exception as e:
        logger.error(f"❌ Error en mis_estadisticas: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(
                    update,
                    f"❌ Error interno: {str(e)[:200]}",
                    [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_puntuacion")]],
                    "HTML",
                    IMAGEN_LOGING
                )
            except Exception as e2:
                logger.error(f"❌ Fallback de mis_estadisticas también falló: {e2}")

# ================= 🏆 RANKING GLOBAL (DESDE CACHÉ) =================

@requiere_login
async def mostrar_ranking(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🏆 Muestra tabla de ranking desde el caché (con imagen)"""
    try:
        query = update.callback_query
        await safe_answer(query)
        
        data = query.data
        if data.startswith("ranking_"):
            try:
                pagina = int(data.split("_")[1])
            except:
                pagina = 1
        else:
            pagina = 1
        
        universo_id = get_current_universo()
        if not universo_id:
            universo_id = context.user_data.get('universo_id')
        if not universo_id:
            try:
                from auth_system import obtener_sesion
                sesion = obtener_sesion(query.from_user.id)
                if sesion:
                    universo_id = sesion.get('universo_id')
                    context.user_data['universo_id'] = universo_id
                    set_current_universo(universo_id)
            except Exception as e:
                logger.error(f"Error obteniendo sesión: {e}")
        if not universo_id:
            universo_id = 1
            logger.warning(f"⚠️ No se pudo determinar universo en mostrar_ranking, usando por defecto: {universo_id}")
        
        old_universo = get_current_universo()
        set_current_universo(universo_id)
        
        try:
            # Obtener ranking desde el caché (MUY RÁPIDO)
            ranking, ultima_actualizacion = obtener_ranking_cache(universo_id)
            
            if not ranking:
                mensaje = (
                    f"🌀 ━━━━━━━━━━━━━━━━━━━ 🌀\n"
                    f"🏆 <b>RANKING GLOBAL</b>\n"
                    f"🌀 ━━━━━━━━━━━━━━━━━━━ 🌀\n\n"
                    f"📭 No hay datos de ranking disponibles.\n"
                    f"🔄 Última actualización: {ultima_actualizacion}\n\n"
                    f"⏳ El caché se actualiza automáticamente cada 35 minutos.\n\n"
                    f"🌀 ━━━━━━━━━━━━━━━━━━━ 🌀"
                )
                keyboard = [
                    [InlineKeyboardButton("🔄 ACTUALIZAR", callback_data="ranking_1")],
                    [InlineKeyboardButton("◀️ VOLVER", callback_data="menu_puntuacion")]
                ]
                await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LOGING)
                return
            
            mensaje, total_paginas = formatear_ranking(ranking, pagina, universo_id, ultima_actualizacion)
            
            keyboard = []
            nav_fila = []
            if pagina > 1:
                nav_fila.append(InlineKeyboardButton("◀️ ANTERIOR", callback_data=f"ranking_{pagina-1}"))
            if pagina < total_paginas:
                nav_fila.append(InlineKeyboardButton("SIGUIENTE ▶️", callback_data=f"ranking_{pagina+1}"))
            
            if nav_fila:
                keyboard.append(nav_fila)
            
            keyboard.append([
                InlineKeyboardButton("📊 MIS ESTADÍSTICAS", callback_data="puntuacion_mis_estadisticas"),
                InlineKeyboardButton("🔄 ACTUALIZAR", callback_data=f"ranking_{pagina}")
            ])
            keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="menu_puntuacion")])
            
            # ✅ FIX: usar enviar_menu_con_foto
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LOGING)
                    
        finally:
            if old_universo is not None:
                set_current_universo(old_universo)
            else:
                clear_current_universo()
    except Exception as e:
        logger.error(f"❌ Error en mostrar_ranking: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(
                    update,
                    f"❌ Error interno: {str(e)[:200]}",
                    [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_puntuacion")]],
                    "HTML",
                    IMAGEN_LOGING
                )
            except Exception as e2:
                logger.error(f"❌ Fallback de mostrar_ranking también falló: {e2}")

# ================= 🏛️ SALÓN ESTRUCTURA =================

@requiere_login
async def salon_estructura(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🏛️ Muestra el menú del Salón Estructura (con imagen)"""
    try:
        query = update.callback_query
        await safe_answer(query)
        
        universo_id = get_current_universo()
        if not universo_id:
            universo_id = context.user_data.get('universo_id')
        if not universo_id:
            universo_id = 1
        
        mensaje = (
            f"🌀 ━━━━━━━━━━━━━━━━━━━ 🌀\n"
            f"🏛️ <b>SALÓN ESTRUCTURA</b>\n"
            f"🌀 ━━━━━━━━━━━━━━━━━━━ 🌀\n"
            f"🌌 Universo: {universo_id}\n"
            f"📊 Ranking por tipo específico\n\n"
            f"Selecciona una categoría:\n\n"
            f"🌀 ━━━━━━━━━━━━━━━━━━━ 🌀"
        )
        
        keyboard = [
            [
                InlineKeyboardButton("🏗️ EDIFICIOS", callback_data="puntuacion_estructura_edificios_1"),
                InlineKeyboardButton("🔬 INVESTIGACIONES", callback_data="puntuacion_estructura_investigaciones_1")
            ],
            [
                InlineKeyboardButton("🚀 NAVES", callback_data="puntuacion_estructura_naves_1"),
                InlineKeyboardButton("🛡️ DEFENSAS", callback_data="puntuacion_estructura_defensas_1")
            ],
            [InlineKeyboardButton("📊 MIS ESTADÍSTICAS", callback_data="puntuacion_mis_estadisticas")],
            [InlineKeyboardButton("◀️ VOLVER", callback_data="menu_puntuacion")]
        ]
        
        # ✅ FIX: usar enviar_menu_con_foto
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LOGING)
    except Exception as e:
        logger.error(f"❌ Error en salon_estructura: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(
                    update,
                    f"❌ Error interno: {str(e)[:200]}",
                    [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_puntuacion")]],
                    "HTML",
                    IMAGEN_LOGING
                )
            except Exception as e2:
                logger.error(f"❌ Fallback de salon_estructura también falló: {e2}")

# ================= 🏛️ RANKING ESTRUCTURA =================

@requiere_login
async def ranking_estructura(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🏛️ Muestra el ranking de una categoría específica (con imagen)"""
    try:
        query = update.callback_query
        await safe_answer(query)
        
        data = query.data
        logger.info(f"📥 ranking_estructura recibió: {data}")
        
        # ===== FORMATO =====
        # El callback viene como: puntuacion_estructura_naves_1
        # Necesitamos extraer categoria y pagina
        
        # Eliminar "puntuacion_estructura_" del inicio
        resto = data.replace("puntuacion_estructura_", "")
        logger.info(f"📥 Resto después de reemplazar: {resto}")
        
        # Dividir por "_"
        partes = resto.split("_")
        logger.info(f"📥 Partes: {partes}")
        
        # La categoría es la primera parte (naves, edificios, etc.)
        categoria = partes[0]
        
        # La página es la última parte (si existe)
        if len(partes) > 1 and partes[-1].isdigit():
            pagina = int(partes[-1])
        else:
            pagina = 1
        
        logger.info(f"📥 Categoría: {categoria}, Página: {pagina}")
        
        # Mapeo de categorías (por si el nombre viene en plural o singular)
        mapa_categorias = {
            "edificios": "edificios",
            "edificio": "edificios",
            "investigaciones": "investigaciones",
            "investigacion": "investigaciones",
            "naves": "naves",
            "nave": "naves",
            "defensas": "defensas",
            "defensa": "defensas"
        }
        
        categoria_normalizada = mapa_categorias.get(categoria, categoria)
        logger.info(f"📥 Categoría normalizada: {categoria_normalizada}")
        
        universo_id = get_current_universo()
        if not universo_id:
            universo_id = context.user_data.get('universo_id')
        if not universo_id:
            universo_id = 1
        
        old_universo = get_current_universo()
        set_current_universo(universo_id)
        
        try:
            # Obtener tipos de estructura
            tipos = obtener_tipos_estructura(universo_id)
            
            # Verificar que la categoría existe
            if categoria_normalizada not in tipos:
                logger.warning(f"⚠️ Categoría no encontrada: {categoria_normalizada}, disponibles: {list(tipos.keys())}")
                mensaje = (
                    f"🌀 ━━━━━━━━━━━━━━━━━━━ 🌀\n"
                    f"❌ <b>CATEGORÍA NO ENCONTRADA</b>\n"
                    f"🌀 ━━━━━━━━━━━━━━━━━━━ 🌀\n\n"
                    f"La categoría '{categoria}' no existe.\n"
                    f"Categorías disponibles:\n"
                    f"  🏗️ edificios\n"
                    f"  🔬 investigaciones\n"
                    f"  🚀 naves\n"
                    f"  🛡️ defensas\n\n"
                    f"🌀 ━━━━━━━━━━━━━━━━━━━ 🌀"
                )
                keyboard = [[InlineKeyboardButton("◀️ VOLVER AL SALÓN", callback_data="puntuacion_salon_estructura")]]
                await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LOGING)
                return
            
            mensaje, total_paginas = formatear_ranking_estructura(tipos, categoria_normalizada, pagina)
            
            keyboard = []
            nav_fila = []
            if pagina > 1:
                nav_fila.append(InlineKeyboardButton("◀️ ANTERIOR", callback_data=f"puntuacion_estructura_{categoria}_{pagina-1}"))
            if pagina < total_paginas:
                nav_fila.append(InlineKeyboardButton("SIGUIENTE ▶️", callback_data=f"puntuacion_estructura_{categoria}_{pagina+1}"))
            
            if nav_fila:
                keyboard.append(nav_fila)
            
            keyboard.append([InlineKeyboardButton("🔄 ACTUALIZAR", callback_data=f"puntuacion_estructura_{categoria}_{pagina}")])
            keyboard.append([InlineKeyboardButton("◀️ VOLVER AL SALÓN", callback_data="puntuacion_salon_estructura")])
            
            # ✅ FIX: usar enviar_menu_con_foto
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_LOGING)
                    
        finally:
            if old_universo is not None:
                set_current_universo(old_universo)
            else:
                clear_current_universo()
    except Exception as e:
        logger.error(f"❌ Error en ranking_estructura: {e}", exc_info=True)
        if update.callback_query:
            try:
                await enviar_menu_con_foto(
                    update,
                    f"❌ Error interno: {str(e)[:200]}",
                    [[InlineKeyboardButton("◀️ VOLVER", callback_data="puntuacion_salon_estructura")]],
                    "HTML",
                    IMAGEN_LOGING
                )
            except Exception as e2:
                logger.error(f"❌ Fallback de ranking_estructura también falló: {e2}")

# ================= 🎯 CALLBACK HANDLER PRINCIPAL =================

async def puntuacion_callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🎯 Handler para todos los callbacks de puntuacion"""
    query = update.callback_query
    if not query:
        return
    data = query.data
    
    if data == "menu_puntuacion":
        await menu_puntuacion(update, context)
    elif data == "puntuacion_mis_estadisticas":
        await mis_estadisticas(update, context)
    elif data.startswith("ranking_"):
        await mostrar_ranking(update, context)
    elif data == "puntuacion_salon_estructura":
        await salon_estructura(update, context)
    elif data.startswith("puntuacion_estructura_"):
        await ranking_estructura(update, context)
    
    return

# ================= 🔄 FUNCIÓN PARA ACTUALIZAR CACHÉ DE TODOS LOS UNIVERSOS =================

def actualizar_cache_todos_universos():
    """
    Actualiza el caché de puntuación de TODOS los universos activos.
    Se ejecuta cada 35 minutos desde la Job Queue.
    """
    try:
        universos = obtener_universos()
        logger.info(f"🔄 Actualizando caché de puntuación para {len(universos)} universos...")
        
        for universo in universos:
            universo_id = universo.get("id")
            if not universo_id:
                continue
            
            if not universo.get("activo", True):
                logger.info(f"⏭️ Universo {universo_id} inactivo - saltando")
                continue
            
            actualizar_cache_puntuacion(universo_id)
            logger.info(f"✅ Caché actualizado para universo {universo_id}")
            
            # Pequeña pausa entre universos para no saturar
            time.sleep(1)
            
        logger.info(f"✅ Actualización de caché completada para todos los universos")
        
    except Exception as e:
        logger.error(f"❌ Error actualizando caché de todos los universos: {e}")

# ================= EXPORTAR =================

__all__ = [
    'menu_puntuacion',
    'puntuacion_callback_handler',
    'calcular_puntuacion_total',
    'obtener_ranking',
    'obtener_ranking_cache',
    'obtener_estadisticas_usuario_cache',
    'actualizar_cache_puntuacion',
    'actualizar_cache_todos_universos',
    'salon_estructura',
    'ranking_estructura',
    'safe_answer',
]
