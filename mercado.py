#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sqlite3
import asyncio
from datetime import datetime, timedelta
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.error import BadRequest
from telegram.ext import (
    ContextTypes, ConversationHandler, CommandHandler,
    MessageHandler, filters, CallbackQueryHandler
)

from log_config import setup_module_logger
logger = setup_module_logger(__name__)

from auth_system import (
    obtener_username, es_admin_global,
    requiere_login, requiere_admin,
    enviar_menu_con_foto  # 🔥 Importamos la función (debe soportar parámetro 'imagen')
)
from database import set_current_universo, get_current_universo, clear_current_universo
from utils import abreviar_numero

# ========== IMPORTAR INVENTARIO (cofres) ==========
from inventario import (
    obtener_inventario_usuario,
    guardar_cofre_usuario,
    EMOJI_COFRE,
    TIPOS_COFRE
)

# ========== IMPORTAR VIP ==========
from vip import obtener_limite_ofertas_compra_vip

# ========== 📢 IMPORTAR NOTIFICACIONES ==========
from notificaciones_config import enviar_notificacion

# ========== 🌙 LUNAS ==========
try:
    from luna import (
        obtener_recursos_luna,
        guardar_recursos_luna,
        obtener_flota_luna,
        guardar_flota_luna,
        obtener_defensas_luna,
        guardar_defensas_luna,
        obtener_luna_por_id,
        obtener_lunas_usuario
    )
    LUNA_DISPONIBLE = True
    logger.info("✅ Sistema de lunas disponible para el mercado")
except ImportError:
    LUNA_DISPONIBLE = False
    def obtener_recursos_luna(*args, **kwargs): return {}
    def guardar_recursos_luna(*args, **kwargs): return False
    def obtener_flota_luna(*args, **kwargs): return {}
    def guardar_flota_luna(*args, **kwargs): return False
    def obtener_defensas_luna(*args, **kwargs): return {}
    def guardar_defensas_luna(*args, **kwargs): return False
    def obtener_luna_por_id(*args, **kwargs): return None
    def obtener_lunas_usuario(*args, **kwargs): return []
    logger.warning("⚠️ Sistema de lunas NO disponible para el mercado")

# ========== 📋 IMPORTAR MISIONES DIARIAS ==========
try:
    from misiones_diarias import actualizar_progreso_por_accion
    MISIONES_DIARIAS_DISPONIBLE = True
except ImportError:
    MISIONES_DIARIAS_DISPONIBLE = False
    def actualizar_progreso_por_accion(*args, **kwargs):
        pass

