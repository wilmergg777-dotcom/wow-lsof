#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
🎰 SISTEMA DE RIFAS - ULTIMATE XNOVA v2.0.4
✅ Múltiples rifas activas simultáneas
✅ Duración de 7 días disponible
✅ Flujo de creación con finalización directa tras agregar premio
✅ Notificaciones automáticas con manejo de errores
✅ Corrección: manejo de callback rifa_actualizar sin ID
✅ Código completo sin omisiones
📸 TODOS LOS MENÚS CON IMAGEN (rifas.jpg)
🔧 SEPARADORES UNIFICADOS (20 caracteres)
🔒 FIX: safe_answer envuelve query.answer() para evitar crash por "Query is too old"
🔒 FIX: edit_message_text sobre mensajes con foto → enviar_menu_con_foto
🔒 FIX: quitar await de cancelar_rifa_db / finalizar_rifa_db / archivar_rifa_db (son sync)
🔒 FIX: reordenado elif admin_rifa_cancelar_confirmar_ antes que admin_rifa_cancelar_
🔒 FIX: índices de split corregidos en admin_rifa_cancelar ([3]) y admin_rifa_cancelar_confirmar ([4])
🔒 FIX: datetime.strptime envuelto en try/except
"""

import os
import sqlite3
import random
import logging
from datetime import datetime, timedelta
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ContextTypes, ConversationHandler, CallbackQueryHandler,
    MessageHandler, filters, CommandHandler
)
from telegram.error import BadRequest, TelegramError

from log_config import setup_module_logger
logger = setup_module_logger(__name__)

from auth_system import obtener_username, es_admin_global, requiere_login, requiere_admin, enviar_menu_con_foto
from database import set_current_universo, get_current_universo, clear_current_universo
from utils import abreviar_numero, formatear_tiempo

# ========== NOTIFICACIONES ==========
try:
    from notificaciones_config import enviar_notificacion
except ImportError:
    async def enviar_notificacion(tipo, mensaje, bot, parse_mode="HTML"):
        logger.warning(f"⚠️ Notificación no enviada: {tipo}")

# ========== RECURSOS/FLOTA/DEFENSAS ==========
try:
    from recursos import obtener_recursos_usuario, guardar_recursos_usuario
    from flota import CONFIG_NAVES, obtener_flota, guardar_flota
    from defensa import CONFIG_DEFENSAS, obtener_defensas, guardar_defensas
except ImportError as e:
    logger.error(f"❌ Error importando recursos/flota/defensa: {e}")
    def obtener_recursos_usuario(user_id, universo_id): return {}
    def guardar_recursos_usuario(user_id, data, universo_id): return True
    CONFIG_NAVES = {}
    CONFIG_DEFENSAS = {}
    def obtener_flota(user_id, universo_id): return {}
    def guardar_flota(user_id, data, universo_id): return True
    def obtener_defensas(user_id, universo_id): return {}
    def guardar_defensas(user_id, data, universo_id): return True

# ========== 🔥 BANCO ==========
try:
    from banco_principal import sumar_al_fondo_banco
    BANCO_DISPONIBLE = True
except ImportError:
    BANCO_DISPONIBLE = False
    def sumar_al_fondo_banco(cantidad, universo_id):
        logger.warning(f"⚠️ Banco no disponible, no se pudo sumar {cantidad} NXT-20 al fondo")
        return False

# ========== LUNA ==========
try:
    from luna import (
        obtener_luna_por_id,
        obtener_lunas_usuario,
        obtener_recursos_luna,
        guardar_recursos_luna,
        obtener_flota_luna,
        guardar_flota_luna,
        obtener_defensas_luna,
        guardar_defensas_luna
    )
    LUNA_DISPONIBLE = True
except ImportError:
    LUNA_DISPONIBLE = False

# ========== CONFIGURACIÓN DE RECURSOS PARA PREMIOS ==========
RECURSOS_CONFIG = {
    'metal': {'nombre': 'Metal', 'icono': '🔩'},
    'cristal': {'nombre': 'Cristal', 'icono': '💎'},
    'deuterio': {'nombre': 'Deuterio', 'icono': '🧪'},
    'materia_oscura': {'nombre': 'Materia Oscura', 'icono': '🌑'},
    'nxt20': {'nombre': 'NXT-20', 'icono': '🪙'}
}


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
            logger.warning("⚠️ [rifas] Query expirado, ignorando answer()")
            return False
        elif "already answered" in s.lower() or "query is already" in s.lower():
            logger.debug("ℹ️ [rifas] Query ya respondido, ignorando answer()")
            return False
        else:
            logger.error(f"❌ [rifas] Error al responder query: {e}")
            return False
    except Exception as e:
        logger.error(f"❌ [rifas] Error inesperado al responder query: {e}")
        return False


# ================= CONSTANTES =================
DATA_DIR = "data"
RIFAS_DB = "rifas.db"
CANTIDAD_GANADORES = 3

def get_rifas_db_path(universo_id: int = None) -> str:
    if universo_id is None:
        universo_id = get_current_universo()
    universo_dir = os.path.join(DATA_DIR, "universos", f"universo_{universo_id}", "data")
    os.makedirs(universo_dir, exist_ok=True)
    return os.path.join(universo_dir, RIFAS_DB)

# Estados para ConversationHandler
(
    ADMIN_RIFA_NOMBRE,
    ADMIN_RIFA_DESCRIPCION,
    ADMIN_RIFA_TIPO_PAGO,
    ADMIN_RIFA_COSTO,
    ADMIN_RIFA_DURACION,
    ADMIN_RIFA_PREMIOS,
    ADMIN_RIFA_PREMIO_TIPO,
    ADMIN_RIFA_PREMIO_ITEM,
    ADMIN_RIFA_PREMIO_CANTIDAD,
    ADMIN_RIFA_CONFIRMAR,
    ADMIN_RIFA_AGREGAR_PREMIO,
) = range(30, 41)

TIPOS_PAGO = ['metal', 'cristal', 'deuterio', 'materia_oscura', 'nxt20']
ICONOS_PAGO = {'metal': '🔩', 'cristal': '💎', 'deuterio': '🧪', 'materia_oscura': '🌑', 'nxt20': '🪙'}
NOMBRES_PAGO = {'metal': 'Metal', 'cristal': 'Cristal', 'deuterio': 'Deuterio', 'materia_oscura': 'Materia Oscura', 'nxt20': 'NXT-20'}

TIPOS_PREMIO = ['recurso', 'nave', 'defensa', 'materia_oscura', 'nxt20']
ICONOS_PREMIO = {'recurso': '📦', 'nave': '🚀', 'defensa': '🛡️', 'materia_oscura': '🌑', 'nxt20': '🪙'}
NOMBRES_PREMIO = {'recurso': 'Recursos', 'nave': 'Naves', 'defensa': 'Defensas', 'materia_oscura': 'Materia Oscura', 'nxt20': 'NXT-20'}

# ================= BASE DE DATOS =================

def get_db_connection(universo_id: int = None):
    return sqlite3.connect(get_rifas_db_path(universo_id))

def crear_tablas_rifas(universo_id: int = None):
    conn = get_db_connection(universo_id)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS rifas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            descripcion TEXT,
            estado TEXT DEFAULT 'activa',
            tipo_pago TEXT NOT NULL,
            costo_ticket INTEGER NOT NULL,
            duracion_horas INTEGER NOT NULL,
            fecha_inicio TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            fecha_fin TIMESTAMP,
            creador_id INTEGER NOT NULL,
            creador_username TEXT NOT NULL,
            total_participantes INTEGER DEFAULT 0,
            ganadores_count INTEGER DEFAULT 0,
            premios_entregados INTEGER DEFAULT 0
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS premios_rifa (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            rifa_id INTEGER NOT NULL,
            tipo TEXT NOT NULL,
            item_name TEXT NOT NULL,
            cantidad INTEGER NOT NULL,
            FOREIGN KEY (rifa_id) REFERENCES rifas(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tickets_rifa (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            rifa_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            username TEXT NOT NULL,
            fecha_compra TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(rifa_id, user_id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ganadores_rifa (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            rifa_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            username TEXT NOT NULL,
            premio_tipo TEXT NOT NULL,
            premio_item TEXT NOT NULL,
            premio_cantidad INTEGER NOT NULL,
            fecha_entrega TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS rifas_historial (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            rifa_id INTEGER NOT NULL,
            nombre TEXT NOT NULL,
            descripcion TEXT,
            fecha_inicio TIMESTAMP,
            fecha_fin TIMESTAMP,
            total_participantes INTEGER,
            ganadores_count INTEGER,
            tipo_pago TEXT,
            costo_ticket INTEGER,
            fecha_archivo TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()
    logger.info(f"✅ Tablas de rifas creadas/actualizadas para universo {universo_id}")

# ================= FUNCIONES DE RIFA =================

def obtener_rifas_activas(universo_id: int = None) -> list:
    """Devuelve todas las rifas activas (estado='activa' y fecha_fin > ahora)."""
    conn = get_db_connection(universo_id)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, nombre, descripcion, tipo_pago, costo_ticket,
               duracion_horas, fecha_inicio, fecha_fin, creador_id, creador_username,
               total_participantes, ganadores_count, premios_entregados, estado
        FROM rifas
        WHERE estado = 'activa' AND fecha_fin > datetime('now')
        ORDER BY fecha_inicio DESC
    """)
    rifas = cursor.fetchall()
    conn.close()
    return [{
        'id': r[0],
        'nombre': r[1],
        'descripcion': r[2],
        'tipo_pago': r[3],
        'costo_ticket': r[4],
        'duracion_horas': r[5],
        'fecha_inicio': r[6],
        'fecha_fin': r[7],
        'creador_id': r[8],
        'creador_username': r[9],
        'total_participantes': r[10],
        'ganadores_count': r[11],
        'premios_entregados': r[12],
        'estado': r[13]
    } for r in rifas]

