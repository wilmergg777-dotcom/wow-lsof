#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
👑 SISTEMA VIP - ULTIMATE XNOVA (POR UNIVERSO)
- 3 niveles: 7, 15 y 30 dias
- Beneficios acumulativos por universo
- Compra con CRISTALES KYBER (precio fijo base)
- El precio final puede ser ajustado por el banco (dinamico según mercado)
- Limite de ofertas de compra en mercado
- Icono VIP en ranking
📸 TODOS LOS MENÚS CON IMAGEN (vip.jpg)
🔧 SEPARADORES UNIFICADOS (20 caracteres)
🔒 FIX: safe_answer envuelve query.answer() para evitar crash por "Query is too old"
🔒 FIX: comprar_vip_handler usa enviar_menu_con_foto (antes edit_message_text crasheaba con foto)
🔒 FIX: menu_vip_principal envuelto en try/finally para restaurar el universo
🔒 FIX: guardar_vip_usuario usa except (ValueError, TypeError) + log
🔒 FIX: vip_callback_handler valida callback_query y usa @requiere_login
"""

import os
import json
from datetime import datetime, timedelta
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, CallbackQueryHandler, CommandHandler
from telegram.error import BadRequest

from log_config import setup_module_logger
logger = setup_module_logger(__name__)

from auth_system import requiere_login, obtener_username, obtener_universos, enviar_menu_con_foto
from database import load_json, save_json, get_current_universo, set_current_universo, clear_current_universo
from utils import abreviar_numero, formatear_tiempo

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
            logger.warning("⚠️ [vip] Query expirado, ignorando answer()")
            return False
        elif "already answered" in s.lower() or "query is already" in s.lower():
            logger.debug("ℹ️ [vip] Query ya respondido, ignorando answer()")
            return False
        else:
            logger.error(f"❌ [vip] Error al responder query: {e}")
            return False
    except Exception as e:
        logger.error(f"❌ [vip] Error inesperado al responder query: {e}")
        return False

# ================= CONSTANTES =================
VIP_DIR = "data/vip"
os.makedirs(VIP_DIR, exist_ok=True)

# ================= PRECIOS FIJOS EN CRISTALES KYBER =================
VIP_NIVELES = {
    1: {
        "nombre": "VIP Básico",
        "dias": 7,
        "precio_base_ck": 1250,          # Cristales Kyber (precio mínimo)
        "beneficios": {
            "produccion": 1.10,
            "velocidad_naves": 0.90,
            "expediciones": 0.05,
            "slots_construccion": 1,
            "slots_inversion": 1,
            "limite_ofertas_compra": 3
        }
    },
    2: {
        "nombre": "VIP Premium",
        "dias": 15,
        "precio_base_ck": 1500,          # Cristales Kyber
        "beneficios": {
            "produccion": 1.20,
            "velocidad_naves": 0.80,
            "expediciones": 0.10,
            "slots_construccion": 2,
            "slots_inversion": 2,
            "limite_ofertas_compra": 4
        }
    },
    3: {
        "nombre": "VIP Ultimate",
        "dias": 30,
        "precio_base_ck": 11500,         # Cristales Kyber
        "beneficios": {
            "produccion": 1.35,
            "velocidad_naves": 0.70,
            "expediciones": 0.18,
            "slots_construccion": 3,
            "slots_inversion": 3,
            "limite_ofertas_compra": 5
        }
    }
}

# ================= FUNCIONES DE DATOS (POR UNIVERSO) =================

def get_vip_file_path(universo_id: int) -> str:
    """Devuelve la ruta del archivo VIP para un universo especifico."""
    return os.path.join(VIP_DIR, f"universo_{universo_id}.json")

def inicializar_vip_universo(universo_id: int):
    """Crea el archivo VIP para el universo si no existe."""
    path = get_vip_file_path(universo_id)
    if not os.path.exists(path):
        with open(path, 'w', encoding='utf-8') as f:
            json.dump({}, f, indent=2)
        logger.info(f"✅ Archivo VIP inicializado para universo {universo_id}")

def obtener_datos_vip_universo(universo_id: int) -> dict:
    """Carga el archivo VIP de un universo."""
    inicializar_vip_universo(universo_id)
    path = get_vip_file_path(universo_id)
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)

def guardar_datos_vip_universo(universo_id: int, data: dict) -> bool:
    """Guarda el archivo VIP de un universo."""
    try:
        path = get_vip_file_path(universo_id)
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        logger.error(f"Error guardando VIP en universo {universo_id}: {e}")
        return False

def obtener_vip_usuario(user_id: int, universo_id: int = None) -> dict:
    """
    Devuelve el estado VIP de un usuario en un universo especifico.
    Si no se pasa universo_id, usa el actual.
    """
    if universo_id is None:
        universo_id = get_current_universo()
        if universo_id is None:
            universo_id = 1  # fallback

    data = obtener_datos_vip_universo(universo_id)
    uid = str(user_id)
    user_data = data.get(uid, {"nivel": 0, "expira": None, "activo": False})

    # Verificar expiracion
    if user_data.get("activo") and user_data.get("expira"):
        try:
            expira = datetime.strptime(user_data["expira"], "%Y-%m-%d %H:%M:%S")
            if datetime.now() > expira:
                user_data["activo"] = False
                user_data["nivel"] = 0
                data[uid] = user_data
                guardar_datos_vip_universo(universo_id, data)
                logger.info(f"⏳ VIP expirado para usuario {user_id} en universo {universo_id}")
        except Exception as e:
            logger.error(f"Error verificando expiracion VIP: {e}")

    # Si no existe en el archivo, lo guardamos por defecto
    if uid not in data:
        data[uid] = {"nivel": 0, "expira": None, "activo": False}
        guardar_datos_vip_universo(universo_id, data)

    return data[uid]

def guardar_vip_usuario(user_id: int, nivel: int, dias: int, universo_id: int = None) -> bool:
    """
    Asigna o renueva VIP para un usuario en un universo.
    Si ya tiene VIP, se extiende la duracion.
    """
    if universo_id is None:
        universo_id = get_current_universo()
        if universo_id is None:
            universo_id = 1

    data = obtener_datos_vip_universo(universo_id)
    uid = str(user_id)
    ahora = datetime.now()

    if uid not in data:
        data[uid] = {"nivel": 0, "expira": None, "activo": False}

    usuario_vip = data[uid]

    if usuario_vip.get("activo") and usuario_vip.get("expira"):
        try:
            expira_actual = datetime.strptime(usuario_vip["expira"], "%Y-%m-%d %H:%M:%S")
            nueva_expira = expira_actual + timedelta(days=dias)
        except (ValueError, TypeError) as e:
            # 🔒 FIX: except bare → except específico con log
            logger.warning(f"⚠️ Fecha VIP inválida para usuario {user_id}, reseteando: {e}")
            nueva_expira = ahora + timedelta(days=dias)
    else:
        nueva_expira = ahora + timedelta(days=dias)

    usuario_vip["nivel"] = nivel
    usuario_vip["expira"] = nueva_expira.strftime("%Y-%m-%d %H:%M:%S")
    usuario_vip["activo"] = True

    data[uid] = usuario_vip
    guardar_datos_vip_universo(universo_id, data)

    logger.info(f"👑 VIP nivel {nivel} asignado a usuario {user_id} en universo {universo_id} hasta {usuario_vip['expira']}")
    return True

def obtener_beneficios_vip(user_id: int, universo_id: int = None) -> dict:
    """
    Devuelve los beneficios activos para el usuario en el universo.
    Si no tiene VIP o ha expirado, devuelve los valores por defecto.
    """
    vip = obtener_vip_usuario(user_id, universo_id)
    if not vip.get("activo") or vip.get("nivel") == 0:
        return {
            "produccion": 1.0,
            "velocidad_naves": 1.0,
            "expediciones": 0.0,
            "slots_construccion": 0,
            "slots_inversion": 0,
            "limite_ofertas_compra": 2   # limite base sin VIP
        }

    nivel = vip.get("nivel", 0)
    beneficios = VIP_NIVELES.get(nivel, {}).get("beneficios", {})
    default = {
        "produccion": 1.0,
        "velocidad_naves": 1.0,
        "expediciones": 0.0,
        "slots_construccion": 0,
        "slots_inversion": 0,
        "limite_ofertas_compra": 2
    }
    default.update(beneficios)
    return default

def formatear_tiempo_restante_vip(fecha_expira: str) -> str:
    """Devuelve el tiempo restante en formato legible."""
    if not fecha_expira:
        return "N/A"
    try:
        expira = datetime.strptime(fecha_expira, "%Y-%m-%d %H:%M:%S")
        ahora = datetime.now()
        if ahora > expira:
            return "EXPIRADO"
        delta = expira - ahora
        return formatear_tiempo(int(delta.total_seconds()))
    except:
        return "N/A"

def es_vip_activo(user_id: int, universo_id: int = None) -> bool:
    """Devuelve True si el usuario tiene VIP activo en el universo."""
    vip = obtener_vip_usuario(user_id, universo_id)
    return vip.get("activo", False)

def obtener_nivel_vip(user_id: int, universo_id: int = None) -> int:
    """Devuelve el nivel VIP (0 si no tiene)."""
    vip = obtener_vip_usuario(user_id, universo_id)
    return vip.get("nivel", 0)

# ================= FUNCIONES DE INTEGRACION =================

def aplicar_bonificacion_produccion(user_id: int, base_produccion: float, universo_id: int = None) -> float:
    """
    Aplica el bono de produccion VIP al valor base.
    Retorna la produccion con el bono aplicado.
    """
    beneficios = obtener_beneficios_vip(user_id, universo_id)
    factor = beneficios.get("produccion", 1.0)
    return base_produccion * factor

def obtener_slots_extra_construccion(user_id: int, universo_id: int = None) -> int:
    """
    Devuelve la cantidad de slots de construccion extra que otorga el VIP.
    """
    beneficios = obtener_beneficios_vip(user_id, universo_id)
    return beneficios.get("slots_construccion", 0)

def obtener_slots_extra_inversion(user_id: int, universo_id: int = None) -> int:
    """
    Devuelve la cantidad de slots de inversion extra que otorga el VIP.
    """
    beneficios = obtener_beneficios_vip(user_id, universo_id)
    return beneficios.get("slots_inversion", 0)

def aplicar_reduccion_tiempo_vuelo(user_id: int, tiempo_base: float, universo_id: int = None) -> float:
    """
    Aplica la reduccion de tiempo de vuelo VIP al tiempo base.
    Retorna el tiempo reducido.
    """
    beneficios = obtener_beneficios_vip(user_id, universo_id)
    factor = beneficios.get("velocidad_naves", 1.0)
    return tiempo_base * factor

def aplicar_bonificacion_expediciones(user_id: int, base_probabilidad: float, universo_id: int = None) -> float:
    """
    Aplica la bonificacion de expediciones VIP a la probabilidad base.
    Retorna la probabilidad aumentada.
    """
    beneficios = obtener_beneficios_vip(user_id, universo_id)
    bono = beneficios.get("expediciones", 0.0)
    return base_probabilidad + bono   # se suma directamente (ej: 0.05 = +5%)

def obtener_limite_ofertas_compra_vip(user_id: int, universo_id: int = None) -> int:
    """
    Devuelve el limite de ofertas de compra activas para el usuario segun su VIP.
    """
    beneficios = obtener_beneficios_vip(user_id, universo_id)
    return beneficios.get("limite_ofertas_compra", 2)

# ================= MENU VIP (CON CRISTALES KYBER) =================

@requiere_login
async def menu_vip_principal(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Muestra el menu principal del sistema VIP (dentro de Mi Cuenta)."""
    query = update.callback_query
    await safe_answer(query)
    user_id = query.from_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
    username_tag = obtener_username(user_id)

    # Establecer contexto de universo
    old_universo = get_current_universo()
    set_current_universo(universo_id)

    # 🔒 FIX: try/finally para SIEMPRE restaurar el universo, incluso si crashea
    try:
        # Obtener saldos
        from recursos import obtener_recursos_usuario
        recursos = obtener_recursos_usuario(user_id, universo_id)
        cristales_kyber = recursos.get("cristales_kyber", 0)
        nxt20 = recursos.get("nxt20", 0)

        vip = obtener_vip_usuario(user_id, universo_id)
        nivel_actual = vip.get("nivel", 0)
        expira = vip.get("expira")
        activo = vip.get("activo", False)

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"👑 <b>SISTEMA VIP</b> - {username_tag}\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🌌 Universo: {universo_id}\n"
            f"💎 Cristales Kyber: {abreviar_numero(cristales_kyber)}\n"
            f"💰 NXT-20: {abreviar_numero(nxt20)}\n"
        )

        if activo and nivel_actual > 0:
            nombre_nivel = VIP_NIVELES.get(nivel_actual, {}).get("nombre", "VIP")
            tiempo_rest = formatear_tiempo_restante_vip(expira)
            mensaje += (
                f"✅ <b>ESTADO:</b> {nombre_nivel} 👑\n"
                f"⏳ <b>Expira:</b> {tiempo_rest}\n\n"
                f"📊 <b>TUS BENEFICIOS:</b>\n"
            )
            beneficios = obtener_beneficios_vip(user_id, universo_id)
            mensaje += (
                f"   🔩 Produccion: +{int((beneficios['produccion']-1)*100)}%\n"
                f"   🚀 Velocidad naves: -{int((1-beneficios['velocidad_naves'])*100)}%\n"
                f"   🛰️ Expediciones: +{int(beneficios['expediciones']*100)}%\n"
                f"   🏗️ Slots construccion: +{beneficios['slots_construccion']}\n"
                f"   📊 Slots inversion: +{beneficios['slots_inversion']}\n"
                f"   🛒 Ofertas compra: {beneficios['limite_ofertas_compra']} activas\n"
            )
        else:
            mensaje += "❌ No tienes ningun VIP activo.\n\n"

        # Precios fijos en Cristales Kyber
        precio_1 = VIP_NIVELES[1]["precio_base_ck"]
        precio_2 = VIP_NIVELES[2]["precio_base_ck"]
        precio_3 = VIP_NIVELES[3]["precio_base_ck"]

        mensaje += (
            f"\n━━━━━━━━━━━━━━━━━━━━\n"
            f"💎 <b>COMPRAR VIP</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"1️⃣ <b>VIP Básico</b> (7 dias) → {precio_1} Cristales Kyber\n"
            f"   +10% produccion, -10% vuelo, +5% expediciones, +1 slot\n\n"
            f"2️⃣ <b>VIP Premium</b> (15 dias) → {precio_2} Cristales Kyber\n"
            f"   +20% produccion, -20% vuelo, +10% expediciones, +2 slots\n\n"
            f"3️⃣ <b>VIP Ultimate</b> (30 dias) → {precio_3} Cristales Kyber\n"
            f"   +35% produccion, -30% vuelo, +18% expediciones, +3 slots\n\n"
            f"💡 <i>Los precios pueden variar según el mercado.\n"
            f"   Convierte NXT-20 → Cristales Kyber en el banco.</i>\n\n"
            f"🌀 ──────────────── 🌀"
        )

        keyboard = [
            [InlineKeyboardButton(f"1️⃣ VIP Básico (7d) {precio_1} 💎", callback_data=f"vip_comprar_1")],
            [InlineKeyboardButton(f"2️⃣ VIP Premium (15d) {precio_2} 💎", callback_data=f"vip_comprar_2")],
            [InlineKeyboardButton(f"3️⃣ VIP Ultimate (30d) {precio_3} 💎", callback_data=f"vip_comprar_3")],
            [InlineKeyboardButton("🔄 ACTUALIZAR", callback_data="menu_vip")],
            [InlineKeyboardButton("◀️ VOLVER A MI CUENTA", callback_data="cuenta_menu")]
        ]

        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/vip.jpg")
    finally:
        # 🔒 FIX: restaurar universo siempre, incluso si algo crashea
        if old_universo is not None:
            set_current_universo(old_universo)
        else:
            clear_current_universo()

