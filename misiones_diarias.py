#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
📋 SISTEMA DE MISIONES CON DIFICULTAD PROGRESIVA
- 8 misiones diarias (reset global cada 24h)
- 4 misiones semanales (reset global cada 7 dias)
- 2 misiones ÉLITE (reset cada 15 dias)
- Solo se muestran 4 diarias, 2 semanales y 1 élite a la vez
- Al completar una misión, desaparece y aparece la siguiente
- Dificultad dinamica segun progreso del jugador
- 23 tipos de misiones diferentes
- Recompensas en NXT-20: 0.30 diarias, 0.80 semanal, 2.00 élite
- Misión Élite: requiere VIP activo
- ✅ PASE DE BATALLA: al completar misiones se obtienen monedas 🎟️ (diarias: 3-5, semanal: 5-8, élite: 8)
- ✅ Las monedas SOLO se entregan si el módulo "menu_pase_batalla" está ACTIVADO
- ✅ NUEVO: Botón "DONAR AL UNIVERSO" para misiones de tipo donación
- 📸 TODOS LOS MENÚS CON IMAGEN (misiones.jpg y misiones_donacion.jpg)
- 🔧 SEPARADORES UNIFICADOS (20 caracteres)
🔒 FIX: reset_diario/reset_semanal usan format_map(defaultdict) para evitar KeyError
        en descripciones con placeholders extra ({edificio}, {investigacion}, etc.)