def obtener_rifa_por_id(rifa_id: int, universo_id: int = None) -> dict:
    """Obtiene una rifa por su ID, independientemente del estado."""
    conn = get_db_connection(universo_id)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, nombre, descripcion, tipo_pago, costo_ticket,
               duracion_horas, fecha_inicio, fecha_fin, creador_id, creador_username,
               total_participantes, ganadores_count, premios_entregados, estado
        FROM rifas
        WHERE id = ?
    """, (rifa_id,))
    rifa = cursor.fetchone()
    conn.close()
    if not rifa:
        return None
    return {
        'id': rifa[0],
        'nombre': rifa[1],
        'descripcion': rifa[2],
        'tipo_pago': rifa[3],
        'costo_ticket': rifa[4],
        'duracion_horas': rifa[5],
        'fecha_inicio': rifa[6],
        'fecha_fin': rifa[7],
        'creador_id': rifa[8],
        'creador_username': rifa[9],
        'total_participantes': rifa[10],
        'ganadores_count': rifa[11],
        'premios_entregados': rifa[12],
        'estado': rifa[13]
    }

def obtener_premios_rifa(rifa_id: int, universo_id: int = None) -> list:
    conn = get_db_connection(universo_id)
    cursor = conn.cursor()
    cursor.execute("SELECT id, tipo, item_name, cantidad FROM premios_rifa WHERE rifa_id = ?", (rifa_id,))
    premios = cursor.fetchall()
    conn.close()
    return [{'id': p[0], 'tipo': p[1], 'item_name': p[2], 'cantidad': p[3]} for p in premios]

def obtener_ticket_usuario(rifa_id: int, user_id: int, universo_id: int = None) -> dict:
    conn = get_db_connection(universo_id)
    cursor = conn.cursor()
    cursor.execute("SELECT id, rifa_id, user_id, username, fecha_compra FROM tickets_rifa WHERE rifa_id = ? AND user_id = ?", (rifa_id, user_id))
    ticket = cursor.fetchone()
    conn.close()
    if not ticket:
        return None
    return {'id': ticket[0], 'rifa_id': ticket[1], 'user_id': ticket[2], 'username': ticket[3], 'fecha_compra': ticket[4]}

def contar_participantes_rifa(rifa_id: int, universo_id: int = None) -> int:
    conn = get_db_connection(universo_id)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM tickets_rifa WHERE rifa_id = ?", (rifa_id,))
    count = cursor.fetchone()[0]
    conn.close()
    return count

def obtener_participantes_rifa(rifa_id: int, universo_id: int = None) -> list:
    conn = get_db_connection(universo_id)
    cursor = conn.cursor()
    cursor.execute("SELECT user_id, username FROM tickets_rifa WHERE rifa_id = ?", (rifa_id,))
    participantes = cursor.fetchall()
    conn.close()
    return [{'user_id': p[0], 'username': p[1]} for p in participantes]

def crear_rifa_db(nombre: str, descripcion: str, tipo_pago: str, costo_ticket: int, duracion_horas: int, creador_id: int, creador_username: str, universo_id: int = None) -> int:
    conn = get_db_connection(universo_id)
    cursor = conn.cursor()
    fecha_fin = datetime.now() + timedelta(hours=duracion_horas)
    cursor.execute("""
        INSERT INTO rifas (nombre, descripcion, tipo_pago, costo_ticket, duracion_horas, fecha_fin, creador_id, creador_username)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (nombre, descripcion, tipo_pago, costo_ticket, duracion_horas, fecha_fin.strftime("%Y-%m-%d %H:%M:%S"), creador_id, creador_username))
    rifa_id = cursor.lastrowid
    conn.commit()
    conn.close()
    logger.info(f"✅ Rifa creada: {nombre} (ID: {rifa_id}) en universo {universo_id}")
    return rifa_id

def agregar_premio_db(rifa_id: int, tipo: str, item_name: str, cantidad: int, universo_id: int = None) -> bool:
    conn = get_db_connection(universo_id)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO premios_rifa (rifa_id, tipo, item_name, cantidad) VALUES (?, ?, ?, ?)", (rifa_id, tipo, item_name, cantidad))
    conn.commit()
    conn.close()
    return True

def comprar_ticket_db(rifa_id: int, user_id: int, username: str, universo_id: int = None) -> bool:
    conn = get_db_connection(universo_id)
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO tickets_rifa (rifa_id, user_id, username) VALUES (?, ?, ?)", (rifa_id, user_id, username))
        conn.commit()
        cursor.execute("UPDATE rifas SET total_participantes = total_participantes + 1 WHERE id = ?", (rifa_id,))
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        conn.close()
        return False

def finalizar_rifa_db(rifa_id: int, universo_id: int = None) -> bool:
    conn = get_db_connection(universo_id)
    cursor = conn.cursor()
    cursor.execute("UPDATE rifas SET estado = 'finalizada' WHERE id = ?", (rifa_id,))
    conn.commit()
    conn.close()
    return True

def cancelar_rifa_db(rifa_id: int, universo_id: int = None) -> bool:
    conn = get_db_connection(universo_id)
    cursor = conn.cursor()
    cursor.execute("UPDATE rifas SET estado = 'cancelada' WHERE id = ?", (rifa_id,))
    conn.commit()
    conn.close()
    return True

def guardar_ganador_db(rifa_id: int, user_id: int, username: str, premio_tipo: str, premio_item: str, premio_cantidad: int, universo_id: int = None) -> bool:
    conn = get_db_connection(universo_id)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO ganadores_rifa (rifa_id, user_id, username, premio_tipo, premio_item, premio_cantidad)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (rifa_id, user_id, username, premio_tipo, premio_item, premio_cantidad))
    conn.commit()
    cursor.execute("UPDATE rifas SET ganadores_count = ganadores_count + 1, premios_entregados = premios_entregados + 1 WHERE id = ?", (rifa_id,))
    conn.commit()
    conn.close()
    return True

def archivar_rifa_db(rifa_id: int, universo_id: int = None) -> bool:
    conn = get_db_connection(universo_id)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO rifas_historial (rifa_id, nombre, descripcion, fecha_inicio, fecha_fin, total_participantes, ganadores_count, tipo_pago, costo_ticket)
        SELECT id, nombre, descripcion, fecha_inicio, fecha_fin, total_participantes, ganadores_count, tipo_pago, costo_ticket
        FROM rifas WHERE id = ?
    """, (rifa_id,))
    conn.commit()
    cursor.execute("DELETE FROM tickets_rifa WHERE rifa_id = ?", (rifa_id,))
    conn.commit()
    conn.close()
    return True

def limpiar_tickets_rifa(rifa_id: int, universo_id: int = None) -> bool:
    conn = get_db_connection(universo_id)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tickets_rifa WHERE rifa_id = ?", (rifa_id,))
    conn.commit()
    conn.close()
    return True

def obtener_historial_rifas(universo_id: int = None, limit: int = 10) -> list:
    conn = get_db_connection(universo_id)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, rifa_id, nombre, descripcion, fecha_inicio, fecha_fin, total_participantes, ganadores_count, tipo_pago, costo_ticket, fecha_archivo
        FROM rifas_historial
        ORDER BY fecha_archivo DESC LIMIT ?
    """, (limit,))
    historial = cursor.fetchall()
    conn.close()
    return historial

# ================= FUNCIONES DE PAGO Y PREMIOS =================

def descontar_pago(user_id: int, tipo_pago: str, cantidad: int, universo_id: int = None) -> bool:
    recursos = obtener_recursos_usuario(user_id, universo_id)

    if tipo_pago == 'metal':
        if recursos.get('metal', 0) < cantidad:
            return False
        recursos['metal'] = recursos.get('metal', 0) - cantidad
    elif tipo_pago == 'cristal':
        if recursos.get('cristal', 0) < cantidad:
            return False
        recursos['cristal'] = recursos.get('cristal', 0) - cantidad
    elif tipo_pago == 'deuterio':
        if recursos.get('deuterio', 0) < cantidad:
            return False
        recursos['deuterio'] = recursos.get('deuterio', 0) - cantidad
    elif tipo_pago == 'materia_oscura':
        if recursos.get('materia_oscura', 0) < cantidad:
            return False
        recursos['materia_oscura'] = recursos.get('materia_oscura', 0) - cantidad
    elif tipo_pago == 'nxt20':
        if recursos.get('nxt20', 0) < cantidad:
            return False
        recursos['nxt20'] = recursos.get('nxt20', 0) - cantidad
    else:
        return False

    guardar_recursos_usuario(user_id, recursos, universo_id)
    return True