# ================= 🔒 HELPER: safe_answer =================
async def safe_answer(query, text=None, show_alert=False):
    """
    🔒 FIX: responde el callback_query de forma segura.
    Evita crashes por: Query is too old, query id invalid, already answered.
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

# ================= 🔒 HELPER: edición segura (foto O texto) =================
async def _safe_edit_mercado(query, text=None, **kwargs):
    """
    🔒 FIX: edita mensaje sin fallar si tiene foto. Cae a edit_message_caption.
    Limpia el hack de type(query).edit_message_text(query, ...) por una llamada directa.
    """
    if not query:
        return None
    try:
        return await query.edit_message_text(text=text, **kwargs)
    except BadRequest as e:
        if "no text in the message to edit" in str(e).lower():
            cap_kwargs = {}
            for k in ("parse_mode", "reply_markup", "disable_notification"):
                if k in kwargs and kwargs[k] is not None:
                    cap_kwargs[k] = kwargs[k]
            try:
                return await query.edit_message_caption(caption=text, **cap_kwargs)
            except BadRequest as e2:
                if "message is not modified" in str(e2).lower():
                    logger.debug("ℹ️ Mensaje sin cambios, no se editó (caption).")
                    return None
                raise
        elif "message is not modified" in str(e).lower():
            logger.debug("ℹ️ Mensaje sin cambios, no se editó.")
            return None
        raise

# ================= 🆕 HELPER: IMAGEN DINÁMICA POR ÍTEM =================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGEN_MERCADO_DEFAULT = os.path.join(BASE_DIR, "themas", "mercado_negro.jpg")
IMAGEN_MERCADO_VENTA = os.path.join(BASE_DIR, "themas", "mercado_veta.jpg")
IMAGEN_MERCADO_COMPRA = os.path.join(BASE_DIR, "themas", "mercado_compra.jpg")

def obtener_imagen_item(item_type: str, item_name: str = None) -> str:
    """
    Devuelve la ruta de la imagen del ítem.
    - recurso → themas/{nombre}.jpg (metal.jpg, cristal.jpg, deuterio.jpg)
    - nave → themas/{nave_id}.jpg (cazador_ligero.jpg, crucero.jpg, ...)
    - defensa → themas/{defensa_id}.jpg (lanza_misiles.jpg, laser_ligero.jpg, ...)
    - cofre → themas/cofre.jpg (genérico para todos los cofres)
    Si el archivo no existe, cae a mercado_negro.jpg
    """
    if not item_name:
        return IMAGEN_MERCADO_DEFAULT

    if item_type == 'cofre':
        ruta = os.path.join(BASE_DIR, "themas", "cofre.jpg")
    else:
        # recurso, nave, defensa → todos usan el nombre como archivo
        ruta = os.path.join(BASE_DIR, "themas", f"{item_name}.jpg")

    if os.path.exists(ruta):
        return ruta
    return IMAGEN_MERCADO_DEFAULT

# ================= CONSTANTES =================
DATA_DIR = "data"
os.makedirs(DATA_DIR, exist_ok=True)

def get_db_path(universo_id: int = None) -> str:
    if universo_id is None:
        universo_id = get_current_universo()
    universo_dir = os.path.join(DATA_DIR, "universos", f"universo_{universo_id}", "data")
    os.makedirs(universo_dir, exist_ok=True)
    return os.path.join(universo_dir, "market.db")

ITEMS_POR_PAGINA = 7
MAX_COMPRA_ACTIVAS_BASE = 2  # Limite base (sin VIP)

# Estados para ConversationHandler
(
    SELECCION_TIPO_VENTA,
    SELECCION_NUMERO_ITEM,
    INGRESAR_CANTIDAD_VENTA,
    INGRESAR_PRECIO_VENTA,
    INGRESAR_CANTIDAD_NXT,
    SELECCION_TIPO_ITEM_COMPRA,
    SELECCION_ITEM_COMPRA,
    INGRESAR_CANTIDAD_ITEM_COMPRA,
    ADMIN_SELECCION_TIPO,
    ADMIN_SELECCION_ITEM_NUMERO,
    ADMIN_INGRESAR_PRECIO_UNITARIO,
    ADMIN_INGRESAR_CANTIDAD_LOTE,
    ADMIN_INGRESAR_NUMERO_LOTES,
    ADMIN_CONFIRMAR_LOTES,
    ADMIN_INGRESAR_EDIT_VALOR,
    ESTADO_BUSQUEDA,
) = range(20, 36)

# 🔥 COMISIONES ACTUALIZADAS: 3% + 7% = 10%
COMISION_INICIAL = 0.03   # 3%
COMISION_FINAL = 0.07     # 7%

# ================= CONFIGURACIONES DE ITEMS =================
RECURSOS_CONFIG = {
    'metal': {'nombre': '🔩 Metal', 'icono': '🔩', 'orden': 1},
    'cristal': {'nombre': '💎 Cristal', 'icono': '💎', 'orden': 2},
    'deuterio': {'nombre': '🧪 Deuterio', 'icono': '🧪', 'orden': 3},
    'nxt20': {'nombre': '🪙 NXT-20', 'icono': '🪙', 'orden': 5}
}

# Carga robusta de CONFIG_NAVES y CONFIG_DEFENSAS
CONFIG_NAVES = {}
CONFIG_DEFENSAS = {}

try:
    from flota import CONFIG_NAVES as _CONFIG_NAVES
    CONFIG_NAVES = _CONFIG_NAVES
    logger.info(f"✅ CONFIG_NAVES cargado correctamente: {len(CONFIG_NAVES)} naves")
except ImportError as e:
    logger.error(f"❌ No se pudo importar flota.CONFIG_NAVES: {e}")
    try:
        import flota
        if hasattr(flota, 'CONFIG_NAVES'):
            CONFIG_NAVES = flota.CONFIG_NAVES
            logger.info(f"✅ CONFIG_NAVES cargado desde modulo flota: {len(CONFIG_NAVES)} naves")
        else:
            logger.warning("El modulo flota no tiene CONFIG_NAVES")
    except ImportError:
        pass

try:
    from defensa import CONFIG_DEFENSAS as _CONFIG_DEFENSAS
    CONFIG_DEFENSAS = _CONFIG_DEFENSAS
    logger.info(f"✅ CONFIG_DEFENSAS cargado correctamente: {len(CONFIG_DEFENSAS)} defensas")
except ImportError as e:
    logger.error(f"❌ No se pudo importar defensa.CONFIG_DEFENSAS: {e}")
    try:
        import defensa
        if hasattr(defensa, 'CONFIG_DEFENSAS'):
            CONFIG_DEFENSAS = defensa.CONFIG_DEFENSAS
            logger.info(f"✅ CONFIG_DEFENSAS cargado desde modulo defensa: {len(CONFIG_DEFENSAS)} defensas")
    except ImportError:
        pass

# Defensas que NO se pueden vender ni comprar
DEFENSAS_NO_VENDIBLES = ['cupula_planetaria', 'escudo_artificial']

# ================= FUNCIÓN AUXILIAR DE SANITIZACIÓN =================
def sanitizar_ubicacion(ubicacion: str) -> str:
    """
    Sanitiza una ubicación: si es None, 'None' o 'luna_None', devuelve 'planeta'.
    Si es 'luna_<id>', verifica que el id sea numérico, si no devuelve 'planeta'.
    """
    if ubicacion is None or ubicacion == "None" or ubicacion == "luna_None":
        return "planeta"
    if ubicacion.startswith("luna_"):
        try:
            int(ubicacion.split("_")[1])
            return ubicacion
        except (ValueError, IndexError):
            return "planeta"
    return ubicacion

# ================= BASE DE DATOS =================
def get_db_connection(universo_id: int = None):
    return sqlite3.connect(get_db_path(universo_id))

def crear_tablas(universo_id: int = None):
    conn = get_db_connection(universo_id)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS user_offers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            username TEXT NOT NULL,
            item_type TEXT NOT NULL,
            item_name TEXT NOT NULL,
            cantidad INTEGER NOT NULL,
            precio_base INTEGER NOT NULL,
            offer_type TEXT DEFAULT 'sell',
            estado TEXT DEFAULT 'activo',
            fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            ubicacion TEXT DEFAULT 'planeta'
        )
    """)
    cursor.execute("PRAGMA table_info(user_offers)")
    columnas = [col[1] for col in cursor.fetchall()]
    if 'offer_type' not in columnas:
        cursor.execute("ALTER TABLE user_offers ADD COLUMN offer_type TEXT DEFAULT 'sell'")
        logger.info("🔄 Columna 'offer_type' anadida a user_offers")
    if 'ubicacion' not in columnas:
        cursor.execute("ALTER TABLE user_offers ADD COLUMN ubicacion TEXT DEFAULT 'planeta'")
        logger.info("🔄 Columna 'ubicacion' anadida a user_offers")

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS system_offers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_type TEXT NOT NULL,
            item_name TEXT NOT NULL,
            cantidad INTEGER NOT NULL,
            precio_nxt INTEGER NOT NULL,
            vendedor TEXT DEFAULT 'Mercado Negro',
            estado TEXT DEFAULT 'activo',
            fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS project_fund (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            total_nxt INTEGER DEFAULT 0
        )
    """)
    cursor.execute("INSERT OR IGNORE INTO project_fund (id, total_nxt) VALUES (1, 0)")
    conn.commit()
    conn.close()
    logger.info(f"✅ Tablas de mercado actualizadas para universo {universo_id}")

# ================= FUNCIONES DE UBICACIÓN (PLANETA / LUNA) =================
def obtener_recursos_ubicacion(user_id: int, universo_id: int = None, ubicacion: str = "planeta") -> dict:
    ubicacion = sanitizar_ubicacion(ubicacion)
    if ubicacion.startswith("luna_") and LUNA_DISPONIBLE:
        luna_id = int(ubicacion.split("_")[1])
        return obtener_recursos_luna(user_id, luna_id, universo_id)
    else:
        from recursos import obtener_recursos_usuario
        return obtener_recursos_usuario(user_id, universo_id)

def guardar_recursos_ubicacion(user_id: int, recursos: dict, universo_id: int = None, ubicacion: str = "planeta") -> bool:
    ubicacion = sanitizar_ubicacion(ubicacion)
    if ubicacion.startswith("luna_") and LUNA_DISPONIBLE:
        luna_id = int(ubicacion.split("_")[1])
        return guardar_recursos_luna(user_id, luna_id, recursos, universo_id)
    else:
        from recursos import guardar_recursos_usuario
        return guardar_recursos_usuario(user_id, recursos, universo_id)

def obtener_flota_ubicacion(user_id: int, universo_id: int = None, ubicacion: str = "planeta") -> dict:
    ubicacion = sanitizar_ubicacion(ubicacion)
    if ubicacion.startswith("luna_") and LUNA_DISPONIBLE:
        luna_id = int(ubicacion.split("_")[1])
        return obtener_flota_luna(user_id, luna_id, universo_id)
    else:
        from flota import obtener_flota
        return obtener_flota(user_id, universo_id)

def guardar_flota_ubicacion(user_id: int, flota: dict, universo_id: int = None, ubicacion: str = "planeta") -> bool:
    ubicacion = sanitizar_ubicacion(ubicacion)
    if ubicacion.startswith("luna_") and LUNA_DISPONIBLE:
        luna_id = int(ubicacion.split("_")[1])
        return guardar_flota_luna(user_id, luna_id, flota, universo_id)
    else:
        from flota import guardar_flota
        return guardar_flota(user_id, flota, universo_id)

def obtener_defensas_ubicacion(user_id: int, universo_id: int = None, ubicacion: str = "planeta") -> dict:
    ubicacion = sanitizar_ubicacion(ubicacion)
    if ubicacion.startswith("luna_") and LUNA_DISPONIBLE:
        luna_id = int(ubicacion.split("_")[1])
        return obtener_defensas_luna(user_id, luna_id, universo_id)
    else:
        from defensa import obtener_defensas
        return obtener_defensas(user_id, universo_id)

def guardar_defensas_ubicacion(user_id: int, defensas: dict, universo_id: int = None, ubicacion: str = "planeta") -> bool:
    ubicacion = sanitizar_ubicacion(ubicacion)
    if ubicacion.startswith("luna_") and LUNA_DISPONIBLE:
        luna_id = int(ubicacion.split("_")[1])
        return guardar_defensas_luna(user_id, luna_id, defensas, universo_id)
    else:
        from defensa import guardar_defensas
        return guardar_defensas(user_id, defensas, universo_id)

# ================= FUNCIONES AUXILIARES =================
def obtener_nombre_mostrar(item_type: str, item_name: str) -> str:
    if item_type == 'recurso' and item_name in RECURSOS_CONFIG:
        return RECURSOS_CONFIG[item_name]['nombre']
    elif item_type == 'nave' and item_name in CONFIG_NAVES:
        return f"{CONFIG_NAVES[item_name].get('icono', '🚀')} {CONFIG_NAVES[item_name].get('nombre', item_name)}"
    elif item_type == 'defensa' and item_name in CONFIG_DEFENSAS:
        return f"{CONFIG_DEFENSAS[item_name].get('icono', '🛡️')} {CONFIG_DEFENSAS[item_name].get('nombre', item_name)}"
    elif item_type == 'cofre':
        return f"{EMOJI_COFRE} {item_name}"
    if item_type == 'nave':
        return f"🚀 {item_name.replace('_', ' ').title()}"
    elif item_type == 'defensa':
        return f"🛡️ {item_name.replace('_', ' ').title()}"
    return item_name

def crear_grafico_barras(valor: int, max_esperado: int, ancho: int = 12) -> str:
    if max_esperado == 0:
        return "░" * ancho
    p = min(valor / max_esperado, 1.0)
    llenos = int(p * ancho)
    return "█" * llenos + "░" * (ancho - llenos)

def formatear_tiempo_restante(fecha_creacion_str: str) -> str:
    try:
        fecha_creacion = datetime.strptime(fecha_creacion_str, "%Y-%m-%d %H:%M:%S")
        expira = fecha_creacion + timedelta(hours=24)
        ahora = datetime.now()
        if ahora >= expira:
            return "⏳ EXPIRADA"
        restante = expira - ahora
        # 🔒 FIX: usar total_seconds() en vez de .seconds (bug si > 1 día)
        total_seg = int(restante.total_seconds())
        horas = total_seg // 3600
        minutos = (total_seg % 3600) // 60
        return f"⏳ {horas}h {minutos}m"
    except Exception:
        return "⏳ N/A"

def obtener_estadisticas_mercado(universo_id: int = None) -> dict:
    conn = get_db_connection(universo_id)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM user_offers WHERE estado = 'activo'")
    ofertas_user = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM system_offers WHERE estado = 'activo'")
    ofertas_sys = cursor.fetchone()[0]
    hoy = datetime.now().strftime("%Y-%m-%d")
    ayer = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
    cursor.execute("SELECT COUNT(*) FROM user_offers WHERE estado = 'vendido' AND date(fecha_creacion) = ?", (hoy,))
    ventas_hoy_user = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM system_offers WHERE estado = 'vendido' AND date(fecha_creacion) = ?", (hoy,))
    ventas_hoy_sys = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM user_offers WHERE estado = 'vendido' AND date(fecha_creacion) = ?", (ayer,))
    ventas_ayer_user = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM system_offers WHERE estado = 'vendido' AND date(fecha_creacion) = ?", (ayer,))
    ventas_ayer_sys = cursor.fetchone()[0]
    ventas_hoy = ventas_hoy_user + ventas_hoy_sys
    ventas_ayer = ventas_ayer_user + ventas_ayer_sys
    cursor.execute("SELECT COUNT(*) FROM user_offers WHERE estado = 'vendido'")
    total_user = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM system_offers WHERE estado = 'vendido'")
    total_sys = cursor.fetchone()[0]
    cursor.execute("SELECT item_name, COUNT(*) as total FROM user_offers WHERE estado = 'vendido' GROUP BY item_name ORDER BY total DESC LIMIT 3")
    top_items = cursor.fetchall()
    cursor.execute("SELECT SUM(precio_base) FROM user_offers WHERE estado = 'vendido'")
    nxt_user = cursor.fetchone()[0] or 0
    cursor.execute("SELECT SUM(precio_nxt) FROM system_offers WHERE estado = 'vendido'")
    nxt_sys = cursor.fetchone()[0] or 0
    conn.close()
    if ventas_ayer == 0:
        tendencia = "+100%" if ventas_hoy > 0 else "0%"
        cambio = "subiendo" if ventas_hoy > 0 else "estable"
    else:
        pct = ((ventas_hoy - ventas_ayer) / ventas_ayer) * 100
        tendencia = f"+{pct:.1f}%" if pct > 0 else f"{pct:.1f}%"
        cambio = "subiendo" if pct > 0 else "bajando" if pct < 0 else "estable"
    return {
        'ofertas_activas': ofertas_user + ofertas_sys,
        'ventas_hoy': ventas_hoy,
        'ventas_ayer': ventas_ayer,
        'tendencia': tendencia,
        'cambio': cambio,
        'total_ventas': total_user + total_sys,
        'top_items': top_items,
        'volumen_nxt': nxt_user + nxt_sys,
    }

# ================= FUNCIONES DE DATOS =================
def listar_ofertas_sistema(estado: str = 'activo', universo_id: int = None):
    conn = get_db_connection(universo_id)
    cursor = conn.cursor()
    cursor.execute("SELECT id, item_type, item_name, cantidad, precio_nxt, fecha_creacion FROM system_offers WHERE estado = ? ORDER BY precio_nxt ASC, fecha_creacion ASC", (estado,))
    ofertas = cursor.fetchall()
    conn.close()
    return ofertas

def listar_ofertas_usuario(estado: str = 'activo', user_id: int = None, universo_id: int = None):
    conn = get_db_connection(universo_id)
    cursor = conn.cursor()
    if user_id:
        cursor.execute("SELECT id, user_id, username, item_type, item_name, cantidad, precio_base, offer_type, fecha_creacion, ubicacion FROM user_offers WHERE estado = ? AND user_id = ? ORDER BY precio_base ASC, fecha_creacion ASC", (estado, user_id))
    else:
        cursor.execute("SELECT id, user_id, username, item_type, item_name, cantidad, precio_base, offer_type, fecha_creacion, ubicacion FROM user_offers WHERE estado = ? ORDER BY precio_base ASC, fecha_creacion ASC", (estado,))
    ofertas = cursor.fetchall()
    conn.close()
    return ofertas

def obtener_oferta_usuario(oferta_id: int, universo_id: int = None):
    conn = get_db_connection(universo_id)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM user_offers WHERE id = ?", (oferta_id,))
    oferta = cursor.fetchone()
    conn.close()
    return oferta

def obtener_oferta_sistema(oferta_id: int, universo_id: int = None):
    conn = get_db_connection(universo_id)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM system_offers WHERE id = ?", (oferta_id,))
    oferta = cursor.fetchone()
    conn.close()
    return oferta

def actualizar_estado_oferta_usuario(oferta_id: int, nuevo_estado: str, universo_id: int = None):
    conn = get_db_connection(universo_id)
    cursor = conn.cursor()
    cursor.execute("UPDATE user_offers SET estado = ? WHERE id = ?", (nuevo_estado, oferta_id))
    conn.commit()
    conn.close()

def actualizar_oferta_sistema(oferta_id: int, universo_id: int = None, **kwargs):
    campos = [f"{k} = ?" for k in kwargs]
    valores = list(kwargs.values())
    valores.append(oferta_id)
    conn = get_db_connection(universo_id)
    cursor = conn.cursor()
    cursor.execute(f"UPDATE system_offers SET {', '.join(campos)} WHERE id = ?", valores)
    conn.commit()
    success = cursor.rowcount > 0
    conn.close()
    return success

def eliminar_oferta_sistema(oferta_id: int, universo_id: int = None):
    return actualizar_oferta_sistema(oferta_id, universo_id, estado='inactivo')

def crear_oferta_usuario(user_id: int, username: str, item_type: str, item_name: str, cantidad: int, precio_base: int, offer_type: str = 'sell', universo_id: int = None, ubicacion: str = "planeta") -> int:
    ubicacion = sanitizar_ubicacion(ubicacion)
    conn = get_db_connection(universo_id)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO user_offers (user_id, username, item_type, item_name, cantidad, precio_base, offer_type, ubicacion) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                   (user_id, username, item_type, item_name, cantidad, precio_base, offer_type, ubicacion))
    conn.commit()
    oferta_id = cursor.lastrowid
    conn.close()
    return oferta_id

def crear_multiples_ofertas_sistema(item_type: str, item_name: str, cantidad_por_lote: int, precio_unitario: int, numero_lotes: int, universo_id: int = None) -> list:
    ids = []
    conn = get_db_connection(universo_id)
    cursor = conn.cursor()
    for _ in range(numero_lotes):
        cursor.execute("INSERT INTO system_offers (item_type, item_name, cantidad, precio_nxt) VALUES (?, ?, ?, ?)", (item_type, item_name, cantidad_por_lote, precio_unitario))
        ids.append(cursor.lastrowid)
    conn.commit()
    conn.close()
    return ids

def obtener_fondo_proyecto(universo_id: int = None) -> int:
    conn = get_db_connection(universo_id)
    cursor = conn.cursor()
    cursor.execute("SELECT total_nxt FROM project_fund WHERE id = 1")
    row = cursor.fetchone()
    conn.close()
    return row[0] if row else 0

def sumar_fondo_proyecto(cantidad: int, universo_id: int = None):
    conn = get_db_connection(universo_id)
    cursor = conn.cursor()
    cursor.execute("UPDATE project_fund SET total_nxt = total_nxt + ? WHERE id = 1", (cantidad,))
    conn.commit()
    conn.close()

def descontar_comision_inicial(precio_base: int) -> int:
    return int(precio_base * COMISION_INICIAL)

def descontar_comision_final(precio_base: int) -> int:
    return int(precio_base * COMISION_FINAL)

def contar_ofertas_compra_activas(user_id: int, universo_id: int = None) -> int:
    conn = get_db_connection(universo_id)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM user_offers WHERE user_id = ? AND offer_type = 'buy' AND estado = 'activo'", (user_id,))
    count = cursor.fetchone()[0]
    conn.close()
    return count

def expirar_ofertas_usuario(universo_id: int = None):
    conn = get_db_connection(universo_id)
    cursor = conn.cursor()
    limite = (datetime.now() - timedelta(hours=24)).strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute("SELECT id, user_id, item_type, item_name, cantidad, precio_base, offer_type, ubicacion FROM user_offers WHERE estado = 'activo' AND fecha_creacion < ?", (limite,))
    ofertas = cursor.fetchall()
    for o in ofertas:
        oferta_id, user_id, item_type, item_name, cantidad, precio_base, offer_type, ubicacion = o
        try:
            if offer_type == 'sell':
                sumar_item_usuario(user_id, item_type, item_name, cantidad, universo_id, ubicacion)
            else:
                from recursos import obtener_recursos_usuario, guardar_recursos_usuario
                r = obtener_recursos_usuario(user_id, universo_id)  # Siempre planeta
                r['nxt20'] = r.get('nxt20', 0) + precio_base
                guardar_recursos_usuario(user_id, r, universo_id)
        except Exception as e:
            logger.error(f"Error al devolver items/NXT en expiracion: {e}")
        cursor.execute("UPDATE user_offers SET estado = 'expirado' WHERE id = ?", (oferta_id,))
    conn.commit()
    conn.close()

def restar_item_usuario(user_id: int, tipo: str, nombre: str, cantidad: int, universo_id: int = None, ubicacion: str = "planeta") -> bool:
    ubicacion = sanitizar_ubicacion(ubicacion)
    if tipo == 'recurso':
        r = obtener_recursos_ubicacion(user_id, universo_id, ubicacion)
        if r.get(nombre, 0) < cantidad:
            return False
        r[nombre] = r.get(nombre, 0) - cantidad
        guardar_recursos_ubicacion(user_id, r, universo_id, ubicacion)
        return True
    elif tipo == 'nave':
        try:
            f = obtener_flota_ubicacion(user_id, universo_id, ubicacion)
            if f.get(nombre, 0) < cantidad:
                return False
            f[nombre] = f.get(nombre, 0) - cantidad
            guardar_flota_ubicacion(user_id, f, universo_id, ubicacion)
            return True
        except Exception as e:
            logger.error(f"Error restar nave {nombre}: {e}")
            return False
    elif tipo == 'defensa':
        d = obtener_defensas_ubicacion(user_id, universo_id, ubicacion)
        if d.get(nombre, 0) < cantidad:
            return False
        d[nombre] = d.get(nombre, 0) - cantidad
        guardar_defensas_ubicacion(user_id, d, universo_id, ubicacion)
        return True
    elif tipo == 'cofre':
        inventario_actual = obtener_inventario_usuario(user_id, universo_id)
        if inventario_actual.get(nombre, 0) < cantidad:
            return False
        from database import load_json, save_json
        inv_data = load_json("inventario.json", {}, universo_id=universo_id)
        uid = str(user_id)
        if uid not in inv_data:
            inv_data[uid] = {"cofres": {}}
        cofres = inv_data[uid].get("cofres", {})
        cofres[nombre] = cofres.get(nombre, 0) - cantidad
        if cofres[nombre] <= 0:
            del cofres[nombre]
        inv_data[uid]["cofres"] = cofres
        save_json("inventario.json", inv_data, universo_id=universo_id)
        return True
    return False

def sumar_item_usuario(user_id: int, tipo: str, nombre: str, cantidad: int, universo_id: int = None, ubicacion: str = "planeta") -> bool:
    ubicacion = sanitizar_ubicacion(ubicacion)
    if tipo == 'recurso':
        r = obtener_recursos_ubicacion(user_id, universo_id, ubicacion)
        r[nombre] = r.get(nombre, 0) + cantidad
        guardar_recursos_ubicacion(user_id, r, universo_id, ubicacion)
        return True
    elif tipo == 'nave':
        f = obtener_flota_ubicacion(user_id, universo_id, ubicacion)
        f[nombre] = f.get(nombre, 0) + cantidad
        guardar_flota_ubicacion(user_id, f, universo_id, ubicacion)
        return True
    elif tipo == 'defensa':
        d = obtener_defensas_ubicacion(user_id, universo_id, ubicacion)
        d[nombre] = d.get(nombre, 0) + cantidad
        guardar_defensas_ubicacion(user_id, d, universo_id, ubicacion)
        return True
    elif tipo == 'cofre':
        cofre_tipo = nombre.split()[-1]
        guardar_cofre_usuario(user_id, cofre_tipo, cantidad, universo_id)
        return True
    return False

def obtener_items_usuario(user_id: int, tipo: str = None, universo_id: int = None, incluir_lunas: bool = True) -> list:
    items = []

    # ---- PLANETA ----
    from recursos import obtener_recursos_usuario
    r = obtener_recursos_usuario(user_id, universo_id)
    if tipo is None or tipo == 'recurso':
        for rid in ['metal', 'cristal', 'deuterio']:
            cant = r.get(rid, 0)
            if cant > 0:
                items.append(('recurso', rid, RECURSOS_CONFIG[rid]['nombre'], cant, 'planeta'))

    if tipo is None or tipo == 'nave':
        if not CONFIG_NAVES:
            try:
                from flota import CONFIG_NAVES as CN
                CONFIG_NAVES.update(CN)
            except Exception:
                pass
        try:
            from flota import obtener_flota
            f = obtener_flota(user_id, universo_id)
            for nave, cant in f.items():
                if cant > 0:
                    if nave in CONFIG_NAVES:
                        nombre = f"{CONFIG_NAVES[nave].get('icono', '🚀')} {CONFIG_NAVES[nave].get('nombre', nave)}"
                    else:
                        nombre = f"🚀 {nave.replace('_', ' ').title()}"
                    items.append(('nave', nave, nombre, cant, 'planeta'))
        except Exception as e:
            logger.error(f"Error obteniendo naves del planeta: {e}")

    if tipo is None or tipo == 'defensa':
        if not CONFIG_DEFENSAS:
            try:
                from defensa import CONFIG_DEFENSAS as CD
                CONFIG_DEFENSAS.update(CD)
            except Exception:
                pass
        try:
            from defensa import obtener_defensas
            d = obtener_defensas(user_id, universo_id)
            for def_id, cant in d.items():
                if cant > 0:
                    if def_id in DEFENSAS_NO_VENDIBLES:
                        continue
                    if def_id in CONFIG_DEFENSAS:
                        nombre = f"{CONFIG_DEFENSAS[def_id].get('icono', '🛡️')} {CONFIG_DEFENSAS[def_id].get('nombre', def_id)}"
                    else:
                        nombre = f"🛡️ {def_id.replace('_', ' ').title()}"
                    items.append(('defensa', def_id, nombre, cant, 'planeta'))
        except Exception as e:
            logger.error(f"Error obteniendo defensas del planeta: {e}")

    # ---- COFRES (planeta) ----
    if tipo is None or tipo == 'cofre':
        inventario = obtener_inventario_usuario(user_id, universo_id)
        for cofre_tipo in TIPOS_COFRE:
            clave = f"Cofre {cofre_tipo}"
            cant = inventario.get(clave, 0)
            if cant > 0:
                items.append(('cofre', clave, clave, cant, 'planeta'))

    # ---- LUNAS ----
    if incluir_lunas and LUNA_DISPONIBLE:
        try:
            lunas = obtener_lunas_usuario(user_id, universo_id)
            for luna in lunas:
                luna_id = luna["id"]
                coords = luna["coordenadas"]
                ubicacion = f"luna_{luna_id}"
                label = f"🌙 Luna {coords['galaxia']}:{coords['sistema']}:{coords['orbita']}"

                if tipo is None or tipo == 'recurso':
                    rl = obtener_recursos_luna(user_id, luna_id, universo_id)
                    for rid in ['metal', 'cristal', 'deuterio']:
                        cant = rl.get(rid, 0)
                        if cant > 0:
                            items.append(('recurso', rid, f"{RECURSOS_CONFIG[rid]['nombre']} ({label})", cant, ubicacion))

                if tipo is None or tipo == 'nave':
                    try:
                        fl = obtener_flota_luna(user_id, luna_id, universo_id)
                        for nave, cant in fl.items():
                            if cant > 0:
                                if nave in CONFIG_NAVES:
                                    nombre = f"{CONFIG_NAVES[nave].get('icono', '🚀')} {CONFIG_NAVES[nave].get('nombre', nave)} ({label})"
                                else:
                                    nombre = f"🚀 {nave.replace('_', ' ').title()} ({label})"
                                items.append(('nave', nave, nombre, cant, ubicacion))
                    except Exception as e:
                        logger.error(f"Error obteniendo naves de luna {luna_id}: {e}")

                if tipo is None or tipo == 'defensa':
                    try:
                        dl = obtener_defensas_luna(user_id, luna_id, universo_id)
                        for def_id, cant in dl.items():
                            if cant > 0:
                                if def_id in DEFENSAS_NO_VENDIBLES:
                                    continue
                                if def_id in CONFIG_DEFENSAS:
                                    nombre = f"{CONFIG_DEFENSAS[def_id].get('icono', '🛡️')} {CONFIG_DEFENSAS[def_id].get('nombre', def_id)} ({label})"
                                else:
                                    nombre = f"🛡️ {def_id.replace('_', ' ').title()} ({label})"
                                items.append(('defensa', def_id, nombre, cant, ubicacion))
                    except Exception as e:
                        logger.error(f"Error obteniendo defensas de luna {luna_id}: {e}")
        except Exception as e:
            logger.error(f"Error obteniendo lunas para items: {e}")

    return items

def obtener_items_posibles(tipo: str) -> list:
    items = []
    if tipo == 'recurso':
        for rid, cfg in RECURSOS_CONFIG.items():
            if rid != 'nxt20':
                items.append((rid, cfg['nombre'], cfg['icono']))
    elif tipo == 'nave':
        for nid, cfg in CONFIG_NAVES.items():
            items.append((nid, cfg.get('nombre', nid), cfg.get('icono', '🚀')))
    elif tipo == 'defensa':
        for did, cfg in CONFIG_DEFENSAS.items():
            if did in DEFENSAS_NO_VENDIBLES:
                continue
            items.append((did, cfg.get('nombre', did), cfg.get('icono', '🛡️')))
    elif tipo == 'cofre':
        for cofre_tipo in TIPOS_COFRE:
            nombre = f"Cofre {cofre_tipo}"
            items.append((nombre, nombre, EMOJI_COFRE))
    return items

# ================= 📢 FUNCION DE NOTIFICACION =================
async def _enviar_notificacion_oferta(
    user_id: int,
    username: str,
    item_type: str,
    item_name: str,
    cantidad: int,
    precio_base: int,
    offer_type: str,
    oferta_id: int,
    universo_id: int,
    bot,
    tipo_origen: str = 'usuario',
    ubicacion: str = 'planeta'
):
    nombre = obtener_nombre_mostrar(item_type, item_name)

    if offer_type == 'sell':
        icono = "💰"
        tipo_texto = "VENTA"
        detalle = f"📦 {nombre} x{cantidad}\n💸 Precio: {precio_base} NXT-20"
    else:
        icono = "🛒"
        tipo_texto = "COMPRA"
        detalle = f"📦 {nombre} x{cantidad}\n💵 Ofrece: {precio_base} NXT-20"

    if tipo_origen == 'sistema':
        vendedor = "🏛️ Mercado Negro"
        user_mention = "Sistema"
    else:
        vendedor = f"👤 @{username}"
        user_mention = f"@{username}"

    ubicacion_texto = ""
    if ubicacion != "planeta":
        if ubicacion.startswith("luna_"):
            try:
                luna_id = int(ubicacion.split("_")[1])
                luna = obtener_luna_por_id(luna_id, universo_id)
                if luna:
                    coords = luna.get("coordenadas", {})
                    ubicacion_texto = f" 🌙 Luna {coords.get('galaxia', '?')}:{coords.get('sistema', '?')}:{coords.get('orbita', '?')}"
            except Exception as e:
                # 🔒 FIX: no crashear si falla obtener_luna_por_id
                logger.warning(f"⚠️ No se pudo obtener luna {ubicacion}: {e}")

    mensaje = (
        f"{icono} <b>NUEVA OFERTA EN EL MERCADO NEGRO</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"{vendedor} · {tipo_texto}\n"
        f"{detalle}\n"
        f"📍 Ubicación: {ubicacion_texto if ubicacion_texto else '🌍 Planeta'}\n"
        f"🔹 ID: {oferta_id}\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"📌 La oferta estará activa 24h."
    )

    await enviar_notificacion(
        tipo="mercado_negro",
        mensaje=mensaje,
        bot=bot,
        parse_mode="HTML"
    )

# ================= FUNCIONES DE REGISTRO =================
def registrar_oferta_usuario_db(user_id: int, username: str, item_type: str, item_name: str, cantidad: int, precio_base: int, offer_type: str = 'sell', universo_id: int = None, ubicacion: str = "planeta"):
    ubicacion = sanitizar_ubicacion(ubicacion)
    comision = descontar_comision_inicial(precio_base)
    r = obtener_recursos_ubicacion(user_id, universo_id, 'planeta')
    if r.get('nxt20', 0) < comision:
        return None, "❌ No tienes suficientes NXT-20 en tu planeta para pagar la comisión inicial (3%)."
    r['nxt20'] = r.get('nxt20', 0) - comision
    guardar_recursos_ubicacion(user_id, r, universo_id, 'planeta')
    oferta_id = crear_oferta_usuario(user_id, username, item_type, item_name, cantidad, precio_base, offer_type, universo_id, ubicacion)
    sumar_fondo_proyecto(comision, universo_id)
    
    if MISIONES_DIARIAS_DISPONIBLE:
        actualizar_progreso_por_accion(user_id, "mercado_ofertas_creadas", 1, universo_id)
    
    return oferta_id, comision

# ================= TECLADOS =================
# 🔥 FIX: Estas funciones devuelven LISTA de listas, NO InlineKeyboardMarkup.

def mercado_principal_keyboard(user_id: int) -> list:
    keyboard = [
        [InlineKeyboardButton("📦 VER OFERTAS", callback_data="mercado_ver")],
        [InlineKeyboardButton("💰 VENDER", callback_data="mercado_vender")],
        [InlineKeyboardButton("🔍 BUSQUEDA RAPIDA", callback_data="mercado_buscar")],
        [InlineKeyboardButton("📋 MIS OFERTAS", callback_data="mercado_mis_ventas")],
    ]
    if es_admin_global(user_id):
        keyboard.append([InlineKeyboardButton("⚙️ ADMIN MERCADO NEGRO", callback_data="mercado_admin")])
    keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal")])
    return keyboard

def seleccionar_tipo_venta_keyboard() -> list:
    keyboard = [
        [InlineKeyboardButton("🔩 RECURSOS", callback_data="mercado_venta_tipo_recurso")],
        [InlineKeyboardButton("🚀 NAVES", callback_data="mercado_venta_tipo_nave")],
        [InlineKeyboardButton("🛡️ DEFENSAS", callback_data="mercado_venta_tipo_defensa")],
        [InlineKeyboardButton("📦 COFRES", callback_data="mercado_venta_tipo_cofre")],
        [InlineKeyboardButton("🪙 NXT-20", callback_data="mercado_venta_tipo_nxt20")],
        [InlineKeyboardButton("❌ CANCELAR", callback_data="cancelar_venta")],
    ]
    return keyboard

def admin_panel_keyboard() -> list:
    keyboard = [
        [InlineKeyboardButton("➕ CREAR OFERTAS", callback_data="mercado_admin_crear")],
        [InlineKeyboardButton("📋 LISTAR OFERTAS", callback_data="mercado_admin_listar")],
        [InlineKeyboardButton("✏️ EDITAR", callback_data="mercado_admin_editar")],
        [InlineKeyboardButton("🗑️ ELIMINAR", callback_data="mercado_admin_eliminar")],
        [InlineKeyboardButton("💰 VER FONDO", callback_data="mercado_admin_fondo")],
        [InlineKeyboardButton("◀️ VOLVER", callback_data="mercado_principal")],
    ]
    return keyboard

def admin_tipo_oferta_keyboard() -> list:
    keyboard = [
        [InlineKeyboardButton("🚀 NAVE", callback_data="mercado_admin_tipo_nave")],
        [InlineKeyboardButton("🛡️ DEFENSA", callback_data="mercado_admin_tipo_defensa")],
        [InlineKeyboardButton("🔩 RECURSO", callback_data="mercado_admin_tipo_recurso")],
        [InlineKeyboardButton("📦 COFRE", callback_data="mercado_admin_tipo_cofre")],
        [InlineKeyboardButton("❌ CANCELAR", callback_data="cancelar_admin")],
    ]
    return keyboard

def admin_ofertas_paginador(ofertas, pagina=0, accion="listar"):
    kb = []
    start = pagina * ITEMS_POR_PAGINA
    end = min(start + ITEMS_POR_PAGINA, len(ofertas))
    for oferta in ofertas[start:end]:
        oferta_id, item_type, item_name, cantidad, precio, _ = oferta[:6]
        if item_type == 'defensa' and item_name in DEFENSAS_NO_VENDIBLES:
            continue
        nombre_mostrar = f"{item_type}: {item_name} x{cantidad} - {precio} NXT"
        callback = f"mercado_admin_{accion}_select:{oferta_id}"
        kb.append([InlineKeyboardButton(nombre_mostrar[:40], callback_data=callback)])
    nav = []
    if pagina > 0:
        nav.append(InlineKeyboardButton("⬅️ ANTERIOR", callback_data=f"mercado_admin_{accion}_page:{pagina-1}"))
    if end < len(ofertas):
        nav.append(InlineKeyboardButton("➡️ SIGUIENTE", callback_data=f"mercado_admin_{accion}_page:{pagina+1}"))
    if nav:
        kb.append(nav)
    kb.append([InlineKeyboardButton("❌ CANCELAR", callback_data="mercado_admin")])
    return kb

def confirmar_keyboard(accion: str, oferta_id: int) -> list:
    kb = [
        [InlineKeyboardButton("✅ SI", callback_data=f"mercado_admin_{accion}_confirm:{oferta_id}")],
        [InlineKeyboardButton("❌ NO", callback_data="cancelar_admin")],
    ]
    return kb

# ================= FUNCIONES DE CANCELACION GLOBAL =================
async def cancelar_conversacion(update: Update, context: ContextTypes.DEFAULT_TYPE, silencioso: bool = False):
    keys_to_clear = [
        'venta_tipo', 'venta_items', 'venta_item_tipo', 'venta_item_nombre',
        'venta_item_cantidad_max', 'venta_item_nombre_mostrar', 'venta_cantidad',
        'venta_item_ubicacion',
        'busqueda_items_lista', 'busqueda_filtro', 'ofertas_filtradas', 'ofertas_pagina',
        'busqueda_item_seleccionado',
        'admin_crear_tipo', 'admin_crear_items', 'admin_crear_item_id', 'admin_crear_item_nombre',
        'admin_crear_precio', 'admin_crear_cantidad', 'admin_crear_lotes',
        'admin_ofertas', 'admin_pagina', 'admin_edit_id', 'admin_edit_campo', 'admin_eliminar_id',
        'compra_cantidad_nxt', 'compra_tipo_item', 'compra_items_disponibles', 'compra_item_seleccionado',
        'compra_cantidad_item', 'compra_precio_unitario', 'compra_ubicacion',
        'luna_actual'
    ]
    for key in keys_to_clear:
        context.user_data.pop(key, None)

    if silencioso:
        return ConversationHandler.END

    # 🔒 FIX: responder de forma segura y manejar caso sin message ni callback
    if update.callback_query:
        await safe_answer(update.callback_query)
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="mercado_principal")]]
        try:
            await enviar_menu_con_foto(update, "❌ Operacion cancelada.", keyboard, "HTML", imagen="themas/mercado_negro.jpg")
        except Exception as e:
            logger.error(f"❌ Error mostrando cancelación: {e}")
    elif update.message:
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="mercado_principal")]]
        try:
            await enviar_menu_con_foto(update, "❌ Operacion cancelada.", keyboard, "HTML", imagen="themas/mercado_negro.jpg")
        except Exception as e:
            logger.error(f"❌ Error mostrando cancelación: {e}")
    else:
        logger.warning("⚠️ cancelar_conversacion: update sin callback_query ni message")

    return ConversationHandler.END

# ================= HANDLERS PRINCIPALES (JUGADORES) =================
@requiere_login
async def mercado_principal(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        query = update.callback_query
        if not query:
            return
        # 🔒 FIX: usar safe_answer
        await safe_answer(query)

        user_id = query.from_user.id
        username_tag = obtener_username(user_id)
        universo_id = get_current_universo() or context.user_data.get('universo_id')
        old = get_current_universo()
        set_current_universo(universo_id)
        try:
            if LUNA_DISPONIBLE:
                luna_id = context.user_data.get('luna_actual')
                context.user_data['luna_actual'] = luna_id
            else:
                context.user_data.pop('luna_actual', None)

            crear_tablas(universo_id)
            expirar_ofertas_usuario(universo_id)
            stats = obtener_estadisticas_mercado(universo_id)
            max_ventas = max(stats['ventas_hoy'], stats['ventas_ayer'], 1)
            barras_hoy = crear_grafico_barras(stats['ventas_hoy'], max_ventas, 12)
            barras_ayer = crear_grafico_barras(stats['ventas_ayer'], max_ventas, 12)
            if stats['cambio'] == "subiendo":
                emoji = "🔥"; estado = f"Subio {stats['tendencia']}"
            elif stats['cambio'] == "bajando":
                emoji = "❄️"; estado = f"Bajo {stats['tendencia']}"
            else:
                emoji = "⚖️"; estado = "Estable"
            top_texto = ""
            if stats['top_items'] and stats['total_ventas'] > 0:
                for i, (item, total) in enumerate(stats['top_items'], 1):
                    nombre = item
                    if item == 'metal': nombre = '🔩 Metal'
                    elif item == 'cristal': nombre = '💎 Cristal'
                    elif item == 'deuterio': nombre = '🧪 Deuterio'
                    elif item == 'nxt20': nombre = '🪙 NXT'
                    top_texto += f"{i}. {nombre} - {total}\n"
            texto = (
                f"🌀 ──────────────── 🌀\n"
                f"          💰 MERCADO NEGRO - {username_tag}\n"
                f"🌀 ──────────────── 🌀\n\n"
                f"🌌 Universo: {universo_id}\n\n"
                f"📊 ESTADISTICAS DEL MERCADO\n"
                f"━━━━━━━━━━━━━━━━━━━━\n"
                f"📦 Ofertas activas      {stats['ofertas_activas']}\n"
                f"🪙 Volumen total        {abreviar_numero(stats['volumen_nxt'])} NXT\n\n"
                f"📈 TENDENCIA DIARIA {emoji}\n"
                f"━━━━━━━━━━━━━━━━━━━━\n"
                f"Hoy: {stats['ventas_hoy']} ventas    {barras_hoy} {stats['tendencia']}\n"
                f"Ayer: {stats['ventas_ayer']} ventas   {barras_ayer}\n"
                f"Estado: {estado}\n"
            )
            if top_texto:
                texto += f"\n🏆 TOP 3 MAS VENDIDOS\n━━━━━━━━━━━━━━━━━━━━\n{top_texto}"
            texto += f"\n\n📌 Comision total: 10% (3% inicial + 7% final)\n📌 Ofertas duran 24h\n📌 Ordenadas de mas baratas a mas caras\n\n🌀 ──────────────── 🌀"
            
            keyboard = mercado_principal_keyboard(user_id)
            await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/mercado_negro.jpg")
        finally:
            if old: set_current_universo(old)
            else: clear_current_universo()
    except Exception as e:
        logger.error(f"❌ Error en mercado_principal: {e}", exc_info=True)
        if update.callback_query:
            try:
                await _safe_edit_mercado(
                    update.callback_query,
                    text=f"❌ Error interno: {str(e)[:200]}",
                    parse_mode="HTML"
                )
            except Exception:
                pass

@requiere_login
async def mercado_ver_ofertas(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        query = update.callback_query
        await safe_answer(query)

        universo_id = get_current_universo() or context.user_data.get('universo_id')
        old = get_current_universo()
        set_current_universo(universo_id)
        try:
            expirar_ofertas_usuario(universo_id)
            context.user_data.pop('busqueda_filtro', None)
            context.user_data.pop('busqueda_item_seleccionado', None)
            ofertas_user = listar_ofertas_usuario('activo', None, universo_id)
            ofertas_sys = listar_ofertas_sistema('activo', universo_id)
            all_ofertas = [('sistema', o) for o in ofertas_sys] + [('usuario', o) for o in ofertas_user]
            if not all_ofertas:
                texto = "🌀 ──────────────── 🌀\n📦 OFERTAS ACTIVAS\n🌀 ──────────────── 🌀\n\n📭 No hay ofertas activas en este momento.\n\n💡 Las ofertas de compra (🛒) aparecen con el item que deseas recibir, no con NXT-20. Busca por el nombre del item que quieras adquirir."
                keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="mercado_principal")]]
                await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/mercado_negro.jpg")
                return
            context.user_data['ofertas_filtradas'] = all_ofertas
            context.user_data['ofertas_pagina'] = 0
            await mostrar_pagina_ofertas_compra(update, context, 0)
        finally:
            if old: set_current_universo(old)
            else: clear_current_universo()
    except Exception as e:
        logger.error(f"❌ Error en mercado_ver_ofertas: {e}", exc_info=True)
        if update.callback_query:
            try:
                await _safe_edit_mercado(
                    update.callback_query,
                    text=f"❌ Error interno: {str(e)[:200]}"
                )
            except Exception:
                pass

async def mostrar_pagina_ofertas_compra(update, context, pagina: int):
    query = update.callback_query
    all_ofertas = context.user_data.get('ofertas_filtradas', [])
    total_paginas = max(1, (len(all_ofertas) + ITEMS_POR_PAGINA - 1) // ITEMS_POR_PAGINA)
    pagina = max(0, min(pagina, total_paginas - 1))
    start = pagina * ITEMS_POR_PAGINA
    end = min(start + ITEMS_POR_PAGINA, len(all_ofertas))
    ofertas_pagina = all_ofertas[start:end]
    texto = f"🌀 ──────────────── 🌀\n📦 COMPRAR - Pagina {pagina+1}/{total_paginas}\n🌀 ──────────────── 🌀\n\n"
    kb = []
    for tipo, oferta in ofertas_pagina:
        if tipo == 'sistema':
            o = oferta
            item_type, item_name, cantidad, precio = o[1], o[2], o[3], o[4]
            if item_type == 'defensa' and item_name in DEFENSAS_NO_VENDIBLES:
                continue
            nombre = obtener_nombre_mostrar(item_type, item_name)
            texto_item = f"🏛️ {nombre} x{cantidad} - {precio} NXT"
            callback = f"mercado_comprar_sistema_{o[0]}"
        else:
            o = oferta
            oferta_id, user_id, username, item_type, item_name, cantidad, precio_base, offer_type, fecha, ubicacion = o[:10]
            nombre = obtener_nombre_mostrar(item_type, item_name)
            if offer_type == 'sell':
                icono = "👤"
                texto_item = f"{icono} @{username} - {nombre} x{cantidad} - {precio_base} NXT"
            else:
                icono = "🛒"
                texto_item = f"{icono} @{username} - COMPRA {nombre} x{cantidad} (ofrece {precio_base} NXT-20)"
            callback = f"mercado_comprar_usuario_{oferta_id}"
        kb.append([InlineKeyboardButton(texto_item, callback_data=callback)])
    nav = []
    if pagina > 0:
        nav.append(InlineKeyboardButton("⬅️ ANTERIOR", callback_data=f"mercado_ver_page:{pagina-1}"))
    if pagina < total_paginas - 1:
        nav.append(InlineKeyboardButton("➡️ SIGUIENTE", callback_data=f"mercado_ver_page:{pagina+1}"))
    if nav:
        kb.append(nav)
    kb.append([InlineKeyboardButton("🔍 BUSQUEDA", callback_data="mercado_buscar")])
    kb.append([InlineKeyboardButton("◀️ VOLVER", callback_data="mercado_principal")])
    # 🔥 Lista general → imagen genérica del mercado
    await enviar_menu_con_foto(update, texto, kb, "HTML", imagen="themas/mercado_negro.jpg")

async def mercado_ver_page(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    try:
        pagina = int(query.data.split(':')[1])
    except (ValueError, IndexError):
        pagina = 0
    await mostrar_pagina_ofertas_compra(update, context, pagina)

# ================= BUSQUEDA RAPIDA =================
@requiere_login
async def mercado_buscar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        query = update.callback_query
        await safe_answer(query)

        for key in ['busqueda_items_lista', 'busqueda_filtro', 'ofertas_filtradas', 'ofertas_pagina', 'busqueda_item_seleccionado']:
            context.user_data.pop(key, None)

        items_lista = []
        for rid, cfg in RECURSOS_CONFIG.items():
            items_lista.append({'tipo': 'recurso', 'id': rid, 'nombre': cfg['nombre'], 'icono': cfg['icono']})
        for nave, cfg in CONFIG_NAVES.items():
            items_lista.append({'tipo': 'nave', 'id': nave, 'nombre': f"{cfg.get('icono','🚀')} {cfg.get('nombre',nave)}", 'icono': cfg.get('icono','🚀')})
        for d, cfg in CONFIG_DEFENSAS.items():
            if d in DEFENSAS_NO_VENDIBLES:
                continue
            items_lista.append({'tipo': 'defensa', 'id': d, 'nombre': f"{cfg.get('icono','🛡️')} {cfg.get('nombre',d)}", 'icono': cfg.get('icono','🛡️')})
        for cofre_tipo in TIPOS_COFRE:
            nombre = f"Cofre {cofre_tipo}"
            items_lista.append({'tipo': 'cofre', 'id': nombre, 'nombre': f"{EMOJI_COFRE} {nombre}", 'icono': EMOJI_COFRE})

        context.user_data['busqueda_items_lista'] = items_lista

        texto = (
            "🌀 ──────────────── 🌀\n"
            "🔍 BUSQUEDA RAPIDA\n"
            "🌀 ──────────────── 🌀\n\n"
            "Escribe el NUMERO del item que deseas buscar:\n\n"
            "💡 Las ofertas de compra (🛒) aparecen con el item que deseas recibir, no con NXT-20.\n"
            "   Para ver ofertas de compra, busca el item que quieras adquirir (ej: Metal).\n\n"
        )

        texto += "📦 RECURSOS\n"
        for i, item in enumerate(items_lista, 1):
            if item['tipo'] == 'recurso':
                texto += f"{i}. {item['nombre']}\n"
        texto += "\n🚀 NAVES\n"
        for i, item in enumerate(items_lista, 1):
            if item['tipo'] == 'nave':
                texto += f"{i}. {item['nombre']}\n"
        texto += "\n🛡️ DEFENSAS\n"
        for i, item in enumerate(items_lista, 1):
            if item['tipo'] == 'defensa':
                texto += f"{i}. {item['nombre']}\n"
        texto += "\n📦 COFRES\n"
        for i, item in enumerate(items_lista, 1):
            if item['tipo'] == 'cofre':
                texto += f"{i}. {item['nombre']}\n"

        texto += "\nEjemplo: Escribe '5' para buscar el item numero 5\n\n🌀 ──────────────── 🌀"

        keyboard = [[InlineKeyboardButton("❌ CANCELAR", callback_data="cancelar_busqueda")]]
        # 🔥 Lista general de items → imagen genérica del mercado
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/mercado_negro.jpg")
        return ESTADO_BUSQUEDA
    except Exception as e:
        logger.error(f"❌ Error en mercado_buscar: {e}", exc_info=True)
        if update.callback_query:
            try:
                await _safe_edit_mercado(
                    update.callback_query,
                    text=f"❌ Error: {str(e)[:200]}",
                    parse_mode="HTML"
                )
            except Exception:
                pass
        return ConversationHandler.END

async def mercado_procesar_busqueda(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        universo_id = get_current_universo() or context.user_data.get('universo_id')
        entrada = update.message.text.strip()
        item_seleccionado = None  # 🔥 Para imagen dinámica
        try:
            numero = int(entrada)
            items = context.user_data.get('busqueda_items_lista', [])
            if numero < 1 or numero > len(items):
                await update.message.reply_text(f"❌ Numero invalido. Elige entre 1 y {len(items)}.", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔍 INTENTAR DE NUEVO", callback_data="mercado_buscar"), InlineKeyboardButton("◀️ VOLVER", callback_data="mercado_principal")]]))
                return ESTADO_BUSQUEDA
            item = items[numero-1]
            busqueda = item['id'].lower()
            nombre_busqueda = f"#{numero} {item['nombre']}"
            item_seleccionado = item  # 🔥 Guardamos para imagen
        except ValueError:
            busqueda = entrada.lower()
            nombre_busqueda = busqueda
            if len(busqueda) < 2:
                await update.message.reply_text("❌ La busqueda debe tener al menos 2 caracteres o un numero valido.", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔍 INTENTAR DE NUEVO", callback_data="mercado_buscar"), InlineKeyboardButton("◀️ VOLVER", callback_data="mercado_principal")]]))
                return ESTADO_BUSQUEDA

        # CASO ESPECIAL: BUSQUEDA DE NXT-20
        if busqueda == "nxt20" or busqueda == "nxt-20":
            ofertas_user = listar_ofertas_usuario('activo', None, universo_id)
            filtradas = []
            for o in ofertas_user:
                if o[7] == 'buy':
                    filtradas.append(('usuario', o))

            if filtradas:
                context.user_data['busqueda_filtro'] = "🪙 Ofertas de compra (NXT-20)"
                context.user_data['ofertas_filtradas'] = filtradas
                context.user_data['ofertas_pagina'] = 0
                context.user_data.pop('busqueda_item_seleccionado', None)
                # 🔥 Si es NXT-20, no tenemos imagen por ítem → genérica
                await mostrar_resultados_busqueda_directo_mensaje(update, context, 0)
                return ConversationHandler.END
            else:
                await update.message.reply_text(
                    "❌ No hay ofertas de compra activas (NXT-20).\n\n"
                    "💡 Puedes crear una oferta de compra desde VENDER → NXT-20.",
                    reply_markup=InlineKeyboardMarkup([
                        [InlineKeyboardButton("💰 CREAR OFERTA", callback_data="mercado_vender")],
                        [InlineKeyboardButton("◀️ VOLVER", callback_data="mercado_principal")]
                    ]),
                    parse_mode="HTML"
                )
                return ConversationHandler.END

        # BUSQUEDA NORMAL
        ofertas_user = listar_ofertas_usuario('activo', None, universo_id)
        ofertas_sys = listar_ofertas_sistema('activo', universo_id)
        filtradas = []
        for o in ofertas_sys:
            if o[1] == 'defensa' and o[2] in DEFENSAS_NO_VENDIBLES:
                continue
            if busqueda in o[2].lower():
                filtradas.append(('sistema', o))
        for o in ofertas_user:
            if busqueda in o[4].lower():
                filtradas.append(('usuario', o))

        context.user_data['busqueda_filtro'] = nombre_busqueda
        # 🔥 Guardamos el ítem buscado para la imagen
        if item_seleccionado:
            context.user_data['busqueda_item_seleccionado'] = item_seleccionado
        else:
            context.user_data.pop('busqueda_item_seleccionado', None)

        if not filtradas:
            mensaje_no_resultados = f"❌ No se encontraron ofertas de '{nombre_busqueda}'."
            await update.message.reply_text(mensaje_no_resultados, reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔍 NUEVA BUSQUEDA", callback_data="mercado_buscar"), InlineKeyboardButton("◀️ VOLVER", callback_data="mercado_principal")]]))
            return ConversationHandler.END

        context.user_data['ofertas_filtradas'] = filtradas
        context.user_data['ofertas_pagina'] = 0
        await mostrar_resultados_busqueda_directo_mensaje(update, context, 0)
        return ConversationHandler.END
    except Exception as e:
        logger.error(f"❌ Error en mercado_procesar_busqueda: {e}", exc_info=True)
        await update.message.reply_text(f"❌ Error interno: {str(e)[:200]}", parse_mode="HTML")
        return ConversationHandler.END

async def mostrar_resultados_busqueda_directo(update: Update, context: ContextTypes.DEFAULT_TYPE, pagina: int):
    """🔒 FIX: se conserva por retro-compatibilidad. Delega al mensaje."""
    await mostrar_resultados_busqueda_directo_mensaje(update, context, pagina)

async def mostrar_resultados_busqueda_directo_mensaje(update: Update, context: ContextTypes.DEFAULT_TYPE, pagina: int):
    all_ofertas = context.user_data.get('ofertas_filtradas', [])
    busqueda = context.user_data.get('busqueda_filtro', '')
    total_paginas = max(1, (len(all_ofertas) + ITEMS_POR_PAGINA - 1) // ITEMS_POR_PAGINA)
    pagina = max(0, min(pagina, total_paginas - 1))
    start = pagina * ITEMS_POR_PAGINA
    end = min(start + ITEMS_POR_PAGINA, len(all_ofertas))
    ofertas_pagina = all_ofertas[start:end]
    texto = f"🌀 ──────────────── 🌀\n🔍 RESULTADOS DE BUSQUEDA\n🌀 ──────────────── 🌀\nBuscaste: {busqueda}\nPagina {pagina+1}/{total_paginas}\n🌀 ──────────────── 🌀\n\n"
    kb = []
    for tipo, oferta in ofertas_pagina:
        if tipo == 'sistema':
            o = oferta
            nombre = obtener_nombre_mostrar(o[1], o[2])
            texto_item = f"🏛️ {nombre} x{o[3]} - {o[4]} NXT"
            callback = f"mercado_comprar_sistema_{o[0]}"
        else:
            o = oferta
            oferta_id, user_id, username, item_type, item_name, cantidad, precio_base, offer_type, fecha, ubicacion = o[:10]
            nombre = obtener_nombre_mostrar(item_type, item_name)
            if offer_type == 'sell':
                texto_item = f"👤 @{username} - {nombre} x{cantidad} - {precio_base} NXT"
            else:
                texto_item = f"🛒 @{username} - COMPRA {nombre} x{cantidad} (ofrece {precio_base} NXT-20)"
            callback = f"mercado_comprar_usuario_{oferta_id}"
        kb.append([InlineKeyboardButton(texto_item, callback_data=callback)])
    nav = []
    if pagina > 0:
        nav.append(InlineKeyboardButton("⬅️ ANTERIOR", callback_data=f"mercado_buscar_page:{pagina-1}"))
    if pagina < total_paginas - 1:
        nav.append(InlineKeyboardButton("➡️ SIGUIENTE", callback_data=f"mercado_buscar_page:{pagina+1}"))
    if nav:
        kb.append(nav)
    kb.append([InlineKeyboardButton("🔍 NUEVA BUSQUEDA", callback_data="mercado_buscar")])
    kb.append([InlineKeyboardButton("◀️ VOLVER", callback_data="mercado_principal")])

    # 🆕 IMAGEN DINÁMICA: si el usuario buscó por número, usar la imagen del ítem buscado
    item_sel = context.user_data.get('busqueda_item_seleccionado')
    imagen = obtener_imagen_item(item_sel['tipo'], item_sel['id']) if item_sel else "themas/mercado_negro.jpg"
    await enviar_menu_con_foto(update, texto, kb, "HTML", imagen=imagen)

async def mercado_buscar_page(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    try:
        pagina = int(query.data.split(':')[1])
    except (ValueError, IndexError):
        pagina = 0
    await mostrar_resultados_busqueda_directo(update, context, pagina)

# ================= MIS OFERTAS =================
@requiere_login
async def mercado_mis_ventas(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        query = update.callback_query
        await safe_answer(query)

        user_id = query.from_user.id
        universo_id = get_current_universo() or context.user_data.get('universo_id')
        old = get_current_universo()
        set_current_universo(universo_id)
        try:
            ofertas = listar_ofertas_usuario('activo', user_id, universo_id)
            vendidas = listar_ofertas_usuario('vendido', user_id, universo_id)

            SEP = "🌀 ──────────────── 🌀"

            texto = f"{SEP}\n"
            texto += "📋 <b>MIS OFERTAS</b>\n"
            texto += f"{SEP}\n\n"

            total_activas = len(ofertas)
            nxt_en_juego = sum(o[6] for o in ofertas)
            tiempo_total = 0
            for o in ofertas:
                tiempo_rest = formatear_tiempo_restante(o[8])
                if "EXPIRADA" not in tiempo_rest and "N/A" not in tiempo_rest:
                    try:
                        parts = tiempo_rest.replace("⏳", "").strip().split()
                        horas = 0; minutos = 0
                        for p in parts:
                            if 'h' in p:
                                horas = int(p.replace('h',''))
                            if 'm' in p:
                                minutos = int(p.replace('m',''))
                        tiempo_total += horas * 60 + minutos
                    except Exception:
                        pass
            promedio = ""
            if total_activas > 0 and tiempo_total > 0:
                promedio_min = tiempo_total // total_activas
                h = promedio_min // 60
                m = promedio_min % 60
                promedio = f"⏳ Promedio: {h}h {m}m"

            texto += f"📊 <b>RESUMEN:</b> {total_activas} activa{'s' if total_activas != 1 else ''} · {abreviar_numero(nxt_en_juego)} NXT en juego\n"
            if promedio:
                texto += f"{promedio}\n"
            texto += "\n"

            if ofertas:
                ventas = [o for o in ofertas if o[7] == 'sell']
                compras = [o for o in ofertas if o[7] == 'buy']

                if ventas:
                    texto += "━━━━━━━━━━━━━━━━━━━━\n"
                    texto += "🔹 <b>VENTAS</b> (ofreces items)\n"
                    for o in ventas:
                        oferta_id, uid, username, item_type, item_name, cantidad, precio_base, offer_type, fecha, ubicacion = o[:10]
                        nombre = obtener_nombre_mostrar(item_type, item_name)
                        ubicacion_texto = ""
                        if ubicacion == "planeta":
                            ubicacion_texto = "🌍 Planeta"
                        elif ubicacion.startswith("luna_"):
                            try:
                                luna_id = int(ubicacion.split("_")[1])
                                luna = obtener_luna_por_id(luna_id, universo_id)
                                if luna:
                                    coords = luna.get("coordenadas", {})
                                    ubicacion_texto = f"🌙 Luna {coords.get('galaxia', '?')}:{coords.get('sistema', '?')}:{coords.get('orbita', '?')}"
                                else:
                                    ubicacion_texto = "🌙 Luna"
                            except Exception:
                                ubicacion_texto = "🌙 Luna"
                        tiempo_rest = formatear_tiempo_restante(fecha)
                        try:
                            creacion = datetime.strptime(fecha, "%Y-%m-%d %H:%M:%S")
                            expira = creacion + timedelta(hours=24)
                            ahora = datetime.now()
                            total_seg = 24 * 3600
                            transcurrido = (ahora - creacion).total_seconds()
                            progreso = min(1.0, max(0.0, transcurrido / total_seg))
                        except Exception:
                            progreso = 0.5
                        barra = crear_grafico_barras(int(progreso * 100), 100, 10)
                        pct = int(progreso * 100)
                        alerta = " ⏰" if pct > 80 else ""
                        texto += f"   🔹 ID {oferta_id}  {nombre} x{cantidad}\n"
                        texto += f"      📍 {ubicacion_texto}\n"
                        texto += f"      💰 {abreviar_numero(precio_base)} NXT  {tiempo_rest}{alerta}\n"
                        texto += f"      ⏳ {barra} {pct}%\n"
                    texto += "\n"

                if compras:
                    texto += "━━━━━━━━━━━━━━━━━━━━\n"
                    texto += "🛒 <b>COMPRAS</b> (ofreces NXT)\n"
                    for o in compras:
                        oferta_id, uid, username, item_type, item_name, cantidad, precio_base, offer_type, fecha, ubicacion = o[:10]
                        nombre = obtener_nombre_mostrar(item_type, item_name)
                        tiempo_rest = formatear_tiempo_restante(fecha)
                        try:
                            creacion = datetime.strptime(fecha, "%Y-%m-%d %H:%M:%S")
                            expira = creacion + timedelta(hours=24)
                            ahora = datetime.now()
                            total_seg = 24 * 3600
                            transcurrido = (ahora - creacion).total_seconds()
                            progreso = min(1.0, max(0.0, transcurrido / total_seg))
                        except Exception:
                            progreso = 0.5
                        barra = crear_grafico_barras(int(progreso * 100), 100, 10)
                        pct = int(progreso * 100)
                        alerta = " ⏰" if pct > 80 else ""
                        texto += f"   🛒 ID {oferta_id}  {nombre} x{cantidad}\n"
                        texto += f"      💰 {abreviar_numero(precio_base)} NXT  {tiempo_rest}{alerta}\n"
                        texto += f"      ⏳ {barra} {pct}%\n"
                    texto += "\n"
            else:
                texto += "📭 No tienes ofertas activas.\n\n"

            if vendidas:
                texto += "━━━━━━━━━━━━━━━━━━━━\n"
                texto += "📜 <b>COMPLETADAS</b> (ultimas 5)\n"
                for o in vendidas[:5]:
                    oferta_id, uid, username, item_type, item_name, cantidad, precio_base, offer_type, fecha, ubicacion = o[:10]
                    nombre = obtener_nombre_mostrar(item_type, item_name)
                    if offer_type == 'sell':
                        tipo_texto = "VENTA"
                    else:
                        tipo_texto = "COMPRA"
                    texto += f"   {tipo_texto}  {nombre} x{cantidad}  {abreviar_numero(precio_base)} NXT\n"
                if len(vendidas) > 5:
                    texto += f"   ... y {len(vendidas)-5} mas\n"
                texto += "\n"

            texto += f"{SEP}"

            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="mercado_principal")]]
            await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/mercado_negro.jpg")
        finally:
            if old: set_current_universo(old)
            else: clear_current_universo()
    except Exception as e:
        logger.error(f"❌ Error en mercado_mis_ventas: {e}", exc_info=True)
        if update.callback_query:
            try:
                await _safe_edit_mercado(
                    update.callback_query,
                    text=f"❌ Error: {str(e)[:200]}",
                    parse_mode="HTML"
                )
            except Exception:
                pass

# ================= COMPRAR =================
async def mercado_comprar_seleccion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        query = update.callback_query
        await safe_answer(query)
        data = query.data
        partes = data.split('_')
        tipo = partes[2]
        oferta_id = int(partes[3])
        universo_id = get_current_universo() or context.user_data.get('universo_id')
        if tipo == 'sistema':
            oferta = obtener_oferta_sistema(oferta_id, universo_id)
            if not oferta:
                await _safe_edit_mercado(query, text="❌ Oferta no encontrada.")
                return
            item_type, item_name, cantidad, precio = oferta[1], oferta[2], oferta[3], oferta[4]
            if item_type == 'defensa' and item_name in DEFENSAS_NO_VENDIBLES:
                await _safe_edit_mercado(query, text="❌ Este item no se puede comprar.")
                return
            nombre = obtener_nombre_mostrar(item_type, item_name)
            texto = f"🌀 ──────────────── 🌀\n🛒 CONFIRMAR COMPRA (SISTEMA)\n🌀 ──────────────── 🌀\n\n📦 {nombre} x{cantidad}\n💸 Precio: {precio} NXT-20\n\n¿Confirmas la compra?"
            keyboard = [[InlineKeyboardButton("✅ CONFIRMAR", callback_data=f"mercado_comprar_confirmar_{tipo}_{oferta_id}"), InlineKeyboardButton("❌ CANCELAR", callback_data="cancelar_compra")]]
            # 🆕 Imagen del ítem
            imagen = obtener_imagen_item(item_type, item_name)
        else:
            oferta = obtener_oferta_usuario(oferta_id, universo_id)
            if not oferta:
                await _safe_edit_mercado(query, text="❌ Oferta no encontrada.")
                return
            (id_o, user_id, username, item_type, item_name, cantidad, precio_base, offer_type, estado, fecha, ubicacion) = oferta[:11]
            nombre = obtener_nombre_mostrar(item_type, item_name)
            if offer_type == 'sell':
                texto = f"🌀 ──────────────── 🌀\n🛒 CONFIRMAR COMPRA (VENTA)\n🌀 ──────────────── 🌀\n\nVendedor: @{username}\n📦 {nombre} x{cantidad}\n💸 Precio: {precio_base} NXT-20\n📍 Ubicación: {ubicacion}\n\n¿Confirmas la compra?"
            else:
                texto = f"🌀 ──────────────── 🌀\n🛒 ACEPTAR OFERTA DE COMPRA\n🌀 ──────────────── 🌀\n\nComprador: @{username}\n📦 {nombre} x{cantidad}\n💵 Recibiras: {precio_base} NXT-20 (menos 7% comision)\n📍 Ubicación: {ubicacion}\n\n¿Confirmas que deseas venderle estos items?"
            keyboard = [[InlineKeyboardButton("✅ CONFIRMAR", callback_data=f"mercado_comprar_confirmar_{tipo}_{oferta_id}"), InlineKeyboardButton("❌ CANCELAR", callback_data="cancelar_compra")]]
            # 🆕 Imagen del ítem
            imagen = obtener_imagen_item(item_type, item_name)
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen=imagen)
    except Exception as e:
        logger.error(f"❌ Error en mercado_comprar_seleccion: {e}", exc_info=True)
        if update.callback_query:
            try:
                await _safe_edit_mercado(
                    update.callback_query,
                    text=f"❌ Error: {str(e)[:200]}"
                )
            except Exception:
                pass

async def mercado_comprar_confirmar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        query = update.callback_query
        await safe_answer(query)
        data = query.data
        partes = data.split('_')
        tipo = partes[3]
        oferta_id = int(partes[4])
        comprador_id = query.from_user.id
        universo_id = get_current_universo() or context.user_data.get('universo_id')
        if tipo == 'sistema':
            resultado = await procesar_compra_sistema(oferta_id, comprador_id, context, universo_id)
        else:
            resultado = await procesar_compra_usuario(oferta_id, comprador_id, context, universo_id)
        if 'error' in resultado:
            errores = {
                'oferta_no_disponible': "❌ Esta oferta ya no esta disponible.",
                'comprador_sin_nxt': "❌ No tienes suficientes NXT-20.",
                'no_puedes_comprar_tus_propias_ofertas': "❌ No puedes comprar tus propias ofertas.",
                'aceptante_sin_items': "❌ No tienes suficientes items para aceptar esta oferta.",
                'item_no_vendible': "❌ Este item no se puede comprar."
            }
            await _safe_edit_mercado(
                query,
                text=errores.get(resultado['error'], "❌ Error"),
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("◀️ VOLVER", callback_data="mercado_ver")]]),
                parse_mode="HTML"
            )
            return
        if resultado.get('tipo') == 'sell':
            texto = f"✅ COMPRA REALIZADA\n\nHas comprado:\n📦 {resultado['item_name']} x{resultado['cantidad']}\n💸 Pagado: {resultado['precio_base']} NXT-20"
        else:
            texto = f"✅ OFERTA ACEPTADA\n\nHas vendido:\n📦 {resultado['item_name']} x{resultado['cantidad']}\n💵 Has recibido: {resultado['precio_base'] - descontar_comision_final(resultado['precio_base'])} NXT-20 (comision 7% aplicada)"
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="mercado_principal")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/mercado_negro.jpg")
    except Exception as e:
        logger.error(f"❌ Error en mercado_comprar_confirmar: {e}", exc_info=True)
        if update.callback_query:
            try:
                await _safe_edit_mercado(
                    update.callback_query,
                    text=f"❌ Error: {str(e)[:200]}"
                )
            except Exception:
                pass

# ================= FLUJO DE VENTA DE USUARIO =================
@requiere_login
async def mercado_vender(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await cancelar_conversacion(update, context, silencioso=True)
    query = update.callback_query
    await safe_answer(query)
    texto = "🌀 ──────────────── 🌀\n💰 VENDER - SELECCIONAR TIPO\n🌀 ──────────────── 🌀\n\n¿Que deseas ofrecer?\n\n• RECURSOS: Metal, Cristal, Deuterio\n• NAVES: Todas las naves de tu flota\n• DEFENSAS: Todas las defensas (excepto Cupula Planetaria y similares)\n• COFRES: Cofres I a VII\n• NXT-20: Ofreces NXT-20 a cambio de otros items"
    keyboard = seleccionar_tipo_venta_keyboard()
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/mercado_veta.jpg")
    return SELECCION_TIPO_VENTA

async def mercado_venta_seleccionar_tipo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    tipo = query.data.replace("mercado_venta_tipo_", "")
    if tipo == "nxt20":
        return await iniciar_oferta_compra(update, context)
    else:
        context.user_data['venta_tipo'] = tipo
        user_id = query.from_user.id
        universo_id = get_current_universo() or context.user_data.get('universo_id')
        logger.info(f"📦 Venta - tipo seleccionado: {tipo}, user_id={user_id}")
        items = obtener_items_usuario(user_id, tipo, universo_id, incluir_lunas=True)
        if not items:
            await _safe_edit_mercado(
                query,
                text=f"❌ No tienes {tipo}s para vender en ninguna ubicación.",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("◀️ VOLVER", callback_data="mercado_vender")]])
            )
            return ConversationHandler.END
        context.user_data['venta_items'] = items
        texto = f"🌀 ──────────────── 🌀\n💰 VENDER - {tipo.upper()}\n🌀 ──────────────── 🌀\n\n"
        for idx, item in enumerate(items, 1):
            _, _, nombre_mostrar, cantidad, ubicacion = item
            ubicacion_texto = ""
            if ubicacion == "planeta":
                ubicacion_texto = "(Planeta)"
            elif ubicacion.startswith("luna_"):
                try:
                    luna_id = int(ubicacion.split("_")[1])
                    luna = obtener_luna_por_id(luna_id, universo_id)
                    if luna:
                        coords = luna.get("coordenadas", {})
                        ubicacion_texto = f"(Luna {coords['galaxia']}:{coords['sistema']}:{coords['orbita']})"
                    else:
                        ubicacion_texto = "(Luna)"
                except Exception:
                    ubicacion_texto = "(Luna)"
            texto += f"{idx}. {nombre_mostrar} {ubicacion_texto} - Cantidad: {cantidad}\n"
        texto += "\n📝 Escribe el **NUMERO** del item que deseas vender:\n\n🌀 ──────────────── 🌀"
        keyboard = [[InlineKeyboardButton("❌ CANCELAR", callback_data="cancelar_venta")]]
        # 🔥 Si el usuario ya tiene un solo tipo, mostramos la imagen del tipo
        # (siempre y cuando exista la imagen "generica" del tipo, si no, la default de venta)
        if tipo == 'recurso':
            imagen = "themas/mercado_veta.jpg"
        elif tipo == 'nave':
            imagen = "themas/mercado_veta.jpg"
        elif tipo == 'defensa':
            imagen = "themas/mercado_veta.jpg"
        elif tipo == 'cofre':
            imagen = "themas/mercado_veta.jpg"
        else:
            imagen = "themas/mercado_veta.jpg"
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen=imagen)
        return SELECCION_NUMERO_ITEM

async def mercado_venta_recibir_numero(update: Update, context: ContextTypes.DEFAULT_TYPE):
    logger.info(f"📦 Venta - recibido numero: {update.message.text}")
    try:
        numero = int(update.message.text.strip())
    except ValueError:
        await update.message.reply_text("❌ Debes escribir un numero valido.")
        return SELECCION_NUMERO_ITEM
    items = context.user_data.get('venta_items', [])
    if numero < 1 or numero > len(items):
        await update.message.reply_text(f"❌ Numero invalido. Elige entre 1 y {len(items)}.")
        return SELECCION_NUMERO_ITEM
    item_seleccionado = items[numero - 1]
    tipo, nombre_id, nombre_mostrar, cantidad_max, ubicacion = item_seleccionado
    context.user_data['venta_item_tipo'] = tipo
    context.user_data['venta_item_nombre'] = nombre_id
    context.user_data['venta_item_cantidad_max'] = cantidad_max
    context.user_data['venta_item_nombre_mostrar'] = nombre_mostrar
    context.user_data['venta_item_ubicacion'] = ubicacion
    # Prompt sin botones (no lleva foto)
    await update.message.reply_text(
        f"🌀 ──────────────── 🌀\n💰 VENDER - {nombre_mostrar}\n🌀 ──────────────── 🌀\n\n"
        f"Cantidad disponible: {abreviar_numero(cantidad_max)}\n"
        f"📍 Ubicación: {ubicacion}\n\n"
        f"Escribe la **cantidad** que deseas vender:\n\n🌀 ──────────────── 🌀",
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("❌ CANCELAR", callback_data="cancelar_venta")]])
    )
    return INGRESAR_CANTIDAD_VENTA

async def mercado_venta_recibir_cantidad(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        cantidad = int(update.message.text.strip())
    except ValueError:
        await update.message.reply_text("❌ Por favor, ingresa un numero valido.")
        return INGRESAR_CANTIDAD_VENTA
    if cantidad <= 0:
        await update.message.reply_text("❌ La cantidad debe ser mayor a 0.")
        return INGRESAR_CANTIDAD_VENTA
    max_cantidad = context.user_data.get('venta_item_cantidad_max', 0)
    if cantidad > max_cantidad:
        await update.message.reply_text(f"❌ No tienes suficientes. Disponible: {abreviar_numero(max_cantidad)}")
        return INGRESAR_CANTIDAD_VENTA
    context.user_data['venta_cantidad'] = cantidad
    item_nombre = context.user_data.get('venta_item_nombre_mostrar', 'item')
    ubicacion = context.user_data.get('venta_item_ubicacion', 'planeta')
    await update.message.reply_text(
        f"🌀 ──────────────── 🌀\n💰 VENDER - {item_nombre}\n🌀 ──────────────── 🌀\n\n"
        f"Cantidad a vender: {abreviar_numero(cantidad)}\n"
        f"📍 Ubicación: {ubicacion}\n\n"
        f"Escribe el **PRECIO TOTAL** en NXT-20 por el que quieres vender estos {cantidad} items:\n\n"
        f"<i>Ejemplo: 5000 NXT-20 (no por unidad)</i>\n\n"
        f"🌀 ──────────────── 🌀",
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("❌ CANCELAR", callback_data="cancelar_venta")]])
    )
    return INGRESAR_PRECIO_VENTA

async def mercado_venta_recibir_precio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        precio_total = int(update.message.text.strip())
    except ValueError:
        await update.message.reply_text("❌ Por favor, ingresa un numero valido.")
        return INGRESAR_PRECIO_VENTA
    if precio_total <= 0:
        await update.message.reply_text("❌ El precio total debe ser mayor a 0.")
        return INGRESAR_PRECIO_VENTA
    user_id = update.effective_user.id
    username = obtener_username(user_id)
    tipo = context.user_data.get('venta_item_tipo')
    nombre_id = context.user_data.get('venta_item_nombre')
    cantidad = context.user_data.get('venta_cantidad')
    ubicacion = context.user_data.get('venta_item_ubicacion', 'planeta')
    universo_id = get_current_universo() or context.user_data.get('universo_id')

    if not restar_item_usuario(user_id, tipo, nombre_id, cantidad, universo_id, ubicacion):
        await update.message.reply_text(f"❌ No tienes suficientes {obtener_nombre_mostrar(tipo, nombre_id)} para vender. Disponible: {abreviar_numero(context.user_data.get('venta_item_cantidad_max', 0))}", parse_mode="HTML")
        return ConversationHandler.END

    oferta_id, comision = registrar_oferta_usuario_db(user_id, username, tipo, nombre_id, cantidad, precio_total, 'sell', universo_id, ubicacion)
    if oferta_id is None:
        sumar_item_usuario(user_id, tipo, nombre_id, cantidad, universo_id, ubicacion)
        await update.message.reply_text(comision, parse_mode="HTML")
        await cancelar_conversacion(update, context)
        return ConversationHandler.END

    await _enviar_notificacion_oferta(
        user_id=user_id,
        username=username,
        item_type=tipo,
        item_name=nombre_id,
        cantidad=cantidad,
        precio_base=precio_total,
        offer_type='sell',
        oferta_id=oferta_id,
        universo_id=universo_id,
        bot=context.bot,
        tipo_origen='usuario',
        ubicacion=ubicacion
    )

    nombre = context.user_data.get('venta_item_nombre_mostrar', obtener_nombre_mostrar(tipo, nombre_id))
    comision_inicial = descontar_comision_inicial(precio_total)
    texto = (
        f"✅ OFERTA DE VENTA CREADA\n\n"
        f"📦 {nombre} x{cantidad}\n"
        f"📍 Ubicación: {ubicacion}\n"
        f"💸 Precio total: {abreviar_numero(precio_total)} NXT-20\n"
        f"💸 Comision inicial (3%): {abreviar_numero(comision_inicial)} NXT-20\n\n"
        f"Tu oferta estara activa por 24 horas.\n"
        f"Se vendera ordenada por precio (mas barato primero)."
    )
    keyboard = [
        [InlineKeyboardButton("📋 VER MIS OFERTAS", callback_data="mercado_mis_ventas")],
        [InlineKeyboardButton("◀️ VOLVER", callback_data="mercado_principal")]
    ]
    # 🆕 Imagen del ítem que se puso a la venta
    imagen = obtener_imagen_item(tipo, nombre_id)
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen=imagen)
    for key in ['venta_tipo', 'venta_items', 'venta_item_tipo', 'venta_item_nombre', 'venta_item_cantidad_max', 'venta_item_nombre_mostrar', 'venta_cantidad', 'venta_item_ubicacion']:
        context.user_data.pop(key, None)
    return ConversationHandler.END

# ================= FLUJO DE OFERTA DE COMPRA (NXT-20) - CON VIP =================
async def iniciar_oferta_compra(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await cancelar_conversacion(update, context, silencioso=True)

    query = update.callback_query
    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id')

    limite = obtener_limite_ofertas_compra_vip(user_id, universo_id)
    activas = contar_ofertas_compra_activas(user_id, universo_id)

    if activas >= limite:
        await _safe_edit_mercado(
            query,
            text=(
                f"❌ Ya tienes {limite} ofertas de compra activas (limite segun tu VIP).\n"
                f"Espera a que se completen o expiren.\n\n"
                f"💡 Los usuarios sin VIP tienen limite de {MAX_COMPRA_ACTIVAS_BASE} ofertas.\n"
                f"👑 Los VIP tienen mas limites:\n"
                f"   • VIP Basico: 3 ofertas\n"
                f"   • VIP Premium: 4 ofertas\n"
                f"   • VIP Ultimate: 5 ofertas"
            ),
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("◀️ VOLVER", callback_data="mercado_vender")
            ]]),
            parse_mode="HTML"
        )
        return ConversationHandler.END

    texto = f"🌀 ──────────────── 🌀\n🪙 OFERTA DE COMPRA (NXT-20 → ITEMS)\n🌀 ──────────────── 🌀\n\n¿Cuantos NXT-20 deseas ofrecer en TOTAL?\n(Este monto se reservara de tu cuenta)\n\nEscribe la cantidad (ej: 1000):"
    keyboard = [[InlineKeyboardButton("❌ CANCELAR", callback_data="cancelar_venta")]]
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/mercado_compra.jpg")
    logger.info(f"🔄 Iniciando oferta de compra para usuario {user_id} (universo {universo_id})")
    return INGRESAR_CANTIDAD_NXT

async def recibir_cantidad_nxt(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("⏳ Procesando...")
    logger.info(f"📥 recibir_cantidad_nxt - mensaje: {update.message.text}")
    try:
        cantidad_nxt = int(update.message.text.strip())
    except ValueError:
        await update.message.reply_text("❌ Debes escribir un numero valido.")
        return INGRESAR_CANTIDAD_NXT
    if cantidad_nxt <= 0:
        await update.message.reply_text("❌ La cantidad debe ser mayor a 0.")
        return INGRESAR_CANTIDAD_NXT
    user_id = update.effective_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id')
    
    ubicacion_raw = context.user_data.get('luna_actual', 'planeta')
    if ubicacion_raw == 'planeta' or ubicacion_raw is None:
        ubicacion = 'planeta'
    else:
        try:
            luna_id = int(ubicacion_raw)
            ubicacion = f"luna_{luna_id}"
        except (ValueError, TypeError):
            ubicacion = 'planeta'
    context.user_data['compra_ubicacion'] = ubicacion

    r = obtener_recursos_ubicacion(user_id, universo_id, ubicacion)
    if r.get('nxt20', 0) < cantidad_nxt:
        await update.message.reply_text(f"❌ No tienes suficientes NXT-20 en {ubicacion}. Disponible: {abreviar_numero(r.get('nxt20',0))}", parse_mode="HTML")
        return INGRESAR_CANTIDAD_NXT
    context.user_data['compra_cantidad_nxt'] = cantidad_nxt
    keyboard = [
        [InlineKeyboardButton("🔩 RECURSOS", callback_data="compra_tipo_recurso")],
        [InlineKeyboardButton("🚀 NAVES", callback_data="compra_tipo_nave")],
        [InlineKeyboardButton("🛡️ DEFENSAS", callback_data="compra_tipo_defensa")],
        [InlineKeyboardButton("📦 COFRES", callback_data="compra_tipo_cofre")],
        [InlineKeyboardButton("❌ CANCELAR", callback_data="cancelar_venta")]
    ]
    await enviar_menu_con_foto(update, "🌀 ──────────────── 🌀\n🪙 OFERTA DE COMPRA\n🌀 ──────────────── 🌀\n\n¿Que tipo de item deseas recibir a cambio de tus NXT-20?", keyboard, "HTML", imagen="themas/mercado_compra.jpg")
    return SELECCION_TIPO_ITEM_COMPRA

async def seleccionar_tipo_item_compra(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    tipo = query.data.replace("compra_tipo_", "")
    context.user_data['compra_tipo_item'] = tipo
    items = obtener_items_posibles(tipo)
    if not items:
        await _safe_edit_mercado(
            query,
            text=f"❌ No hay {tipo}s disponibles para ofertar.",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("◀️ VOLVER", callback_data="mercado_vender")]])
        )
        return ConversationHandler.END
    context.user_data['compra_items_disponibles'] = items
    texto = f"🌀 ──────────────── 🌀\n🪙 OFERTA DE COMPRA\n🌀 ──────────────── 🌀\n\nSelecciona el item que deseas recibir:\n\n"
    for idx, (_, nombre, icono) in enumerate(items, 1):
        texto += f"{idx}. {icono} {nombre}\n"
    texto += "\nEscribe el numero del item:"
    await _safe_edit_mercado(query, text=texto, parse_mode="HTML")
    return SELECCION_ITEM_COMPRA

async def seleccionar_item_compra(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        numero = int(update.message.text.strip())
    except ValueError:
        await update.message.reply_text("❌ Debes escribir un numero valido.")
        return SELECCION_ITEM_COMPRA
    items = context.user_data.get('compra_items_disponibles', [])
    if numero < 1 or numero > len(items):
        await update.message.reply_text(f"❌ Numero invalido. Elige entre 1 y {len(items)}.")
        return SELECCION_ITEM_COMPRA
    item = items[numero-1]
    item_id, item_nombre, item_icono = item
    context.user_data['compra_item_seleccionado'] = (item_id, item_nombre, item_icono)
    await update.message.reply_text(f"🌀 ──────────────── 🌀\n🪙 OFERTA DE COMPRA\n🌀 ──────────────── 🌀\n\nItem: {item_icono} {item_nombre}\n\n¿Cuantas unidades deseas recibir?\n\nEscribe la cantidad:", parse_mode="HTML")
    return INGRESAR_CANTIDAD_ITEM_COMPRA

async def recibir_cantidad_item_compra(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        cantidad_item = int(update.message.text.strip())
    except ValueError:
        await update.message.reply_text("❌ Debes escribir un numero valido.")
        return INGRESAR_CANTIDAD_ITEM_COMPRA
    if cantidad_item <= 0:
        await update.message.reply_text("❌ La cantidad debe ser mayor a 0.")
        return INGRESAR_CANTIDAD_ITEM_COMPRA
    context.user_data['compra_cantidad_item'] = cantidad_item
    cantidad_nxt = context.user_data['compra_cantidad_nxt']
    item_id, item_nombre, item_icono = context.user_data['compra_item_seleccionado']
    tipo = context.user_data['compra_tipo_item']
    ubicacion = context.user_data.get('compra_ubicacion', 'planeta')
    user_id = update.effective_user.id
    username = obtener_username(user_id)
    universo_id = get_current_universo() or context.user_data.get('universo_id')
    activas = contar_ofertas_compra_activas(user_id, universo_id)
    limite = obtener_limite_ofertas_compra_vip(user_id, universo_id)
    if activas >= limite:
        await update.message.reply_text(
            f"❌ Ya tienes {limite} ofertas de compra activas (limite segun tu VIP).",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("◀️ VOLVER", callback_data="mercado_principal")
            ]]),
            parse_mode="HTML"
        )
        return ConversationHandler.END
    r = obtener_recursos_ubicacion(user_id, universo_id, 'planeta')
    comision = descontar_comision_inicial(cantidad_nxt)
    if r.get('nxt20', 0) < cantidad_nxt + comision:
        await update.message.reply_text(
            f"❌ No tienes suficientes NXT-20 en tu planeta. Necesitas {abreviar_numero(cantidad_nxt + comision)} (cantidad ofrecida + comisión 3%).",
            parse_mode="HTML"
        )
        return ConversationHandler.END
    r['nxt20'] = r.get('nxt20', 0) - (cantidad_nxt + comision)
    guardar_recursos_ubicacion(user_id, r, universo_id, 'planeta')
    oferta_id = crear_oferta_usuario(user_id, username, tipo, item_id, cantidad_item, cantidad_nxt, 'buy', universo_id, ubicacion)
    sumar_fondo_proyecto(comision, universo_id)

    if MISIONES_DIARIAS_DISPONIBLE:
        actualizar_progreso_por_accion(user_id, "mercado_ofertas_creadas", 1, universo_id)

    await _enviar_notificacion_oferta(
        user_id=user_id,
        username=username,
        item_type=tipo,
        item_name=item_id,
        cantidad=cantidad_item,
        precio_base=cantidad_nxt,
        offer_type='buy',
        oferta_id=oferta_id,
        universo_id=universo_id,
        bot=context.bot,
        tipo_origen='usuario',
        ubicacion=ubicacion
    )

    for key in ['compra_cantidad_nxt', 'compra_tipo_item', 'compra_items_disponibles', 'compra_item_seleccionado', 'compra_cantidad_item', 'compra_ubicacion']:
        context.user_data.pop(key, None)
    texto = f"✅ OFERTA DE COMPRA CREADA\n\n🪙 Ofreces: {abreviar_numero(cantidad_nxt)} NXT-20\n📦 {item_icono} {item_nombre} x{cantidad_item}\n📍 Ubicación de entrega: {ubicacion}\n💸 Precio unitario: {cantidad_nxt/cantidad_item:.2f} NXT/unidad\n💸 Comision inicial (3%): {comision} NXT (descontada de tu planeta)\n\nTu oferta estara activa por 24 horas.\nAparecera en la lista de ofertas con el icono 🛒."
    keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="mercado_principal")]]
    # 🆕 Imagen del ítem que se está comprando
    imagen = obtener_imagen_item(tipo, item_id)
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen=imagen)
    return ConversationHandler.END

# ================= ADMINISTRACION DEL MERCADO =================
@requiere_admin
async def mercado_admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    user_id = query.from_user.id
    if not es_admin_global(user_id):
        await _safe_edit_mercado(query, text="❌ No tienes permisos de administrador.")
        return
    texto = "🌀 ──────────────── 🌀\n👑 ADMINISTRACION DEL MERCADO NEGRO\n🌀 ──────────────── 🌀\n\nSelecciona una opcion:\n\n🌀 ──────────────── 🌀"
    keyboard = admin_panel_keyboard()
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/mercado_negro.jpg")

@requiere_admin
async def mercado_admin_fondo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    universo_id = get_current_universo() or context.user_data.get('universo_id')
    fondo = obtener_fondo_proyecto(universo_id)
    texto = f"🌀 ──────────────── 🌀\n💰 FONDO DEL PROYECTO\n🌀 ──────────────── 🌀\n\nTotal acumulado (comisiones): {abreviar_numero(fondo)} NXT-20\n\nEste fondo se usa para mantenimiento y desarrollo del mercado.\n\n🌀 ──────────────── 🌀"
    keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="mercado_admin")]]
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/mercado_negro.jpg")

# ================= FUNCIONES DE ADMIN (CREAR, EDITAR, ELIMINAR) =================
@requiere_admin
async def admin_crear_inicio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    texto = "🌀 ──────────────── 🌀\n➕ CREAR OFERTAS DEL SISTEMA\n🌀 ──────────────── 🌀\n\nSelecciona el tipo de item:\n\n🌀 ──────────────── 🌀"
    keyboard = admin_tipo_oferta_keyboard()
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/mercado_negro.jpg")
    return ADMIN_SELECCION_TIPO

@requiere_admin
async def admin_crear_seleccionar_tipo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    tipo = query.data.replace("mercado_admin_tipo_", "")
    context.user_data['admin_crear_tipo'] = tipo
    items = []
    if tipo == 'recurso':
        items = [(rid, cfg['nombre']) for rid, cfg in RECURSOS_CONFIG.items() if rid in ['metal', 'cristal', 'deuterio']]
    elif tipo == 'nave':
        items = [(nid, f"{cfg.get('icono', '🚀')} {cfg.get('nombre', nid)}") for nid, cfg in CONFIG_NAVES.items()]
    elif tipo == 'defensa':
        items = [(did, f"{cfg.get('icono', '🛡️')} {cfg.get('nombre', did)}") for did, cfg in CONFIG_DEFENSAS.items() if did not in DEFENSAS_NO_VENDIBLES]
    elif tipo == 'cofre':
        for cofre_tipo in TIPOS_COFRE:
            nombre = f"Cofre {cofre_tipo}"
            items.append((nombre, nombre))
    else:
        await _safe_edit_mercado(query, text="❌ Tipo no valido.")
        return ConversationHandler.END
    if not items:
        await _safe_edit_mercado(query, text=f"❌ No hay {tipo}s disponibles para crear ofertas.")
        return ConversationHandler.END
    context.user_data['admin_crear_items'] = items
    texto = f"🌀 ──────────────── 🌀\n➕ CREAR OFERTAS - {tipo.upper()}\n🌀 ──────────────── 🌀\n\n"
    for idx, (_, nombre) in enumerate(items, 1):
        texto += f"{idx}. {nombre}\n"
    texto += "\n📝 Escribe el **NUMERO** del item que deseas ofrecer:\n\n🌀 ──────────────── 🌀"
    await _safe_edit_mercado(query, text=texto, parse_mode="HTML")
    return ADMIN_SELECCION_ITEM_NUMERO

@requiere_admin
async def admin_crear_recibir_numero(update: Update, context: ContextTypes.DEFAULT_TYPE):
    logger.info("admin_crear_recibir_numero: Recibiendo numero")
    try:
        numero = int(update.message.text.strip())
    except ValueError:
        await update.message.reply_text("❌ Debes escribir un numero valido.")
        return ADMIN_SELECCION_ITEM_NUMERO
    items = context.user_data.get('admin_crear_items', [])
    if numero < 1 or numero > len(items):
        await update.message.reply_text(f"❌ Numero invalido. Elige entre 1 y {len(items)}.")
        return ADMIN_SELECCION_ITEM_NUMERO
    item_seleccionado = items[numero - 1]
    item_id, item_nombre = item_seleccionado
    context.user_data['admin_crear_item_id'] = item_id
    context.user_data['admin_crear_item_nombre'] = item_nombre
    await update.message.reply_text(
        f"🌀 ──────────────── 🌀\n➕ CREAR OFERTAS - {item_nombre}\n🌀 ──────────────── 🌀\n\n"
        f"Escribe el **PRECIO UNITARIO** en NXT-20:\n\n🌀 ──────────────── 🌀",
        parse_mode="HTML"
    )
    logger.info(f"admin_crear_recibir_numero: item_id={item_id}")
    return ADMIN_INGRESAR_PRECIO_UNITARIO

@requiere_admin
async def admin_crear_recibir_precio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    logger.info("admin_crear_recibir_precio: Recibiendo precio")
    try:
        precio = int(update.message.text.strip())
    except ValueError:
        await update.message.reply_text("❌ Debe ser un numero entero.")
        return ADMIN_INGRESAR_PRECIO_UNITARIO
    if precio <= 0:
        await update.message.reply_text("❌ El precio debe ser mayor a 0.")
        return ADMIN_INGRESAR_PRECIO_UNITARIO
    context.user_data['admin_crear_precio'] = precio
    await update.message.reply_text(
        f"🌀 ──────────────── 🌀\n➕ CREAR OFERTAS\n🌀 ──────────────── 🌀\n\n"
        f"Escribe la **CANTIDAD POR LOTE**:\n\n🌀 ──────────────── 🌀",
        parse_mode="HTML"
    )
    logger.info(f"admin_crear_recibir_precio: precio={precio}")
    return ADMIN_INGRESAR_CANTIDAD_LOTE

@requiere_admin
async def admin_crear_recibir_cantidad(update: Update, context: ContextTypes.DEFAULT_TYPE):
    logger.info("admin_crear_recibir_cantidad: Recibiendo cantidad por lote")
    try:
        cantidad = int(update.message.text.strip())
    except ValueError:
        await update.message.reply_text("❌ Debe ser un numero entero.")
        return ADMIN_INGRESAR_CANTIDAD_LOTE
    if cantidad <= 0:
        await update.message.reply_text("❌ La cantidad debe ser mayor a 0.")
        return ADMIN_INGRESAR_CANTIDAD_LOTE
    context.user_data['admin_crear_cantidad'] = cantidad
    await update.message.reply_text(
        f"🌀 ──────────────── 🌀\n➕ CREAR OFERTAS\n🌀 ──────────────── 🌀\n\n"
        f"Escribe el **NUMERO DE LOTES** a crear (cada lote se publica por separado):\n\n🌀 ──────────────── 🌀",
        parse_mode="HTML"
    )
    logger.info(f"admin_crear_recibir_cantidad: cantidad={cantidad}")
    return ADMIN_INGRESAR_NUMERO_LOTES

@requiere_admin
async def admin_crear_recibir_lotes(update: Update, context: ContextTypes.DEFAULT_TYPE):
    logger.info("admin_crear_recibir_lotes: Recibiendo numero de lotes")
    try:
        lotes = int(update.message.text.strip())
    except ValueError:
        await update.message.reply_text("❌ Debe ser un numero entero.")
        return ADMIN_INGRESAR_NUMERO_LOTES
    if lotes <= 0 or lotes > 100:
        await update.message.reply_text("❌ Numero de lotes debe ser entre 1 y 100.")
        return ADMIN_INGRESAR_NUMERO_LOTES
    context.user_data['admin_crear_lotes'] = lotes
    tipo = context.user_data.get('admin_crear_tipo')
    nombre = context.user_data.get('admin_crear_item_nombre')
    precio = context.user_data.get('admin_crear_precio')
    cantidad = context.user_data.get('admin_crear_cantidad')
    texto = f"🌀 ──────────────── 🌀\n✅ CONFIRMAR CREACION\n🌀 ──────────────── 🌀\n\nTipo: {tipo}\nItem: {nombre}\nPrecio unitario: {precio} NXT\nCantidad por lote: {cantidad}\nNumero de lotes: {lotes}\nTotal de items: {cantidad*lotes}\n\n¿Confirmas la creacion?\n\n🌀 ──────────────── 🌀"
    keyboard = confirmar_keyboard("crear", 0)
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/mercado_negro.jpg")
    logger.info(f"admin_crear_recibir_lotes: lotes={lotes}")
    return ADMIN_CONFIRMAR_LOTES

@requiere_admin
async def admin_crear_confirmar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    tipo = context.user_data.get('admin_crear_tipo')
    nombre = context.user_data.get('admin_crear_item_id')
    precio = context.user_data.get('admin_crear_precio')
    cantidad = context.user_data.get('admin_crear_cantidad')
    lotes = context.user_data.get('admin_crear_lotes')
    universo_id = get_current_universo() or context.user_data.get('universo_id')

    # 🔒 FIX: validar que lotes sea int válido antes de range()
    if not isinstance(lotes, int) or lotes <= 0 or lotes > 100:
        await _safe_edit_mercado(
            query,
            text="❌ Error: número de lotes inválido. Vuelve a empezar.",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("◀️ VOLVER", callback_data="mercado_admin")]])
        )
        return ConversationHandler.END

    ids = []
    conn = get_db_connection(universo_id)
    cursor = conn.cursor()
    for _ in range(lotes):
        cursor.execute("INSERT INTO system_offers (item_type, item_name, cantidad, precio_nxt) VALUES (?, ?, ?, ?)", (tipo, nombre, cantidad, precio))
        ids.append(cursor.lastrowid)
    conn.commit()
    conn.close()

    nombre_mostrar = obtener_nombre_mostrar(tipo, nombre)
    mensaje = (
        f"🏛️ <b>NUEVAS OFERTAS DEL SISTEMA</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"📦 {nombre_mostrar} x{cantidad} (por lote)\n"
        f"💰 Precio unitario: {precio} NXT\n"
        f"📦 Número de lotes: {lotes}\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"🔹 ID de los lotes: {', '.join(str(i) for i in ids)}"
    )
    await enviar_notificacion(
        tipo="mercado_negro",
        mensaje=mensaje,
        bot=context.bot,
        parse_mode="HTML"
    )

    texto = f"✅ Se crearon {len(ids)} ofertas correctamente.\n📢 Notificación enviada al grupo."
    keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="mercado_admin")]]
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/mercado_negro.jpg")
    for key in ['admin_crear_tipo', 'admin_crear_items', 'admin_crear_item_id', 'admin_crear_item_nombre', 'admin_crear_precio', 'admin_crear_cantidad', 'admin_crear_lotes']:
        context.user_data.pop(key, None)
    logger.info("admin_crear_confirmar: ofertas creadas")
    return ConversationHandler.END

async def admin_listar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    universo_id = get_current_universo() or context.user_data.get('universo_id')
    ofertas = listar_ofertas_sistema('activo', universo_id)
    if not ofertas:
        await _safe_edit_mercado(
            query,
            text="📭 No hay ofertas del sistema activas.",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("◀️ VOLVER", callback_data="mercado_admin")]])
        )
        return
    context.user_data['admin_ofertas'] = ofertas
    context.user_data['admin_pagina'] = 0
    await admin_listar_page(update, context, 0)

async def admin_listar_page(update, context, pagina):
    query = update.callback_query
    ofertas = context.user_data.get('admin_ofertas', [])
    total_paginas = max(1, (len(ofertas) + ITEMS_POR_PAGINA - 1) // ITEMS_POR_PAGINA)
    pagina = max(0, min(pagina, total_paginas - 1))
    start = pagina * ITEMS_POR_PAGINA
    end = min(start + ITEMS_POR_PAGINA, len(ofertas))
    ofertas_pagina = ofertas[start:end]
    texto = f"🌀 ──────────────── 🌀\n📋 OFERTAS DEL SISTEMA (pag {pagina+1}/{total_paginas})\n🌀 ──────────────── 🌀\n\n"
    kb = []
    for o in ofertas_pagina:
        oferta_id, item_type, item_name, cantidad, precio, fecha = o
        if item_type == 'defensa' and item_name in DEFENSAS_NO_VENDIBLES:
            continue
        nombre = obtener_nombre_mostrar(item_type, item_name)
        texto += f"ID {oferta_id}: {nombre} x{cantidad} - {precio} NXT\n"
        kb.append([InlineKeyboardButton(f"✏️ Editar {oferta_id}", callback_data=f"mercado_admin_editar_select:{oferta_id}"), InlineKeyboardButton(f"🗑️ Eliminar {oferta_id}", callback_data=f"mercado_admin_eliminar_select:{oferta_id}")])
    nav = []
    if pagina > 0:
        nav.append(InlineKeyboardButton("⬅️ ANTERIOR", callback_data=f"mercado_admin_listar_page:{pagina-1}"))
    if pagina < total_paginas - 1:
        nav.append(InlineKeyboardButton("➡️ SIGUIENTE", callback_data=f"mercado_admin_listar_page:{pagina+1}"))
    if nav:
        kb.append(nav)
    kb.append([InlineKeyboardButton("◀️ VOLVER", callback_data="mercado_admin")])
    await enviar_menu_con_foto(update, texto, kb, "HTML", imagen="themas/mercado_negro.jpg")

async def admin_listar_select(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    oferta_id = int(query.data.split(":")[1])
    context.user_data['admin_edit_id'] = oferta_id
    universo_id = get_current_universo() or context.user_data.get('universo_id')
    oferta = obtener_oferta_sistema(oferta_id, universo_id)
    if not oferta:
        await _safe_edit_mercado(query, text="❌ Oferta no encontrada.")
        return
    texto = f"🌀 ──────────────── 🌀\n✏️ EDITAR OFERTA ID {oferta_id}\n🌀 ──────────────── 🌀\n\nItem: {obtener_nombre_mostrar(oferta[1], oferta[2])}\nCantidad: {oferta[3]}\nPrecio: {oferta[4]} NXT\n\n¿Que deseas editar?"
    keyboard = [
        [InlineKeyboardButton("📦 CANTIDAD", callback_data=f"mercado_admin_editar_campo:cantidad")],
        [InlineKeyboardButton("💰 PRECIO", callback_data=f"mercado_admin_editar_campo:precio")],
        [InlineKeyboardButton("🗑️ ELIMINAR OFERTA", callback_data=f"mercado_admin_eliminar_select:{oferta_id}")],
        [InlineKeyboardButton("◀️ CANCELAR", callback_data="cancelar_admin")],
    ]
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/mercado_negro.jpg")

async def admin_editar_campo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    campo = query.data.split(":")[1]
    context.user_data['admin_edit_campo'] = campo
    await _safe_edit_mercado(
        query,
        text=f"🌀 ──────────────── 🌀\n✏️ EDITAR {campo.upper()}\n🌀 ──────────────── 🌀\n\nEscribe el nuevo valor:",
        parse_mode="HTML"
    )
    return ADMIN_INGRESAR_EDIT_VALOR

async def admin_recibir_edit_valor(update: Update, context: ContextTypes.DEFAULT_TYPE):
    nuevo_valor = update.message.text.strip()
    campo = context.user_data.get('admin_edit_campo')
    oferta_id = context.user_data.get('admin_edit_id')
    universo_id = get_current_universo() or context.user_data.get('universo_id')
    try:
        if campo == 'cantidad':
            nuevo_valor = int(nuevo_valor)
            if nuevo_valor <= 0:
                await update.message.reply_text("❌ La cantidad debe ser positiva.")
                return ADMIN_INGRESAR_EDIT_VALOR
            actualizar_oferta_sistema(oferta_id, universo_id, cantidad=nuevo_valor)
        elif campo == 'precio':
            nuevo_valor = int(nuevo_valor)
            if nuevo_valor <= 0:
                await update.message.reply_text("❌ El precio debe ser positivo.")
                return ADMIN_INGRESAR_EDIT_VALOR
            actualizar_oferta_sistema(oferta_id, universo_id, precio_nxt=nuevo_valor)
        else:
            await update.message.reply_text("❌ Campo no valido.")
            return ConversationHandler.END
        texto = "✅ Oferta actualizada correctamente."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="mercado_admin_listar")]]
        await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/mercado_negro.jpg")
        return ConversationHandler.END
    except ValueError:
        await update.message.reply_text("❌ Debe ser un numero entero.")
        return ADMIN_INGRESAR_EDIT_VALOR

async def admin_eliminar_select(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    oferta_id = int(query.data.split(":")[1])
    context.user_data['admin_eliminar_id'] = oferta_id
    universo_id = get_current_universo() or context.user_data.get('universo_id')
    oferta = obtener_oferta_sistema(oferta_id, universo_id)
    if not oferta:
        await _safe_edit_mercado(query, text="❌ Oferta no encontrada.")
        return
    texto = f"🌀 ──────────────── 🌀\n⚠️ CONFIRMAR ELIMINACION\n🌀 ──────────────── 🌀\n\nID: {oferta_id}\nItem: {obtener_nombre_mostrar(oferta[1], oferta[2])}\nCantidad: {oferta[3]}\nPrecio: {oferta[4]} NXT\n\n¿Estas seguro de eliminar esta oferta?\n\nEsta accion no se puede deshacer.\n\n🌀 ──────────────── 🌀"
    keyboard = confirmar_keyboard("eliminar", oferta_id)
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/mercado_negro.jpg")

async def admin_eliminar_confirmar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    oferta_id = context.user_data.get('admin_eliminar_id')
    universo_id = get_current_universo() or context.user_data.get('universo_id')
    eliminar_oferta_sistema(oferta_id, universo_id)
    texto = "✅ Oferta eliminada correctamente."
    keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="mercado_admin_listar")]]
    await enviar_menu_con_foto(update, texto, keyboard, "HTML", imagen="themas/mercado_negro.jpg")

# ================= PROCESAR COMPRA =================
async def procesar_compra_usuario(oferta_id: int, comprador_id: int, context, universo_id: int = None):
    oferta = obtener_oferta_usuario(oferta_id, universo_id)
    if not oferta or oferta[8] != 'activo':
        return {'error': 'oferta_no_disponible'}
    (id_o, user_id, username, item_type, item_name, cantidad, precio_base, offer_type, estado, fecha, ubicacion) = oferta[:11]
    if user_id == comprador_id:
        return {'error': 'no_puedes_comprar_tus_propias_ofertas'}

    from recursos import obtener_recursos_usuario, guardar_recursos_usuario

    if offer_type == 'sell':
        r_comprador = obtener_recursos_ubicacion(comprador_id, universo_id, 'planeta')
        if r_comprador.get('nxt20', 0) < precio_base:
            return {'error': 'comprador_sin_nxt'}
        comision_inicial = descontar_comision_inicial(precio_base)
        comision_final = descontar_comision_final(precio_base)
        ganancia_vendedor = precio_base - comision_inicial - comision_final
        r_comprador['nxt20'] -= precio_base
        guardar_recursos_ubicacion(comprador_id, r_comprador, universo_id, 'planeta')
        r_vendedor = obtener_recursos_ubicacion(user_id, universo_id, 'planeta')
        r_vendedor['nxt20'] = r_vendedor.get('nxt20', 0) + ganancia_vendedor
        guardar_recursos_ubicacion(user_id, r_vendedor, universo_id, 'planeta')
        
        ubicacion_raw = context.user_data.get('luna_actual', 'planeta')
        if ubicacion_raw == 'planeta' or ubicacion_raw is None:
            ubicacion_comprador = 'planeta'
        else:
            try:
                luna_id = int(ubicacion_raw)
                ubicacion_comprador = f"luna_{luna_id}"
            except (ValueError, TypeError):
                ubicacion_comprador = 'planeta'
        
        sumar_item_usuario(comprador_id, item_type, item_name, cantidad, universo_id, ubicacion_comprador)
        sumar_fondo_proyecto(comision_final, universo_id)
        actualizar_estado_oferta_usuario(oferta_id, 'vendido', universo_id)
        username_comprador = obtener_username(comprador_id)
        try:
            await context.bot.send_message(
                chat_id=user_id,
                text=f"💰 ¡VENTA REALIZADA!\n\nHas vendido:\n📦 {obtener_nombre_mostrar(item_type, item_name)} x{cantidad}\n👤 Comprador: @{username_comprador}\n💵 Ganancia: {ganancia_vendedor} NXT-20\n📍 Tu item estaba en {ubicacion}",
                parse_mode="HTML"
            )
        except Exception as e:
            logger.error(f"Error notificando venta a {user_id}: {e}")
        try:
            await context.bot.send_message(
                chat_id=comprador_id,
                text=f"✅ ¡COMPRA REALIZADA!\n\nHas comprado:\n📦 {obtener_nombre_mostrar(item_type, item_name)} x{cantidad}\n👤 Vendedor: @{username}\n💸 Pagado: {precio_base} NXT-20\n📍 Item entregado en {ubicacion_comprador}",
                parse_mode="HTML"
            )
        except Exception as e:
            logger.error(f"Error notificando compra a {comprador_id}: {e}")

        if MISIONES_DIARIAS_DISPONIBLE:
            actualizar_progreso_por_accion(comprador_id, "mercado_compras_realizadas", 1, universo_id)

        return {'exito': True, 'item_name': obtener_nombre_mostrar(item_type, item_name), 'cantidad': cantidad, 'precio_base': precio_base, 'username': username, 'tipo': 'sell'}
    else:
        if not restar_item_usuario(comprador_id, item_type, item_name, cantidad, universo_id, 'planeta'):
            return {'error': 'aceptante_sin_items'}
        comision_final = descontar_comision_final(precio_base)
        ganancia_aceptante = precio_base - comision_final
        r_aceptante = obtener_recursos_ubicacion(comprador_id, universo_id, 'planeta')
        r_aceptante['nxt20'] = r_aceptante.get('nxt20', 0) + ganancia_aceptante
        guardar_recursos_ubicacion(comprador_id, r_aceptante, universo_id, 'planeta')
        sumar_item_usuario(user_id, item_type, item_name, cantidad, universo_id, ubicacion)
        sumar_fondo_proyecto(comision_final, universo_id)
        actualizar_estado_oferta_usuario(oferta_id, 'vendido', universo_id)
        username_aceptante = obtener_username(comprador_id)
        try:
            await context.bot.send_message(
                chat_id=user_id,
                text=f"✅ ¡OFERTA DE COMPRA COMPLETADA!\n\nHas recibido:\n📦 {obtener_nombre_mostrar(item_type, item_name)} x{cantidad}\n👤 Vendedor (aceptante): @{username_aceptante}\n💸 NXT-20 ofrecido: {precio_base} (comision ya descontada)\n📍 Item recibido en {ubicacion}",
                parse_mode="HTML"
            )
        except Exception as e:
            logger.error(f"Error notificando compra completada a {user_id}: {e}")
        try:
            await context.bot.send_message(
                chat_id=comprador_id,
                text=f"💰 ¡HAS ACEPTADO UNA OFERTA DE COMPRA!\n\nHas entregado:\n📦 {obtener_nombre_mostrar(item_type, item_name)} x{cantidad}\n👤 Comprador: @{username}\n💵 Has recibido: {ganancia_aceptante} NXT-20",
                parse_mode="HTML"
            )
        except Exception as e:
            logger.error(f"Error notificando aceptación a {comprador_id}: {e}")
        return {'exito': True, 'item_name': obtener_nombre_mostrar(item_type, item_name), 'cantidad': cantidad, 'precio_base': precio_base, 'username': username, 'tipo': 'buy'}

async def procesar_compra_sistema(oferta_id: int, comprador_id: int, context, universo_id: int = None):
    oferta = obtener_oferta_sistema(oferta_id, universo_id)
    if not oferta or oferta[6] != 'activo':
        return {'error': 'oferta_no_disponible'}
    item_type = oferta[1]
    item_name = oferta[2]
    cantidad = oferta[3]
    precio = oferta[4]
    if item_type == 'defensa' and item_name in DEFENSAS_NO_VENDIBLES:
        return {'error': 'item_no_vendible'}
    from recursos import obtener_recursos_usuario, guardar_recursos_usuario
    r_comprador = obtener_recursos_ubicacion(comprador_id, universo_id, 'planeta')
    if r_comprador.get('nxt20', 0) < precio:
        return {'error': 'comprador_sin_nxt'}
    r_comprador['nxt20'] -= precio
    guardar_recursos_ubicacion(comprador_id, r_comprador, universo_id, 'planeta')
    sumar_fondo_proyecto(precio, universo_id)
    
    ubicacion_raw = context.user_data.get('luna_actual', 'planeta')
    if ubicacion_raw == 'planeta' or ubicacion_raw is None:
        ubicacion_comprador = 'planeta'
    else:
        try:
            luna_id = int(ubicacion_raw)
            ubicacion_comprador = f"luna_{luna_id}"
        except (ValueError, TypeError):
            ubicacion_comprador = 'planeta'
    
    sumar_item_usuario(comprador_id, item_type, item_name, cantidad, universo_id, ubicacion_comprador)
    actualizar_oferta_sistema(oferta_id, universo_id, estado='vendido')

    if MISIONES_DIARIAS_DISPONIBLE:
        actualizar_progreso_por_accion(comprador_id, "mercado_compras_realizadas", 1, universo_id)

    return {
        'exito': True,
        'item_name': obtener_nombre_mostrar(item_type, item_name),
        'cantidad': cantidad,
        'precio_base': precio,
        'tipo': 'sell'
    }

# ================= FUNCIÓN PARA REPARAR OFERTAS EXISTENTES =================
def reparar_ofertas_ubicacion(universo_id: int):
    """Repara ofertas con ubicación inválida (luna_None, etc.) en la BD."""
    conn = get_db_connection(universo_id)
    cursor = conn.cursor()
    cursor.execute("UPDATE user_offers SET ubicacion = 'planeta' WHERE ubicacion = 'luna_None' OR ubicacion IS NULL OR ubicacion = 'None'")
    conn.commit()
    reparadas = cursor.rowcount
    conn.close()
    if reparadas:
        logger.info(f"🔄 Reparadas {reparadas} ofertas con ubicación inválida en universo {universo_id}")

# ================= CALLBACK ROUTER =================
async def mercado_callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    data = query.data
    logger.info(f"🔔 MERCADO CALLBACK: {data}")
    if data == "mercado_principal":
        await mercado_principal(update, context)
    elif data == "mercado_vender":
        return await mercado_vender(update, context)
    elif data == "mercado_ver":
        await mercado_ver_ofertas(update, context)
    elif data == "mercado_buscar":
        return await mercado_buscar(update, context)
    elif data == "mercado_mis_ventas":
        await mercado_mis_ventas(update, context)
    elif data.startswith("mercado_ver_page:"):
        await mercado_ver_page(update, context)
    elif data.startswith("mercado_buscar_page:"):
        await mercado_buscar_page(update, context)
    elif data.startswith("mercado_comprar_sistema_") or data.startswith("mercado_comprar_usuario_"):
        await mercado_comprar_seleccion(update, context)
    elif data.startswith("mercado_comprar_confirmar_"):
        await mercado_comprar_confirmar(update, context)
    elif data == "mercado_admin":
        await mercado_admin_panel(update, context)
    elif data == "mercado_admin_fondo":
        await mercado_admin_fondo(update, context)
    elif data == "mercado_admin_listar":
        await admin_listar(update, context)
    elif data.startswith("mercado_admin_listar_page:"):
        await admin_listar_page(update, context, int(data.split(":")[1]))
    elif data.startswith("mercado_admin_editar_select:"):
        await admin_listar_select(update, context)
    elif data.startswith("mercado_admin_editar_campo:"):
        return await admin_editar_campo(update, context)
    elif data.startswith("mercado_admin_eliminar_select:"):
        await admin_eliminar_select(update, context)
    elif data.startswith("mercado_admin_eliminar_confirm:"):
        await admin_eliminar_confirmar(update, context)
    elif data == "mercado_admin_crear":
        return await admin_crear_inicio(update, context)
    elif data.startswith("mercado_admin_tipo_"):
        return await admin_crear_seleccionar_tipo(update, context)
    elif data == "mercado_admin_editar":
        await admin_listar(update, context)
    elif data == "mercado_admin_eliminar":
        await admin_listar(update, context)
    elif data in ("cancelar_venta", "cancelar_compra", "cancelar_admin", "cancelar_busqueda"):
        await cancelar_conversacion(update, context)
        return ConversationHandler.END
    elif data.startswith("compra_tipo_"):
        return await seleccionar_tipo_item_compra(update, context)
    elif data.startswith("mercado_venta_tipo_recurso") or data.startswith("mercado_venta_tipo_nave") or data.startswith("mercado_venta_tipo_defensa") or data.startswith("mercado_venta_tipo_cofre"):
        return await mercado_venta_seleccionar_tipo(update, context)
    else:
        logger.warning(f"⚠️ Callback de mercado no manejado: {data}")

# ================= EXPORTAR =================
def obtener_conversation_handlers_mercado():
    # 🔥 FIX: añadidos los CallbackQueryHandler de cancelar_* tanto en states como en fallbacks
    # para que NO se pierdan cuando el usuario pulse el botón "CANCELAR" dentro de un estado.
    # 🔥 FIX: allow_reentry=True para permitir reintentos sin crashear.
    # 🔥 FIX: admin_editar_campo añadido como state de admin_editar_conv.

    vender_conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(mercado_vender, pattern="^mercado_vender$")],
        states={
            SELECCION_TIPO_VENTA: [
                CallbackQueryHandler(mercado_venta_seleccionar_tipo, pattern="^mercado_venta_tipo_(recurso|nave|defensa|cofre)$"),
                CallbackQueryHandler(cancelar_conversacion, pattern="^cancelar_venta$"),
            ],
            SELECCION_NUMERO_ITEM: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, mercado_venta_recibir_numero),
                CallbackQueryHandler(cancelar_conversacion, pattern="^cancelar_venta$"),
            ],
            INGRESAR_CANTIDAD_VENTA: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, mercado_venta_recibir_cantidad),
                CallbackQueryHandler(cancelar_conversacion, pattern="^cancelar_venta$"),
            ],
            INGRESAR_PRECIO_VENTA: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, mercado_venta_recibir_precio),
                CallbackQueryHandler(cancelar_conversacion, pattern="^cancelar_venta$"),
            ],
        },
        fallbacks=[
            CommandHandler("cancelar", cancelar_conversacion),
            CallbackQueryHandler(cancelar_conversacion, pattern="^cancelar_venta$"),
        ],
        name="mercado_vender",
        persistent=False,
        allow_reentry=True,
    )

    compra_conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(iniciar_oferta_compra, pattern="^mercado_venta_tipo_nxt20$")],
        states={
            INGRESAR_CANTIDAD_NXT: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_cantidad_nxt),
                CallbackQueryHandler(cancelar_conversacion, pattern="^cancelar_venta$"),
            ],
            SELECCION_TIPO_ITEM_COMPRA: [
                CallbackQueryHandler(seleccionar_tipo_item_compra, pattern="^compra_tipo_"),
                CallbackQueryHandler(cancelar_conversacion, pattern="^cancelar_venta$"),
            ],
            SELECCION_ITEM_COMPRA: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, seleccionar_item_compra),
                CallbackQueryHandler(cancelar_conversacion, pattern="^cancelar_venta$"),
            ],
            INGRESAR_CANTIDAD_ITEM_COMPRA: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_cantidad_item_compra),
                CallbackQueryHandler(cancelar_conversacion, pattern="^cancelar_venta$"),
            ],
        },
        fallbacks=[
            CommandHandler("cancelar", cancelar_conversacion),
            CallbackQueryHandler(cancelar_conversacion, pattern="^cancelar_venta$"),
        ],
        name="mercado_compra",
        persistent=False,
        allow_reentry=True,
    )

    admin_crear_conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(admin_crear_inicio, pattern="^mercado_admin_crear$")],
        states={
            ADMIN_SELECCION_TIPO: [
                CallbackQueryHandler(admin_crear_seleccionar_tipo, pattern="^mercado_admin_tipo_"),
                CallbackQueryHandler(cancelar_conversacion, pattern="^cancelar_admin$"),
            ],
            ADMIN_SELECCION_ITEM_NUMERO: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, admin_crear_recibir_numero),
                CallbackQueryHandler(cancelar_conversacion, pattern="^cancelar_admin$"),
            ],
            ADMIN_INGRESAR_PRECIO_UNITARIO: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, admin_crear_recibir_precio),
                CallbackQueryHandler(cancelar_conversacion, pattern="^cancelar_admin$"),
            ],
            ADMIN_INGRESAR_CANTIDAD_LOTE: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, admin_crear_recibir_cantidad),
                CallbackQueryHandler(cancelar_conversacion, pattern="^cancelar_admin$"),
            ],
            ADMIN_INGRESAR_NUMERO_LOTES: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, admin_crear_recibir_lotes),
                CallbackQueryHandler(cancelar_conversacion, pattern="^cancelar_admin$"),
            ],
            ADMIN_CONFIRMAR_LOTES: [
                CallbackQueryHandler(admin_crear_confirmar, pattern="^mercado_admin_crear_confirm:"),
                CallbackQueryHandler(cancelar_conversacion, pattern="^cancelar_admin$"),
            ],
        },
        fallbacks=[
            CommandHandler("cancelar", cancelar_conversacion),
            CallbackQueryHandler(cancelar_conversacion, pattern="^cancelar_admin$"),
        ],
        name="mercado_admin_crear",
        persistent=False,
        allow_reentry=True,
    )

    # 🔥 FIX CRÍTICO: admin_editar_campo añadido como state para que el botón
    # "CANTIDAD" / "PRECIO" del menú de edición funcione correctamente.
    admin_editar_conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(admin_listar_select, pattern="^mercado_admin_editar_select:")],
        states={
            ADMIN_INGRESAR_EDIT_VALOR: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, admin_recibir_edit_valor),
                CallbackQueryHandler(admin_editar_campo, pattern="^mercado_admin_editar_campo:"),  # 🆕 CRÍTICO
                CallbackQueryHandler(cancelar_conversacion, pattern="^cancelar_admin$"),
            ],
        },
        fallbacks=[
            CommandHandler("cancelar", cancelar_conversacion),
            CallbackQueryHandler(cancelar_conversacion, pattern="^cancelar_admin$"),
        ],
        name="mercado_admin_editar",
        persistent=False,
        allow_reentry=True,
    )

    # 🔥 FIX PRINCIPAL: buscar_conv con cancelar_busqueda capturado
    buscar_conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(mercado_buscar, pattern="^mercado_buscar$")],
        states={
            ESTADO_BUSQUEDA: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, mercado_procesar_busqueda),
                # 🆕 CRÍTICO: capturar el botón CANCELAR mientras estamos buscando
                CallbackQueryHandler(cancelar_conversacion, pattern="^cancelar_busqueda$"),
            ],
        },
        fallbacks=[
            CommandHandler("cancelar", cancelar_conversacion),
            # 🆕 CRÍTICO: también en fallbacks para máxima cobertura
            CallbackQueryHandler(cancelar_conversacion, pattern="^cancelar_busqueda$"),
        ],
        name="mercado_buscar",
        persistent=False,
        allow_reentry=True,
    )

    return [vender_conv, compra_conv, admin_crear_conv, admin_editar_conv, buscar_conv]

__all__ = [
    'mercado_callback_handler',
    'obtener_conversation_handlers_mercado',
    'mercado_principal',
    'obtener_imagen_item',
    'safe_answer',
]