🔒 FIX: safe_answer() en TODAS las respuestas de callback_query
🔒 FIX: construir_menu_misiones y menu_misiones_diarias soportan comandos (sin callback_query)
🔒 FIX: comando_misiones ya no usa FakeQuery roto
🔒 FIX: reclamar_mision_handler responde la query UNA sola vez
🔒 FIX: ejecutar_donacion maneja updates de callback y de mensaje
🔒 FIX: ConversationHandler registrado para el flujo "otra cantidad"
"""

import os
import json
import random
from collections import defaultdict
from datetime import datetime, timedelta
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.error import BadRequest
from telegram.ext import ContextTypes, CallbackQueryHandler, CommandHandler, ConversationHandler, MessageHandler, filters

from log_config import setup_module_logger
logger = setup_module_logger(__name__)

from auth_system import requiere_login, obtener_username, obtener_sesion, enviar_menu_con_foto
from database import load_json, save_json, get_current_universo, set_current_universo, clear_current_universo
from utils import abreviar_numero
from vip import es_vip_activo
from modulos_config import esta_activo

# ========== ⚔️ IMPORTAR PASE DE BATALLA ==========
try:
    from pase_batalla import agregar_monedas
    PASE_BATALLA_DISPONIBLE = True
except ImportError:
    PASE_BATALLA_DISPONIBLE = False
    def agregar_monedas(*args, **kwargs):
        pass

# ================= CONSTANTES =================
MISIONES_FILE = "misiones_diarias.json"
DATA_DIR = "data"
MISIONES_DIR = os.path.join(DATA_DIR, "misiones")
os.makedirs(MISIONES_DIR, exist_ok=True)

DIAS_RESET_ELITE = 15
CANTIDAD_MISIONES_DIARIAS = 8      # Total generadas
CANTIDAD_MISIONES_SEMANALES = 4    # Total generadas
CANTIDAD_MISIONES_ELITE = 2        # Total generadas

# Cantidad visible en el menú
VISIBLES_DIARIAS = 4
VISIBLES_SEMANALES = 2
VISIBLES_ELITE = 1

# Estado para la conversación de donación
ESPERANDO_CANTIDAD_DONACION = 40

# Edificios e investigaciones disponibles para misiones especiales
EDIFICIOS_DISPONIBLES = [
    "metal", "cristal", "deuterio", "solar", "almacen_metal",
    "almacen_cristal", "almacen_deuterio", "fabrica_robots",
    "fabrica_naves", "silo", "laboratorio"
]

INVESTIGACIONES_DISPONIBLES = [
    "tecnologia_laser", "tecnologia_ion", "tecnologia_plasma",
    "blindaje", "motor_combustion", "motor_impulso",
    "motor_hiperespacio", "astronomia", "red_computacional"
]

# ================= 🔧 HELPER: safe_answer =================

async def safe_answer(query, text=None, show_alert=False):
    """
    Responde el callback_query de forma segura, evitando crashes por:
    - Query is too old and response timeout expired
    - Query id is invalid
    - Query is already answered
    """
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
            logger.warning("⚠️ Query expirado, ignorando answer()")
            return False
        elif "already answered" in s.lower() or "query is already" in s.lower():
            logger.debug("ℹ️ Query ya respondido, ignorando answer()")
            return False
        else:
            logger.error(f"❌ Error al responder query: {e}")
            return False
    except Exception as e:
        logger.error(f"❌ Error inesperado al responder query: {e}")
        return False

# ================= CONFIGURACION DE DIFICULTAD =================

NIVELES_DIFICULTAD = [
    {"nombre": "Novato", "min_puntos": 0, "max_puntos": 1000, "multiplicador": 0.5},
    {"nombre": "Aprendiz", "min_puntos": 1000, "max_puntos": 5000, "multiplicador": 1.0},
    {"nombre": "Explorador", "min_puntos": 5000, "max_puntos": 20000, "multiplicador": 1.5},
    {"nombre": "Veterano", "min_puntos": 20000, "max_puntos": 50000, "multiplicador": 2.0},
    {"nombre": "Elite", "min_puntos": 50000, "max_puntos": 100000, "multiplicador": 3.0},
    {"nombre": "Leyenda", "min_puntos": 100000, "max_puntos": 999999999, "multiplicador": 4.0}
]

# ================= TIPOS DE MISIONES DIARIAS (23 tipos) =================

TIPOS_MISIONES_DIARIAS = [
    # ===== PRODUCCION =====
    {
        "id": "producir_metal",
        "nombre": "🔩 Productor de Metal",
        "descripcion": "Produce {objetivo} de Metal en tus minas.",
        "objetivo_base": 188,
        "objetivo_por_nivel": 95,
        "unidad": "Metal",
        "categoria": "produccion",
        "verificar": lambda usuario, objetivo: usuario.get("metal_producido_hoy", 0) >= objetivo
    },
    {
        "id": "producir_cristal",
        "nombre": "💎 Productor de Cristal",
        "descripcion": "Produce {objetivo} de Cristal en tus minas.",
        "objetivo_base": 150,
        "objetivo_por_nivel": 75,
        "unidad": "Cristal",
        "categoria": "produccion",
        "verificar": lambda usuario, objetivo: usuario.get("cristal_producido_hoy", 0) >= objetivo
    },
    {
        "id": "producir_deuterio",
        "nombre": "🧪 Productor de Deuterio",
        "descripcion": "Produce {objetivo} de Deuterio en tus sintetizadores.",
        "objetivo_base": 120,
        "objetivo_por_nivel": 60,
        "unidad": "Deuterio",
        "categoria": "produccion",
        "verificar": lambda usuario, objetivo: usuario.get("deuterio_producido_hoy", 0) >= objetivo
    },
    
    # ===== CONSTRUCCION =====
    {
        "id": "construir_edificios",
        "nombre": "🏗️ Constructor de Edificios",
        "descripcion": "Construye {objetivo} niveles de edificios.",
        "objetivo_base": 2,
        "objetivo_por_nivel": 2,
        "unidad": "niveles",
        "categoria": "construccion",
        "verificar": lambda usuario, objetivo: usuario.get("edificios_construidos_hoy", 0) >= objetivo
    },
    {
        "id": "construir_naves",
        "nombre": "🚀 Constructor de Naves",
        "descripcion": "Construye {objetivo} naves (cualquier tipo).",
        "objetivo_base": 15,
        "objetivo_por_nivel": 8,
        "unidad": "naves",
        "categoria": "construccion",
        "verificar": lambda usuario, objetivo: usuario.get("naves_construidas_hoy", 0) >= objetivo
    },
    {
        "id": "construir_defensas",
        "nombre": "🛡️ Constructor de Defensas",
        "descripcion": "Construye {objetivo} defensas (cualquier tipo).",
        "objetivo_base": 15,
        "objetivo_por_nivel": 8,
        "unidad": "defensas",
        "categoria": "construccion",
        "verificar": lambda usuario, objetivo: usuario.get("defensas_construidas_hoy", 0) >= objetivo
    },
    
    # ===== INVESTIGACION =====
    {
        "id": "investigar",
        "nombre": "🔬 Investigador",
        "descripcion": "Completa {objetivo} investigaciones.",
        "objetivo_base": 2,
        "objetivo_por_nivel": 2,
        "unidad": "investigaciones",
        "categoria": "investigacion",
        "verificar": lambda usuario, objetivo: usuario.get("investigaciones_completadas_hoy", 0) >= objetivo
    },
    
    # ===== EXPLORACION =====
    {
        "id": "enviar_expediciones",
        "nombre": "🛰️ Explorador Espacial",
        "descripcion": "Envia {objetivo} expediciones espaciales.",
        "objetivo_base": 2,
        "objetivo_por_nivel": 2,
        "unidad": "expediciones",
        "categoria": "exploracion",
        "verificar": lambda usuario, objetivo: usuario.get("expediciones_enviadas_hoy", 0) >= objetivo
    },
    
    # ===== COMBATE =====
    {
        "id": "destruir_naves",
        "nombre": "💀 Destructor de Naves",
        "descripcion": "Destruye {objetivo} naves enemigas en combate.",
        "objetivo_base": 8,
        "objetivo_por_nivel": 5,
        "unidad": "naves enemigas",
        "categoria": "combate",
        "verificar": lambda usuario, objetivo: usuario.get("naves_destruidas_hoy", 0) >= objetivo
    },
    {
        "id": "destruir_defensas",
        "nombre": "⚔️ Asaltante de Defensas",
        "descripcion": "Destruye {objetivo} defensas enemigas en combate.",
        "objetivo_base": 8,
        "objetivo_por_nivel": 5,
        "unidad": "defensas enemigas",
        "categoria": "combate",
        "verificar": lambda usuario, objetivo: usuario.get("defensas_destruidas_hoy", 0) >= objetivo
    },
    {
        "id": "ganar_batallas",
        "nombre": "🏆 Comandante Victorioso",
        "descripcion": "Gana {objetivo} batallas contra otros jugadores.",
        "objetivo_base": 2,
        "objetivo_por_nivel": 2,
        "unidad": "batallas",
        "categoria": "combate",
        "verificar": lambda usuario, objetivo: usuario.get("batallas_ganadas_hoy", 0) >= objetivo
    },
    
    # ===== ECONOMICO =====
    {
        "id": "ahorrar_nxt20",
        "nombre": "💰 Ahorrador de NXT-20",
        "descripcion": "Acumula {objetivo} NXT-20 en tu cuenta (sin gastar).",
        "objetivo_base": 8,
        "objetivo_por_nivel": 5,
        "unidad": "NXT-20",
        "categoria": "economico",
        "verificar": lambda usuario, objetivo: usuario.get("nxt20_actual", 0) >= objetivo
    },
    {
        "id": "gastar_recursos",
        "nombre": "📦 Gastador de Recursos",
        "descripcion": "Gasta {objetivo} recursos totales (Metal + Cristal + Deuterio).",
        "objetivo_base": 938,
        "objetivo_por_nivel": 375,
        "unidad": "recursos",
        "categoria": "economico",
        "verificar": lambda usuario, objetivo: usuario.get("recursos_gastados_hoy", 0) >= objetivo
    },
    
    # ===== NUEVAS MISIONES (8) =====
    {
        "id": "mercado_beta",
        "nombre": "📊 Creador de Ofertas",
        "descripcion": "Crea {objetivo} oferta(s) en el Mercado Negro.",
        "objetivo_base": 1,
        "objetivo_por_nivel": 1,
        "unidad": "ofertas",
        "categoria": "economico",
        "verificar": lambda usuario, objetivo: usuario.get("mercado_ofertas_creadas", 0) >= objetivo
    },
    {
        "id": "mercado_compra",
        "nombre": "🛒 Comprador Frecuente",
        "descripcion": "Realiza {objetivo} compra(s) en el Mercado Negro.",
        "objetivo_base": 1,
        "objetivo_por_nivel": 1,
        "unidad": "compras",
        "categoria": "economico",
        "verificar": lambda usuario, objetivo: usuario.get("mercado_compras_realizadas", 0) >= objetivo
    },
    {
        "id": "expediciones_multiples",
        "nombre": "🛰️ Explorador Incansable",
        "descripcion": "Envía {objetivo} expediciones.",
        "objetivo_base": 5,
        "objetivo_por_nivel": 2,
        "unidad": "expediciones",
        "categoria": "exploracion",
        "verificar": lambda usuario, objetivo: usuario.get("expediciones_enviadas_hoy", 0) >= objetivo
    },
    {
        "id": "misiles_ataques",
        "nombre": "💥 Señor de los Misiles",
        "descripcion": "Realiza {objetivo} ataque(s) con misiles interplanetarios.",
        "objetivo_base": 2,
        "objetivo_por_nivel": 1,
        "unidad": "ataques con misiles",
        "categoria": "combate",
        "verificar": lambda usuario, objetivo: usuario.get("misiles_ataques_realizados", 0) >= objetivo
    },
    {
        "id": "ataques_naves_multiples",
        "nombre": "⚔️ Comandante de Flota",
        "descripcion": "Realiza {objetivo} ataque(s) con naves.",
        "objetivo_base": 5,
        "objetivo_por_nivel": 2,
        "unidad": "ataques con naves",
        "categoria": "combate",
        "verificar": lambda usuario, objetivo: usuario.get("ataques_naves_realizados", 0) >= objetivo
    },
    {
        "id": "donaciones_universo",
        "nombre": "🤝 Donador Universal",
        "descripcion": "Dona {objetivo} recursos/naves/defensas (suma total).",
        "objetivo_base": 1000,
        "objetivo_por_nivel": 500,
        "unidad": "unidades donadas",
        "categoria": "especial",
        "verificar": lambda usuario, objetivo: usuario.get("donaciones_universo", 0) >= objetivo
    },
    {
        "id": "nivel_edificio",
        "nombre": "🏗️ Arquitecto Estelar",
        "descripcion": "Alcanza el nivel {objetivo} en {edificio}.",
        "objetivo_base": 10,
        "objetivo_por_nivel": 3,
        "unidad": "nivel",
        "categoria": "construccion",
        "verificar": None
    },
    {
        "id": "nivel_investigacion",
        "nombre": "🔬 Científico Avanzado",
        "descripcion": "Alcanza el nivel {objetivo} en {investigacion}.",
        "objetivo_base": 8,
        "objetivo_por_nivel": 2,
        "unidad": "nivel",
        "categoria": "investigacion",
        "verificar": None
    }
]

# ================= TIPOS DE MISIONES SEMANALES =================

TIPOS_MISIONES_SEMANALES = [
    {
        "id": "semanal_producir",
        "nombre": "🏭 Magnate de Recursos",
        "descripcion": "Produce un total de {objetivo} recursos (Metal + Cristal + Deuterio).",
        "objetivo_base": 938,
        "objetivo_por_nivel": 375,
        "unidad": "recursos",
        "categoria": "produccion",
        "verificar": lambda usuario, objetivo: (usuario.get("metal_producido_semana", 0) + 
                                                usuario.get("cristal_producido_semana", 0) + 
                                                usuario.get("deuterio_producido_semana", 0)) >= objetivo
    },
    {
        "id": "semanal_construir",
        "nombre": "🏗️ Arquitecto Estelar",
        "descripcion": "Construye {objetivo} edificios/naves/defensas en total.",
        "objetivo_base": 30,
        "objetivo_por_nivel": 15,
        "unidad": "construcciones",
        "categoria": "construccion",
        "verificar": lambda usuario, objetivo: (usuario.get("edificios_construidos_semana", 0) + 
                                                usuario.get("naves_construidas_semana", 0) + 
                                                usuario.get("defensas_construidas_semana", 0)) >= objetivo
    },
    {
        "id": "semanal_investigar",
        "nombre": "🔬 Cientifico Espacial",
        "descripcion": "Completa {objetivo} investigaciones.",
        "objetivo_base": 5,
        "objetivo_por_nivel": 3,
        "unidad": "investigaciones",
        "categoria": "investigacion",
        "verificar": lambda usuario, objetivo: usuario.get("investigaciones_completadas_semana", 0) >= objetivo
    },
    {
        "id": "semanal_combate",
        "nombre": "⚔️ Senor de la Guerra",
        "descripcion": "Destruye {objetivo} naves enemigas en combate.",
        "objetivo_base": 30,
        "objetivo_por_nivel": 15,
        "unidad": "naves enemigas",
        "categoria": "combate",
        "verificar": lambda usuario, objetivo: usuario.get("naves_destruidas_semana", 0) >= objetivo
    },
    {
        "id": "semanal_expediciones",
        "nombre": "🛰️ Explorador Estelar",
        "descripcion": "Envia {objetivo} expediciones espaciales.",
        "objetivo_base": 8,
        "objetivo_por_nivel": 5,
        "unidad": "expediciones",
        "categoria": "exploracion",
        "verificar": lambda usuario, objetivo: usuario.get("expediciones_enviadas_semana", 0) >= objetivo
    },
    {
        "id": "semanal_economico",
        "nombre": "💰 Magnate Financiero",
        "descripcion": "Acumula {objetivo} NXT-20 en tu cuenta.",
        "objetivo_base": 18,
        "objetivo_por_nivel": 9,
        "unidad": "NXT-20",
        "categoria": "economico",
        "verificar": lambda usuario, objetivo: usuario.get("nxt20_actual_semana", 0) >= objetivo
    }
]

# ================= FUNCIONES DE DIFICULTAD =================

def calcular_nivel_dificultad(puntuacion: int) -> dict:
    for nivel in NIVELES_DIFICULTAD:
        if nivel["min_puntos"] <= puntuacion <= nivel["max_puntos"]:
            return nivel
    return NIVELES_DIFICULTAD[0]

def calcular_objetivo(tipo_mision: dict, multiplicador: float) -> int:
    base = tipo_mision["objetivo_base"]
    por_nivel = tipo_mision.get("objetivo_por_nivel", base // 2)
    objetivo = int((base + (por_nivel * (multiplicador - 0.5))) * multiplicador)
    variacion = random.uniform(0.8, 1.2)
    objetivo = int(objetivo * variacion)
    return max(1, objetivo)

# ================= RECOMPENSAS =================

def calcular_recompensa(multiplicador: float, es_semanal: bool = False) -> float:
    if es_semanal:
        return 0.80
    else:
        return 0.30

# ================= FUNCIONES DE DATOS =================

def get_misiones_path(universo_id: int) -> str:
    return os.path.join(MISIONES_DIR, f"universo_{universo_id}.json")

def guardar_datos_directo(universo_id: int, data: dict) -> bool:
    try:
        path = get_misiones_path(universo_id)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        logger.info(f"✅ Datos guardados correctamente en {path}")
        return True
    except Exception as e:
        logger.error(f"❌ Error guardando datos: {e}")
        return False

def inicializar_misiones_universo(universo_id: int):
    path = get_misiones_path(universo_id)
    if not os.path.exists(path):
        data = {
            "ultimo_reset_diario": datetime.now().isoformat(),
            "ultimo_reset_semanal": datetime.now().isoformat(),
            "ultimo_reset_elite": datetime.now().isoformat(),
            "misiones_diarias": [],
            "misiones_semanales": [],
            "misiones_elite": [],
            "usuarios": {}
        }
        guardar_datos_directo(universo_id, data)
        logger.info(f"✅ Misiones inicializadas para universo {universo_id}")
    return path

def cargar_misiones(universo_id: int) -> dict:
    path = inicializar_misiones_universo(universo_id)
    try:
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        if "misiones_semanales" not in data:
            data["misiones_semanales"] = []
        if "misiones_elite" not in data:
            data["misiones_elite"] = []
        return data
    except Exception as e:
        logger.error(f"❌ Error cargando datos: {e}")
        return {"misiones_diarias": [], "misiones_semanales": [], "misiones_elite": [], "usuarios": {}}

def guardar_misiones(universo_id: int, data: dict) -> bool:
    return guardar_datos_directo(universo_id, data)

def obtener_puntuacion_usuario(user_id: int, universo_id: int) -> int:
    try:
        from puntuacion import calcular_puntuacion_total
        puntos = calcular_puntuacion_total(user_id, universo_id)
        return puntos.get("total", 0)
    except Exception as e:
        logger.error(f"Error obteniendo puntuacion: {e}")
        return 0

def obtener_usuario_misiones(user_id: int, universo_id: int) -> dict:
    data = cargar_misiones(universo_id)
    uid = str(user_id)
    if uid not in data.get("usuarios", {}):
        if "usuarios" not in data:
            data["usuarios"] = {}
        data["usuarios"][uid] = {
            "misiones_diarias": [{"completada": False, "reclamada": False} for _ in range(CANTIDAD_MISIONES_DIARIAS)],
            "misiones_semanales": [{"completada": False, "reclamada": False} for _ in range(CANTIDAD_MISIONES_SEMANALES)],
            "misiones_elite": [{"completada": False, "reclamada": False} for _ in range(CANTIDAD_MISIONES_ELITE)],
            # Índices de progreso para saber qué misiones mostrar
            "progreso_diario": 0,
            "progreso_semanal": 0,
            "progreso_elite": 0,
            # Contadores diarios/semanales
            "metal_producido_hoy": 0,
            "cristal_producido_hoy": 0,
            "deuterio_producido_hoy": 0,
            "edificios_construidos_hoy": 0,
            "investigaciones_completadas_hoy": 0,
            "naves_construidas_hoy": 0,
            "defensas_construidas_hoy": 0,
            "expediciones_enviadas_hoy": 0,
            "naves_destruidas_hoy": 0,
            "defensas_destruidas_hoy": 0,
            "batallas_ganadas_hoy": 0,
            "nxt20_actual": 0,
            "recursos_gastados_hoy": 0,
            "oficiales_mejorados_hoy": 0,
            "recursos_donados_hoy": 0,
            "metal_producido_semana": 0,
            "cristal_producido_semana": 0,
            "deuterio_producido_semana": 0,
            "edificios_construidos_semana": 0,
            "investigaciones_completadas_semana": 0,
            "naves_construidas_semana": 0,
            "defensas_construidas_semana": 0,
            "expediciones_enviadas_semana": 0,
            "naves_destruidas_semana": 0,
            "nxt20_actual_semana": 0,
            "recursos_producidos_elite": 0,
            "mercado_ofertas_creadas": 0,
            "mercado_compras_realizadas": 0,
            "misiles_ataques_realizados": 0,
            "ataques_naves_realizados": 0,
            "donaciones_universo": 0,
            # 🆕 Niveles específicos para misiones de edificios/investigaciones
            "edificios_niveles": {},
            "investigaciones_niveles": {}
        }
        guardar_misiones(universo_id, data)
    return data["usuarios"][uid]

def guardar_usuario_misiones(user_id: int, universo_id: int, datos: dict) -> bool:
    data = cargar_misiones(universo_id)
    if "usuarios" not in data:
        data["usuarios"] = {}
    data["usuarios"][str(user_id)] = datos
    return guardar_misiones(universo_id, data)

# ================= FUNCIONES DE RESET CON DIFICULTAD =================

def reset_diario(universo_id: int):
    logger.info(f"🔄 Iniciando reset diario para universo {universo_id}")
    data = cargar_misiones(universo_id)
    ahora = datetime.now()
    
    usuarios_data = data.get("usuarios", {})
    puntuaciones = {}
    for uid in usuarios_data.keys():
        user_id = int(uid)
        puntuacion = obtener_puntuacion_usuario(user_id, universo_id)
        puntuaciones[uid] = puntuacion
    
    misiones_diarias = []
    tipos_seleccionados = random.sample(TIPOS_MISIONES_DIARIAS, CANTIDAD_MISIONES_DIARIAS)
    
    for tipo in tipos_seleccionados:
        if puntuaciones:
            puntuacion_promedio = sum(puntuaciones.values()) // len(puntuaciones)
        else:
            puntuacion_promedio = 0
        
        nivel_dificultad = calcular_nivel_dificultad(puntuacion_promedio)
        multiplicador = nivel_dificultad["multiplicador"]
        
        objetivo = calcular_objetivo(tipo, multiplicador)
        recompensa = calcular_recompensa(multiplicador, es_semanal=False)
        
        # 🔒 FIX: usar format_map con defaultdict para evitar KeyError cuando
        # la descripción tiene placeholders extra ({edificio}, {investigacion}, etc.)
        # que se rellenan más abajo en el bloque if/elif.
        valores_formato = defaultdict(str, objetivo=objetivo)
        
        mision = {
            "tipo_id": tipo["id"],
            "nombre": tipo["nombre"],
            "descripcion": tipo["descripcion"].format_map(valores_formato),
            "objetivo": objetivo,
            "unidad": tipo["unidad"],
            "recompensa": recompensa,
            "categoria": tipo["categoria"],
            "nivel_dificultad": nivel_dificultad["nombre"],
            "multiplicador": multiplicador
        }
        
        if tipo["id"] == "nivel_edificio":
            edificio = random.choice(EDIFICIOS_DISPONIBLES)
            mision["edificio"] = edificio
            mision["descripcion"] = f"Alcanza el nivel {objetivo} en {edificio}."
        elif tipo["id"] == "nivel_investigacion":
            investigacion = random.choice(INVESTIGACIONES_DISPONIBLES)
            mision["investigacion"] = investigacion
            mision["descripcion"] = f"Alcanza el nivel {objetivo} en {investigacion}."
        
        misiones_diarias.append(mision)
    
    data["misiones_diarias"] = misiones_diarias
    data["ultimo_reset_diario"] = ahora.isoformat()
    
    for uid in data.get("usuarios", {}).keys():
        usuario = data["usuarios"][uid]
        usuario["misiones_diarias"] = [{"completada": False, "reclamada": False} for _ in range(CANTIDAD_MISIONES_DIARIAS)]
        usuario["progreso_diario"] = 0
        usuario["metal_producido_hoy"] = 0
        usuario["cristal_producido_hoy"] = 0
        usuario["deuterio_producido_hoy"] = 0
        usuario["edificios_construidos_hoy"] = 0
        usuario["investigaciones_completadas_hoy"] = 0
        usuario["naves_construidas_hoy"] = 0
        usuario["defensas_construidas_hoy"] = 0
        usuario["expediciones_enviadas_hoy"] = 0
        usuario["naves_destruidas_hoy"] = 0
        usuario["defensas_destruidas_hoy"] = 0
        usuario["batallas_ganadas_hoy"] = 0
        usuario["nxt20_actual"] = 0
        usuario["recursos_gastados_hoy"] = 0
        usuario["oficiales_mejorados_hoy"] = 0
        usuario["recursos_donados_hoy"] = 0
        usuario["mercado_ofertas_creadas"] = 0
        usuario["mercado_compras_realizadas"] = 0
        usuario["misiles_ataques_realizados"] = 0
        usuario["ataques_naves_realizados"] = 0
        usuario["donaciones_universo"] = 0
        # Reiniciamos niveles (se irán actualizando con las construcciones)
        usuario["edificios_niveles"] = {}
        usuario["investigaciones_niveles"] = {}
    
    if guardar_misiones(universo_id, data):
        logger.info(f"🔄 Misiones diarias reiniciadas para universo {universo_id}")
    else:
        logger.error(f"❌ Error guardando misiones diarias para universo {universo_id}")

def reset_semanal(universo_id: int):
    logger.info(f"🔄 Iniciando reset semanal para universo {universo_id}")
    data = cargar_misiones(universo_id)
    ahora = datetime.now()
    
    usuarios_data = data.get("usuarios", {})
    puntuaciones = {}
    for uid in usuarios_data.keys():
        user_id = int(uid)
        puntuacion = obtener_puntuacion_usuario(user_id, universo_id)
        puntuaciones[uid] = puntuacion
    
    if puntuaciones:
        puntuacion_promedio = sum(puntuaciones.values()) // len(puntuaciones)
    else:
        puntuacion_promedio = 0
    
    nivel_dificultad = calcular_nivel_dificultad(puntuacion_promedio)
    multiplicador = nivel_dificultad["multiplicador"]
    
    tipos_seleccionados = random.sample(TIPOS_MISIONES_SEMANALES, CANTIDAD_MISIONES_SEMANALES)
    misiones_semanales = []
    
    for tipo in tipos_seleccionados:
        objetivo = calcular_objetivo(tipo, multiplicador)
        recompensa = calcular_recompensa(multiplicador, es_semanal=True)
        # 🔒 FIX: mismo tratamiento que en reset_diario (robusto ante placeholders extra).
        valores_formato = defaultdict(str, objetivo=objetivo)
        mision = {
            "tipo_id": tipo["id"],
            "nombre": tipo["nombre"],
            "descripcion": tipo["descripcion"].format_map(valores_formato),
            "objetivo": objetivo,
            "unidad": tipo["unidad"],
            "recompensa": recompensa,
            "categoria": tipo["categoria"],
            "nivel_dificultad": nivel_dificultad["nombre"],
            "multiplicador": multiplicador
        }
        misiones_semanales.append(mision)
    
    data["misiones_semanales"] = misiones_semanales
    data["ultimo_reset_semanal"] = ahora.isoformat()
    
    for uid in data.get("usuarios", {}).keys():
        usuario = data["usuarios"][uid]
        usuario["misiones_semanales"] = [{"completada": False, "reclamada": False} for _ in range(CANTIDAD_MISIONES_SEMANALES)]
        usuario["progreso_semanal"] = 0
        usuario["metal_producido_semana"] = 0
        usuario["cristal_producido_semana"] = 0
        usuario["deuterio_producido_semana"] = 0
        usuario["edificios_construidos_semana"] = 0
        usuario["investigaciones_completadas_semana"] = 0
        usuario["naves_construidas_semana"] = 0
        usuario["defensas_construidas_semana"] = 0
        usuario["expediciones_enviadas_semana"] = 0
        usuario["naves_destruidas_semana"] = 0
        usuario["nxt20_actual_semana"] = 0
    
    if guardar_misiones(universo_id, data):
        logger.info(f"🔄 Misiones semanales reiniciadas para universo {universo_id}")
    else:
        logger.error(f"❌ Error guardando misiones semanales para universo {universo_id}")

def reset_elite(universo_id: int):
    logger.info(f"🔄 Iniciando reset élite para universo {universo_id}")
    data = cargar_misiones(universo_id)
    ahora = datetime.now()

    misiones_diarias = data.get("misiones_diarias", [])
    misiones_semanales = data.get("misiones_semanales", [])

    suma_objetivos = 0
    for m in misiones_diarias:
        if m.get("tipo_id") in ["producir_metal", "producir_cristal", "producir_deuterio"]:
            suma_objetivos += m.get("objetivo", 0)
    for m in misiones_semanales:
        if m.get("tipo_id") == "semanal_producir":
            suma_objetivos += m.get("objetivo", 0)

    if suma_objetivos == 0:
        suma_objetivos = 500

    misiones_elite = []
    for i in range(CANTIDAD_MISIONES_ELITE):
        objetivo_elite = max(1, int(suma_objetivos * 0.80))
        mision_elite = {
            "tipo_id": f"elite_{i}",
            "nombre": f"👑 Misión Élite {i+1}",
            "descripcion": f"Produce un total de {objetivo_elite} recursos (Metal + Cristal + Deuterio) en el período de 15 días.",
            "objetivo": objetivo_elite,
            "unidad": "recursos",
            "recompensa": 2.00,
            "categoria": "especial",
            "nivel_dificultad": "Élite",
            "multiplicador": 1.0,
            "requiere_vip": True
        }
        misiones_elite.append(mision_elite)

    data["misiones_elite"] = misiones_elite
    data["ultimo_reset_elite"] = ahora.isoformat()

    for uid in data.get("usuarios", {}).keys():
        usuario = data["usuarios"][uid]
        usuario["misiones_elite"] = [{"completada": False, "reclamada": False} for _ in range(CANTIDAD_MISIONES_ELITE)]
        usuario["progreso_elite"] = 0
        usuario["recursos_producidos_elite"] = 0

    if guardar_misiones(universo_id, data):
        logger.info(f"🔄 Misiones élite reiniciadas para universo {universo_id}")
    else:
        logger.error(f"❌ Error guardando misiones élite para universo {universo_id}")

# ================= VERIFICACIÓN DE RESETS =================

def verificar_resets(universo_id: int):
    data = cargar_misiones(universo_id)
    ahora = datetime.now()
    
    if not data.get("misiones_diarias"):
        reset_diario(universo_id)
        return True
    
    ultimo_reset_diario = datetime.fromisoformat(data.get("ultimo_reset_diario", datetime.now().isoformat()))
    if (ahora - ultimo_reset_diario).total_seconds() >= 86400:
        reset_diario(universo_id)
        return True
    
    if not data.get("misiones_semanales"):
        reset_semanal(universo_id)
        return True
    
    ultimo_reset_semanal = datetime.fromisoformat(data.get("ultimo_reset_semanal", datetime.now().isoformat()))
    if (ahora - ultimo_reset_semanal).total_seconds() >= 604800:
        reset_semanal(universo_id)
        return True

    if not data.get("misiones_elite"):
        reset_elite(universo_id)
        return True

    ultimo_reset_elite = datetime.fromisoformat(data.get("ultimo_reset_elite", datetime.now().isoformat()))
    if (ahora - ultimo_reset_elite).total_seconds() >= DIAS_RESET_ELITE * 86400:
        reset_elite(universo_id)
        return True
    
    return False

# ================= FUNCIONES DE PROGRESO =================

def obtener_funcion_verificacion(tipo_id: str, es_semanal: bool = False):
    if es_semanal:
        for tipo in TIPOS_MISIONES_SEMANALES:
            if tipo["id"] == tipo_id:
                return tipo["verificar"]
    else:
        for tipo in TIPOS_MISIONES_DIARIAS:
            if tipo["id"] == tipo_id:
                return tipo["verificar"]
    return None

def verificar_nivel_especial(user_id: int, universo_id: int, mision: dict, usuario_data: dict = None) -> bool:
    """
    Verifica misiones especiales de nivel de edificio o investigación.
    Ahora usa los niveles almacenados en los datos del usuario.
    """
    tipo = mision["tipo_id"]
    
    if tipo == "nivel_edificio":
        edificio = mision.get("edificio", "metal")
        objetivo = mision.get("objetivo", 0)
        if usuario_data is None:
            usuario_data = obtener_usuario_misiones(user_id, universo_id)
        nivel_actual = usuario_data.get("edificios_niveles", {}).get(edificio, 0)
        logger.debug(f"🔍 Verificando nivel_edificio: {edificio} actual={nivel_actual}, objetivo={objetivo}")
        return nivel_actual >= objetivo
    
    elif tipo == "nivel_investigacion":
        investigacion = mision.get("investigacion", "tecnologia_laser")
        objetivo = mision.get("objetivo", 0)
        if usuario_data is None:
            usuario_data = obtener_usuario_misiones(user_id, universo_id)
        nivel_actual = usuario_data.get("investigaciones_niveles", {}).get(investigacion, 0)
        logger.debug(f"🔍 Verificando nivel_investigacion: {investigacion} actual={nivel_actual}, objetivo={objetivo}")
        return nivel_actual >= objetivo
    
    return False

# ================= 🆕 FUNCIÓN DE VERIFICACIÓN COMPLETA =================

def verificar_todas_misiones(user_id: int, universo_id: int) -> bool:
    """
    Recorre todas las misiones del usuario (diarias, semanales, élite)
    y actualiza los estados de completada en función de los datos actuales.
    Retorna True si se completó al menos una misión.
    """
    logger.info(f"🔄 Verificando todas las misiones para usuario {user_id} en universo {universo_id}")
    
    usuario = obtener_usuario_misiones(user_id, universo_id)
    data = cargar_misiones(universo_id)
    alguna_completada = False

    # === MISIONES DIARIAS ===
    misiones_diarias = data.get("misiones_diarias", [])
    for i, mision in enumerate(misiones_diarias):
        if i >= len(usuario["misiones_diarias"]):
            while len(usuario["misiones_diarias"]) <= i:
                usuario["misiones_diarias"].append({"completada": False, "reclamada": False})
        if not usuario["misiones_diarias"][i]["completada"]:
            if mision["tipo_id"] in ["nivel_edificio", "nivel_investigacion"]:
                if verificar_nivel_especial(user_id, universo_id, mision, usuario):
                    usuario["misiones_diarias"][i]["completada"] = True
                    alguna_completada = True
                    # Otorgar monedas del pase de batalla
                    if PASE_BATALLA_DISPONIBLE and esta_activo("menu_pase_batalla", universo_id):
                        monedas = random.randint(3, 5)
                        agregar_monedas(user_id, monedas, universo_id, "diaria")
                        logger.info(f"🎟️ +{monedas} monedas de batalla por completar diaria {i+1}")
                    logger.info(f"✅ Misión diaria {i+1} completada por verificación automática")
            else:
                verificar_func = obtener_funcion_verificacion(mision["tipo_id"], es_semanal=False)
                if verificar_func and verificar_func(usuario, mision["objetivo"]):
                    usuario["misiones_diarias"][i]["completada"] = True
                    alguna_completada = True
                    if PASE_BATALLA_DISPONIBLE and esta_activo("menu_pase_batalla", universo_id):
                        monedas = random.randint(3, 5)
                        agregar_monedas(user_id, monedas, universo_id, "diaria")
                        logger.info(f"🎟️ +{monedas} monedas de batalla por completar diaria {i+1}")
                    logger.info(f"✅ Misión diaria {i+1} completada por verificación automática")

    # Recalcular progreso diario
    nuevo_progreso_diario = 0
    for idx, m in enumerate(usuario["misiones_diarias"]):
        if not m["completada"]:
            nuevo_progreso_diario = idx
            break
    else:
        nuevo_progreso_diario = CANTIDAD_MISIONES_DIARIAS
    if usuario["progreso_diario"] != nuevo_progreso_diario:
        usuario["progreso_diario"] = nuevo_progreso_diario
        logger.info(f"📊 Progreso diario actualizado a {nuevo_progreso_diario} para usuario {user_id}")

    # === MISIONES SEMANALES ===
    misiones_semanales = data.get("misiones_semanales", [])
    for i, mision in enumerate(misiones_semanales):
        if i >= len(usuario["misiones_semanales"]):
            while len(usuario["misiones_semanales"]) <= i:
                usuario["misiones_semanales"].append({"completada": False, "reclamada": False})
        if not usuario["misiones_semanales"][i]["completada"]:
            verificar_func = obtener_funcion_verificacion(mision["tipo_id"], es_semanal=True)
            if verificar_func and verificar_func(usuario, mision["objetivo"]):
                usuario["misiones_semanales"][i]["completada"] = True
                alguna_completada = True
                if PASE_BATALLA_DISPONIBLE and esta_activo("menu_pase_batalla", universo_id):
                    monedas = random.randint(5, 8)
                    agregar_monedas(user_id, monedas, universo_id, "semanal")
                    logger.info(f"🎟️ +{monedas} monedas de batalla por completar semanal {i+1}")
                logger.info(f"✅ Misión semanal {i+1} completada por verificación automática")

    nuevo_progreso_semanal = 0
    for idx, m in enumerate(usuario["misiones_semanales"]):
        if not m["completada"]:
            nuevo_progreso_semanal = idx
            break
    else:
        nuevo_progreso_semanal = CANTIDAD_MISIONES_SEMANALES
    if usuario["progreso_semanal"] != nuevo_progreso_semanal:
        usuario["progreso_semanal"] = nuevo_progreso_semanal
        logger.info(f"📊 Progreso semanal actualizado a {nuevo_progreso_semanal} para usuario {user_id}")

    # === MISIONES ÉLITE ===
    misiones_elite = data.get("misiones_elite", [])
    for i, mision in enumerate(misiones_elite):
        if i >= len(usuario["misiones_elite"]):
            while len(usuario["misiones_elite"]) <= i:
                usuario["misiones_elite"].append({"completada": False, "reclamada": False})
        if not usuario["misiones_elite"][i]["completada"]:
            if usuario.get("recursos_producidos_elite", 0) >= mision["objetivo"]:
                usuario["misiones_elite"][i]["completada"] = True
                alguna_completada = True
                if PASE_BATALLA_DISPONIBLE and esta_activo("menu_pase_batalla", universo_id):
                    agregar_monedas(user_id, 8, universo_id, "elite")
                    logger.info(f"🎟️ +8 monedas de batalla por completar élite {i+1}")
                logger.info(f"✅ Misión élite {i+1} completada por verificación automática")

    nuevo_progreso_elite = 0
    for idx, m in enumerate(usuario["misiones_elite"]):
        if not m["completada"]:
            nuevo_progreso_elite = idx
            break
    else:
        nuevo_progreso_elite = CANTIDAD_MISIONES_ELITE
    if usuario["progreso_elite"] != nuevo_progreso_elite:
        usuario["progreso_elite"] = nuevo_progreso_elite
        logger.info(f"📊 Progreso élite actualizado a {nuevo_progreso_elite} para usuario {user_id}")

    if alguna_completada:
        guardar_usuario_misiones(user_id, universo_id, usuario)
        logger.info(f"✅ Se completaron misiones, datos guardados para usuario {user_id}")
    else:
        # Si no hubo cambios, igual guardamos por si los progresos cambiaron
        guardar_usuario_misiones(user_id, universo_id, usuario)

    return alguna_completada

# ================= FUNCIÓN DE ACTUALIZACIÓN DE PROGRESO (modificada) =================

def actualizar_progreso_usuario(user_id: int, tipo: str, cantidad: int, universo_id: int, **kwargs):
    """
    Actualiza los contadores y niveles del usuario, y verifica misiones.
    Ahora soporta los tipos 'edificio_nivel' e 'investigacion_nivel' para actualizar los niveles específicos.
    """
    usuario = obtener_usuario_misiones(user_id, universo_id)
    
    mapeo = {
        "metal_producido": ["metal_producido_hoy", "metal_producido_semana"],
        "cristal_producido": ["cristal_producido_hoy", "cristal_producido_semana"],
        "deuterio_producido": ["deuterio_producido_hoy", "deuterio_producido_semana"],
        "edificios_construidos": ["edificios_construidos_hoy", "edificios_construidos_semana"],
        "investigaciones_completadas": ["investigaciones_completadas_hoy", "investigaciones_completadas_semana"],
        "naves_construidas": ["naves_construidas_hoy", "naves_construidas_semana"],
        "defensas_construidas": ["defensas_construidas_hoy", "defensas_construidas_semana"],
        "expediciones_enviadas": ["expediciones_enviadas_hoy", "expediciones_enviadas_semana"],
        "naves_destruidas": ["naves_destruidas_hoy", "naves_destruidas_semana"],
        "defensas_destruidas": ["defensas_destruidas_hoy"],
        "batallas_ganadas": ["batallas_ganadas_hoy"],
        "oficiales_mejorados": ["oficiales_mejorados_hoy"],
        "recursos_donados": ["recursos_donados_hoy"],
        "recursos_gastados": ["recursos_gastados_hoy"],
        "nxt20_actual": ["nxt20_actual", "nxt20_actual_semana"],
        "mercado_ofertas_creadas": ["mercado_ofertas_creadas"],
        "mercado_compras_realizadas": ["mercado_compras_realizadas"],
        "misiles_ataques_realizados": ["misiles_ataques_realizados"],
        "ataques_naves_realizados": ["ataques_naves_realizados"],
        "donaciones_universo": ["donaciones_universo"],
        # 🆕 Tipos especiales para niveles
        "edificio_nivel": [],
        "investigacion_nivel": []
    }
    
    if tipo in mapeo:
        campos = mapeo[tipo]
        for campo in campos:
            usuario[campo] = usuario.get(campo, 0) + cantidad

        if tipo in ["metal_producido", "cristal_producido", "deuterio_producido"]:
            usuario["recursos_producidos_elite"] = usuario.get("recursos_producidos_elite", 0) + cantidad

        # ===== MANEJO DE NIVELES ESPECÍFICOS =====
        if tipo == "edificio_nivel":
            edificio = kwargs.get("edificio")
            nivel = kwargs.get("nivel")
            if edificio and nivel is not None:
                if "edificios_niveles" not in usuario:
                    usuario["edificios_niveles"] = {}
                usuario["edificios_niveles"][edificio] = nivel
                logger.info(f"🏗️ Nivel de edificio actualizado: {edificio} = {nivel} para usuario {user_id}")
        
        elif tipo == "investigacion_nivel":
            investigacion = kwargs.get("investigacion")
            nivel = kwargs.get("nivel")
            if investigacion and nivel is not None:
                if "investigaciones_niveles" not in usuario:
                    usuario["investigaciones_niveles"] = {}
                usuario["investigaciones_niveles"][investigacion] = nivel
                logger.info(f"🔬 Nivel de investigación actualizado: {investigacion} = {nivel} para usuario {user_id}")

        data = cargar_misiones(universo_id)
        
        # ===== Verificar misiones diarias =====
        misiones_diarias = data.get("misiones_diarias", [])
        completada_hoy = False
        for i, mision in enumerate(misiones_diarias):
            if i >= len(usuario["misiones_diarias"]):
                while len(usuario["misiones_diarias"]) <= i:
                    usuario["misiones_diarias"].append({"completada": False, "reclamada": False})
            if not usuario["misiones_diarias"][i]["completada"]:
                if mision["tipo_id"] in ["nivel_edificio", "nivel_investigacion"]:
                    if verificar_nivel_especial(user_id, universo_id, mision, usuario):
                        usuario["misiones_diarias"][i]["completada"] = True
                        completada_hoy = True
                        if PASE_BATALLA_DISPONIBLE and esta_activo("menu_pase_batalla", universo_id):
                            monedas = random.randint(3, 5)
                            agregar_monedas(user_id, monedas, universo_id, "diaria")
                            logger.info(f"🎟️ +{monedas} monedas de batalla por completar diaria {i+1}")
                else:
                    verificar_func = obtener_funcion_verificacion(mision["tipo_id"], es_semanal=False)
                    if verificar_func and verificar_func(usuario, mision["objetivo"]):
                        usuario["misiones_diarias"][i]["completada"] = True
                        completada_hoy = True
                        if PASE_BATALLA_DISPONIBLE and esta_activo("menu_pase_batalla", universo_id):
                            monedas = random.randint(3, 5)
                            agregar_monedas(user_id, monedas, universo_id, "diaria")
                            logger.info(f"🎟️ +{monedas} monedas de batalla por completar diaria {i+1}")
        
        if completada_hoy:
            nuevo_progreso = 0
            for i, m in enumerate(usuario["misiones_diarias"]):
                if not m["completada"]:
                    nuevo_progreso = i
                    break
            else:
                nuevo_progreso = CANTIDAD_MISIONES_DIARIAS
            usuario["progreso_diario"] = nuevo_progreso
            logger.info(f"📊 Progreso diario actualizado a {nuevo_progreso} para usuario {user_id}")

        # ===== Verificar misiones semanales =====
        misiones_semanales = data.get("misiones_semanales", [])
        completada_semana = False
        for i, mision in enumerate(misiones_semanales):
            if i >= len(usuario["misiones_semanales"]):
                while len(usuario["misiones_semanales"]) <= i:
                    usuario["misiones_semanales"].append({"completada": False, "reclamada": False})
            if not usuario["misiones_semanales"][i]["completada"]:
                verificar_func = obtener_funcion_verificacion(mision["tipo_id"], es_semanal=True)
                if verificar_func and verificar_func(usuario, mision["objetivo"]):
                    usuario["misiones_semanales"][i]["completada"] = True
                    completada_semana = True
                    if PASE_BATALLA_DISPONIBLE and esta_activo("menu_pase_batalla", universo_id):
                        monedas = random.randint(5, 8)
                        agregar_monedas(user_id, monedas, universo_id, "semanal")
                        logger.info(f"🎟️ +{monedas} monedas de batalla por completar semanal {i+1}")
        
        if completada_semana:
            nuevo_progreso = 0
            for i, m in enumerate(usuario["misiones_semanales"]):
                if not m["completada"]:
                    nuevo_progreso = i
                    break
            else:
                nuevo_progreso = CANTIDAD_MISIONES_SEMANALES
            usuario["progreso_semanal"] = nuevo_progreso
            logger.info(f"📊 Progreso semanal actualizado a {nuevo_progreso} para usuario {user_id}")

        # ===== Verificar misiones élite =====
        misiones_elite = data.get("misiones_elite", [])
        completada_elite = False
        for i, mision in enumerate(misiones_elite):
            if i >= len(usuario["misiones_elite"]):
                while len(usuario["misiones_elite"]) <= i:
                    usuario["misiones_elite"].append({"completada": False, "reclamada": False})
            if not usuario["misiones_elite"][i]["completada"]:
                if usuario.get("recursos_producidos_elite", 0) >= mision["objetivo"]:
                    usuario["misiones_elite"][i]["completada"] = True
                    completada_elite = True
                    if PASE_BATALLA_DISPONIBLE and esta_activo("menu_pase_batalla", universo_id):
                        agregar_monedas(user_id, 8, universo_id, "elite")
                        logger.info(f"🎟️ +8 monedas de batalla por completar élite {i+1}")
        
        if completada_elite:
            nuevo_progreso = 0
            for i, m in enumerate(usuario["misiones_elite"]):
                if not m["completada"]:
                    nuevo_progreso = i
                    break
            else:
                nuevo_progreso = CANTIDAD_MISIONES_ELITE
            usuario["progreso_elite"] = nuevo_progreso
            logger.info(f"📊 Progreso élite actualizado a {nuevo_progreso} para usuario {user_id}")

        guardar_usuario_misiones(user_id, universo_id, usuario)

# ================= FUNCIONES DE RECOMPENSAS =================

def reclamar_recompensa(user_id: int, universo_id: int, tipo: str, indice: int = None) -> tuple:
    logger.info(f"💰 Intentando reclamar recompensa: user={user_id}, tipo={tipo}, indice={indice}")
    usuario = obtener_usuario_misiones(user_id, universo_id)
    data = cargar_misiones(universo_id)
    
    if tipo == "diaria":
        if indice is None or indice < 0 or indice >= len(usuario["misiones_diarias"]):
            logger.error(f"❌ Índice inválido: {indice}")
            return False, "❌ Mision no valida.", 0
        
        # 🔧 FIX: bounds check también contra data["misiones_diarias"]
        if indice >= len(data.get("misiones_diarias", [])):
            logger.error(f"❌ Índice fuera de rango de misiones diarias: {indice}")
            return False, "❌ Mision no valida.", 0
        
        mision_data = usuario["misiones_diarias"][indice]
        if mision_data["reclamada"]:
            logger.warning(f"⚠️ Recompensa ya reclamada para misión {indice}")
            return False, "❌ Ya reclamaste esta recompensa.", 0
        
        if not mision_data["completada"]:
            logger.warning(f"⚠️ Misión {indice} no completada")
            return False, "❌ No has completado esta mision todavia.", 0
        
        mision = data["misiones_diarias"][indice]
        recompensa = mision["recompensa"]
        mision_data["reclamada"] = True
        guardar_usuario_misiones(user_id, universo_id, usuario)
        
        try:
            from recursos import obtener_recursos_usuario, guardar_recursos_usuario
            recursos = obtener_recursos_usuario(user_id, universo_id)
            recursos["nxt20"] = recursos.get("nxt20", 0) + recompensa
            guardar_recursos_usuario(user_id, recursos, universo_id)
            logger.info(f"✅ Recompensa diaria otorgada: {recompensa} NXT-20 a usuario {user_id}")
        except Exception as e:
            logger.error(f"❌ Error otorgando recompensa: {e}")
            mision_data["reclamada"] = False
            guardar_usuario_misiones(user_id, universo_id, usuario)
            return False, f"❌ Error al otorgar la recompensa: {str(e)}", 0
        
        return True, f"✅ ¡Recompensa diaria reclamada! +{recompensa} NXT-20", recompensa
    
    elif tipo == "semanal":
        if indice is None or indice < 0 or indice >= len(usuario["misiones_semanales"]):
            logger.error(f"❌ Índice inválido para semanal: {indice}")
            return False, "❌ Misión semanal no válida.", 0
        
        # 🔧 FIX: bounds check también contra data["misiones_semanales"]
        if indice >= len(data.get("misiones_semanales", [])):
            logger.error(f"❌ Índice fuera de rango de misiones semanales: {indice}")
            return False, "❌ Misión semanal no válida.", 0
        
        mision_data = usuario["misiones_semanales"][indice]
        if mision_data["reclamada"]:
            return False, "❌ Ya reclamaste esta recompensa semanal.", 0
        if not mision_data["completada"]:
            return False, "❌ No has completado esta misión semanal todavía.", 0
        
        mision = data["misiones_semanales"][indice]
        recompensa = mision["recompensa"]
        mision_data["reclamada"] = True
        guardar_usuario_misiones(user_id, universo_id, usuario)
        
        try:
            from recursos import obtener_recursos_usuario, guardar_recursos_usuario
            recursos = obtener_recursos_usuario(user_id, universo_id)
            recursos["nxt20"] = recursos.get("nxt20", 0) + recompensa
            guardar_recursos_usuario(user_id, recursos, universo_id)
            logger.info(f"✅ Recompensa semanal otorgada: {recompensa} NXT-20 a usuario {user_id}")
        except Exception as e:
            logger.error(f"❌ Error otorgando recompensa semanal: {e}")
            mision_data["reclamada"] = False
            guardar_usuario_misiones(user_id, universo_id, usuario)
            return False, f"❌ Error al otorgar la recompensa: {str(e)}", 0
        
        return True, f"✅ ¡Recompensa semanal reclamada! +{recompensa} NXT-20", recompensa

    elif tipo == "elite":
        if indice is None or indice < 0 or indice >= len(usuario["misiones_elite"]):
            logger.error(f"❌ Índice inválido para élite: {indice}")
            return False, "❌ Misión élite no válida.", 0
        
        # 🔧 FIX: bounds check también contra data["misiones_elite"]
        if indice >= len(data.get("misiones_elite", [])):
            logger.error(f"❌ Índice fuera de rango de misiones élite: {indice}")
            return False, "❌ Misión élite no válida.", 0
        
        mision_data = usuario["misiones_elite"][indice]
        if mision_data["reclamada"]:
            return False, "❌ Ya reclamaste esta recompensa élite.", 0
        if not mision_data["completada"]:
            return False, "❌ No has completado esta misión élite todavía.", 0
        
        if not es_vip_activo(user_id, universo_id):
            return False, "❌ Se requiere VIP activo para reclamar la misión élite.\n\n💎 Compra VIP en el menú de Mi Cuenta.", 0
        
        mision = data["misiones_elite"][indice]
        recompensa = mision["recompensa"]
        mision_data["reclamada"] = True
        guardar_usuario_misiones(user_id, universo_id, usuario)
        
        try:
            from recursos import obtener_recursos_usuario, guardar_recursos_usuario
            recursos = obtener_recursos_usuario(user_id, universo_id)
            recursos["nxt20"] = recursos.get("nxt20", 0) + recompensa
            guardar_recursos_usuario(user_id, recursos, universo_id)
            logger.info(f"✅ Recompensa élite otorgada: {recompensa} NXT-20 a usuario {user_id} (VIP activo)")
        except Exception as e:
            logger.error(f"❌ Error otorgando recompensa élite: {e}")
            mision_data["reclamada"] = False
            guardar_usuario_misiones(user_id, universo_id, usuario)
            return False, f"❌ Error al otorgar la recompensa élite: {str(e)}", 0
        
        return True, f"👑 ¡Recompensa élite reclamada! +{recompensa} NXT-20\n\n💎 Gracias por ser VIP.", recompensa
    
    return False, "❌ Tipo de mision no valido.", 0

# ================= FUNCION AUXILIAR: FORMATO DE TIEMPO RESTANTE =================

def formatear_tiempo_restante(segundos: int) -> str:
    if segundos <= 0:
        return "🔄 ¡Ya disponible!"
    
    dias = segundos // 86400
    segundos %= 86400
    horas = segundos // 3600
    segundos %= 3600
    minutos = segundos // 60
    segundos %= 60
    
    partes = []
    if dias > 0:
        partes.append(f"{dias} día{'s' if dias > 1 else ''}")
    if horas > 0:
        partes.append(f"{horas} h")
    if minutos > 0 and dias == 0:
        partes.append(f"{minutos} min")
    if segundos > 0 and dias == 0 and horas == 0:
        partes.append(f"{segundos} s")
    
    return " ".join(partes) if partes else "🔄 ¡Ya disponible!"

# ================= FUNCION PARA CONSTRUIR EL MENU =================

async def construir_menu_misiones(update: Update, context: ContextTypes.DEFAULT_TYPE, edit: bool = True):
    """
    🔧 FIX: soporta tanto updates de callback_query como de message (comando /misiones).
    """
    # 🔧 FIX: detectar si venimos de callback o de mensaje
    if update.callback_query:
        query = update.callback_query
        user_id = query.from_user.id
    else:
        query = None
        if update.effective_user is None:
            logger.error("❌ Ni callback_query ni effective_user presentes en update")
            return
        user_id = update.effective_user.id
    
    usuario = obtener_username(user_id)
    universo_id = get_current_universo() or context.user_data.get('universo_id')
    
    if not universo_id:
        if query:
            await safe_answer(query)
            try:
                await query.edit_message_text("❌ No se pudo determinar el universo.")
            except BadRequest:
                if update.message:
                    await update.message.reply_text("❌ No se pudo determinar el universo.")
        elif update.message:
            await update.message.reply_text("❌ No se pudo determinar el universo.")
        return
    
    old_universo = get_current_universo()
    set_current_universo(universo_id)
    
    try:
        verificar_resets(universo_id)
        
        # ===== 🔥 VERIFICAR TODAS LAS MISIONES AUTOMÁTICAMENTE =====
        verificar_todas_misiones(user_id, universo_id)
        
        data = cargar_misiones(universo_id)
        
        if not data.get("misiones_elite"):
            reset_elite(universo_id)
            data = cargar_misiones(universo_id)
        
        usuario_data = obtener_usuario_misiones(user_id, universo_id)
        puntuacion = obtener_puntuacion_usuario(user_id, universo_id)
        nivel = calcular_nivel_dificultad(puntuacion)
        
        ahora = datetime.now()
        ultimo_reset_diario = datetime.fromisoformat(data.get("ultimo_reset_diario", ahora.isoformat()))
        proximo_reset_diario = ultimo_reset_diario + timedelta(seconds=86400)
        segundos_restantes_diario = max(0, (proximo_reset_diario - ahora).total_seconds())
        tiempo_diario = formatear_tiempo_restante(int(segundos_restantes_diario))
        
        ultimo_reset_semanal = datetime.fromisoformat(data.get("ultimo_reset_semanal", ahora.isoformat()))
        proximo_reset_semanal = ultimo_reset_semanal + timedelta(seconds=604800)
        segundos_restantes_semanal = max(0, (proximo_reset_semanal - ahora).total_seconds())
        tiempo_semanal = formatear_tiempo_restante(int(segundos_restantes_semanal))
        
        ultimo_reset_elite = datetime.fromisoformat(data.get("ultimo_reset_elite", ahora.isoformat()))
        proximo_reset_elite = ultimo_reset_elite + timedelta(seconds=DIAS_RESET_ELITE * 86400)
        segundos_restantes_elite = max(0, (proximo_reset_elite - ahora).total_seconds())
        tiempo_elite = formatear_tiempo_restante(int(segundos_restantes_elite))
        
        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"📋 <b>MISIONES</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"👤 {usuario}\n"
            f"🌌 Universo: {universo_id}\n"
            f"⭐ Nivel: {nivel['nombre']} ({nivel['multiplicador']}x dificultad)\n"
            f"🏆 Puntuacion: {abreviar_numero(puntuacion)}\n\n"
            f"🕐 <b>Próximo reinicio diario:</b> {tiempo_diario}\n"
            f"🕐 <b>Próximo reinicio semanal:</b> {tiempo_semanal}\n"
            f"🕐 <b>Próximo reinicio élite:</b> {tiempo_elite}\n\n"
        )
        
        # ===== MISIONES DIARIAS (mostrar solo 4 visibles) =====
        misiones_diarias = data.get("misiones_diarias", [])
        progreso_diario = usuario_data.get("progreso_diario", 0)
        
        mensaje += f"📅 <b>MISIONES DIARIAS ({VISIBLES_DIARIAS} visibles)</b>\n"
        mensaje += "━━━━━━━━━━━━━━━━━━━━\n"
        
        if progreso_diario >= len(misiones_diarias):
            mensaje += "✅ <b>Todas las misiones diarias completadas</b>\n\n"
        else:
            fin = min(progreso_diario + VISIBLES_DIARIAS, len(misiones_diarias))
            for idx in range(progreso_diario, fin):
                i = idx
                mision = misiones_diarias[i]
                if i >= len(usuario_data["misiones_diarias"]):
                    while len(usuario_data["misiones_diarias"]) <= i:
                        usuario_data["misiones_diarias"].append({"completada": False, "reclamada": False})
                estado = usuario_data["misiones_diarias"][i]
                if estado["reclamada"]:
                    estado_icono = "✅"
                    estado_texto = "RECLAMADA"
                elif estado["completada"]:
                    estado_icono = "🟢"
                    estado_texto = "COMPLETADA"
                else:
                    estado_icono = "⬜"
                    estado_texto = "EN PROGRESO"
                
                categoria = mision.get("categoria", "").capitalize()
                mensaje += f"{idx - progreso_diario + 1}. {mision['nombre']}\n"
                mensaje += f"   📝 {mision['descripcion']}\n"
                mensaje += f"   🎁 Recompensa: +{mision['recompensa']} NXT-20\n"
                mensaje += f"   📊 Estado: {estado_icono} {estado_texto}\n"
                mensaje += f"   🏷️ {categoria} | {mision.get('nivel_dificultad', 'Normal')}\n\n"
        
        # ===== MISIONES SEMANALES (mostrar solo 2 visibles) =====
        misiones_semanales = data.get("misiones_semanales", [])
        progreso_semanal = usuario_data.get("progreso_semanal", 0)
        
        mensaje += f"📆 <b>MISIONES SEMANALES ({VISIBLES_SEMANALES} visibles)</b>\n"
        mensaje += "━━━━━━━━━━━━━━━━━━━━\n"
        
        if progreso_semanal >= len(misiones_semanales):
            mensaje += "✅ <b>Todas las misiones semanales completadas</b>\n\n"
        else:
            fin = min(progreso_semanal + VISIBLES_SEMANALES, len(misiones_semanales))
            for idx in range(progreso_semanal, fin):
                i = idx
                mision = misiones_semanales[i]
                if i >= len(usuario_data["misiones_semanales"]):
                    while len(usuario_data["misiones_semanales"]) <= i:
                        usuario_data["misiones_semanales"].append({"completada": False, "reclamada": False})
                estado = usuario_data["misiones_semanales"][i]
                if estado["reclamada"]:
                    estado_icono = "✅"
                    estado_texto = "RECLAMADA"
                elif estado["completada"]:
                    estado_icono = "🟢"
                    estado_texto = "COMPLETADA"
                else:
                    estado_icono = "⬜"
                    estado_texto = "EN PROGRESO"
                
                categoria = mision.get("categoria", "").capitalize()
                mensaje += f"⭐ {mision['nombre']}\n"
                mensaje += f"   📝 {mision['descripcion']}\n"
                mensaje += f"   🎁 Recompensa: +{mision['recompensa']} NXT-20\n"
                mensaje += f"   📊 Estado: {estado_icono} {estado_texto}\n"
                mensaje += f"   🏷️ {categoria} | {mision.get('nivel_dificultad', 'Normal')}\n\n"
        
        # ===== MISIONES ÉLITE (mostrar solo 1 visible) =====
        misiones_elite = data.get("misiones_elite", [])
        progreso_elite = usuario_data.get("progreso_elite", 0)
        
        mensaje += f"👑 <b>MISIONES ÉLITE ({VISIBLES_ELITE} visible)</b> (15 días)\n"
        mensaje += "━━━━━━━━━━━━━━━━━━━━\n"
        
        if progreso_elite >= len(misiones_elite):
            mensaje += "✅ <b>Todas las misiones élite completadas</b>\n\n"
        else:
            fin = min(progreso_elite + VISIBLES_ELITE, len(misiones_elite))
            for idx in range(progreso_elite, fin):
                i = idx
                mision = misiones_elite[i]
                if i >= len(usuario_data["misiones_elite"]):
                    while len(usuario_data["misiones_elite"]) <= i:
                        usuario_data["misiones_elite"].append({"completada": False, "reclamada": False})
                estado = usuario_data["misiones_elite"][i]
                if estado["reclamada"]:
                    estado_icono = "✅"
                    estado_texto = "RECLAMADA"
                elif estado["completada"]:
                    estado_icono = "🟢"
                    estado_texto = "COMPLETADA"
                else:
                    estado_icono = "⬜"
                    estado_texto = "EN PROGRESO"
                
                vip_activo = es_vip_activo(user_id, universo_id)
                if not vip_activo:
                    requisito_texto = "🔒 Requiere VIP activo"
                elif estado["completada"]:
                    requisito_texto = "✅ VIP activo"
                else:
                    requisito_texto = "✅ VIP activo (completa la misión)"
                
                mensaje += f"👑 {mision['nombre']}\n"
                mensaje += f"   📝 {mision['descripcion']}\n"
                mensaje += f"   🎁 Recompensa: +{mision['recompensa']} NXT-20\n"
                mensaje += f"   📊 Estado: {estado_icono} {estado_texto}\n"
                mensaje += f"   🔹 Requisito: {requisito_texto}\n"
                mensaje += f"   🏷️ {mision.get('categoria', 'Especial')}\n\n"
        
        mensaje += f"🌀 ──────────────── 🌀"
        
        # ===== TECLADO (botones para reclamar y donar) =====
        keyboard = []
        
        # Diarias visibles
        if progreso_diario < len(misiones_diarias):
            fin = min(progreso_diario + VISIBLES_DIARIAS, len(misiones_diarias))
            for idx in range(progreso_diario, fin):
                i = idx
                estado = usuario_data["misiones_diarias"][i]
                mision = misiones_diarias[i]
                # Botón de reclamar si está completada y no reclamada
                if estado["completada"] and not estado["reclamada"]:
                    keyboard.append([InlineKeyboardButton(f"🎁 RECLAMAR DIARIA {idx - progreso_diario + 1}", callback_data=f"mision_reclamar_diaria_{i}")])
                # Botón de donar si la misión es de tipo donación y no está completada
                elif not estado["completada"] and mision.get("tipo_id") == "donaciones_universo":
                    keyboard.append([InlineKeyboardButton("🤝 DONAR AL UNIVERSO", callback_data=f"mision_donar_universo_{i}")])
        
        # Semanales visibles
        if progreso_semanal < len(misiones_semanales):
            fin = min(progreso_semanal + VISIBLES_SEMANALES, len(misiones_semanales))
            for idx in range(progreso_semanal, fin):
                i = idx
                estado = usuario_data["misiones_semanales"][i]
                if estado["completada"] and not estado["reclamada"]:
                    keyboard.append([InlineKeyboardButton(f"🎁 RECLAMAR SEMANAL {idx - progreso_semanal + 1}", callback_data=f"mision_reclamar_semanal_{i}")])
        
        # Élite visibles
        if progreso_elite < len(misiones_elite):
            fin = min(progreso_elite + VISIBLES_ELITE, len(misiones_elite))
            for idx in range(progreso_elite, fin):
                i = idx
                estado = usuario_data["misiones_elite"][i]
                if estado["completada"] and not estado["reclamada"]:
                    if es_vip_activo(user_id, universo_id):
                        keyboard.append([InlineKeyboardButton(f"👑 RECLAMAR ÉLITE {idx - progreso_elite + 1}", callback_data=f"mision_reclamar_elite_{i}")])
                    else:
                        keyboard.append([InlineKeyboardButton(f"🔒 ÉLITE {idx - progreso_elite + 1} (requiere VIP)", callback_data="noop")])
        
        keyboard.append([
            InlineKeyboardButton("🔄 ACTUALIZAR", callback_data="menu_misiones_diarias"),
            InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal")
        ])
        
        # ===== ENVÍO DEL MENÚ =====
        # 🔧 FIX: manejo de los 3 casos (callback+edit, callback+nuevo, mensaje)
        try:
            if query is None:
                # Viene de /misiones (mensaje), enviamos como nuevo mensaje con foto
                await enviar_menu_con_foto(
                    update,
                    mensaje,
                    keyboard,
                    "HTML",
                    imagen="themas/misiones.jpg"
                )
            elif edit:
                # Viene de callback y queremos editar
                await enviar_menu_con_foto(
                    update,
                    mensaje,
                    keyboard,
                    "HTML",
                    imagen="themas/misiones.jpg"
                )
            else:
                # Viene de callback y queremos nuevo mensaje
                await query.message.reply_text(
                    text=mensaje,
                    reply_markup=InlineKeyboardMarkup(keyboard),
                    parse_mode="HTML"
                )
        except BadRequest as e:
            if "Message is not modified" in str(e):
                logger.debug("ℹ️ Mensaje sin cambios, no se editó.")
            else:
                logger.error(f"❌ Error editando mensaje: {e}")
                raise
    finally:
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()

# ================= 🆕 FLUJO DE DONACIÓN AL UNIVERSO =================

async def iniciar_donacion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Inicia el proceso de donación para la misión 'donaciones_universo'.
    Muestra opciones de cantidad a donar.
    """
    query = update.callback_query
    await safe_answer(query)
    
    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id')
    if not universo_id:
        try:
            await query.edit_message_text("❌ No se pudo determinar el universo.")
        except BadRequest:
            pass
        return
    
    # Extraer el índice de la misión
    try:
        indice = int(query.data.split("_")[3])
    except (IndexError, ValueError):
        try:
            await query.edit_message_text("❌ Datos inválidos.")
        except BadRequest:
            pass
        return
    
    # Guardar el índice en el contexto
    context.user_data['donacion_indice'] = indice
    context.user_data['donacion_universo_id'] = universo_id
    
    # Mostrar opciones de cantidad a donar (con imagen)
    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"🤝 <b>DONAR AL UNIVERSO</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"Selecciona la cantidad de recursos que deseas donar:\n"
        f"(La donación cuenta para tu misión actual)\n\n"
        f"💡 Puedes donar Metal, Cristal o Deuterio.\n"
        f"La cantidad que elijas se sumará a tu progreso."
    )
    
    keyboard = [
        [InlineKeyboardButton("🔩 100 Metal", callback_data="donar_metal_100"),
         InlineKeyboardButton("💎 100 Cristal", callback_data="donar_cristal_100"),
         InlineKeyboardButton("🧪 100 Deuterio", callback_data="donar_deuterio_100")],
        [InlineKeyboardButton("🔩 500 Metal", callback_data="donar_metal_500"),
         InlineKeyboardButton("💎 500 Cristal", callback_data="donar_cristal_500"),
         InlineKeyboardButton("🧪 500 Deuterio", callback_data="donar_deuterio_500")],
        [InlineKeyboardButton("🔩 1000 Metal", callback_data="donar_metal_1000"),
         InlineKeyboardButton("💎 1000 Cristal", callback_data="donar_cristal_1000"),
         InlineKeyboardButton("🧪 1000 Deuterio", callback_data="donar_deuterio_1000")],
        [InlineKeyboardButton("🔩 5000 Metal", callback_data="donar_metal_5000"),
         InlineKeyboardButton("💎 5000 Cristal", callback_data="donar_cristal_5000"),
         InlineKeyboardButton("🧪 5000 Deuterio", callback_data="donar_deuterio_5000")],
        [InlineKeyboardButton("✏️ OTRA CANTIDAD", callback_data="donar_otra_cantidad")],
        [InlineKeyboardButton("❌ CANCELAR", callback_data="menu_misiones_diarias")]
    ]
    
    # Menú con imagen de donación
    await enviar_menu_con_foto(
        update,
        mensaje,
        keyboard,
        "HTML",
        imagen="themas/misiones_donacion.jpg"
    )
    
    context.user_data['donacion_estado'] = 'seleccionando'