def obtener_nombre_item(tipo: str, item_name: str) -> str:
    if tipo == 'recurso':
        return RECURSOS_CONFIG.get(item_name, {}).get('nombre', item_name)
    elif tipo == 'nave':
        return CONFIG_NAVES.get(item_name, {}).get('nombre', item_name)
    elif tipo == 'defensa':
        return CONFIG_DEFENSAS.get(item_name, {}).get('nombre', item_name)
    return item_name

def obtener_icono_item(tipo: str, item_name: str) -> str:
    if tipo == 'recurso':
        return RECURSOS_CONFIG.get(item_name, {}).get('icono', '📦')
    elif tipo == 'nave':
        return CONFIG_NAVES.get(item_name, {}).get('icono', '🚀')
    elif tipo == 'defensa':
        return CONFIG_DEFENSAS.get(item_name, {}).get('icono', '🛡️')
    elif tipo == 'materia_oscura':
        return '🌑'
    elif tipo == 'nxt20':
        return '🪙'
    return '📦'

def entregar_premio(user_id: int, premio_tipo: str, premio_item: str, premio_cantidad: int, universo_id: int = None) -> bool:
    try:
        if premio_tipo == 'recurso':
            recursos = obtener_recursos_usuario(user_id, universo_id)
            recursos[premio_item] = recursos.get(premio_item, 0) + premio_cantidad
            guardar_recursos_usuario(user_id, recursos, universo_id)

        elif premio_tipo == 'nave':
            flota = obtener_flota(user_id, universo_id)
            flota[premio_item] = flota.get(premio_item, 0) + premio_cantidad
            guardar_flota(user_id, flota, universo_id)

        elif premio_tipo == 'defensa':
            defensas = obtener_defensas(user_id, universo_id)
            defensas[premio_item] = defensas.get(premio_item, 0) + premio_cantidad
            guardar_defensas(user_id, defensas, universo_id)

        elif premio_tipo == 'materia_oscura':
            recursos = obtener_recursos_usuario(user_id, universo_id)
            recursos['materia_oscura'] = recursos.get('materia_oscura', 0) + premio_cantidad
            guardar_recursos_usuario(user_id, recursos, universo_id)

        elif premio_tipo == 'nxt20':
            recursos = obtener_recursos_usuario(user_id, universo_id)
            recursos['nxt20'] = recursos.get('nxt20', 0) + premio_cantidad
            guardar_recursos_usuario(user_id, recursos, universo_id)
            if BANCO_DISPONIBLE:
                sumar_al_fondo_banco(premio_cantidad, universo_id)
                logger.info(f"🏦 {premio_cantidad} NXT-20 añadidos al fondo del banco (premio rifa)")

        return True
    except Exception as e:
        logger.error(f"❌ Error entregando premio: {e}")
        return False

# ================= FUNCIONES DE CIERRE DE RIFA =================

def seleccionar_ganadores(rifa_id: int, cantidad_ganadores: int = 3, universo_id: int = None) -> list:
    participantes = obtener_participantes_rifa(rifa_id, universo_id)
    if not participantes:
        return []
    random.shuffle(participantes)
    ganadores = []
    for p in participantes:
        if len(ganadores) >= cantidad_ganadores:
            break
        ganadores.append(p)
    return ganadores

async def procesar_fin_rifa(rifa_id: int, universo_id: int = None, bot=None):
    logger.info(f"🎰 Procesando fin de rifa {rifa_id} en universo {universo_id}")

    rifa = obtener_rifa_por_id(rifa_id, universo_id)
    if not rifa or rifa['estado'] != 'activa':
        logger.warning(f"⚠️ Rifa {rifa_id} no encontrada o ya finalizada")
        return

    premios = obtener_premios_rifa(rifa_id, universo_id)
    if not premios:
        logger.warning(f"⚠️ Rifa {rifa_id} no tiene premios")
        # 🔒 FIX: quitar await (cancelar_rifa_db es SYNC)
        cancelar_rifa_db(rifa_id, universo_id)
        return

    participantes = obtener_participantes_rifa(rifa_id, universo_id)
    if len(participantes) < 1:
        logger.info(f"📭 Rifa {rifa_id} sin participantes, cancelando")
        # 🔒 FIX: quitar await (cancelar_rifa_db es SYNC)
        cancelar_rifa_db(rifa_id, universo_id)
        return

    ganadores = seleccionar_ganadores(rifa_id, CANTIDAD_GANADORES, universo_id)
    mensaje_ganadores = []
    for idx, ganador in enumerate(ganadores, 1):
        user_id = ganador['user_id']
        username = ganador['username']
        premios_recibidos = []
        for premio in premios:
            tipo = premio['tipo']
            item = premio['item_name']
            cantidad = premio['cantidad']
            if entregar_premio(user_id, tipo, item, cantidad, universo_id):
                icono = obtener_icono_item(tipo, item)
                nombre = obtener_nombre_item(tipo, item)
                premios_recibidos.append(f"{icono} {nombre}: {abreviar_numero(cantidad)}")
                guardar_ganador_db(rifa_id, user_id, username, tipo, item, cantidad, universo_id)
            else:
                # 🔒 FIX: log si falla la entrega
                logger.error(f"❌ No se pudo entregar premio {tipo}/{item} a {user_id} en rifa {rifa_id}")
        mensaje_ganadores.append(f"{idx}. @{username} → {', '.join(premios_recibidos)}")
        if bot:
            try:
                texto_privado = (
                    f"🎉 ──────────────── 🎉\n"
                    f"🏆 <b>¡FELICIDADES!</b>\n"
                    f"🎉 ──────────────── 🎉\n\n"
                    f"Has ganado en la rifa:\n"
                    f"<b>{rifa['nombre']}</b>\n\n"
                    f"🎁 <b>PREMIO(S) GANADO(S):</b>\n"
                )
                for premio in premios_recibidos:
                    texto_privado += f"   • {premio}\n"
                tiene_nxt = any(p['tipo'] == 'nxt20' for p in premios)
                if tiene_nxt:
                    texto_privado += f"\n💡 <i>Los NXT-20 entregados como premio han sido añadidos al fondo del banco.</i>\n"
                texto_privado += f"\n🎰 ──────────────── 🎰"
                await bot.send_message(chat_id=user_id, text=texto_privado, parse_mode="HTML")
            except Exception as e:
                logger.error(f"❌ Error enviando mensaje privado a {user_id}: {e}")

    # 🔒 FIX: quitar await (finalizar_rifa_db y archivar_rifa_db son SYNC)
    finalizar_rifa_db(rifa_id, universo_id)
    archivar_rifa_db(rifa_id, universo_id)

    mensaje_grupo = (
        f"🎉 ──────────────── 🎉\n"
        f"🏆 <b>¡RIFA FINALIZADA!</b>\n"
        f"🎉 ──────────────── 🎉\n\n"
        f"📌 <b>{rifa['nombre']}</b>\n\n"
        f"👥 <b>GANADORES:</b>\n"
    )
    for g in mensaje_ganadores:
        mensaje_grupo += f"   {g}\n"
    mensaje_grupo += f"\n📊 <b>TOTAL PARTICIPANTES:</b> {len(participantes)} jugadores\n"
    tiene_nxt = any(p['tipo'] == 'nxt20' for p in premios)
    if tiene_nxt:
        mensaje_grupo += f"\n💡 <i>Los NXT-20 entregados como premio han sido añadidos al fondo del banco.</i>\n"
    mensaje_grupo += f"\n🎰 ──────────────── 🎰"

    if bot:
        await enviar_notificacion(
            tipo="rifa_finalizada",
            mensaje=mensaje_grupo,
            bot=bot,
            parse_mode="HTML"
        )

    logger.info(f"✅ Rifa {rifa_id} finalizada con {len(ganadores)} ganadores")

# ================= FUNCIÓN AUXILIAR PARA GENERAR MENSAJE DE RIFA =================

