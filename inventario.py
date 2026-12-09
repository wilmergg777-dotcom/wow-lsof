#!/usr/bin/env python3
# -*- coding: utf-8 -*-

# inventario.py - Sistema de inventario de cofres de batalla
# ✅ Almacenamiento en inventario.json (por universo)
# ✅ Funciones para añadir, obtener y formatear cofres
# ✅ Emoji único: 📦 para todos los cofres
# ✅ Compatible con multiuniverso
# ✅ Apertura de cofres con recompensas aleatorias (recursos, naves, defensas)
# ✅ Cofres I–IV: normales (2‑5 unidades)
# ✅ Cofres V–VII: raros (1‑2 unidades) con probabilidades (V:50%, VI:30%, VII:10%)
# ✅ NXT-20 solo en cofres VI (8%) y VII (12%), máx 6 unidades
# ✅ Recompensas aplicadas a los archivos correspondientes
# ✅ Apertura múltiple de cofres (abrir_multiples_cofres)
# 🔒 FIX: unificado "ntx20" → "nxt20" en REWARD_POOL y _aplicar_recompensas
# 🔒 FIX: imports de defensas corregidos (obtener_defensas/guardar_defensas desde defensa)
# 🔒 FIX: abrir_cofre ya no lee inventario.json dos veces
# 🔒 FIX: _aplicar_recompensas con try/except para no perder recompensas
# 🔒 FIX: validación de tipos dict/list en guardar/sumar
# 🔒 FIX: cmd_inventario con manejo de errores

import random
from datetime import datetime

from database import load_json, save_json, get_current_universo
from log_config import setup_module_logger
from utils import abreviar_numero

logger = setup_module_logger(__name__)

# ================= CONSTANTES =================
EMOJI_COFRE = "📦"
TIPOS_COFRE = ["I", "II", "III", "IV", "V", "VI", "VII"]
ORDEN_RAREZA = ["VII", "VI", "V", "IV", "III", "II", "I"]  # De más raro a menos raro

# Nombres de recursos aceptados (canónicos en el proyecto)
RECURSOS_VALIDOS = {"metal", "cristal", "deuterio", "materia_oscura", "nxt20"}


# ================= FUNCIONES PRINCIPALES =================

def obtener_inventario_usuario(user_id: int, universo_id: int = None) -> dict:
    """
    Obtiene el diccionario de cofres de un usuario desde inventario.json.
    Si no existe, retorna un diccionario vacío.
    Formato retornado: {'Cofre I': cantidad, 'Cofre II': cantidad, ...}
    """
    if universo_id is None:
        universo_id = get_current_universo()
    inventario = load_json("inventario.json", {}, universo_id=universo_id)
    if not isinstance(inventario, dict):
        inventario = {}
    uid = str(user_id)
    entrada = inventario.get(uid, {})
    if not isinstance(entrada, dict):
        return {}
    cofres = entrada.get("cofres", {})
    if not isinstance(cofres, dict):
        return {}
    return cofres


def guardar_cofre_usuario(user_id: int, cofre: str, cantidad: int = 1, universo_id: int = None) -> bool:
    """
    Añade una cantidad de cofres de un tipo al inventario del usuario.
    El cofre debe ser una cadena como "I", "II", ..., "VII".
    Retorna True si se guardó correctamente, False en caso de error.
    """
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
        logger.error(f"Error al guardar cofre para usuario {user_id}: {e}")
        return False


def formatear_inventario(cofres: dict) -> str:
    """
    Convierte el diccionario de cofres en un string legible para mostrar en mensajes.
    Ejemplo: "Cofre VII: 3 | Cofre V: 5 | Cofre IV: 12"
    Si el diccionario está vacío, retorna "Sin cofres".
    """
    if not cofres or not isinstance(cofres, dict):
        return "Sin cofres"
    partes = []
    for tipo in ORDEN_RAREZA:
        clave = f"Cofre {tipo}"
        if clave in cofres and cofres[clave] > 0:
            partes.append(f"{clave}: {cofres[clave]}")
    return " | ".join(partes) if partes else "Sin cofres"