async def iniciar_donacion_otra_cantidad(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    🔧 FIX: Entry point del ConversationHandler para la opción "otra cantidad".
    Pide al usuario que escriba la cantidad a donar.
    """
    query = update.callback_query
    await safe_answer(query)
    
    try:
        await query.edit_message_text(
            f"🌀 ──────────────── 🌀\n"
            f"✏️ <b>OTRA CANTIDAD</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"Escribe la cantidad de <b>recursos</b> que deseas donar.\n"
            f"(Se restará de Metal, Cristal y Deuterio por igual)\n\n"
            f"Ejemplo: 750\n\n"
            f"Escribe /cancelar para cancelar.",
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("❌ CANCELAR", callback_data="menu_misiones_diarias")
            ]])
        )
    except BadRequest as e:
        logger.warning(f"⚠️ No se pudo editar mensaje en iniciar_donacion_otra_cantidad: {e}")
    
    return ESPERANDO_CANTIDAD_DONACION

async def procesar_donacion_seleccion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Procesa la selección de cantidad y recurso a donar desde botones predefinidos.
    🔧 FIX: ya no maneja "donar_otra_cantidad" (eso lo hace el ConversationHandler).
    """
    query = update.callback_query
    await safe_answer(query)
    
    data = query.data
    
    # Parsear el callback: donar_<recurso>_<cantidad>
    try:
        parts = data.split("_")
        if len(parts) < 3:
            raise ValueError("formato inválido")
        _, recurso, cantidad_str = parts[0], parts[1], parts[2]
        cantidad = int(cantidad_str)
    except (ValueError, IndexError):
        try:
            await query.edit_message_text("❌ Datos inválidos.")
        except BadRequest:
            pass
        return
    
    # Ejecutar la donación
    await ejecutar_donacion(update, context, recurso, cantidad)

async def ejecutar_donacion(update: Update, context: ContextTypes.DEFAULT_TYPE, recurso: str = None, cantidad: int = None):
    """
    Ejecuta la donación: resta recursos al jugador y actualiza el contador de donaciones.
    🔧 FIX: maneja tanto updates de callback_query como de mensaje para responder
    correctamente (antes usaba update.message.reply_text siempre → crash en callback).
    """
    # 🔧 FIX: helper para obtener el "message" correcto
    if update.callback_query:
        message = update.callback_query.message
        user_id = update.callback_query.from_user.id
    else:
        message = update.message
        user_id = update.effective_user.id
    
    universo_id = context.user_data.get('donacion_universo_id', get_current_universo())
    indice = context.user_data.get('donacion_indice')
    if indice is None:
        if message:
            await message.reply_text("❌ No se encontró la misión a completar.")
        return ConversationHandler.END
    
    # Obtener los recursos del jugador (en el planeta)
    from recursos import obtener_recursos_usuario, guardar_recursos_usuario
    recursos = obtener_recursos_usuario(user_id, universo_id)
    
    if recurso is not None and cantidad is not None:
        # Donación de un solo tipo de recurso
        if recurso not in ['metal', 'cristal', 'deuterio']:
            if message:
                await message.reply_text("❌ Recurso no válido.")
            return ConversationHandler.END
        
        if recursos.get(recurso, 0) < cantidad:
            if message:
                await message.reply_text(f"❌ No tienes suficiente {recurso} para donar.")
            return ConversationHandler.END
        
        # Restar el recurso
        recursos[recurso] = recursos.get(recurso, 0) - cantidad
        guardar_recursos_usuario(user_id, recursos, universo_id)
        
        # Actualizar el contador de donaciones
        actualizar_progreso_por_accion(user_id, "donaciones_universo", cantidad, universo_id)
        
        mensaje = f"✅ Has donado {cantidad} de {recurso.capitalize()} al Universo.\n\n¡Sigue así!"
        
    else:
        # Sin recurso/cantidad → no debería pasar aquí (lo maneja el ConversationHandler)
        if message:
            await message.reply_text("❌ Función en desarrollo. Usa los botones de cantidad predefinidos.")
        return ConversationHandler.END
    
    # Verificar si la misión se completó
    usuario_data = obtener_usuario_misiones(user_id, universo_id)
    data = cargar_misiones(universo_id)
    misiones_diarias = data.get("misiones_diarias", [])
    if 0 <= indice < len(misiones_diarias):
        mision = misiones_diarias[indice]
        verificar_func = obtener_funcion_verificacion(mision["tipo_id"], es_semanal=False)
        if verificar_func and verificar_func(usuario_data, mision["objetivo"]):
            # Marcar como completada
            if indice < len(usuario_data["misiones_diarias"]):
                usuario_data["misiones_diarias"][indice]["completada"] = True
                guardar_usuario_misiones(user_id, universo_id, usuario_data)
                mensaje += "\n\n🎉 ¡Has completado la misión de donación! Reclama tu recompensa."
    
    # Mostrar mensaje final y actualizar menú
    keyboard = [[InlineKeyboardButton("📋 VER MISIONES", callback_data="menu_misiones_diarias")]]
    if update.callback_query:
        # Si es callback, usar imagen
        await enviar_menu_con_foto(
            update,
            mensaje,
            keyboard,
            "HTML",
            imagen="themas/misiones_donacion.jpg"
        )
    elif message:
        await message.reply_text(
            text=mensaje,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="HTML"
        )
    
    # Limpiar contexto
    context.user_data.pop('donacion_indice', None)
    context.user_data.pop('donacion_universo_id', None)
    context.user_data.pop('donacion_estado', None)
    
    return ConversationHandler.END

async def recibir_cantidad_donacion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Recibe la cantidad escrita por el usuario para la donación (cuando elige "otra cantidad").
    🔧 FIX: funciona como parte del ConversationHandler.
    """
    try:
        cantidad = int(update.message.text.strip())
    except ValueError:
        await update.message.reply_text("❌ Por favor, ingresa un número válido.")
        return ESPERANDO_CANTIDAD_DONACION
    
    if cantidad <= 0:
        await update.message.reply_text("❌ La cantidad debe ser mayor a 0.")
        return ESPERANDO_CANTIDAD_DONACION
    
    # Verificar que tenga al menos esa cantidad sumando metal+cristal+deuterio
    user_id = update.effective_user.id
    universo_id = context.user_data.get('donacion_universo_id', get_current_universo())
    from recursos import obtener_recursos_usuario
    recursos = obtener_recursos_usuario(user_id, universo_id)
    total_recursos = recursos.get('metal', 0) + recursos.get('cristal', 0) + recursos.get('deuterio', 0)
    
    if total_recursos < cantidad:
        await update.message.reply_text(f"❌ No tienes suficientes recursos. Tienes {abreviar_numero(total_recursos)} en total.")
        return ESPERANDO_CANTIDAD_DONACION
    
    # Proporcionalmente restar de cada recurso
    metal_actual = recursos.get('metal', 0)
    cristal_actual = recursos.get('cristal', 0)
    deuterio_actual = recursos.get('deuterio', 0)
    total = metal_actual + cristal_actual + deuterio_actual
    if total == 0:
        await update.message.reply_text("❌ No tienes recursos para donar.")
        return ConversationHandler.END
    
    # Calcular cantidades a restar proporcionalmente
    metal_donar = int(cantidad * (metal_actual / total))
    cristal_donar = int(cantidad * (cristal_actual / total))
    deuterio_donar = cantidad - metal_donar - cristal_donar  # el resto para deuterio
    
    # Ajustar para no exceder
    if metal_donar > metal_actual: metal_donar = metal_actual
    if cristal_donar > cristal_actual: cristal_donar = cristal_actual
    if deuterio_donar > deuterio_actual: deuterio_donar = deuterio_actual
    
    # Restar los recursos
    from recursos import guardar_recursos_usuario
    recursos['metal'] = metal_actual - metal_donar
    recursos['cristal'] = cristal_actual - cristal_donar
    recursos['deuterio'] = deuterio_actual - deuterio_donar
    guardar_recursos_usuario(user_id, recursos, universo_id)
    
    # Actualizar contador de donaciones
    actualizar_progreso_por_accion(user_id, "donaciones_universo", cantidad, universo_id)
    
    # Verificar si se completó la misión
    indice = context.user_data.get('donacion_indice')
    if indice is not None:
        usuario_data = obtener_usuario_misiones(user_id, universo_id)
        data = cargar_misiones(universo_id)
        misiones_diarias = data.get("misiones_diarias", [])
        if 0 <= indice < len(misiones_diarias):
            mision = misiones_diarias[indice]
            verificar_func = obtener_funcion_verificacion(mision["tipo_id"], es_semanal=False)
            if verificar_func and verificar_func(usuario_data, mision["objetivo"]):
                if indice < len(usuario_data["misiones_diarias"]):
                    usuario_data["misiones_diarias"][indice]["completada"] = True
                    guardar_usuario_misiones(user_id, universo_id, usuario_data)
                    await update.message.reply_text("🎉 ¡Has completado la misión de donación! Reclama tu recompensa.")
    
    keyboard = [[InlineKeyboardButton("📋 VER MISIONES", callback_data="menu_misiones_diarias")]]
    await update.message.reply_text(
        f"✅ Has donado {metal_donar} Metal, {cristal_donar} Cristal y {deuterio_donar} Deuterio (total {cantidad}) al Universo.",
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="HTML"
    )
    
    # Limpiar contexto
    context.user_data.pop('donacion_indice', None)
    context.user_data.pop('donacion_universo_id', None)
    context.user_data.pop('donacion_estado', None)
    
    return ConversationHandler.END

async def cancelar_donacion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    🔧 FIX: Fallback del ConversationHandler de donación para cancelar con /cancelar.
    """
    if update.callback_query:
        await safe_answer(update.callback_query)
        try:
            await update.callback_query.edit_message_text("❌ Donación cancelada.")
        except BadRequest:
            pass
    elif update.message:
        await update.message.reply_text("❌ Donación cancelada.")
    
    context.user_data.pop('donacion_indice', None)
    context.user_data.pop('donacion_universo_id', None)
    context.user_data.pop('donacion_estado', None)
    return ConversationHandler.END

# ================= HANDLERS DE TELEGRAM =================

@requiere_login
async def menu_misiones_diarias(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # 🔧 FIX: solo responder query si existe (soporta comandos)
    if update.callback_query:
        await safe_answer(update.callback_query)
    await construir_menu_misiones(update, context, edit=True)

@requiere_login
async def reclamar_mision_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    # 🔧 FIX: NO responder la query aquí, se responde UNA sola vez al final
    
    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id')
    
    if not universo_id:
        await safe_answer(query, "❌ No se pudo determinar el universo.", show_alert=True)
        return
    
    data = query.data
    logger.info(f"📥 Reclamando misión: {data}")
    
    if data.startswith("mision_reclamar_diaria_"):
        try:
            indice = int(data.split("_")[3])
        except (IndexError, ValueError):
            await safe_answer(query, "❌ Datos de misión inválidos.", show_alert=True)
            return
        exito, mensaje, recompensa = reclamar_recompensa(user_id, universo_id, "diaria", indice)
    
    elif data.startswith("mision_reclamar_semanal_"):
        try:
            indice = int(data.split("_")[3])
        except (IndexError, ValueError):
            await safe_answer(query, "❌ Datos de misión inválidos.", show_alert=True)
            return
        exito, mensaje, recompensa = reclamar_recompensa(user_id, universo_id, "semanal", indice)
    
    elif data.startswith("mision_reclamar_elite_"):
        try:
            indice = int(data.split("_")[3])
        except (IndexError, ValueError):
            await safe_answer(query, "❌ Datos de misión inválidos.", show_alert=True)
            return
        exito, mensaje, recompensa = reclamar_recompensa(user_id, universo_id, "elite", indice)
    
    else:
        await safe_answer(query, "❌ Opcion no valida.", show_alert=True)
        return
    
    if exito:
        # 🔧 FIX: actualizar menú y luego responder la query UNA vez con show_alert
        await construir_menu_misiones(update, context, edit=True)
        await safe_answer(query, f"🎉 {mensaje}", show_alert=True)
    else:
        # Mensaje de error con botón para volver (tiene imagen)
        keyboard = [[InlineKeyboardButton("📋 VER MISIONES", callback_data="menu_misiones_diarias")]]
        try:
            await enviar_menu_con_foto(
                update,
                f"❌ {mensaje}",
                keyboard,
                "HTML",
                imagen="themas/misiones.jpg"
            )
        except BadRequest as e:
            logger.error(f"❌ Error mostrando mensaje de error: {e}")
        await safe_answer(query, f"❌ {mensaje}", show_alert=True)

# ================= COMANDO /MISIONES =================

async def comando_misiones(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    🔧 FIX: ya no usa FakeQuery roto. Llama directamente a construir_menu_misiones
    que ahora soporta updates sin callback_query.
    """
    user_id = update.effective_user.id
    sesion = obtener_sesion(user_id)
    if not sesion:
        await update.message.reply_text("❌ Debes iniciar sesion primero. Usa /start.")
        return
    
    # Guardar universo_id en context por si acaso
    universo_id = get_current_universo()
    if universo_id:
        context.user_data['universo_id'] = universo_id
    
    await construir_menu_misiones(update, context, edit=False)

# ================= INTEGRACION CON OTROS MODULOS =================

def actualizar_progreso_por_accion(user_id: int, accion: str, cantidad: int = 1, universo_id: int = None, **kwargs):
    if universo_id is None:
        universo_id = get_current_universo()
    if not universo_id:
        return
    actualizar_progreso_usuario(user_id, accion, cantidad, universo_id, **kwargs)

# ================= CALLBACK HANDLER =================

async def misiones_diarias_callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    data = query.data
    
    logger.info(f"📥 misiones_diarias_callback_handler: {data}")
    
    if data == "menu_misiones_diarias":
        await menu_misiones_diarias(update, context)
    elif data.startswith("mision_reclamar_"):
        await reclamar_mision_handler(update, context)
    elif data.startswith("mision_donar_universo_"):
        await iniciar_donacion(update, context)
    elif data.startswith("donar_"):
        # 🔧 FIX: "donar_otra_cantidad" lo maneja el ConversationHandler (registrado primero).
        # Cualquier otro donar_<recurso>_<cantidad> llega aquí.
        await procesar_donacion_seleccion(update, context)
    else:
        await safe_answer(query, "Opcion no valida", show_alert=True)

# ================= CONVERSATION HANDLER (donación otra cantidad) =================

def obtener_conversacion_donacion():
    """
    🔧 FIX: ConversationHandler para el flujo de "otra cantidad".
    - Entry point: click en botón "donar_otra_cantidad"
    - Estado ESPERANDO_CANTIDAD_DONACION: el usuario escribe un número
    - Fallbacks: /cancelar o click en "menu_misiones_diarias"
    """
    return ConversationHandler(
        entry_points=[
            CallbackQueryHandler(
                iniciar_donacion_otra_cantidad,
                pattern="^donar_otra_cantidad$"
            )
        ],
        states={
            ESPERANDO_CANTIDAD_DONACION: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_cantidad_donacion)
            ]
        },
        fallbacks=[
            CommandHandler("cancelar", cancelar_donacion),
            CallbackQueryHandler(menu_misiones_diarias, pattern="^menu_misiones_diarias$"),
        ],
        per_message=False,
        allow_reentry=True,
    )

# ================= FUNCION DE REGISTRO PARA ULTIMATEXNOVA =================

def registrar_handlers_misiones():
    """
    🔧 FIX: registra el ConversationHandler ANTES que el CallbackQueryHandler general
    para que "donar_otra_cantidad" sea capturado por el ConversationHandler.
    """
    return [
        CommandHandler("misiones", comando_misiones),
        # ConversationHandler de donación (debe ir ANTES del CallbackQueryHandler general)
        obtener_conversacion_donacion(),
        # Handler general para callbacks de misiones
        CallbackQueryHandler(
            misiones_diarias_callback_handler,
            pattern="^(menu_misiones_diarias|mision_reclamar_|mision_donar_universo_|donar_(?!otra_cantidad))"
        ),
    ]

# ================= EXPORTAR =================

__all__ = [
    'menu_misiones_diarias',
    'misiones_diarias_callback_handler',
    'actualizar_progreso_por_accion',
    'comando_misiones',
    'registrar_handlers_misiones',
    'verificar_todas_misiones',
    'safe_answer',
]