async def obtener_mensaje_rifa(user_id: int, universo_id: int, rifa_id: int = None) -> tuple:
    """
    Genera el texto y el teclado para mostrar:
    - Si rifa_id es None: listado de todas las rifas activas.
    - Si rifa_id está especificado: detalle de esa rifa.
    """
    if rifa_id is None:
        # Listado de rifas activas
        rifas = obtener_rifas_activas(universo_id)
        if not rifas:
            texto = (
                f"🎰 ──────────────── 🎰\n"
                f"❌ <b>No hay rifas activas</b>\n"
                f"🎰 ──────────────── 🎰\n\n"
                f"📭 Vuelve más tarde para participar.\n\n"
                f"🎰 ──────────────── 🎰"
            )
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal")]]
            return texto, keyboard

        texto = (
            f"🎰 ──────────────── 🎰\n"
            f"🎟️ <b>RIFAS ACTIVAS</b>\n"
            f"🎰 ──────────────── 🎰\n\n"
        )
        keyboard = []
        for rifa in rifas:
            premios = obtener_premios_rifa(rifa['id'], universo_id)
            premio_resumen = ", ".join([
                f"{obtener_icono_item(p['tipo'], p['item_name'])} {obtener_nombre_item(p['tipo'], p['item_name'])} ({abreviar_numero(p['cantidad'])})"
                for p in premios[:2]
            ])
            if len(premios) > 2:
                premio_resumen += " ..."
            # 🔒 FIX: try/except por si fecha_fin está corrupta
            try:
                fin = datetime.strptime(rifa['fecha_fin'], "%Y-%m-%d %H:%M:%S")
                tiempo = formatear_tiempo(int((fin - datetime.now()).total_seconds()))
            except (ValueError, TypeError):
                tiempo = "N/A"
            texto += (
                f"📌 <b>{rifa['nombre']}</b>\n"
                f"   🎁 {premio_resumen}\n"
                f"   💰 {abreviar_numero(rifa['costo_ticket'])} {NOMBRES_PAGO[rifa['tipo_pago']]}\n"
                f"   ⏱️ {tiempo}\n\n"
            )
            keyboard.append([InlineKeyboardButton(f"🎟️ Ver {rifa['nombre']}", callback_data=f"rifa_ver_{rifa['id']}")])

        keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal")])
        return texto, keyboard

    else:
        # Detalle de una rifa específica
        rifa = obtener_rifa_por_id(rifa_id, universo_id)
        # 🔒 FIX: try/except por si fecha_fin está corrupta
        try:
            fecha_valida = rifa and datetime.strptime(rifa['fecha_fin'], "%Y-%m-%d %H:%M:%S") >= datetime.now()
        except (ValueError, TypeError):
            fecha_valida = False
        if not rifa or rifa['estado'] != 'activa' or not fecha_valida:
            texto = "❌ Rifa no disponible o finalizada."
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="rifa_lista")]]
            return texto, keyboard

        premios = obtener_premios_rifa(rifa['id'], universo_id)
        participantes = obtener_participantes_rifa(rifa['id'], universo_id)
        ticket = obtener_ticket_usuario(rifa['id'], user_id, universo_id)

        try:
            fin = datetime.strptime(rifa['fecha_fin'], "%Y-%m-%d %H:%M:%S")
            tiempo_restante = formatear_tiempo(int((fin - datetime.now()).total_seconds()))
        except (ValueError, TypeError):
            tiempo_restante = "N/A"

        mensaje = (
            f"🎰 ──────────────── 🎰\n"
            f"🎟️ <b>RIFA ACTIVA</b>\n"
            f"🎰 ──────────────── 🎰\n\n"
            f"📌 <b>{rifa['nombre']}</b>\n"
            f"📝 {rifa['descripcion'] if rifa['descripcion'] else '¡Participa y gana!'}\n\n"
            f"🎁 <b>PREMIO(S):</b>\n"
        )

        for premio in premios:
            icono = obtener_icono_item(premio['tipo'], premio['item_name'])
            nombre = obtener_nombre_item(premio['tipo'], premio['item_name'])
            mensaje += f"   {icono} {nombre}: {abreviar_numero(premio['cantidad'])}\n"

        tiene_nxt = any(p['tipo'] == 'nxt20' for p in premios)
        if tiene_nxt:
            mensaje += f"\n💡 <i>⚠️ Los NXT-20 entregados como premio contarán para el fondo del banco.</i>\n"

        mensaje += (
            f"\n💰 <b>COSTO POR TICKET:</b> {abreviar_numero(rifa['costo_ticket'])} {NOMBRES_PAGO[rifa['tipo_pago']]}\n"
            f"📊 <b>PARTICIPANTES:</b> {len(participantes)}\n"
            f"⏱️ <b>FINALIZA:</b> {tiempo_restante}\n\n"
        )

        if ticket:
            mensaje += f"🎫 <b>TU TICKET:</b> ✅ COMPRADO\n"
        else:
            mensaje += f"🎫 <b>TU TICKET:</b> ❌ NO COMPRADO\n"

        mensaje += f"\n🎰 ──────────────── 🎰"

        keyboard = []
        if not ticket:
            keyboard.append([InlineKeyboardButton(
                f"🎟️ COMPRAR TICKET ({abreviar_numero(rifa['costo_ticket'])} {NOMBRES_PAGO[rifa['tipo_pago']]})",
                callback_data=f"rifa_comprar_{rifa['id']}"
            )])
        else:
            keyboard.append([InlineKeyboardButton("✅ YA TIENES TICKET", callback_data="noop")])

        keyboard.append([InlineKeyboardButton("🔄 ACTUALIZAR", callback_data=f"rifa_actualizar_{rifa['id']}")])
        keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="rifa_lista")])

        return mensaje, keyboard

# ================= COMANDOS Y CALLBACKS =================

async def comando_rifas(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🎰 Muestra la lista de rifas activas (comando /rifas)"""
    user_id = update.effective_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

    # 🔒 FIX: try/except también alrededor de la generación
    try:
        texto, keyboard = await obtener_mensaje_rifa(user_id, universo_id)
    except Exception as e:
        logger.error(f"❌ Error generando mensaje de rifa: {e}")
        await update.message.reply_text("❌ Error al generar la lista de rifas. Intenta de nuevo.")
        return

    try:
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/rifas.jpg")
    except Exception as e:
        logger.error(f"❌ Error al enviar mensaje de rifa: {e}")
        await update.message.reply_text("❌ Error al mostrar la rifa. Intenta de nuevo.")

async def rifa_lista(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🔄 Vuelve al listado de rifas activas (desde botón)"""
    query = update.callback_query
    await safe_answer(query)
    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
    try:
        texto, keyboard = await obtener_mensaje_rifa(user_id, universo_id)
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/rifas.jpg")
    except Exception as e:
        logger.error(f"❌ Error en rifa_lista: {e}")

async def rifa_ver(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """👁️ Muestra el detalle de una rifa específica"""
    query = update.callback_query
    await safe_answer(query)
    data = query.data
    rifa_id = int(data.split("_")[2])
    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
    try:
        texto, keyboard = await obtener_mensaje_rifa(user_id, universo_id, rifa_id)
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/rifas.jpg")
    except Exception as e:
        logger.error(f"❌ Error en rifa_ver: {e}")

async def rifa_comprar_ticket(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🎟️ Compra un ticket para una rifa específica"""
    query = update.callback_query
    await safe_answer(query)
    data = query.data
    rifa_id = int(data.split("_")[2])
    user_id = query.from_user.id
    username = obtener_username(user_id)
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

    rifa = obtener_rifa_por_id(rifa_id, universo_id)
    # 🔒 FIX: usar enviar_menu_con_foto en vez de edit_message_text (el mensaje tiene foto)
    try:
        fecha_valida = rifa and datetime.strptime(rifa['fecha_fin'], "%Y-%m-%d %H:%M:%S") >= datetime.now()
    except (ValueError, TypeError):
        fecha_valida = False
    if not rifa or rifa['estado'] != 'activa' or not fecha_valida:
        await enviar_menu_con_foto(
            update,
            "❌ Esta rifa no está activa.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="rifa_lista")]],
            "HTML",
            imagen="themas/rifas.jpg"
        )
        return

    ticket = obtener_ticket_usuario(rifa['id'], user_id, universo_id)
    if ticket:
        await safe_answer(query, "❌ Ya tienes un ticket para esta rifa", show_alert=True)
        return

    if not descontar_pago(user_id, rifa['tipo_pago'], rifa['costo_ticket'], universo_id):
        await safe_answer(query, f"❌ No tienes suficientes {NOMBRES_PAGO[rifa['tipo_pago']]}", show_alert=True)
        return

    if comprar_ticket_db(rifa['id'], user_id, username, universo_id):
        await safe_answer(query, "🎟️ ¡Ticket comprado con éxito!", show_alert=True)
        texto, keyboard = await obtener_mensaje_rifa(user_id, universo_id, rifa_id)
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/rifas.jpg")
    else:
        await safe_answer(query, "❌ Error al comprar ticket", show_alert=True)

async def rifa_actualizar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🔄 Actualiza la vista de una rifa específica (desde botón)"""
    query = update.callback_query
    await safe_answer(query)
    data = query.data
    parts = data.split("_")
    if len(parts) < 3:
        await rifa_lista(update, context)
        return

    rifa_id = int(parts[2])
    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

    texto, keyboard = await obtener_mensaje_rifa(user_id, universo_id, rifa_id)
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/rifas.jpg")

# ================= PANEL DE ADMIN =================

@requiere_admin
async def admin_rifa_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)

    user_id = query.from_user.id
    if not es_admin_global(user_id):
        # 🔒 FIX: usar enviar_menu_con_foto
        await enviar_menu_con_foto(
            update,
            "❌ No tienes permisos de administrador.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")]],
            "HTML",
            imagen="themas/rifas.jpg"
        )
        return

    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
    rifas = obtener_rifas_activas(universo_id)

    texto = (
        f"🎰 ──────────────── 🎰\n"
        f"👑 <b>ADMINISTRACIÓN DE RIFAS</b>\n"
        f"🎰 ──────────────── 🎰\n\n"
    )

    if rifas:
        texto += f"📌 <b>RIFAS ACTIVAS ({len(rifas)})</b>\n\n"
        for rifa in rifas:
            participantes = obtener_participantes_rifa(rifa['id'], universo_id)
            try:
                fin = datetime.strptime(rifa['fecha_fin'], "%Y-%m-%d %H:%M:%S")
                tiempo = formatear_tiempo(int((fin - datetime.now()).total_seconds()))
            except (ValueError, TypeError):
                tiempo = "N/A"
            texto += f"• <b>{rifa['nombre']}</b> (ID: {rifa['id']})\n"
            texto += f"  👥 {len(participantes)} participantes | ⏱️ {tiempo}\n"
        texto += "\n"
        keyboard = []
        for rifa in rifas:
            keyboard.append([InlineKeyboardButton(f"❌ Cancelar {rifa['nombre']}", callback_data=f"admin_rifa_cancelar_{rifa['id']}")])
        keyboard.append([InlineKeyboardButton("➕ CREAR NUEVA RIFA", callback_data="admin_rifa_crear")])
    else:
        texto += "📭 No hay rifas activas.\n\n"
        keyboard = [[InlineKeyboardButton("➕ CREAR RIFA", callback_data="admin_rifa_crear")]]

    keyboard.append([InlineKeyboardButton("📜 HISTORIAL", callback_data="admin_rifa_historial")])
    keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")])

    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/rifas.jpg")