def mostrar_inventario_texto(user_id: int, universo_id: int = None) -> str:
    """
    Devuelve un texto formateado con el inventario completo del usuario,
    incluyendo emojis y distinción de rareza.
    Útil para comandos como /inventario.
    """
    cofres = obtener_inventario_usuario(user_id, universo_id)
    if not cofres:
        return "🎁 No tienes cofres en tu inventario."
    texto = "🎁 <b>INVENTARIO DE COFRES</b>\n\n"
    for tipo in ORDEN_RAREZA:
        clave = f"Cofre {tipo}"
        cantidad = cofres.get(clave, 0)
        if cantidad > 0:
            if tipo in ["V", "VI", "VII"]:
                texto += f"   {EMOJI_COFRE} {clave} 🔥RARO🔥: {cantidad}\n"
            else:
                texto += f"   {EMOJI_COFRE} {clave}: {cantidad}\n"
    total = sum(v for v in cofres.values() if isinstance(v, (int, float)) and v > 0)
    texto += f"\n<b>Total de cofres:</b> {total}"
    return texto


def cantidad_cofres_por_tipo(user_id: int, cofre: str, universo_id: int = None) -> int:
    """
    Retorna la cantidad de un tipo específico de cofre (ej. "Cofre V").
    Si el usuario no tiene ese cofre, retorna 0.
    """
    inventario = obtener_inventario_usuario(user_id, universo_id)
    clave = f"Cofre {cofre}"
    return inventario.get(clave, 0)


def sumar_cofres(user_id: int, cofres_a_sumar: dict, universo_id: int = None) -> bool:
    """
    Suma un diccionario de cofres al inventario del usuario.
    cofres_a_sumar debe tener el formato {'Cofre I': 3, 'Cofre V': 2, ...}
    Retorna True si todos se guardaron correctamente.
    """
    if universo_id is None:
        universo_id = get_current_universo()
    if not isinstance(cofres_a_sumar, dict):
        logger.error(f"sumar_cofres: cofres_a_sumar no es dict: {type(cofres_a_sumar)}")
        return False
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
        for clave, cantidad in cofres_a_sumar.items():
            if cantidad > 0:
                cofres[clave] = cofres.get(clave, 0) + cantidad
        inventario[uid]["cofres"] = cofres
        return save_json("inventario.json", inventario, universo_id=universo_id)
    except Exception as e:
        logger.error(f"Error al sumar cofres para usuario {user_id}: {e}")
        return False