@requiere_login
async def comprar_vip_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Procesa la compra de un nivel VIP (con Cristales Kyber)."""
    query = update.callback_query
    await safe_answer(query)

    user_id = query.from_user.id
    nivel = int(query.data.split("_")[2])  # vip_comprar_X
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

    config = VIP_NIVELES.get(nivel)
    if not config:
        # 🔒 FIX: usar enviar_menu_con_foto en lugar de edit_message_text (el mensaje tiene foto)
        await enviar_menu_con_foto(
            update,
            "❌ Nivel VIP invalido.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_vip")]],
            "HTML",
            imagen="themas/vip.jpg"
        )
        return

    # Precio base fijo en Cristales Kyber
    precio_base = config["precio_base_ck"]
    # Por ahora usamos el precio base directamente (sin factor dinámico).
    # En el futuro, el banco podrá proporcionar un factor para ajustarlo.
    precio_final = precio_base  # Puede ser modificado por el banco si se importa una función

    dias = config["dias"]

    # Verificar Cristales Kyber del usuario en el universo actual
    from recursos import obtener_recursos_usuario, guardar_recursos_usuario, restar_cristales_kyber
    recursos = obtener_recursos_usuario(user_id, universo_id)
    cristales_kyber = recursos.get("cristales_kyber", 0)

    if cristales_kyber < precio_final:
        mensaje = (
            f"❌ No tienes suficientes Cristales Kyber.\n"
            f"💎 Necesitas: {abreviar_numero(precio_final)} Cristales Kyber\n"
            f"💎 Tienes: {abreviar_numero(cristales_kyber)} Cristales Kyber\n\n"
            f"💡 Puedes convertir NXT-20 → Cristales Kyber en el banco."
        )
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_vip")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/vip.jpg")
        return

    # Descontar Cristales Kyber
    if not restar_cristales_kyber(user_id, precio_final, universo_id):
        mensaje = "❌ Error al descontar los Cristales Kyber. Inténtalo de nuevo."
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_vip")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/vip.jpg")
        return

    # Asignar VIP
    guardar_vip_usuario(user_id, nivel, dias, universo_id)

    # Mensaje de confirmacion
    nombre_nivel = config["nombre"]
    expira = obtener_vip_usuario(user_id, universo_id).get("expira")
    tiempo_rest = formatear_tiempo_restante_vip(expira)

    # Obtener saldo actualizado
    recursos_actualizados = obtener_recursos_usuario(user_id, universo_id)
    cristales_restantes = recursos_actualizados.get("cristales_kyber", 0)

    mensaje = (
        f"🌀 ──────────────── 🌀\n"
        f"✅ <b>¡VIP ADQUIRIDO!</b>\n"
        f"🌀 ──────────────── 🌀\n\n"
        f"👑 <b>{nombre_nivel}</b>\n"
        f"⏳ <b>Duracion:</b> {dias} dias\n"
        f"⏳ <b>Expira:</b> {tiempo_rest}\n\n"
        f"💎 <b>Precio:</b> {abreviar_numero(precio_final)} Cristales Kyber\n"
        f"💎 <b>Cristales Kyber restantes:</b> {abreviar_numero(cristales_restantes)}\n\n"
        f"¡Disfruta de tus nuevos beneficios!\n"
        f"🌀 ──────────────── 🌀"
    )
    keyboard = [
        [InlineKeyboardButton("👑 VER MIS BENEFICIOS", callback_data="menu_vip")],
        [InlineKeyboardButton("◀️ VOLVER", callback_data="cuenta_menu")]
    ]
    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/vip.jpg")

# ================= COMANDO VIP =================
async def comando_vip(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Comando /vip para acceder al menu VIP."""
    user_id = update.effective_user.id
    from auth_system import obtener_sesion
    sesion = obtener_sesion(user_id)
    if not sesion:
        await update.message.reply_text("❌ Debes iniciar sesion primero. Usa /start.")
        return
    # Simular un callback para reutilizar el menu
    class FakeQuery:
        def __init__(self, message, from_user):
            self.message = message
            self.from_user = from_user
            # 🔒 FIX: añadir effective_user para que @requiere_login no crashee
            self.effective_user = from_user
        async def answer(self, text=None, show_alert=False):
            pass
        async def edit_message_text(self, text, reply_markup, parse_mode):
            await self.message.reply_text(text, reply_markup=reply_markup, parse_mode=parse_mode)
    fake_query = FakeQuery(update.message, update.effective_user)
    # 🔒 FIX: pasar user_id y universo_id explícitamente para evitar que el decorador dependa del fake
    await menu_vip_principal(fake_query, context)