# ================= FLUJO DE CREACIÓN DE RIFA (ADMIN) =================

async def admin_rifa_crear_inicio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)

    user_id = query.from_user.id
    if not es_admin_global(user_id):
        await enviar_menu_con_foto(
            update,
            "❌ No tienes permisos de administrador.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")]],
            "HTML",
            imagen="themas/rifas.jpg"
        )
        return

    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

    for key in ['admin_rifa_premios', 'admin_rifa_nombre', 'admin_rifa_descripcion', 'admin_rifa_tipo_pago', 'admin_rifa_costo', 'admin_rifa_duracion']:
        context.user_data.pop(key, None)
    context.user_data['admin_rifa_premios'] = []

    logger.info(f"📝 Iniciando creación de rifa por admin {user_id}")

    texto = (
        f"🎰 ──────────────── 🎰\n"
        f"🆕 <b>CREAR RIFA - PASO 1/6</b>\n"
        f"🎰 ──────────────── 🎰\n\n"
        f"Escribe el <b>NOMBRE</b> de la rifa:\n\n"
        f"<i>Ejemplo: Rifa Aniversario</i>\n\n"
        f"🎰 ──────────────── 🎰"
    )
    keyboard = [[InlineKeyboardButton("❌ CANCELAR", callback_data="cancelar_admin_rifa")]]

    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/rifas.jpg")
    return ADMIN_RIFA_NOMBRE

async def admin_rifa_recibir_nombre(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """📝 Recibe el nombre de la rifa"""
    logger.info(f"📥 admin_rifa_recibir_nombre llamado. user_id: {update.effective_user.id}")

    message = update.message if update.message else update.effective_message
    if not message:
        logger.warning("⚠️ No se pudo obtener el mensaje.")
        await update.effective_chat.send_message("❌ Error: no se recibió el mensaje. Intenta de nuevo.")
        return ADMIN_RIFA_NOMBRE

    nombre = message.text.strip()
    if len(nombre) < 3:
        await message.reply_text("❌ El nombre debe tener al menos 3 caracteres.")
        return ADMIN_RIFA_NOMBRE

    context.user_data['admin_rifa_nombre'] = nombre
    logger.info(f"📝 Nombre guardado: {nombre}")

    texto = (
        f"🎰 ──────────────── 🎰\n"
        f"🆕 <b>CREAR RIFA - PASO 2/6</b>\n"
        f"🎰 ──────────────── 🎰\n\n"
        f"📌 Nombre: <b>{nombre}</b>\n\n"
        f"Escribe una <b>DESCRIPCIÓN</b> para la rifa (opcional):\n"
        f"<i>Ejemplo: Rifa especial con grandes premios</i>\n\n"
        f"🎰 ──────────────── 🎰"
    )
    keyboard = [[InlineKeyboardButton("⏭️ SALTAR", callback_data="admin_rifa_saltar_descripcion")]]
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/rifas.jpg")
    return ADMIN_RIFA_DESCRIPCION

async def admin_rifa_recibir_descripcion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    descripcion = update.message.text.strip()
    context.user_data['admin_rifa_descripcion'] = descripcion if descripcion else ""
    return await admin_rifa_seleccionar_tipo_pago(update, context)

async def admin_rifa_saltar_descripcion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    context.user_data['admin_rifa_descripcion'] = ""
    return await admin_rifa_seleccionar_tipo_pago(update, context)

async def admin_rifa_seleccionar_tipo_pago(update, context):
    texto = (
        f"🎰 ──────────────── 🎰\n"
        f"🆕 <b>CREAR RIFA - PASO 3/6</b>\n"
        f"🎰 ──────────────── 🎰\n\n"
        f"📌 Nombre: <b>{context.user_data.get('admin_rifa_nombre', '')}</b>\n"
        f"📝 Descripción: {context.user_data.get('admin_rifa_descripcion', 'Sin descripción')}\n\n"
        f"Selecciona el <b>TIPO DE PAGO</b> para los tickets:\n"
    )

    keyboard = []
    for tipo in TIPOS_PAGO:
        keyboard.append([InlineKeyboardButton(
            f"{ICONOS_PAGO[tipo]} {NOMBRES_PAGO[tipo]}",
            callback_data=f"admin_rifa_pago_{tipo}"
        )])
    keyboard.append([InlineKeyboardButton("❌ CANCELAR", callback_data="cancelar_admin_rifa")])

    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/rifas.jpg")
    return ADMIN_RIFA_TIPO_PAGO

async def admin_rifa_seleccionar_pago(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)

    tipo_pago = query.data.replace("admin_rifa_pago_", "")
    context.user_data['admin_rifa_tipo_pago'] = tipo_pago

    texto = (
        f"🎰 ──────────────── 🎰\n"
        f"🆕 <b>CREAR RIFA - PASO 4/6</b>\n"
        f"🎰 ──────────────── 🎰\n\n"
        f"📌 Nombre: <b>{context.user_data.get('admin_rifa_nombre', '')}</b>\n"
        f"💰 Tipo de pago: <b>{NOMBRES_PAGO[tipo_pago]}</b>\n\n"
        f"Escribe el <b>COSTO POR TICKET</b> (en {NOMBRES_PAGO[tipo_pago]}):\n"
        f"<i>Ejemplo: 1000</i>\n\n"
        f"🎰 ──────────────── 🎰"
    )
    # 🔒 FIX: el mensaje tiene foto → usar enviar_menu_con_foto
    await enviar_menu_con_foto(
        update,
        texto,
        [[InlineKeyboardButton("❌ CANCELAR", callback_data="cancelar_admin_rifa")]],
        "HTML",
        imagen="themas/rifas.jpg"
    )
    return ADMIN_RIFA_COSTO

async def admin_rifa_recibir_costo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        costo = int(update.message.text.strip())
    except ValueError:
        await update.message.reply_text("❌ Debes escribir un número entero.")
        return ADMIN_RIFA_COSTO

    if costo <= 0:
        await update.message.reply_text("❌ El costo debe ser mayor a 0.")
        return ADMIN_RIFA_COSTO

    context.user_data['admin_rifa_costo'] = costo

    texto = (
        f"🎰 ──────────────── 🎰\n"
        f"🆕 <b>CREAR RIFA - PASO 5/6</b>\n"
        f"🎰 ──────────────── 🎰\n\n"
        f"📌 Nombre: <b>{context.user_data.get('admin_rifa_nombre', '')}</b>\n"
        f"💰 Costo por ticket: <b>{abreviar_numero(costo)} {NOMBRES_PAGO[context.user_data.get('admin_rifa_tipo_pago')]}</b>\n\n"
        f"Selecciona la <b>DURACIÓN</b> de la rifa:\n\n"
    )
    keyboard = [
        [InlineKeyboardButton("⏱️ 24 HORAS", callback_data="admin_rifa_duracion_24")],
        [InlineKeyboardButton("⏱️ 48 HORAS", callback_data="admin_rifa_duracion_48")],
        [InlineKeyboardButton("⏱️ 7 DÍAS", callback_data="admin_rifa_duracion_168")],
        [InlineKeyboardButton("❌ CANCELAR", callback_data="cancelar_admin_rifa")]
    ]
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/rifas.jpg")
    return ADMIN_RIFA_DURACION

async def admin_rifa_seleccionar_duracion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)

    duracion = int(query.data.replace("admin_rifa_duracion_", ""))
    context.user_data['admin_rifa_duracion'] = duracion

    premios = context.user_data.get('admin_rifa_premios', [])

    texto = (
        f"🎰 ──────────────── 🎰\n"
        f"🆕 <b>CREAR RIFA - PASO 6/6</b>\n"
        f"🎰 ──────────────── 🎰\n\n"
        f"📌 Nombre: <b>{context.user_data.get('admin_rifa_nombre', '')}</b>\n"
        f"💰 Costo por ticket: <b>{abreviar_numero(context.user_data.get('admin_rifa_costo', 0))} {NOMBRES_PAGO[context.user_data.get('admin_rifa_tipo_pago')]}</b>\n"
        f"⏱️ Duración: <b>{duracion} horas</b>\n\n"
        f"🎁 <b>PREMIO(S) ACTUALES:</b>\n"
    )

    if premios:
        for i, p in enumerate(premios, 1):
            icono = obtener_icono_item(p['tipo'], p['item_name'])
            nombre = obtener_nombre_item(p['tipo'], p['item_name'])
            texto += f"   {i}. {icono} {nombre}: {abreviar_numero(p['cantidad'])}\n"
        tiene_nxt = any(p['tipo'] == 'nxt20' for p in premios)
        if tiene_nxt:
            texto += f"\n💡 <i>⚠️ Los NXT-20 entregados como premio contarán para el fondo del banco.</i>\n"
    else:
        texto += "   📭 No hay premios agregados aún.\n"

    texto += f"\n<b>Selecciona una opción:</b>\n"

    keyboard = [
        [InlineKeyboardButton("➕ AGREGAR PREMIO", callback_data="admin_rifa_agregar_premio")],
    ]
    if premios:
        keyboard.append([InlineKeyboardButton("✅ FINALIZAR CREACIÓN", callback_data="admin_rifa_confirmar")])
    keyboard.append([InlineKeyboardButton("❌ CANCELAR", callback_data="cancelar_admin_rifa")])

    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/rifas.jpg")
    return ADMIN_RIFA_PREMIOS