# ================= CONFIGURACIÓN DE RECOMPENSAS POR COFRE =================
# 🔒 FIX: "ntx20" → "nxt20" (nombre canónico en el resto del proyecto)
REWARD_POOL = {
    "I": {
        "num_items": (2, 3),
        "items": [
            {"tipo": "metal", "prob": 0.8, "cantidad": (10, 50)},
            {"tipo": "cristal", "prob": 0.6, "cantidad": (5, 30)},
            {"tipo": "deuterio", "prob": 0.4, "cantidad": (2, 20)},
            {"tipo": "materia_oscura", "prob": 0.1, "cantidad": (1, 3)},
            {"tipo": "nave", "prob": 0.05, "nave_id": "cazador_ligero", "cantidad": (1, 3)},
            {"tipo": "defensa", "prob": 0.05, "defensa_id": "lanza_misiles", "cantidad": (1, 5)},
        ]
    },
    "II": {
        "num_items": (2, 4),
        "items": [
            {"tipo": "metal", "prob": 0.8, "cantidad": (20, 80)},
            {"tipo": "cristal", "prob": 0.7, "cantidad": (10, 50)},
            {"tipo": "deuterio", "prob": 0.5, "cantidad": (5, 30)},
            {"tipo": "materia_oscura", "prob": 0.15, "cantidad": (2, 5)},
            {"tipo": "nave", "prob": 0.1, "nave_id": "cazador_pesado", "cantidad": (1, 3)},
            {"tipo": "defensa", "prob": 0.1, "defensa_id": "laser_ligero", "cantidad": (1, 5)},
        ]
    },
    "III": {
        "num_items": (3, 4),
        "items": [
            {"tipo": "metal", "prob": 0.9, "cantidad": (50, 150)},
            {"tipo": "cristal", "prob": 0.8, "cantidad": (30, 100)},
            {"tipo": "deuterio", "prob": 0.6, "cantidad": (15, 60)},
            {"tipo": "materia_oscura", "prob": 0.2, "cantidad": (3, 8)},
            {"tipo": "nave", "prob": 0.15, "nave_id": "crucero", "cantidad": (1, 2)},
            {"tipo": "defensa", "prob": 0.15, "defensa_id": "laser_pesado", "cantidad": (1, 4)},
        ]
    },
    "IV": {
        "num_items": (3, 5),
        "items": [
            {"tipo": "metal", "prob": 0.9, "cantidad": (100, 300)},
            {"tipo": "cristal", "prob": 0.8, "cantidad": (60, 200)},
            {"tipo": "deuterio", "prob": 0.7, "cantidad": (30, 100)},
            {"tipo": "materia_oscura", "prob": 0.25, "cantidad": (5, 12)},
            {"tipo": "nave", "prob": 0.2, "nave_id": "nave_batalla", "cantidad": (1, 2)},
            {"tipo": "defensa", "prob": 0.2, "defensa_id": "canion_ionico", "cantidad": (1, 3)},
        ]
    },
    "V": {
        "num_items": (3, 5),
        "items": [
            {"tipo": "metal", "prob": 0.9, "cantidad": (200, 500)},
            {"tipo": "cristal", "prob": 0.9, "cantidad": (120, 350)},
            {"tipo": "deuterio", "prob": 0.8, "cantidad": (60, 200)},
            {"tipo": "materia_oscura", "prob": 0.35, "cantidad": (8, 20)},
            {"tipo": "nave", "prob": 0.3, "nave_id": "acorazado", "cantidad": (1, 3)},
            {"tipo": "defensa", "prob": 0.25, "defensa_id": "canion_gauss", "cantidad": (1, 3)},
        ]
    },
    "VI": {
        "num_items": (4, 6),
        "items": [
            {"tipo": "metal", "prob": 0.9, "cantidad": (400, 1000)},
            {"tipo": "cristal", "prob": 0.9, "cantidad": (250, 700)},
            {"tipo": "deuterio", "prob": 0.9, "cantidad": (120, 400)},
            {"tipo": "materia_oscura", "prob": 0.5, "cantidad": (15, 35)},
            {"tipo": "nxt20", "prob": 0.08, "cantidad": (1, 6)},   # 8% de probabilidad, máx 6
            {"tipo": "nave", "prob": 0.4, "nave_id": "destructor", "cantidad": (1, 2)},
            {"tipo": "defensa", "prob": 0.35, "defensa_id": "canion_plasma", "cantidad": (1, 3)},
        ]
    },
    "VII": {
        "num_items": (5, 7),
        "items": [
            {"tipo": "metal", "prob": 0.9, "cantidad": (800, 2000)},
            {"tipo": "cristal", "prob": 0.9, "cantidad": (500, 1500)},
            {"tipo": "deuterio", "prob": 0.9, "cantidad": (250, 800)},
            {"tipo": "materia_oscura", "prob": 0.6, "cantidad": (25, 60)},
            {"tipo": "nxt20", "prob": 0.12, "cantidad": (2, 6)},  # 12% de probabilidad, máx 6
            {"tipo": "nave", "prob": 0.5, "nave_id": "ejecutor", "cantidad": (1, 2)},
            {"tipo": "defensa", "prob": 0.5, "defensa_id": "canion_lepton", "cantidad": (1, 2)},
        ]
    }
}


# ================= LÓGICA DE APERTURA DE COFRES =================

