#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
🌌 SISTEMA DE GALAXIAS - ULTIMATE XNOVA (ACTUALIZADO CON LUNAS)
- Múltiples galaxias (1-9) activables por admin
- Sistemas (1-500) y órbitas (1-16) con ocupación única
- Colonización de nuevos planetas (órbita 1-15, 16 solo expedición)
- Límite según Terraformer y oficiales
- Cálculo de distancias para misiones
- Verificación global de coordenadas al iniciar el bot
- ✅ INTEGRACIÓN CON LUNAS: cada órbita puede tener planeta y/o luna
🔒 FIX: logger central (setup_module_logger)
🔒 FIX: `except (ImportError, Exception)` → `except Exception`
🔒 FIX: `except:` desnudo → `except Exception`
🔒 FIX: colonizar_planeta retorna el emoji REAL guardado (no genérico)
🔒 FIX: rectificar_coordenadas_todos conserva UN duplicado y reasigna el resto
🔒 FIX: reiniciar_galaxia usa universo_id explícito
🔒 FIX: verificar_y_asignar_coordenadas_a_todos usa auth_system
🔒 FIX: try/except en funciones de rectificación
🔒 FIX: calcular_distancia con validación de tipos
"""

import os
import json
import random
import logging
from datetime import datetime

from database import load_json, save_json, get_current_universo
from utils import abreviar_numero

from log_config import setup_module_logger
logger = setup_module_logger(__name__)

GALAXIA_FILE = "galaxia.json"

# ================= CONFIGURACIÓN =================
GALAXIAS_DISPONIBLES = list(range(1, 10))          # 1 a 9
SISTEMAS_POR_GALAXIA = 500                         # 1 a 500
ORBITAS_POR_SISTEMA = 16                           # 1 a 16
MAX_PLANETAS_BASE = 1                             # Sin mejoras, solo 1 planeta
ORBITAS_POR_PAGINA = 16                           # Bloque de 16 órbitas (siempre el mismo)

# Emojis de planetas (se asignan aleatoriamente al colonizar)
PLANETA_EMOJIS = ["🪐", "🌍", "🌕", "🔴", "🟠", "🟡", "🟢", "🔵", "🟣", "⛰️", "🏜️", "🌋", "❄️", "🌊", "🌲", "🏝️"]


# ================= FUNCIONES DE DATOS =================

def obtener_datos_galaxia(universo_id: int = None) -> dict:
    """Carga el archivo de galaxia del universo especificado."""
    if universo_id is None:
        universo_id = get_current_universo()
    data = load_json(GALAXIA_FILE, {}, universo_id=universo_id)
    if not isinstance(data, dict):
        data = {}
    if "galaxias" not in data or not isinstance(data["galaxias"], dict):
        data["galaxias"] = {}
        # Inicializar galaxia 1 por defecto como activa
        data["galaxias"]["1"] = {
            "nombre": "Vía Láctea",
            "activa": True,
            "sistemas": {}
        }
        # Inicializar las demás galaxias como inactivas
        for g in range(2, 10):
            data["galaxias"][str(g)] = {
                "nombre": f"Galaxia {g}",
                "activa": False,
                "sistemas": {}
            }
    if "usuarios" not in data or not isinstance(data["usuarios"], dict):
        data["usuarios"] = {}
    if "ocupados" not in data or not isinstance(data["ocupados"], dict):
        data["ocupados"] = {}
    return data


def guardar_datos_galaxia(data: dict, universo_id: int = None) -> bool:
    """Guarda el archivo de galaxia del universo especificado."""
    if universo_id is None:
        universo_id = get_current_universo()
    return save_json(GALAXIA_FILE, data, universo_id=universo_id)


def clave_coordenada(galaxia: int, sistema: int, orbita: int) -> str:
    """Genera una clave única para una coordenada."""
    return f"{galaxia}_{sistema}_{orbita}"


def coordenada_ocupada(galaxia: int, sistema: int, orbita: int, universo_id: int = None) -> bool:
    """
    Verifica si una coordenada está ocupada por un planeta o una luna.
    """
    data = obtener_datos_galaxia(universo_id)
    # Verificar planeta
    if clave_coordenada(galaxia, sistema, orbita) in data["ocupados"]:
        return True

    # Verificar luna (si el módulo lunas está disponible)
    try:
        from luna import obtener_luna_por_coordenadas
        luna = obtener_luna_por_coordenadas(galaxia, sistema, orbita, universo_id)
        if luna:
            return True
    except Exception as e:
        # 🔒 FIX: except (ImportError, Exception) → except Exception
        logger.debug(f"coordenada_ocupada: no se pudo verificar luna: {e}")

    return False


def obtener_coordenada_libre(universo_id: int = None, rango_orbita: tuple = (1, 15)) -> dict:
    """
    Busca una coordenada libre en cualquier galaxia activa.
    rango_orbita: tupla (min, max) para restringir la órbita (por defecto 1-15).
    Para obtener la órbita 16 usar (16,16).
    """
    data = obtener_datos_galaxia(universo_id)
    galaxias_activas = [int(g) for g, info in data["galaxias"].items() if info.get("activa", False)]

    if not galaxias_activas:
        return None

    orb_min, orb_max = rango_orbita
    # Intentar hasta 5000 veces
    for _ in range(5000):
        galaxia = random.choice(galaxias_activas)
        sistema = random.randint(1, SISTEMAS_POR_GALAXIA)
        orbita = random.randint(orb_min, orb_max)
        if not coordenada_ocupada(galaxia, sistema, orbita, universo_id):
            return {"galaxia": galaxia, "sistema": sistema, "orbita": orbita}

    # Si no encuentra, buscar la primera libre recorriendo
    for g in galaxias_activas:
        for s in range(1, SISTEMAS_POR_GALAXIA + 1):
            for o in range(orb_min, orb_max + 1):
                if not coordenada_ocupada(g, s, o, universo_id):
                    return {"galaxia": g, "sistema": s, "orbita": o}
    return None


def registrar_coordenada(user_id: int, galaxia: int, sistema: int, orbita: int,
                         nombre: str = None, es_principal: bool = False,
                         universo_id: int = None) -> bool:
    """Registra un planeta en una coordenada para un usuario."""
    # Verificar que no esté ocupado (planeta o luna)
    if coordenada_ocupada(galaxia, sistema, orbita, universo_id):
        return False

    data = obtener_datos_galaxia(universo_id)
    uid = str(user_id)

    # Crear el planeta
    emoji = random.choice(PLANETA_EMOJIS)
    planeta_data = {
        "coordenadas": {"galaxia": galaxia, "sistema": sistema, "orbita": orbita},
        "nombre": nombre or f"Planeta {galaxia}:{sistema}:{orbita}",
        "emoji": emoji,
        "fecha_colonizacion": datetime.now().isoformat(),
        "es_principal": es_principal,
        "tiene_luna": random.random() < 0.15,   # 15% de probabilidad de luna
        "escombros": False
    }

    # Añadir a la lista de planetas del usuario
    if uid not in data["usuarios"]:
        data["usuarios"][uid] = {"planetas": []}
    data["usuarios"][uid]["planetas"].append(planeta_data)

    # Marcar como ocupado
    data["ocupados"][clave_coordenada(galaxia, sistema, orbita)] = user_id

    # Actualizar la estructura de galaxias
    g_key = str(galaxia)
    s_key = str(sistema)
    if g_key not in data["galaxias"]:
        data["galaxias"][g_key] = {"nombre": f"Galaxia {galaxia}", "activa": False, "sistemas": {}}
    if "sistemas" not in data["galaxias"][g_key]:
        data["galaxias"][g_key]["sistemas"] = {}
    if s_key not in data["galaxias"][g_key]["sistemas"]:
        data["galaxias"][g_key]["sistemas"][s_key] = {}
    data["galaxias"][g_key]["sistemas"][s_key][str(orbita)] = {
        "planeta_id": uid,
        "nombre": planeta_data["nombre"],
        "propietario": user_id,
        "emoji": emoji,
        "tiene_luna": planeta_data["tiene_luna"],
        "escombros": False
    }

    guardar_datos_galaxia(data, universo_id)
    logger.info(f"🌍 Usuario {user_id} colonizó {galaxia}:{sistema}:{orbita} en universo {universo_id}")
    return True


def obtener_planetas_usuario(user_id: int, universo_id: int = None) -> list:
    """Obtiene la lista de planetas colonizados por el usuario."""
    data = obtener_datos_galaxia(universo_id)
    info = data["usuarios"].get(str(user_id), {})
    if not isinstance(info, dict):
        return []
    planetas = info.get("planetas", [])
    return planetas if isinstance(planetas, list) else []


def obtener_planeta_principal(user_id: int, universo_id: int = None) -> dict:
    """Obtiene el planeta principal del usuario (el primero con es_principal=True)."""
    planetas = obtener_planetas_usuario(user_id, universo_id)
    for p in planetas:
        if p.get("es_principal", False):
            return p
    return planetas[0] if planetas else None


def obtener_max_planetas(user_id: int, universo_id: int = None) -> int:
    """Calcula el límite de planetas según Terraformer y oficiales."""
    from edificios import obtener_nivel
    nivel_terraformer = obtener_nivel(user_id, "terraformer", universo_id)

    # Bonus de Terraformer: +1 planeta cada 5 niveles
    bonus_terraformer = nivel_terraformer // 5

    # Bonus de oficiales (si existe un oficial que dé más planetas)
    bonus_oficial = 0
    try:
        from oficiales import obtener_oficiales_usuario, calcular_bonificaciones_totales
        oficiales = obtener_oficiales_usuario(user_id, universo_id)
        bonos = calcular_bonificaciones_totales(oficiales)
        bonus_oficial = bonos.get("colonizacion", 0)
    except Exception as e:
        # 🔒 FIX: except: desnudo → except Exception
        logger.debug(f"obtener_max_planetas: oficiales no disponibles: {e}")
        bonus_oficial = 0

    return MAX_PLANETAS_BASE + bonus_terraformer + bonus_oficial


def obtener_info_orbita(galaxia: int, sistema: int, orbita: int, universo_id: int = None) -> dict:
    """
    Obtiene la información de una órbita específica.
    Retorna un diccionario con:
        - ocupado: bool (planeta o luna)
        - propietario: int (user_id del propietario del planeta)
        - nombre: str (nombre del planeta)
        - emoji: str (emoji del planeta)
        - tiene_luna: bool (si el planeta tiene luna, solo para compatibilidad)
        - escombros: bool
        - luna: dict o None (datos de la luna si existe)
    """
    data = obtener_datos_galaxia(universo_id)
    g_key = str(galaxia)
    s_key = str(sistema)
    o_key = str(orbita)

    resultado = {
        "ocupado": False,
        "propietario": None,
        "nombre": None,
        "emoji": "🪐",
        "tiene_luna": False,
        "escombros": False,
        "luna": None
    }

    # Buscar planeta
    if g_key in data["galaxias"]:
        galaxia_info = data["galaxias"][g_key]
        if isinstance(galaxia_info, dict) and s_key in galaxia_info.get("sistemas", {}):
            orbita_data = galaxia_info["sistemas"][s_key].get(o_key)
            if orbita_data:
                resultado["ocupado"] = True
                resultado["propietario"] = orbita_data.get("propietario")
                resultado["nombre"] = orbita_data.get("nombre")
                resultado["emoji"] = orbita_data.get("emoji", "🪐")
                resultado["tiene_luna"] = orbita_data.get("tiene_luna", False)
                resultado["escombros"] = orbita_data.get("escombros", False)

    # Buscar luna en esta coordenada (independientemente de si hay planeta)
    try:
        from luna import obtener_luna_por_coordenadas
        luna_data = obtener_luna_por_coordenadas(galaxia, sistema, orbita, universo_id)
        if luna_data:
            # Si la luna existe, la añadimos al resultado
            resultado["luna"] = {
                "id": luna_data.get("id"),
                "usuario_id": luna_data.get("usuario_id"),
                "recursos": luna_data.get("recursos", {}),
                "edificios": luna_data.get("edificios", {}),
                "fecha_creacion": luna_data.get("fecha_creacion")
            }
            # Si no hay planeta, marcamos como ocupado (por la luna)
            if not resultado["ocupado"]:
                resultado["ocupado"] = True
                resultado["propietario"] = luna_data.get("usuario_id")
                resultado["nombre"] = f"Luna en {galaxia}:{sistema}:{orbita}"
                resultado["emoji"] = "🌙"
    except Exception as e:
        # 🔒 FIX: except (ImportError, Exception) → except Exception
        logger.debug(f"obtener_info_orbita: no se pudo verificar luna: {e}")

    return resultado


def obtener_galaxias_activas(universo_id: int = None) -> list:
    """Devuelve lista de IDs de galaxias activas."""
    data = obtener_datos_galaxia(universo_id)
    return [int(g) for g, info in data["galaxias"].items() if isinstance(info, dict) and info.get("activa", False)]


def obtener_bloque_orbita(orbita_inicio: int) -> tuple:
    """Dado un número de órbita, devuelve el rango de 16 (inicio, fin) y la lista de órbitas."""
    inicio = ((orbita_inicio - 1) // ORBITAS_POR_PAGINA) * ORBITAS_POR_PAGINA + 1
    fin = min(inicio + ORBITAS_POR_PAGINA - 1, ORBITAS_POR_SISTEMA)
    return inicio, fin, list(range(inicio, fin + 1))


# ================= CÁLCULO DE DISTANCIA =================

def calcular_distancia(coords1: dict, coords2: dict) -> int:
    """
    Calcula la distancia entre dos coordenadas (galaxia, sistema, órbita).
    Retorna un número entero.
    🔒 FIX: validación de tipos.
    """
    if not coords1 or not coords2:
        return 0
    if not isinstance(coords1, dict) or not isinstance(coords2, dict):
        return 0

    try:
        g1 = int(coords1.get("galaxia", 1))
        s1 = int(coords1.get("sistema", 1))
        o1 = int(coords1.get("orbita", 1))
        g2 = int(coords2.get("galaxia", 1))
        s2 = int(coords2.get("sistema", 1))
        o2 = int(coords2.get("orbita", 1))
    except (ValueError, TypeError):
        logger.warning(f"calcular_distancia: coordenadas inválidas: {coords1} / {coords2}")
        return 0

    dif_galaxia = abs(g1 - g2) * 20000
    dif_sistema = abs(s1 - s2) * 100
    dif_orbita = abs(o1 - o2) * 5
    return dif_galaxia + dif_sistema + dif_orbita


# ================= FUNCIONES DE COLONIZACIÓN =================

def colonizar_planeta(user_id: int, galaxia: int, sistema: int, orbita: int,
                      nombre: str = None, universo_id: int = None) -> tuple:
    """
    Intenta colonizar un planeta en la coordenada especificada.
    Retorna: (éxito, mensaje, datos_planeta)
    """
    if universo_id is None:
        universo_id = get_current_universo()

    # Verificar que la galaxia esté activa
    data = obtener_datos_galaxia(universo_id)
    if str(galaxia) not in data["galaxias"] or not data["galaxias"][str(galaxia)].get("activa", False):
        return False, "❌ Esta galaxia no está disponible para colonizar.", None

    # Verificar límite de planetas
    planetas_actuales = obtener_planetas_usuario(user_id, universo_id)
    max_planetas = obtener_max_planetas(user_id, universo_id)
    if len(planetas_actuales) >= max_planetas:
        return False, f"❌ Has alcanzado el límite de {max_planetas} planetas.", None

    # Verificar que la órbita esté libre (solo 1-15 para colonización)
    if orbita < 1 or orbita > 15:
        return False, "❌ Solo se pueden colonizar órbitas entre 1 y 15. La órbita 16 está reservada para expediciones.", None
    if coordenada_ocupada(galaxia, sistema, orbita, universo_id):
        return False, "❌ Esta órbita ya está ocupada (planeta o luna).", None

    # Verificar recursos para colonizar
    from recursos import obtener_recursos_usuario, guardar_recursos_usuario
    recursos = obtener_recursos_usuario(user_id, universo_id)
    costo_metal = 1000
    costo_cristal = 500
    costo_deuterio = 200

    if recursos.get("metal", 0) < costo_metal or recursos.get("cristal", 0) < costo_cristal or recursos.get("deuterio", 0) < costo_deuterio:
        return False, f"❌ Necesitas {abreviar_numero(costo_metal)} Metal, {abreviar_numero(costo_cristal)} Cristal y {abreviar_numero(costo_deuterio)} Deuterio para colonizar.", None

    # Descontar recursos
    recursos["metal"] -= costo_metal
    recursos["cristal"] -= costo_cristal
    recursos["deuterio"] -= costo_deuterio
    guardar_recursos_usuario(user_id, recursos, universo_id)

    # Registrar el nuevo planeta
    es_principal = len(planetas_actuales) == 0
    exito = registrar_coordenada(user_id, galaxia, sistema, orbita, nombre, es_principal, universo_id)
    if not exito:
        return False, "❌ Error al registrar el planeta. La órbita puede haberse ocupado justo ahora.", None

    # 🔒 FIX: recuperar el planeta REAL guardado (con su emoji asignado), no el genérico.
    planeta_guardado = None
    planetas_actualizados = obtener_planetas_usuario(user_id, universo_id)
    for p in planetas_actualizados:
        c = p.get("coordenadas", {})
        if c.get("galaxia") == galaxia and c.get("sistema") == sistema and c.get("orbita") == orbita:
            planeta_guardado = p
            break

    if not planeta_guardado:
        planeta_guardado = {
            "coordenadas": {"galaxia": galaxia, "sistema": sistema, "orbita": orbita},
            "nombre": nombre or f"Planeta {galaxia}:{sistema}:{orbita}",
            "emoji": "🪐",
            "fecha_colonizacion": datetime.now().isoformat(),
            "es_principal": es_principal
        }

    return True, f"✅ ¡Planeta colonizado! Coordenadas: {galaxia}:{sistema}:{orbita}", planeta_guardado


# ================= INICIALIZACIÓN PARA NUEVOS USUARIOS =================

def inicializar_planeta_principal(user_id: int, username: str = None, universo_id: int = None) -> dict:
    """
    Asigna el primer planeta a un nuevo usuario.
    El planeta se colocará en una galaxia activa, sistema aleatorio (1-500) y órbita aleatoria (1-15).
    Nunca se asignará la órbita 16.
    """
    if universo_id is None:
        universo_id = get_current_universo()

    planetas = obtener_planetas_usuario(user_id, universo_id)
    if planetas:
        return planetas[0]

    coords = obtener_coordenada_libre(universo_id, rango_orbita=(1, 15))
    if not coords:
        # Fallback: asignar coordenadas fijas (muy improbable)
        coords = {"galaxia": 1, "sistema": 1, "orbita": 1}

    nombre = f"Planeta de {username}" if username else f"Planeta {coords['galaxia']}:{coords['sistema']}:{coords['orbita']}"
    exito = registrar_coordenada(user_id, coords["galaxia"], coords["sistema"], coords["orbita"],
                                 nombre, es_principal=True, universo_id=universo_id)
    if exito:
        return {"coordenadas": coords, "nombre": nombre, "es_principal": True}
    else:
        # Si falla, intentar con otra coordenada
        coords2 = obtener_coordenada_libre(universo_id, rango_orbita=(1, 15))
        if coords2:
            registrar_coordenada(user_id, coords2["galaxia"], coords2["sistema"], coords2["orbita"],
                                 nombre, es_principal=True, universo_id=universo_id)
            return {"coordenadas": coords2, "nombre": nombre, "es_principal": True}
        else:
            return None


# ================= FUNCIÓN DE MIGRACIÓN PARA DATOS ANTIGUOS =================

def migrar_coordenadas_antiguas(universo_id: int = None):
    """
    Convierte el formato antiguo (coordenada única por usuario) al nuevo formato.
    Ejecutar una sola vez al actualizar el bot.
    """
    if universo_id is None:
        universo_id = get_current_universo()

    data_antigua = load_json(GALAXIA_FILE, {}, universo_id=universo_id)
    data_nueva = {"galaxias": {}, "usuarios": {}, "ocupados": {}}

    # Si ya tiene la nueva estructura, no hacer nada
    if "galaxias" in data_antigua and "ocupados" in data_antigua:
        return

    # Inicializar galaxias
    for g in range(1, 10):
        data_nueva["galaxias"][str(g)] = {
            "nombre": f"Galaxia {g}",
            "activa": g == 1,
            "sistemas": {}
        }

    # Migrar usuarios
    for uid, info in data_antigua.items():
        if uid in ["ocupados", "galaxias", "usuarios"]:
            continue
        if not isinstance(info, dict):
            continue
        coords = info.get("coordenadas", {"galaxia": 1, "sistema": random.randint(1, 100), "planeta": random.randint(1, 15)})
        sistema = coords.get("sistema", random.randint(1, 100))
        orbita = coords.get("planeta", random.randint(1, 15))
        nombre = info.get("nombre", f"Planeta {coords.get('galaxia', 1)}:{sistema}:{orbita}")
        emoji = random.choice(PLANETA_EMOJIS)

        data_nueva["usuarios"][uid] = {
            "planetas": [{
                "coordenadas": {"galaxia": 1, "sistema": sistema, "orbita": orbita},
                "nombre": nombre,
                "emoji": emoji,
                "fecha_colonizacion": info.get("fecha", datetime.now().isoformat()),
                "es_principal": True,
                "tiene_luna": random.random() < 0.15,
                "escombros": False
            }]
        }
        data_nueva["ocupados"][clave_coordenada(1, sistema, orbita)] = int(uid)

        g_key = "1"
        s_key = str(sistema)
        o_key = str(orbita)
        if g_key not in data_nueva["galaxias"]:
            data_nueva["galaxias"][g_key] = {"nombre": "Vía Láctea", "activa": True, "sistemas": {}}
        if s_key not in data_nueva["galaxias"][g_key]["sistemas"]:
            data_nueva["galaxias"][g_key]["sistemas"][s_key] = {}
        data_nueva["galaxias"][g_key]["sistemas"][s_key][o_key] = {
            "planeta_id": uid,
            "nombre": nombre,
            "propietario": int(uid),
            "emoji": emoji,
            "tiene_luna": data_nueva["usuarios"][uid]["planetas"][0]["tiene_luna"],
            "escombros": False
        }

    guardar_datos_galaxia(data_nueva, universo_id)
    logger.info(f"✅ Migración de galaxia completada para universo {universo_id}")


# ================= FUNCIONES DE ADMINISTRACIÓN =================

def activar_galaxia(galaxia_id: int, universo_id: int = None) -> bool:
    """Activa una galaxia (permite colonización en ella)."""
    if galaxia_id < 1 or galaxia_id > 9:
        return False
    data = obtener_datos_galaxia(universo_id)
    g_key = str(galaxia_id)
    if g_key not in data["galaxias"]:
        data["galaxias"][g_key] = {"nombre": f"Galaxia {galaxia_id}", "activa": True, "sistemas": {}}
    data["galaxias"][g_key]["activa"] = True
    guardar_datos_galaxia(data, universo_id)
    return True


def desactivar_galaxia(galaxia_id: int, universo_id: int = None) -> bool:
    """Desactiva una galaxia (no permite nuevas colonizaciones, pero los planetas existentes se mantienen)."""
    if galaxia_id < 1 or galaxia_id > 9:
        return False
    data = obtener_datos_galaxia(universo_id)
    g_key = str(galaxia_id)
    if g_key in data["galaxias"]:
        data["galaxias"][g_key]["activa"] = False
        guardar_datos_galaxia(data, universo_id)
        return True
    return False


def obtener_estado_galaxia(galaxia_id: int, universo_id: int = None) -> dict:
    """Devuelve información de una galaxia."""
    data = obtener_datos_galaxia(universo_id)
    g_key = str(galaxia_id)
    if g_key in data["galaxias"]:
        info = data["galaxias"][g_key]
        return {
            "activa": info.get("activa", False),
            "nombre": info.get("nombre", f"Galaxia {galaxia_id}"),
            "sistemas_ocupados": len(info.get("sistemas", {}))
        }
    return {"activa": False, "nombre": f"Galaxia {galaxia_id}", "sistemas_ocupados": 0}


def reiniciar_galaxia(universo_id: int = None) -> bool:
    """Elimina todas las ocupaciones y planetas, dejando solo la galaxia 1 activa."""
    # 🔒 FIX: resolver universo_id explícitamente antes de guardar
    if universo_id is None:
        universo_id = get_current_universo()
    if universo_id is None:
        logger.error("❌ reiniciar_galaxia: no se pudo resolver universo_id")
        return False

    data = {"galaxias": {}, "usuarios": {}, "ocupados": {}}
    for g in range(1, 10):
        data["galaxias"][str(g)] = {
            "nombre": f"Galaxia {g}",
            "activa": g == 1,
            "sistemas": {}
        }
    guardar_datos_galaxia(data, universo_id)
    logger.info(f"🔄 Galaxia reiniciada en universo {universo_id}")
    return True


# ================= FUNCIÓN DE VERIFICACIÓN GLOBAL =================

def verificar_y_asignar_coordenadas_a_todos():
    """
    Recorre todos los universos y todos los usuarios registrados en cada universo.
    Si un usuario no tiene planeta principal, se le asigna uno automáticamente.
    Esta función se ejecuta al iniciar el bot para evitar usuarios sin coordenadas.
    """
    from auth_system import obtener_universos, obtener_usuario_global
    from database import UNIVERSOS_DIR

    logger.info("🔍 Iniciando verificación de coordenadas para todos los usuarios...")

    universos = obtener_universos()
    total_usuarios = 0
    usuarios_asignados = 0
    errores = 0

    for universo in universos:
        universo_id = universo.get("id")
        if not universo_id:
            continue

        # Cargar lista de usuarios de este universo
        usuarios_file = os.path.join(UNIVERSOS_DIR, f"universo_{universo_id}", "data", "usuarios.json")
        if not os.path.exists(usuarios_file):
            continue

        try:
            with open(usuarios_file, 'r', encoding='utf-8') as f:
                usuarios_data = json.load(f)
        except Exception as e:
            logger.error(f"❌ Error leyendo usuarios del universo {universo_id}: {e}")
            continue

        if not usuarios_data:
            continue

        logger.info(f"🌌 Procesando universo {universo_id} ({len(usuarios_data)} usuarios)")

        for user_id_str in usuarios_data.keys():
            try:
                user_id = int(user_id_str)
            except (ValueError, TypeError):
                continue
            total_usuarios += 1

            # Verificar si ya tiene planeta principal
            planeta = obtener_planeta_principal(user_id, universo_id)
            if planeta:
                continue  # Ya tiene coordenadas

            # Si no tiene, asignar uno
            try:
                usuario_global = obtener_usuario_global(user_id)
                username = usuario_global.get("username", f"Usuario_{user_id}")

                coords = inicializar_planeta_principal(user_id, username, universo_id)
                if coords:
                    usuarios_asignados += 1
                    logger.info(f"✅ Asignado planeta a {username} (ID: {user_id}) en universo {universo_id} -> {coords['coordenadas']}")
                else:
                    errores += 1
                    logger.error(f"❌ No se pudo asignar planeta a {username} (ID: {user_id}) en universo {universo_id}")
            except Exception as e:
                errores += 1
                logger.error(f"❌ Error asignando planeta a {user_id} en universo {universo_id}: {e}")

    logger.info(f"✅ Verificación completada: {total_usuarios} usuarios revisados, {usuarios_asignados} asignados, {errores} errores.")


# ================= RECTIFICAR COORDENADAS INVÁLIDAS =================

def rectificar_coordenadas_todos(universo_id: int = None):
    """
    Rectifica las coordenadas de TODOS los planetas de TODOS los usuarios.
    Si alguna coordenada no es válida (galaxia inactiva, sistema/órbita fuera de rango, duplicada),
    se reasigna automáticamente a una coordenada libre válida.
    Además, asigna un planeta principal a los usuarios que no tengan ninguno.
    🔒 FIX: conserva UN duplicado y reasigna el resto (antes invalidaba ambos).
    """
    from auth_system import obtener_universos

    if universo_id is not None:
        universos = [{"id": universo_id}]
    else:
        universos = obtener_universos()

    total_rectificados = 0
    total_asignados = 0

    for universo in universos:
        uid = universo["id"]
        try:
            _rectificar_universo(uid)
        except Exception as e:
            logger.error(f"❌ Error rectificando universo {uid}: {e}", exc_info=True)

    logger.info("✅ Rectificación global finalizada.")


def _rectificar_universo(universo_id: int) -> tuple:
    """
    🔒 FIX: lógica interna separada, con try/except propio.
    Retorna (total_rectificados, total_asignados).
    """
    data = obtener_datos_galaxia(universo_id)
    usuarios = data.get("usuarios", {})
    galaxias_activas = obtener_galaxias_activas(universo_id)

    total_rectificados = 0
    total_asignados = 0

    # Diccionario para almacenar planetas por usuario después de rectificar
    nuevos_usuarios = {}
    # Set global de coordenadas ya usadas (para detectar duplicados entre usuarios)
    coordenadas_usadas = set()

    # Primera pasada: recolectar planetas válidos y detectar duplicados
    # Mapa: coord_key -> user_id (el primero que la reclamó)
    dueno_de_coord = {}

    for user_id_str, info in usuarios.items():
        if not isinstance(info, dict):
            continue
        planetas = info.get("planetas", [])
        if not isinstance(planetas, list):
            planetas = []

        # Si no tiene planetas, asignar uno principal
        if not planetas:
            coords = obtener_coordenada_libre(universo_id, rango_orbita=(1, 15))
            if coords:
                nombre = f"Planeta de {user_id_str}"
                registrar_coordenada(int(user_id_str), coords["galaxia"], coords["sistema"], coords["orbita"],
                                     nombre, es_principal=True, universo_id=universo_id)
                total_asignados += 1
            continue

        nuevos_planetas = []
        for planeta in planetas:
            coords = planeta.get("coordenadas", {})
            try:
                galaxia = int(coords.get("galaxia", 0))
                sistema = int(coords.get("sistema", 0))
                orbita = int(coords.get("orbita", 0))
            except (ValueError, TypeError):
                # Coordenada inválida → reasignar
                galaxia = sistema = orbita = 0

            # Validaciones
            coord_key = clave_coordenada(galaxia, sistema, orbita)
            valido = (
                galaxia in galaxias_activas
                and 1 <= sistema <= SISTEMAS_POR_GALAXIA
                and 1 <= orbita <= 15
                and coord_key not in dueno_de_coord  # 🔒 FIX: solo el PRIMERO la conserva
            )

            if valido:
                dueno_de_coord[coord_key] = user_id_str
                nuevos_planetas.append(planeta)
            else:
                # Reasignar
                nuevas_coords = obtener_coordenada_libre(universo_id, rango_orbita=(1, 15))
                if nuevas_coords:
                    planeta["coordenadas"] = nuevas_coords
                    nueva_key = clave_coordenada(
                        nuevas_coords["galaxia"],
                        nuevas_coords["sistema"],
                        nuevas_coords["orbita"]
                    )
                    dueno_de_coord[nueva_key] = user_id_str
                    total_rectificados += 1
                    logger.info(
                        f"🔄 Rectificado usuario {user_id_str}: "
                        f"{galaxia}:{sistema}:{orbita} → "
                        f"{nuevas_coords['galaxia']}:{nuevas_coords['sistema']}:{nuevas_coords['orbita']} "
                        f"(universo {universo_id})"
                    )
                    nuevos_planetas.append(planeta)
                else:
                    logger.warning(f"⚠️ No hay coordenadas libres para rectificar planeta de {user_id_str} en universo {universo_id}")

        nuevos_usuarios[user_id_str] = {"planetas": nuevos_planetas}

    # Reconstruir completamente la estructura de galaxias y ocupados
    nueva_ocupados = {}
    nueva_galaxias = {
        str(g): {
            "nombre": f"Galaxia {g}",
            "activa": g in galaxias_activas,
            "sistemas": {}
        }
        for g in range(1, 10)
    }

    for user_id_str, info in nuevos_usuarios.items():
        for planeta in info.get("planetas", []):
            coords = planeta.get("coordenadas", {})
            try:
                g = int(coords.get("galaxia", 0))
                s = int(coords.get("sistema", 0))
                o = int(coords.get("orbita", 0))
            except (ValueError, TypeError):
                continue
            if g < 1 or g > 9 or s < 1 or s > SISTEMAS_POR_GALAXIA or o < 1 or o > 15:
                continue

            clave = clave_coordenada(g, s, o)
            try:
                nueva_ocupados[clave] = int(user_id_str)
            except (ValueError, TypeError):
                continue

            g_key = str(g)
            s_key = str(s)
            o_key = str(o)
            if g_key not in nueva_galaxias:
                nueva_galaxias[g_key] = {"nombre": f"Galaxia {g}", "activa": g in galaxias_activas, "sistemas": {}}
            if s_key not in nueva_galaxias[g_key]["sistemas"]:
                nueva_galaxias[g_key]["sistemas"][s_key] = {}
            nueva_galaxias[g_key]["sistemas"][s_key][o_key] = {
                "planeta_id": user_id_str,
                "nombre": planeta.get("nombre", f"Planeta {g}:{s}:{o}"),
                "propietario": int(user_id_str),
                "emoji": planeta.get("emoji", "🪐"),
                "tiene_luna": planeta.get("tiene_luna", False),
                "escombros": False
            }

    # Guardar en el archivo
    data["usuarios"] = nuevos_usuarios
    data["ocupados"] = nueva_ocupados
    data["galaxias"] = nueva_galaxias
    guardar_datos_galaxia(data, universo_id)
    logger.info(f"🌌 Rectificación completada para universo {universo_id}: {total_rectificados} rectificados, {total_asignados} asignados")
    return total_rectificados, total_asignados


# ================= EXPORTAR =================
__all__ = [
    'obtener_datos_galaxia',
    'guardar_datos_galaxia',
    'clave_coordenada',
    'coordenada_ocupada',
    'obtener_coordenada_libre',
    'registrar_coordenada',
    'obtener_planetas_usuario',
    'obtener_planeta_principal',
    'obtener_max_planetas',
    'obtener_info_orbita',
    'obtener_galaxias_activas',
    'obtener_bloque_orbita',
    'calcular_distancia',
    'colonizar_planeta',
    'inicializar_planeta_principal',
    'migrar_coordenadas_antiguas',
    'activar_galaxia',
    'desactivar_galaxia',
    'obtener_estado_galaxia',
    'reiniciar_galaxia',
    'verificar_y_asignar_coordenadas_a_todos',
    'rectificar_coordenadas_todos',
]