# ================= FLUJO DE AGREGAR PREMIOS =================

async def admin_rifa_agregar_premio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)

    texto = (
        f"🎰 ──────────────── 🎰\n"
        f"➕ <b>AGREGAR PREMIO</b>\n"
        f"🎰 ──────────────── 🎰\n\n"
        f"Selecciona el <b>TIPO DE PREMIO</b>:\n\n"
    )

    keyboard = []
    for tipo in TIPOS_PREMIO:
        keyboard.append([InlineKeyboardButton(
            f"{ICONOS_PREMIO[tipo]} {NOMBRES_PREMIO[tipo]}",
            callback_data=f"admin_rifa_premio_tipo_{tipo}"
        )])
    keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="admin_rifa_volver_premios")])

    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/rifas.jpg")
    return ADMIN_RIFA_PREMIO_TIPO

async def admin_rifa_seleccionar_tipo_premio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)

    tipo = query.data.replace("admin_rifa_premio_tipo_", "")
    context.user_data['admin_rifa_premio_tipo'] = tipo

    if tipo == 'recurso':
        items = [('metal', 'Metal', '🔩'), ('cristal', 'Cristal', '💎'), ('deuterio', 'Deuterio', '🧪')]
    elif tipo == 'nave':
        items = [(nid, cfg.get('nombre', nid), cfg.get('icono', '🚀')) for nid, cfg in CONFIG_NAVES.items()]
    elif tipo == 'defensa':
        items = [(did, cfg.get('nombre', did), cfg.get('icono', '🛡️')) for did, cfg in CONFIG_DEFENSAS.items()]
    elif tipo == 'materia_oscura':
        items = [('materia_oscura', 'Materia Oscura', '🌑')]
    elif tipo == 'nxt20':
        items = [('nxt20', 'NXT-20', '🪙')]
    else:
        # 🔒 FIX: usar enviar_menu_con_foto
        await enviar_menu_con_foto(
            update,
            "❌ Tipo no válido.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_rifa_agregar_premio")]],
            "HTML",
            imagen="themas/rifas.jpg"
        )
        return ADMIN_RIFA_PREMIO_TIPO

    context.user_data['admin_rifa_premio_items'] = items

    texto = (
        f"🎰 ──────────────── 🎰\n"
        f"➕ <b>AGREGAR PREMIO - {NOMBRES_PREMIO[tipo]}</b>\n"
        f"🎰 ──────────────── 🎰\n\n"
        f"Selecciona el <b>ITEM</b> a premiar:\n\n"
    )

    keyboard = []
    for idx, (item_id, nombre, icono) in enumerate(items[:20], 1):
        keyboard.append([InlineKeyboardButton(
            f"{icono} {nombre}",
            callback_data=f"admin_rifa_premio_item_{item_id}"
        )])
    keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="admin_rifa_volver_premios")])

    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/rifas.jpg")
    return ADMIN_RIFA_PREMIO_ITEM

async def admin_rifa_seleccionar_item_premio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)

    item_name = query.data.replace("admin_rifa_premio_item_", "")
    context.user_data['admin_rifa_premio_item'] = item_name

    tipo = context.user_data.get('admin_rifa_premio_tipo')
    icono = obtener_icono_item(tipo, item_name)
    nombre = obtener_nombre_item(tipo, item_name)

    if tipo == 'nxt20':
        advertencia = (
            f"\n⚠️ <b>IMPORTANTE:</b>\n"
            f"Los NXT-20 entregados como premio contarán para el <b>fondo del banco</b>.\n"
            f"Esto aplica para todos los ganadores.\n\n"
        )
    else:
        advertencia = ""

    texto = (
        f"🎰 ──────────────── 🎰\n"
        f"➕ <b>AGREGAR PREMIO</b>\n"
        f"🎰 ──────────────── 🎰\n\n"
        f"{icono} <b>{nombre}</b>\n"
        f"{advertencia}"
        f"Escribe la <b>CANTIDAD</b> a entregar por ganador:\n"
        f"<i>Ejemplo: 1000</i>\n\n"
        f"🎰 ──────────────── 🎰"
    )
    # 🔒 FIX: usar enviar_menu_con_foto
    await enviar_menu_con_foto(
        update,
        texto,
        [[InlineKeyboardButton("❌ CANCELAR", callback_data="cancelar_admin_rifa")]],
        "HTML",
        imagen="themas/rifas.jpg"
    )
    return ADMIN_RIFA_PREMIO_CANTIDAD

async def admin_rifa_recibir_cantidad_premio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        cantidad = int(update.message.text.strip())
    except ValueError:
        await update.message.reply_text("❌ Debes escribir un número entero.")
        return ADMIN_RIFA_PREMIO_CANTIDAD

    if cantidad <= 0:
        await update.message.reply_text("❌ La cantidad debe ser mayor a 0.")
        return ADMIN_RIFA_PREMIO_CANTIDAD

    tipo = context.user_data.get('admin_rifa_premio_tipo')
    item_name = context.user_data.get('admin_rifa_premio_item')

    premios = context.user_data.get('admin_rifa_premios', [])
    premios.append({
        'tipo': tipo,
        'item_name': item_name,
        'cantidad': cantidad
    })
    context.user_data['admin_rifa_premios'] = premios

    if tipo == 'nxt20':
        logger.info(f"⚠️ Premio NXT-20 agregado: {cantidad} NXT-20 (irá al fondo del banco)")

    texto = f"✅ Premio agregado correctamente.\n\nTotal premios actuales: {len(premios)}"
    keyboard = [
        [InlineKeyboardButton("➕ AGREGAR OTRO PREMIO", callback_data="admin_rifa_agregar_premio")],
        [InlineKeyboardButton("📋 VER PREMIOS", callback_data="admin_rifa_volver_premios")],
        [InlineKeyboardButton("✅ FINALIZAR Y CREAR RIFA", callback_data="admin_rifa_confirmar")]
    ]
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/rifas.jpg")
    return ADMIN_RIFA_PREMIOS

async def admin_rifa_volver_premios(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)

    premios = context.user_data.get('admin_rifa_premios', [])
    duracion = context.user_data.get('admin_rifa_duracion', 24)

    texto = (
        f"🎰 ──────────────── 🎰\n"
        f"🆕 <b>CREAR RIFA - PREMIOS</b>\n"
        f"🎰 ──────────────── 🎰\n\n"
        f"📌 Nombre: <b>{context.user_data.get('admin_rifa_nombre', '')}</b>\n"
        f"💰 Costo por ticket: <b>{abreviar_numero(context.user_data.get('admin_rifa_costo', 0))} {NOMBRES_PAGO[context.user_data.get('admin_rifa_tipo_pago')]}</b>\n"
        f"⏱️ Duración: <b>{duracion} horas</b>\n\n"
        f"🎁 <b>PREMIO(S) ACTUALES:</b>\n"
    )

    if premios:
        for i, p in enumerate(premios, 1):
            icono = obtener_icono_item(p['tipo'], p['item_name'])
            nombre = obtener_nombre_item(p['tipo'], p['item_name'])
            texto += f"   {i}. {icono} {nombre}: {abreviar_numero(p['cantidad'])}\n"
        tiene_nxt = any(p['tipo'] == 'nxt20' for p in premios)
        if tiene_nxt:
            texto += f"\n💡 <i>⚠️ Los NXT-20 entregados como premio contarán para el fondo del banco.</i>\n"
    else:
        texto += "   📭 No hay premios agregados aún.\n"

    texto += f"\n<b>Selecciona una opción:</b>\n"

    keyboard = [
        [InlineKeyboardButton("➕ AGREGAR PREMIO", callback_data="admin_rifa_agregar_premio")],
    ]
    if premios:
        keyboard.append([InlineKeyboardButton("✅ CONFIRMAR Y CREAR RIFA", callback_data="admin_rifa_confirmar")])
    keyboard.append([InlineKeyboardButton("❌ CANCELAR", callback_data="cancelar_admin_rifa")])

    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/rifas.jpg")
    return ADMIN_RIFA_PREMIOS