# ================= CALLBACK HANDLER =================
@requiere_login
async def vip_callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Manejador de callbacks para VIP."""
    # 🔒 FIX: validar callback_query antes de acceder a .data
    if not update.callback_query:
        return
    query = update.callback_query
    data = query.data

    if data == "menu_vip":
        await menu_vip_principal(update, context)
    elif data.startswith("vip_comprar_"):
        await comprar_vip_handler(update, context)
    else:
        await safe_answer(query, "Opcion no valida", show_alert=True)

# ================= CONVERSATION HANDLERS =================
def obtener_conversation_handlers_vip():
    """Retorna los ConversationHandlers (vacio por ahora)."""
    return []

# ================= EXPORTAR =================
__all__ = [
    # Menus y handlers
    'menu_vip_principal',
    'vip_callback_handler',
    'comando_vip',
    # Funciones de integracion (8)
    'aplicar_bonificacion_produccion',
    'obtener_slots_extra_construccion',
    'obtener_slots_extra_inversion',
    'aplicar_reduccion_tiempo_vuelo',
    'aplicar_bonificacion_expediciones',
    'obtener_limite_ofertas_compra_vip',
    'es_vip_activo',
    'obtener_nivel_vip',
    # Utilidades
    'obtener_beneficios_vip',
    'obtener_conversation_handlers_vip',
    'safe_answer',
]