def _aplicar_recompensas(user_id: int, recompensas: dict, universo_id: int) -> None:
    """
    Aplica las recompensas obtenidas al usuario en el universo especificado.
    recompensas tiene el formato: {
        'recursos': {'metal': 100, 'cristal': 50, 'materia_oscura': 5, 'nxt20': 3},
        'naves': {'cazador_ligero': 2, ...},
        'defensas': {'lanza_misiles': 3, ...}
    }
    🔒 FIX: try/except por bloque para no perder recompensas si falla algo.
    🔒 FIX: usa "nxt20" (canónico) y compatibilidad con "ntx20" por si hay datos viejos.
    """
    if not recompensas:
        return

    # --- Recursos ---
    if recompensas.get("recursos"):
        try:
            recursos_data = load_json("recursos.json", {}, universo_id=universo_id)
            if not isinstance(recursos_data, dict):
                recursos_data = {}
            uid = str(user_id)
            if uid not in recursos_data or not isinstance(recursos_data[uid], dict):
                recursos_data[uid] = {}
            for recurso, cantidad in recompensas["recursos"].items():
                # 🔒 FIX: normalizar "ntx20" → "nxt20" por si viene de datos viejos
                clave_recurso = "nxt20" if recurso in ("ntx20", "nxt-20") else recurso
                recursos_data[uid][clave_recurso] = recursos_data[uid].get(clave_recurso, 0) + cantidad
            save_json("recursos.json", recursos_data, universo_id=universo_id)
        except Exception as e:
            logger.error(f"❌ Error aplicando recursos al usuario {user_id}: {e}")

    # --- Naves ---
    if recompensas.get("naves"):
        try:
            from flota import obtener_flota, guardar_flota
            flota = obtener_flota(user_id, universo_id)
            if not isinstance(flota, dict):
                flota = {}
            for nave_id, cantidad in recompensas["naves"].items():
                flota[nave_id] = flota.get(nave_id, 0) + cantidad
            guardar_flota(user_id, flota, universo_id)
        except ImportError:
            logger.error("❌ No se pudo importar flota para aplicar recompensas de naves")
        except Exception as e:
            logger.error(f"❌ Error aplicando naves al usuario {user_id}: {e}")

    # --- Defensas ---
    # 🔒 FIX: import corregido (defensa expone obtener_defensas/guardar_defensas)
    if recompensas.get("defensas"):
        try:
            from defensa import obtener_defensas, guardar_defensas
            defensas = obtener_defensas(user_id, universo_id)
            if not isinstance(defensas, dict):
                defensas = {}
            for def_id, cantidad in recompensas["defensas"].items():
                defensas[def_id] = defensas.get(def_id, 0) + cantidad
            guardar_defensas(user_id, defensas, universo_id)
        except ImportError as e:
            logger.error(f"❌ No se pudo importar defensa para aplicar recompensas: {e}")
        except Exception as e:
            logger.error(f"❌ Error aplicando defensas al usuario {user_id}: {e}")


def abrir_cofre(user_id: int, tipo_cofre: str, universo_id: int = None) -> dict:
    """
    Abre un cofre del tipo indicado, consume 1 unidad del inventario,
    y retorna un diccionario con las recompensas obtenidas.
    Estructura de retorno: {
        'recursos': {'metal': 100, 'cristal': 50, 'materia_oscura': 5, 'nxt20': 3},
        'naves': {'cazador_ligero': 2, ...},
        'defensas': {'lanza_misiles': 3, ...}
    }
    Si el usuario no tiene ese cofre, retorna None.
    🔒 FIX: una sola lectura de inventario.json (antes leía dos veces).
    """
    if universo_id is None:
        universo_id = get_current_universo()

    clave = f"Cofre {tipo_cofre}"

    # 🔒 FIX: una sola lectura del inventario
    try:
        inventario = load_json("inventario.json", {}, universo_id=universo_id)
        if not isinstance(inventario, dict):
            inventario = {}
    except Exception as e:
        logger.error(f"❌ Error cargando inventario para usuario {user_id}: {e}")
        return None

    uid = str(user_id)
    if uid not in inventario or not isinstance(inventario[uid], dict):
        inventario[uid] = {"cofres": {}}
    cofres = inventario[uid].get("cofres", {})
    if not isinstance(cofres, dict):
        cofres = {}

    # Verificar que el usuario tiene al menos 1 cofre de ese tipo
    if cofres.get(clave, 0) <= 0:
        logger.warning(f"Usuario {user_id} intentó abrir {clave} pero no tiene ninguno.")
        return None

    # Consumir un cofre
    cofres[clave] -= 1
    if cofres[clave] == 0:
        del cofres[clave]
    inventario[uid]["cofres"] = cofres
    save_json("inventario.json", inventario, universo_id=universo_id)

    # Obtener la configuración de recompensas para este tipo de cofre
    pool = REWARD_POOL.get(tipo_cofre)
    if not pool:
        logger.error(f"Tipo de cofre desconocido: {tipo_cofre}")
        return None

    # Decidir cuántos ítems dar
    num_items = random.randint(pool["num_items"][0], pool["num_items"][1])
    items_disponibles = pool["items"]

    # Seleccionar ítems según probabilidad
    recompensas = {"recursos": {}, "naves": {}, "defensas": {}}

    for _ in range(num_items):
        # Filtramos los ítems que superen su probabilidad
        posibles = [item for item in items_disponibles if random.random() < item["prob"]]
        if not posibles:
            continue
        item = random.choice(posibles)
        tipo = item["tipo"]
        cantidad = random.randint(item["cantidad"][0], item["cantidad"][1])

        # 🔒 FIX: aceptar "nxt20" y compatibilidad con "ntx20"
        if tipo in ("metal", "cristal", "deuterio", "materia_oscura", "nxt20", "ntx20"):
            clave_recurso = "nxt20" if tipo in ("ntx20", "nxt-20") else tipo
            recompensas["recursos"][clave_recurso] = recompensas["recursos"].get(clave_recurso, 0) + cantidad
        elif tipo == "nave":
            nave_id = item["nave_id"]
            recompensas["naves"][nave_id] = recompensas["naves"].get(nave_id, 0) + cantidad
        elif tipo == "defensa":
            defensa_id = item["defensa_id"]
            recompensas["defensas"][defensa_id] = recompensas["defensas"].get(defensa_id, 0) + cantidad

    # Aplicar recompensas al usuario
    _aplicar_recompensas(user_id, recompensas, universo_id)

    return recompensas