async def admin_rifa_confirmar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)

    user_id = query.from_user.id
    username = obtener_username(user_id)
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

    nombre = context.user_data.get('admin_rifa_nombre')
    descripcion = context.user_data.get('admin_rifa_descripcion', '')
    tipo_pago = context.user_data.get('admin_rifa_tipo_pago')
    costo = context.user_data.get('admin_rifa_costo')
    duracion = context.user_data.get('admin_rifa_duracion')
    premios = context.user_data.get('admin_rifa_premios', [])

    if not nombre or not tipo_pago or not costo or not duracion or not premios:
        # 🔒 FIX: usar enviar_menu_con_foto
        await enviar_menu_con_foto(
            update,
            "❌ Faltan datos para crear la rifa.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_rifa_panel")]],
            "HTML",
            imagen="themas/rifas.jpg"
        )
        return

    rifa_id = crear_rifa_db(nombre, descripcion, tipo_pago, costo, duracion, user_id, username, universo_id)
    for p in premios:
        agregar_premio_db(rifa_id, p['tipo'], p['item_name'], p['cantidad'], universo_id)

    texto_exito = (
        f"✅ <b>RIFA CREADA CON ÉXITO</b>\n\n"
        f"📌 <b>{nombre}</b>\n"
        f"📝 {descripcion if descripcion else 'Sin descripción'}\n"
        f"💰 Costo por ticket: {abreviar_numero(costo)} {NOMBRES_PAGO[tipo_pago]}\n"
        f"⏱️ Duración: {duracion} horas\n\n"
        f"🎁 <b>PREMIO(S):</b>\n"
    )
    for p in premios:
        icono = obtener_icono_item(p['tipo'], p['item_name'])
        nombre_item = obtener_nombre_item(p['tipo'], p['item_name'])
        texto_exito += f"   {icono} {nombre_item}: {abreviar_numero(p['cantidad'])}\n"

    tiene_nxt = any(p['tipo'] == 'nxt20' for p in premios)
    if tiene_nxt:
        texto_exito += f"\n💡 <i>⚠️ Los NXT-20 entregados como premio contarán para el fondo del banco.</i>\n"

    mensaje_grupo = (
        f"🎰 ──────────────── 🎰\n"
        f"🎟️ <b>¡NUEVA RIFA ACTIVA!</b>\n"
        f"🎰 ──────────────── 🎰\n\n"
        f"📌 <b>{nombre}</b>\n"
        f"📝 {descripcion if descripcion else '¡Participa y gana!'}\n\n"
        f"🎁 <b>PREMIOS:</b>\n"
    )
    for p in premios:
        icono = obtener_icono_item(p['tipo'], p['item_name'])
        nombre_item = obtener_nombre_item(p['tipo'], p['item_name'])
        mensaje_grupo += f"   {icono} {nombre_item}: {abreviar_numero(p['cantidad'])}\n"
    if tiene_nxt:
        mensaje_grupo += f"\n💡 <i>⚠️ Los NXT-20 entregados como premio contarán para el fondo del banco.</i>\n"
    mensaje_grupo += (
        f"\n💰 <b>COSTO POR TICKET:</b> {abreviar_numero(costo)} {NOMBRES_PAGO[tipo_pago]}\n"
        f"⏱️ <b>DURACIÓN:</b> {duracion} horas\n\n"
        f"📌 <b>¡COMPRA TU TICKET!</b>\n"
        f"Usa el botón 🎰 RIFA en el menú principal.\n\n"
        f"🎰 ──────────────── 🎰"
    )

    notificacion_enviada = False
    try:
        await enviar_notificacion(
            tipo="rifa_nueva",
            mensaje=mensaje_grupo,
            bot=context.bot,
            parse_mode="HTML"
        )
        notificacion_enviada = True
    except Exception as e:
        logger.warning(f"⚠️ No se pudo enviar la notificación de rifa: {e}")

    if notificacion_enviada:
        texto_exito += f"\n📢 <b>Notificación enviada al grupo.</b>"
    else:
        texto_exito += f"\n⚠️ <b>No se pudo enviar la notificación al grupo.</b> (La rifa está activa igualmente)"

    keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_rifa_panel")]]
    await enviar_menu_con_foto(update, texto_exito, keyboard, "HTML", imagen="themas/rifas.jpg")

    for key in ['admin_rifa_nombre', 'admin_rifa_descripcion', 'admin_rifa_tipo_pago', 'admin_rifa_costo', 'admin_rifa_duracion', 'admin_rifa_premios']:
        context.user_data.pop(key, None)

    return ConversationHandler.END

async def admin_rifa_cancelar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Inicia la cancelación de una rifa específica desde el panel de admin"""
    query = update.callback_query
    await safe_answer(query)
    data = query.data
    # 🔒 FIX: índice correcto [3] ("admin_rifa_cancelar_5" → '5')
    rifa_id = int(data.split("_")[3])

    user_id = query.from_user.id
    if not es_admin_global(user_id):
        await enviar_menu_con_foto(
            update,
            "❌ No tienes permisos de administrador.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="panel_admin")]],
            "HTML",
            imagen="themas/rifas.jpg"
        )
        return

    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
    rifa = obtener_rifa_por_id(rifa_id, universo_id)
    if not rifa:
        # 🔒 FIX: usar enviar_menu_con_foto
        await enviar_menu_con_foto(
            update,
            "❌ Rifa no encontrada.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_rifa_panel")]],
            "HTML",
            imagen="themas/rifas.jpg"
        )
        return

    texto = (
        f"⚠️ <b>¿Cancelar rifa?</b>\n\n"
        f"📌 <b>{rifa['nombre']}</b>\n"
        f"👥 Participantes: {rifa['total_participantes']}\n\n"
        f"Esta acción no se puede deshacer.\n"
        f"Los tickets comprados serán eliminados.\n\n"
        f"¿Estás seguro?"
    )
    keyboard = [
        [InlineKeyboardButton("✅ SÍ, CANCELAR", callback_data=f"admin_rifa_cancelar_confirmar_{rifa_id}")],
        [InlineKeyboardButton("❌ NO, VOLVER", callback_data="admin_rifa_panel")]
    ]
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/rifas.jpg")

async def admin_rifa_cancelar_confirmar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Confirma y ejecuta la cancelación de una rifa"""
    query = update.callback_query
    await safe_answer(query)
    data = query.data
    # 🔒 FIX: índice correcto [4] ("admin_rifa_cancelar_confirmar_5" → '5')
    rifa_id = int(data.split("_")[4])

    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
    rifa = obtener_rifa_por_id(rifa_id, universo_id)
    if not rifa:
        # 🔒 FIX: usar enviar_menu_con_foto
        await enviar_menu_con_foto(
            update,
            "❌ Rifa no encontrada.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_rifa_panel")]],
            "HTML",
            imagen="themas/rifas.jpg"
        )
        return

    # 🔒 FIX: quitar await (son SYNC)
    cancelar_rifa_db(rifa_id, universo_id)
    archivar_rifa_db(rifa_id, universo_id)
    limpiar_tickets_rifa(rifa_id, universo_id)

    texto = f"✅ Rifa <b>{rifa['nombre']}</b> cancelada correctamente.\nLos tickets han sido eliminados."
    keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_rifa_panel")]]
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/rifas.jpg")

    await enviar_notificacion(
        tipo="rifa_cancelada",
        mensaje=f"❌ Rifa <b>{rifa['nombre']}</b> ha sido cancelada por el administrador.",
        bot=context.bot,
        parse_mode="HTML"
    )

async def admin_rifa_historial(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)

    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
    historial = obtener_historial_rifas(universo_id, 20)

    if not historial:
        texto = "📭 No hay historial de rifas.\n\n🎰 ──────────────── 🎰"
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_rifa_panel")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/rifas.jpg")
    else:
        texto = (
            f"📜 ──────────────── 📜\n"
            f"<b>HISTORIAL DE RIFAS</b>\n"
            f"📜 ──────────────── 📜\n\n"
        )
        for h in historial[:10]:
            id_hist, rifa_id, nombre, desc, fecha_ini, fecha_fin, participantes, ganadores, tipo_pago, costo, fecha_arch = h
            texto += f"📌 <b>{nombre}</b>\n"
            texto += f"   👥 {participantes} participantes | 🏆 {ganadores} ganadores\n"
            texto += f"   💰 {costo} {tipo_pago} por ticket\n"
            if fecha_ini:
                try:
                    fecha = datetime.strptime(fecha_ini, "%Y-%m-%d %H:%M:%S").strftime("%d/%m/%Y")
                    texto += f"   📅 {fecha}\n"
                except (ValueError, TypeError):
                    pass
            texto += "\n"

        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_rifa_panel")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/rifas.jpg")

# ================= CALLBACK ROUTER =================

async def rifas_callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.callback_query:
        return ConversationHandler.END
    query = update.callback_query
    data = query.data

    logger.info(f"🎰 RIFAS CALLBACK: {data}")

    if data == "rifa_lista":
        await rifa_lista(update, context)
    elif data.startswith("rifa_ver_"):
        await rifa_ver(update, context)
    elif data.startswith("rifa_comprar_"):
        await rifa_comprar_ticket(update, context)
    elif data.startswith("rifa_actualizar"):
        await rifa_actualizar(update, context)
    elif data == "admin_rifa_panel":
        await admin_rifa_panel(update, context)
    elif data == "admin_rifa_historial":
        await admin_rifa_historial(update, context)
    # 🔒 FIX: reordenar — _confirmar_ ANTES del genérico
    elif data.startswith("admin_rifa_cancelar_confirmar_"):
        await admin_rifa_cancelar_confirmar(update, context)
    elif data.startswith("admin_rifa_cancelar_"):
        await admin_rifa_cancelar(update, context)
    elif data == "admin_rifa_saltar_descripcion":
        return await admin_rifa_saltar_descripcion(update, context)
    elif data.startswith("admin_rifa_pago_"):
        return await admin_rifa_seleccionar_pago(update, context)
    elif data.startswith("admin_rifa_duracion_"):
        return await admin_rifa_seleccionar_duracion(update, context)
    elif data == "admin_rifa_agregar_premio":
        return await admin_rifa_agregar_premio(update, context)
    elif data == "admin_rifa_volver_premios":
        return await admin_rifa_volver_premios(update, context)
    elif data == "admin_rifa_confirmar":
        return await admin_rifa_confirmar(update, context)
    elif data.startswith("admin_rifa_premio_tipo_"):
        return await admin_rifa_seleccionar_tipo_premio(update, context)
    elif data.startswith("admin_rifa_premio_item_"):
        return await admin_rifa_seleccionar_item_premio(update, context)
    elif data == "noop":
        await safe_answer(query)
    elif data == "cancelar_admin_rifa":
        await cancelar_conversacion_admin_rifa(update, context)
        return ConversationHandler.END
    else:
        logger.warning(f"⚠️ Callback de rifas no manejado: {data}")
        await safe_answer(query, "⚠️ Opción no disponible", show_alert=True)
    return ConversationHandler.END

async def cancelar_conversacion_admin_rifa(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if query:
        await safe_answer(query)

    for key in ['admin_rifa_nombre', 'admin_rifa_descripcion', 'admin_rifa_tipo_pago', 'admin_rifa_costo', 'admin_rifa_duracion', 'admin_rifa_premios']:
        context.user_data.pop(key, None)

    texto = "❌ Creación de rifa cancelada."
    keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="admin_rifa_panel")]]
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/rifas.jpg")
    return ConversationHandler.END

# ================= CONVERSATION HANDLER =================

def obtener_conversation_handlers_rifas():
    logger.info("📦 Generando ConversationHandler para rifas...")

    admin_rifa_conv = ConversationHandler(
        entry_points=[
            CallbackQueryHandler(admin_rifa_crear_inicio, pattern="^admin_rifa_crear$"),
        ],
        states={
            ADMIN_RIFA_NOMBRE: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, admin_rifa_recibir_nombre)
            ],
            ADMIN_RIFA_DESCRIPCION: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, admin_rifa_recibir_descripcion),
                CallbackQueryHandler(admin_rifa_saltar_descripcion, pattern="^admin_rifa_saltar_descripcion$")
            ],
            ADMIN_RIFA_TIPO_PAGO: [
                CallbackQueryHandler(admin_rifa_seleccionar_pago, pattern="^admin_rifa_pago_")
            ],
            ADMIN_RIFA_COSTO: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, admin_rifa_recibir_costo)
            ],
            ADMIN_RIFA_DURACION: [
                CallbackQueryHandler(admin_rifa_seleccionar_duracion, pattern="^admin_rifa_duracion_")
            ],
            ADMIN_RIFA_PREMIOS: [
                CallbackQueryHandler(admin_rifa_agregar_premio, pattern="^admin_rifa_agregar_premio$"),
                CallbackQueryHandler(admin_rifa_volver_premios, pattern="^admin_rifa_volver_premios$"),
                CallbackQueryHandler(admin_rifa_confirmar, pattern="^admin_rifa_confirmar$")
            ],
            ADMIN_RIFA_PREMIO_TIPO: [
                CallbackQueryHandler(admin_rifa_seleccionar_tipo_premio, pattern="^admin_rifa_premio_tipo_"),
                CallbackQueryHandler(admin_rifa_volver_premios, pattern="^admin_rifa_volver_premios$")
            ],
            ADMIN_RIFA_PREMIO_ITEM: [
                CallbackQueryHandler(admin_rifa_seleccionar_item_premio, pattern="^admin_rifa_premio_item_"),
                CallbackQueryHandler(admin_rifa_volver_premios, pattern="^admin_rifa_volver_premios$")
            ],
            ADMIN_RIFA_PREMIO_CANTIDAD: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, admin_rifa_recibir_cantidad_premio),
                CallbackQueryHandler(admin_rifa_volver_premios, pattern="^admin_rifa_volver_premios$")
            ],
        },
        fallbacks=[
            CommandHandler("cancelar", cancelar_conversacion_admin_rifa),
            CallbackQueryHandler(cancelar_conversacion_admin_rifa, pattern="^cancelar_admin_rifa$")
        ],
        name="admin_rifas",
        persistent=False,
        allow_reentry=True,
        block=False
    )

    logger.info(f"✅ ConversationHandler de rifas generado: {admin_rifa_conv}")
    return [admin_rifa_conv]

# ================= TAREA PROGRAMADA PARA CIERRE DE RIFA =================

async def verificar_y_finalizar_rifas(context: ContextTypes.DEFAULT_TYPE):
    try:
        from auth_system import obtener_universos
        universos = obtener_universos()
    except Exception as e:
        logger.error(f"❌ Error obteniendo universos: {e}")
        return

    for universo in universos:
        universo_id = universo.get("id")
        if not universo_id or not universo.get("activo", True):
            continue

        try:
            rifas = obtener_rifas_activas(universo_id)
            for rifa in rifas:
                try:
                    fin = datetime.strptime(rifa['fecha_fin'], "%Y-%m-%d %H:%M:%S")
                except (ValueError, TypeError):
                    continue
                if datetime.now() >= fin:
                    logger.info(f"⏰ Finalizando rifa {rifa['id']} en universo {universo_id}")
                    await procesar_fin_rifa(rifa['id'], universo_id, context.bot)
        except Exception as e:
            logger.error(f"❌ Error procesando rifa en universo {universo_id}: {e}")

async def programar_verificacion_rifas(application):
    job_queue = application.job_queue
    if job_queue:
        job_queue.run_repeating(verificar_y_finalizar_rifas, interval=300, first=60)
        logger.info("✅ Verificación de rifas programada (cada 5 minutos)")

# ================= COMANDO /RIFAS =================

async def comando_rifas_global(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    from auth_system import obtener_sesion
    sesion = obtener_sesion(user_id)
    if not sesion:
        await update.message.reply_text("❌ Debes iniciar sesión primero. Usa /start.")
        return

    await comando_rifas(update, context)

# ================= REGISTRO DE HANDLERS =================

def registrar_handlers_rifas():
    return [
        CommandHandler("rifas", comando_rifas_global),
        CallbackQueryHandler(rifas_callback_handler, pattern="^(rifa_|admin_rifa_(?!crear))"),
        CallbackQueryHandler(rifas_callback_handler, pattern="^cancelar_admin_rifa$"),
        CallbackQueryHandler(rifas_callback_handler, pattern="^noop$"),
    ]

def registrar_handlers_rifas_completos(application):
    for handler in registrar_handlers_rifas():
        application.add_handler(handler)

    for conv_handler in obtener_conversation_handlers_rifas():
        application.add_handler(conv_handler, group=2)
        logger.info(f"✅ ConversationHandler añadido con group=2: {conv_handler}")

    logger.info("✅ Todos los handlers de rifas registrados correctamente (incluido ConversationHandler)")

# ================= EXPORTAR =================

__all__ = [
    'comando_rifas',
    'comando_rifas_global',
    'rifas_callback_handler',
    'registrar_handlers_rifas',
    'registrar_handlers_rifas_completos',
    'obtener_conversation_handlers_rifas',
    'programar_verificacion_rifas',
    'procesar_fin_rifa',
    'crear_tablas_rifas',
    'obtener_rifas_activas',
    'obtener_rifa_por_id',
    'comprar_ticket_db',
    'entregar_premio',
    'admin_rifa_crear_inicio',
    'admin_rifa_recibir_nombre',
    'safe_answer',
]