def abrir_multiples_cofres(user_id: int, seleccion: dict, universo_id: int = None) -> dict:
    """
    Abre múltiples cofres según la selección {tipo_cofre: cantidad}.
    Retorna un resumen total de recompensas.
    Ejemplo: {'recursos': {'metal': 1000, ...}, 'naves': {...}, 'defensas': {...}}
    🔒 FIX: log si algún cofre no se puede abrir; no devuelve dict vacío silenciosamente.
    """
    if universo_id is None:
        universo_id = get_current_universo()

    if not isinstance(seleccion, dict):
        logger.error(f"abrir_multiples_cofres: seleccion no es dict: {type(seleccion)}")
        return {"recursos": {}, "naves": {}, "defensas": {}}

    total_recompensas = {"recursos": {}, "naves": {}, "defensas": {}}
    exitos = 0
    fallos = 0

    for tipo_cofre, cantidad in seleccion.items():
        if cantidad <= 0:
            continue
        for _ in range(cantidad):
            recomp = abrir_cofre(user_id, tipo_cofre, universo_id)
            if recomp:
                exitos += 1
                # Sumar a totales
                for cat in ["recursos", "naves", "defensas"]:
                    for item, cant in recomp.get(cat, {}).items():
                        total_recompensas[cat][item] = total_recompensas[cat].get(item, 0) + cant
            else:
                fallos += 1

    if fallos > 0:
        logger.warning(
            f"⚠️ abrir_multiples_cofres: {fallos} cofres no se pudieron abrir "
            f"(de {exitos + fallos} intentos) para usuario {user_id}"
        )

    return total_recompensas


# ================= COMANDO PARA MOSTRAR INVENTARIO (opcional) =================

async def cmd_inventario(update, context):
    """
    Comando /inventario para mostrar el inventario de cofres del usuario.
    🔒 FIX: manejo de errores al enviar el mensaje.
    """
    if not update.effective_user or not update.message:
        return

    user_id = update.effective_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

    try:
        texto = mostrar_inventario_texto(user_id, universo_id)
        await update.message.reply_text(texto, parse_mode="HTML")
    except Exception as e:
        logger.error(f"❌ Error en cmd_inventario para usuario {user_id}: {e}")
        try:
            await update.message.reply_text("❌ Error al mostrar el inventario. Intenta de nuevo.")
        except Exception:
            pass


# ================= EXPORTAR =================

__all__ = [
    'obtener_inventario_usuario',
    'guardar_cofre_usuario',
    'formatear_inventario',
    'mostrar_inventario_texto',
    'cantidad_cofres_por_tipo',
    'sumar_cofres',
    'abrir_cofre',
    'abrir_multiples_cofres',
    'EMOJI_COFRE',
    'ORDEN_RAREZA',
    'REWARD_POOL',
    'TIPOS_COFRE',
    'cmd_inventario',
]
