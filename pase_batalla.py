#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
⚔️ SISTEMA DE PASE DE BATALLA
- 60 niveles con coste doble (base 10)
- Monedas 🎟️ obtenidas al completar misiones: diarias (3-5), semanales (5-8), élite (8)
- Recompensas normales y VIP en cada nivel
- Cofres: 4 normales, 7 VIP (último nivel siempre VIP cofre)
- Cofres otorgan aleatoriamente: naves, defensas, MO (2-10) o NXT-20 (1-7, baja prob.)
- Último cofre VIP: NXT-20 (5-12) con mayor probabilidad
- Reinicio cada 744 horas (31 días)
- Interfaz: N1, N2, N3... | 5 niveles visibles | reemplazo al reclamar
- Corona 👑 para VIP, cofre 🎁
- Actualización automática al abrir el menú y al reclamar
📸 TODOS LOS MENÚS CON IMAGEN (pase_batalla.jpg)
🔧 SEPARADORES UNIFICADOS (20 caracteres)
🔒 FIX: safe_answer envuelve query.answer() para evitar crash por "Query is too old"
🔒 FIX: edit_message_text sobre mensajes con foto → enviar_menu_con_foto
🔒 FIX: doble query.answer() eliminado en pase_callback_handler
🔒 FIX: la recompensa reclamada ahora se muestra en un answer() (no se sobreescribe con el menú)
🔒 FIX: int(partes[3]) con try/except
"""

import os
import json
import random
from datetime import datetime, timedelta
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, CallbackQueryHandler, CommandHandler
from telegram.error import BadRequest

from log_config import setup_module_logger
logger = setup_module_logger(__name__)

from auth_system import requiere_login, obtener_username, enviar_menu_con_foto
from database import load_json, save_json, get_current_universo, set_current_universo, clear_current_universo
from utils import abreviar_numero
from vip import es_vip_activo

# ================= CONSTANTES =================
PASE_DIR = os.path.join("data", "pase_batalla")
os.makedirs(PASE_DIR, exist_ok=True)

NUM_NIVELES = 60
COSTE_BASE = 10
HORAS_REINICIO = 744  # 31 días
SEGUNDOS_REINICIO = HORAS_REINICIO * 3600
CANTIDAD_VISIBLE = 5  # Niveles visibles en el menú

COFRE_NAVES_DEF_MIN = 2
COFRE_NAVES_DEF_MAX = 10
COFRE_MO_MIN = 2
COFRE_MO_MAX = 10
COFRE_NXT_MIN = 1
COFRE_NXT_MAX = 7
COFRE_NXT_PROB = 0.15

ULTIMO_COFRE_NXT_MIN = 5
ULTIMO_COFRE_NXT_MAX = 12
ULTIMO_COFRE_NXT_PROB = 0.40

NAVES_DISPONIBLES = [
    "cazador_ligero", "cazador_pesado", "crucero", "nave_batalla",
    "bombardero", "acorazado", "destructor", "ifrit", "segador", "xwing"
]
DEFENSAS_DISPONIBLES = [
    "misil_intercepcion", "misil_interplanetario", "cañon_laser",
    "cañon_ion", "cañon_plasma", "cañon_gauss", "cañon_neutron"
]


# ================= HELPER SEGURO PARA ANSWER =================

async def safe_answer(query, text=None, show_alert=False):
    """Responde el callback_query de forma segura (evita crash por 'Query is too old').
    🔒 FIX: envuelve query.answer() en try/except para capturar BadRequest."""
    if not query:
        return False
    try:
        await query.answer(text, show_alert=show_alert)
        return True
    except BadRequest as e:
        s = str(e)
        if "Query is too old" in s or "query id is invalid" in s or "query is too old" in s.lower():
            logger.warning("⚠️ [pase_batalla] Query expirado, ignorando answer()")
            return False
        elif "already answered" in s.lower() or "query is already" in s.lower():
            logger.debug("ℹ️ [pase_batalla] Query ya respondido, ignorando answer()")
            return False
        else:
            logger.error(f"❌ [pase_batalla] Error al responder query: {e}")
            return False
    except Exception as e:
        logger.error(f"❌ [pase_batalla] Error inesperado al responder query: {e}")
        return False


# ================= FUNCIONES DE DATOS =================

def get_pase_path(universo_id: int) -> str:
    return os.path.join(PASE_DIR, f"universo_{universo_id}.json")

def inicializar_pase(universo_id: int):
    path = get_pase_path(universo_id)
    if not os.path.exists(path):
        data = {
            "version": 1,
            "fecha_inicio": datetime.now().isoformat(),
            "ultimo_reset": datetime.now().isoformat(),
            "niveles": generar_niveles(),
            "usuarios": {}
        }
        guardar_pase(universo_id, data)
        logger.info(f"✅ Pase de batalla inicializado para universo {universo_id}")
    return path

def cargar_pase(universo_id: int) -> dict:
    path = inicializar_pase(universo_id)
    try:
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            if not isinstance(data, dict):
                data = {}
            if "niveles" not in data or not isinstance(data["niveles"], list):
                data["niveles"] = generar_niveles()
            if "usuarios" not in data or not isinstance(data["usuarios"], dict):
                data["usuarios"] = {}
            return data
    except Exception as e:
        logger.error(f"❌ Error cargando pase: {e}")
        return {"niveles": [], "usuarios": {}}

def guardar_pase(universo_id: int, data: dict) -> bool:
    try:
        path = get_pase_path(universo_id)
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        logger.error(f"❌ Error guardando pase: {e}")
        return False

def obtener_usuario_pase(user_id: int, universo_id: int) -> dict:
    data = cargar_pase(universo_id)
    uid = str(user_id)
    if uid not in data.get("usuarios", {}):
        data["usuarios"][uid] = {
            "nivel": 0,
            "monedas_actuales": 0,
            "monedas_totales": 0,
            "reclamados_normal": [False] * NUM_NIVELES,
            "reclamados_vip": [False] * NUM_NIVELES,
            "fecha_inicio": datetime.now().isoformat()
        }
        guardar_pase(universo_id, data)
    return data["usuarios"][uid]

def guardar_usuario_pase(user_id: int, universo_id: int, datos_usuario: dict):
    data = cargar_pase(universo_id)
    data["usuarios"][str(user_id)] = datos_usuario
    guardar_pase(universo_id, data)


# ================= GENERACIÓN DE NIVELES =================

def generar_niveles() -> list:
    niveles = []
    coste = COSTE_BASE
    for nivel in range(1, NUM_NIVELES + 1):
        recomp_normal = generar_recompensa_fija()
        recomp_vip = generar_recompensa_fija()
        niveles.append({
            "nivel": nivel,
            "monedas_requeridas": coste,
            "recompensa_normal": recomp_normal,
            "recompensa_vip": recomp_vip,
            "es_cofre_normal": False,
            "es_cofre_vip": False
        })
        coste *= 2

    indices_normales = random.sample(range(0, NUM_NIVELES - 1), 4)
    for idx in indices_normales:
        niveles[idx]["es_cofre_normal"] = True
        niveles[idx]["recompensa_normal"] = None

    indices_vip = random.sample(range(0, NUM_NIVELES), 7)
    if NUM_NIVELES - 1 not in indices_vip:
        indices_vip[-1] = NUM_NIVELES - 1
    for idx in indices_vip:
        niveles[idx]["es_cofre_vip"] = True
        niveles[idx]["recompensa_vip"] = None

    return niveles

def generar_recompensa_fija() -> dict:
    tipo = random.choice(["naves", "defensas", "materia_oscura", "nxt20"])
    if tipo == "naves":
        nave = random.choice(NAVES_DISPONIBLES)
        cantidad = random.randint(2, 10)
        return {"tipo": "naves", "nave": nave, "cantidad": cantidad}
    elif tipo == "defensas":
        defensa = random.choice(DEFENSAS_DISPONIBLES)
        cantidad = random.randint(2, 10)
        return {"tipo": "defensas", "defensa": defensa, "cantidad": cantidad}
    elif tipo == "materia_oscura":
        cantidad = random.randint(2, 10)
        return {"tipo": "materia_oscura", "cantidad": cantidad}
    else:
        cantidad = random.randint(1, 5)
        return {"tipo": "nxt20", "cantidad": cantidad}

def generar_recompensa_cofre(es_vip: bool = False, es_ultimo: bool = False) -> dict:
    if es_vip and es_ultimo:
        if random.random() < ULTIMO_COFRE_NXT_PROB:
            cantidad = random.randint(ULTIMO_COFRE_NXT_MIN, ULTIMO_COFRE_NXT_MAX)
            return {"tipo": "nxt20", "cantidad": cantidad}
        else:
            tipo = random.choice(["naves", "defensas", "materia_oscura"])
            if tipo == "naves":
                nave = random.choice(NAVES_DISPONIBLES)
                cantidad = random.randint(5, 12)
                return {"tipo": "naves", "nave": nave, "cantidad": cantidad}
            elif tipo == "defensas":
                defensa = random.choice(DEFENSAS_DISPONIBLES)
                cantidad = random.randint(5, 12)
                return {"tipo": "defensas", "defensa": defensa, "cantidad": cantidad}
            else:
                cantidad = random.randint(5, 12)
                return {"tipo": "materia_oscura", "cantidad": cantidad}
    else:
        if random.random() < COFRE_NXT_PROB:
            cantidad = random.randint(COFRE_NXT_MIN, COFRE_NXT_MAX)
            return {"tipo": "nxt20", "cantidad": cantidad}
        else:
            tipo = random.choice(["naves", "defensas", "materia_oscura"])
            if tipo == "naves":
                nave = random.choice(NAVES_DISPONIBLES)
                cantidad = random.randint(COFRE_NAVES_DEF_MIN, COFRE_NAVES_DEF_MAX)
                return {"tipo": "naves", "nave": nave, "cantidad": cantidad}
            elif tipo == "defensas":
                defensa = random.choice(DEFENSAS_DISPONIBLES)
                cantidad = random.randint(COFRE_NAVES_DEF_MIN, COFRE_NAVES_DEF_MAX)
                return {"tipo": "defensas", "defensa": defensa, "cantidad": cantidad}
            else:
                cantidad = random.randint(COFRE_MO_MIN, COFRE_MO_MAX)
                return {"tipo": "materia_oscura", "cantidad": cantidad}


# ================= LÓGICA DE PROGRESO =================

def obtener_coste_nivel(nivel: int) -> int:
    return COSTE_BASE * (2 ** (nivel - 1))

def agregar_monedas(user_id: int, cantidad: int, universo_id: int, tipo_mision: str):
    data = cargar_pase(universo_id)
    uid = str(user_id)
    if uid not in data["usuarios"]:
        data["usuarios"][uid] = {
            "nivel": 0,
            "monedas_actuales": 0,
            "monedas_totales": 0,
            "reclamados_normal": [False] * NUM_NIVELES,
            "reclamados_vip": [False] * NUM_NIVELES,
            "fecha_inicio": datetime.now().isoformat()
        }
    usuario = data["usuarios"][uid]
    usuario["monedas_actuales"] += cantidad
    usuario["monedas_totales"] += cantidad

    nivel_actual = usuario["nivel"]
    while nivel_actual < NUM_NIVELES:
        coste = obtener_coste_nivel(nivel_actual + 1)
        if usuario["monedas_actuales"] >= coste:
            usuario["monedas_actuales"] -= coste
            nivel_actual += 1
            usuario["nivel"] = nivel_actual
            logger.info(f"⬆️ Usuario {user_id} subió al nivel {nivel_actual}")
        else:
            break

    guardar_pase(universo_id, data)
    return nivel_actual

def verificar_reinicio(universo_id: int):
    data = cargar_pase(universo_id)
    try:
        ultimo_reset = datetime.fromisoformat(data.get("ultimo_reset", datetime.now().isoformat()))
    except (ValueError, TypeError):
        ultimo_reset = datetime.now()

    ahora = datetime.now()
    if (ahora - ultimo_reset).total_seconds() >= SEGUNDOS_REINICIO:
        logger.info(f"🔄 Reiniciando pase de batalla para universo {universo_id}")
        data["niveles"] = generar_niveles()
        data["ultimo_reset"] = ahora.isoformat()
        data["fecha_inicio"] = ahora.isoformat()
        for uid in data.get("usuarios", {}):
            data["usuarios"][uid] = {
                "nivel": 0,
                "monedas_actuales": 0,
                "monedas_totales": 0,
                "reclamados_normal": [False] * NUM_NIVELES,
                "reclamados_vip": [False] * NUM_NIVELES,
                "fecha_inicio": ahora.isoformat()
            }
        guardar_pase(universo_id, data)
        return True
    return False


# ================= RECLAMAR RECOMPENSAS =================

def reclamar_recompensa(user_id: int, universo_id: int, nivel: int, tipo: str) -> tuple:
    if nivel < 1 or nivel > NUM_NIVELES:
        return False, "❌ Nivel inválido.", None

    if tipo not in ("normal", "vip"):
        return False, "❌ Tipo de recompensa inválido.", None

    data = cargar_pase(universo_id)
    uid = str(user_id)
    if uid not in data["usuarios"]:
        return False, "❌ No tienes progreso en el pase.", None

    usuario = data["usuarios"][uid]

    # 🔒 FIX: validar estructura de reclamados (por si el JSON está corrupto)
    if "reclamados_normal" not in usuario or not isinstance(usuario["reclamados_normal"], list):
        usuario["reclamados_normal"] = [False] * NUM_NIVELES
    if "reclamados_vip" not in usuario or not isinstance(usuario["reclamados_vip"], list):
        usuario["reclamados_vip"] = [False] * NUM_NIVELES

    if usuario["nivel"] < nivel:
        return False, f"❌ No has alcanzado el nivel {nivel} aún.", None

    # 🔒 FIX: validar que data["niveles"] tenga suficientes niveles
    if nivel - 1 >= len(data["niveles"]):
        return False, "❌ Nivel no encontrado en el pase.", None

    nivel_data = data["niveles"][nivel - 1]

    if tipo == "normal":
        if usuario["reclamados_normal"][nivel - 1]:
            return False, "❌ Ya reclamaste esta recompensa.", None
        if nivel_data["es_cofre_normal"]:
            recompensa = generar_recompensa_cofre(es_vip=False, es_ultimo=False)
        else:
            recompensa = nivel_data["recompensa_normal"]
            if recompensa is None:
                return False, "❌ Error: recompensa no definida.", None
        exito, msg = entregar_recompensa(user_id, recompensa, universo_id)
        if exito:
            usuario["reclamados_normal"][nivel - 1] = True
            guardar_pase(universo_id, data)
            return True, msg, recompensa
        else:
            return False, msg, None

    elif tipo == "vip":
        if not es_vip_activo(user_id, universo_id):
            return False, "❌ Necesitas VIP activo para reclamar recompensas VIP.", None
        if usuario["reclamados_vip"][nivel - 1]:
            return False, "❌ Ya reclamaste esta recompensa VIP.", None
        if nivel_data["es_cofre_vip"]:
            es_ultimo = (nivel == NUM_NIVELES)
            recompensa = generar_recompensa_cofre(es_vip=True, es_ultimo=es_ultimo)
        else:
            recompensa = nivel_data["recompensa_vip"]
            if recompensa is None:
                return False, "❌ Error: recompensa VIP no definida.", None
        exito, msg = entregar_recompensa(user_id, recompensa, universo_id)
        if exito:
            usuario["reclamados_vip"][nivel - 1] = True
            guardar_pase(universo_id, data)
            return True, msg, recompensa
        else:
            return False, msg, None

    return False, "❌ Tipo de recompensa inválido.", None


def entregar_recompensa(user_id: int, recompensa: dict, universo_id: int) -> tuple:
    try:
        if recompensa["tipo"] == "naves":
            from flota import obtener_flota, guardar_flota
            flota = obtener_flota(user_id, universo_id)
            nave = recompensa["nave"]
            cantidad = recompensa["cantidad"]
            flota[nave] = flota.get(nave, 0) + cantidad
            guardar_flota(user_id, flota, universo_id)
            return True, f"✅ Recibiste {cantidad} {nave}(s)."
        elif recompensa["tipo"] == "defensas":
            from defensa import obtener_defensas, guardar_defensas
            defensas = obtener_defensas(user_id, universo_id)
            defensa = recompensa["defensa"]
            cantidad = recompensa["cantidad"]
            defensas[defensa] = defensas.get(defensa, 0) + cantidad
            guardar_defensas(user_id, defensas, universo_id)
            return True, f"✅ Recibiste {cantidad} {defensa}(s)."
        elif recompensa["tipo"] == "materia_oscura":
            from recursos import obtener_recursos_usuario, guardar_recursos_usuario
            recursos = obtener_recursos_usuario(user_id, universo_id)
            cantidad = recompensa["cantidad"]
            recursos["materia_oscura"] = recursos.get("materia_oscura", 0) + cantidad
            guardar_recursos_usuario(user_id, recursos, universo_id)
            return True, f"✅ Recibiste {cantidad} de Materia Oscura."
        elif recompensa["tipo"] == "nxt20":
            from recursos import obtener_recursos_usuario, guardar_recursos_usuario
            recursos = obtener_recursos_usuario(user_id, universo_id)
            cantidad = recompensa["cantidad"]
            recursos["nxt20"] = recursos.get("nxt20", 0) + cantidad
            guardar_recursos_usuario(user_id, recursos, universo_id)
            return True, f"✅ Recibiste {cantidad} NXT-20."
        else:
            return False, "❌ Tipo de recompensa desconocido."
    except Exception as e:
        logger.error(f"❌ Error entregando recompensa: {e}")
        return False, f"❌ Error al entregar recompensa: {str(e)}"


# ================= MENÚ EN TELEGRAM =================

@requiere_login
async def menu_pase_batalla(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query if update.callback_query else None
    if query:
        # 🔒 FIX: usar safe_answer (antes crash por query expirado)
        await safe_answer(query)

    user_id = query.from_user.id if query else update.effective_user.id
    universo_id = get_current_universo() or context.user_data.get('universo_id')
    if not universo_id:
        # 🔒 FIX: usar enviar_menu_con_foto (el mensaje puede tener foto)
        await enviar_menu_con_foto(
            update,
            "❌ No se pudo determinar el universo.",
            [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal")]],
            "HTML",
            imagen="themas/pase_batalla.jpg"
        )
        return

    old_universo = get_current_universo()
    set_current_universo(universo_id)

    try:
        verificar_reinicio(universo_id)
        data = cargar_pase(universo_id)
        usuario = obtener_usuario_pase(user_id, universo_id)
        niveles = data["niveles"]

        try:
            ultimo_reset = datetime.fromisoformat(data.get("ultimo_reset", datetime.now().isoformat()))
        except (ValueError, TypeError):
            ultimo_reset = datetime.now()

        proximo_reset = ultimo_reset + timedelta(seconds=SEGUNDOS_REINICIO)
        ahora = datetime.now()
        seg_rest = max(0, (proximo_reset - ahora).total_seconds())
        dias = int(seg_rest // 86400)
        horas = int((seg_rest % 86400) // 3600)
        mins = int((seg_rest % 3600) // 60)

        username = obtener_username(user_id)
        vip_activo = es_vip_activo(user_id, universo_id)

        # Mensaje de estado según progreso
        if usuario["nivel"] == 0:
            estado_texto = "📌 Comienza a jugar para desbloquear niveles."
        elif usuario["nivel"] < 10:
            estado_texto = "📌 Sigue completando misiones para subir de nivel."
        elif usuario["nivel"] < 30:
            estado_texto = "📌 ¡Buen trabajo! Sigue así."
        elif usuario["nivel"] < 50:
            estado_texto = "📌 ¡Vas muy bien! Estás cerca del final."
        else:
            estado_texto = "📌 ¡Estás en la recta final! ¡No te rindas!"

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"⚔️ PASE DE BATALLA\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"👤 {username}  🌌 {universo_id}\n\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"   📊 NIVEL  {usuario['nivel']} / {NUM_NIVELES}\n"
            f"━━━━━━━━━━━━━━━━━━━━\n\n"
            f"🎟️ {abreviar_numero(usuario['monedas_actuales'])}  👑 {'✅' if vip_activo else '❌'}\n"
            f"🔄 {dias}d {horas}h {mins}m\n"
            f"{estado_texto}\n\n"
            f"📦 PROGRESO\n"
        )

        nivel_actual = usuario["nivel"]
        if nivel_actual < NUM_NIVELES:
            coste = obtener_coste_nivel(nivel_actual + 1)
            monedas = usuario["monedas_actuales"]
            porcentaje = min(100, int((monedas / coste) * 100)) if coste > 0 else 0
            barra = "█" * (porcentaje // 10) + "░" * (10 - (porcentaje // 10))
            mensaje += f"N{nivel_actual+1}: {barra} {porcentaje}%\n"
            mensaje += f"🎟️ {abreviar_numero(monedas)}/{abreviar_numero(coste)}\n\n"
        else:
            mensaje += "🏆 ¡Nivel máximo alcanzado!\n\n"

        mensaje += "👑 = VIP activo\n\n"
        mensaje += "━━━━━━━━━━━━━━━━━━━━\n"

        # Mostrar 5 niveles (visibles)
        inicio = max(0, nivel_actual)
        fin = min(NUM_NIVELES, inicio + CANTIDAD_VISIBLE)
        if fin - inicio < CANTIDAD_VISIBLE and inicio > 0:
            inicio = max(0, fin - CANTIDAD_VISIBLE)

        for i in range(inicio, fin):
            nivel = i + 1
            nivel_data = niveles[i]

            # Estado normal
            if usuario["reclamados_normal"][i]:
                icono_normal = "✅"
            elif nivel <= usuario["nivel"]:
                icono_normal = "🔓"
            else:
                icono_normal = "🔒"

            # Estado VIP
            if not vip_activo:
                icono_vip = "👑"
            else:
                if usuario["reclamados_vip"][i]:
                    icono_vip = "✅"
                elif nivel <= usuario["nivel"]:
                    icono_vip = "🔓"
                else:
                    icono_vip = "🔒"

            # Texto recompensa normal
            if nivel_data["es_cofre_normal"]:
                txt_normal = "🎁 cofre"
            else:
                r = nivel_data["recompensa_normal"]
                if r:
                    emoji = "🚀" if r["tipo"] == "naves" else ("🛡️" if r["tipo"] == "defensas" else ("🌑" if r["tipo"] == "materia_oscura" else "🪙"))
                    txt_normal = f"{emoji} {r['tipo'][:4]} x{r['cantidad']}"
                else:
                    txt_normal = "?"

            # Texto recompensa VIP
            if nivel_data["es_cofre_vip"]:
                txt_vip = "🎁 cofre VIP"
            else:
                r = nivel_data["recompensa_vip"]
                if r:
                    emoji = "🚀" if r["tipo"] == "naves" else ("🛡️" if r["tipo"] == "defensas" else ("🌑" if r["tipo"] == "materia_oscura" else "🪙"))
                    txt_vip = f"{emoji} {r['tipo'][:4]} x{r['cantidad']}"
                else:
                    txt_vip = "?"

            mensaje += f"{icono_normal} N{nivel}  {txt_normal}  {icono_vip} {txt_vip}\n"

        mensaje += "━━━━━━━━━━━━━━━━━━━━\n"
        mensaje += f"\n🌀 ──────────────── 🌀"

        # ===== TECLADO =====
        keyboard = []

        if usuario["nivel"] > 0:
            n_act = usuario["nivel"]
            # 🔒 FIX: validar índice
            if n_act - 1 < len(usuario["reclamados_normal"]) and not usuario["reclamados_normal"][n_act - 1]:
                keyboard.append([InlineKeyboardButton("🎁 RECLAMAR NORMAL", callback_data=f"pase_reclamar_normal_{n_act}")])

        if vip_activo:
            for i in range(usuario["nivel"]):
                if i < len(usuario["reclamados_vip"]) and not usuario["reclamados_vip"][i]:
                    keyboard.append([InlineKeyboardButton(f"👑 RECLAMAR VIP N{i+1}", callback_data=f"pase_reclamar_vip_{i+1}")])
                    break

        keyboard.append([InlineKeyboardButton("🔄 ACTUALIZAR", callback_data="menu_pase_batalla")])
        keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal")])

        if query:
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/pase_batalla.jpg")
        else:
            await update.message.reply_text(
                mensaje,
                reply_markup=InlineKeyboardMarkup(keyboard),
                parse_mode="HTML"
            )
    finally:
        if old_universo:
            set_current_universo(old_universo)
        else:
            clear_current_universo()


# ================= HANDLERS =================

async def pase_callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Manejador de callbacks del Pase de Batalla.
    🔒 FIX: eliminado el doble query.answer() (antes crasheaba con 'already answered').
    🔒 FIX: la recompensa se muestra en el answer() como alerta (antes se sobreescribía con el menú).
    """
    # 🔒 FIX: validar callback_query
    if not update.callback_query:
        return
    query = update.callback_query
    data = query.data

    if data == "menu_pase_batalla":
        # 🔒 FIX: menu_pase_batalla hace el answer() internamente con safe_answer
        await menu_pase_batalla(update, context)
        return

    if data.startswith("pase_reclamar_"):
        # 🔒 FIX: parsear con try/except (antes crasheaba con callback malformado)
        partes = data.split("_")
        if len(partes) < 4:
            await safe_answer(query, "❌ Callback malformado.", show_alert=True)
            return
        tipo = partes[2]  # normal o vip
        try:
            nivel = int(partes[3])
        except (ValueError, TypeError):
            await safe_answer(query, "❌ Nivel inválido.", show_alert=True)
            return

        user_id = query.from_user.id
        universo_id = get_current_universo() or context.user_data.get('universo_id')
        if not universo_id:
            await safe_answer(query, "❌ No se pudo determinar el universo.", show_alert=True)
            return

        exito, msg, recompensa = reclamar_recompensa(user_id, universo_id, nivel, tipo)

        if exito:
            # 🔒 FIX: mostrar la recompensa como ALERTA (no se sobreescribe con el menú)
            # El usuario ve claramente qué recibió en una ventana emergente.
            await safe_answer(query, f"✅ {msg}", show_alert=True)
            # Luego renderizar el menú actualizado (con el mismo query del callback original)
            # Para evitar doble answer, NO llamamos a menu_pase_batalla; renderizamos aquí.
            # Pero sí queremos refrescar el menú. Lo llamamos SIN hacer otro answer.
            try:
                # Guardamos el user_id y universo en el context para el render
                context.user_data['pase_refresh_user_id'] = user_id
                context.user_data['pase_refresh_universo_id'] = universo_id
                await _render_pase_sin_answer(update, context, user_id, universo_id)
            except Exception as e:
                logger.error(f"❌ Error refrescando menú del pase: {e}")
        else:
            # 🔒 FIX: mostrar error como alerta
            await safe_answer(query, f"❌ {msg}", show_alert=True)
        return

    # 🔒 FIX: usar safe_answer para callbacks desconocidos
    await safe_answer(query, "Opción no válida", show_alert=True)


async def _render_pase_sin_answer(update: Update, context: ContextTypes.DEFAULT_TYPE,
                                   user_id: int, universo_id: int):
    """
    🔒 FIX: renderiza el menú del pase SIN hacer query.answer().
    Se usa después de un answer() con show_alert=True para refrescar el mensaje
    sin provocar el error 'query is already answered'.
    """
    query = update.callback_query

    old_universo = get_current_universo()
    set_current_universo(universo_id)

    try:
        data = cargar_pase(universo_id)
        usuario = obtener_usuario_pase(user_id, universo_id)
        niveles = data["niveles"]

        try:
            ultimo_reset = datetime.fromisoformat(data.get("ultimo_reset", datetime.now().isoformat()))
        except (ValueError, TypeError):
            ultimo_reset = datetime.now()

        proximo_reset = ultimo_reset + timedelta(seconds=SEGUNDOS_REINICIO)
        ahora = datetime.now()
        seg_rest = max(0, (proximo_reset - ahora).total_seconds())
        dias = int(seg_rest // 86400)
        horas = int((seg_rest % 86400) // 3600)
        mins = int((seg_rest % 3600) // 60)

        username = obtener_username(user_id)
        vip_activo = es_vip_activo(user_id, universo_id)

        if usuario["nivel"] == 0:
            estado_texto = "📌 Comienza a jugar para desbloquear niveles."
        elif usuario["nivel"] < 10:
            estado_texto = "📌 Sigue completando misiones para subir de nivel."
        elif usuario["nivel"] < 30:
            estado_texto = "📌 ¡Buen trabajo! Sigue así."
        elif usuario["nivel"] < 50:
            estado_texto = "📌 ¡Vas muy bien! Estás cerca del final."
        else:
            estado_texto = "📌 ¡Estás en la recta final! ¡No te rindas!"

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"⚔️ PASE DE BATALLA\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"👤 {username}  🌌 {universo_id}\n\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"   📊 NIVEL  {usuario['nivel']} / {NUM_NIVELES}\n"
            f"━━━━━━━━━━━━━━━━━━━━\n\n"
            f"🎟️ {abreviar_numero(usuario['monedas_actuales'])}  👑 {'✅' if vip_activo else '❌'}\n"
            f"🔄 {dias}d {horas}h {mins}m\n"
            f"{estado_texto}\n\n"
            f"📦 PROGRESO\n"
        )

        nivel_actual = usuario["nivel"]
        if nivel_actual < NUM_NIVELES:
            coste = obtener_coste_nivel(nivel_actual + 1)
            monedas = usuario["monedas_actuales"]
            porcentaje = min(100, int((monedas / coste) * 100)) if coste > 0 else 0
            barra = "█" * (porcentaje // 10) + "░" * (10 - (porcentaje // 10))
            mensaje += f"N{nivel_actual+1}: {barra} {porcentaje}%\n"
            mensaje += f"🎟️ {abreviar_numero(monedas)}/{abreviar_numero(coste)}\n\n"
        else:
            mensaje += "🏆 ¡Nivel máximo alcanzado!\n\n"

        mensaje += "👑 = VIP activo\n\n"
        mensaje += "━━━━━━━━━━━━━━━━━━━━\n"

        inicio = max(0, nivel_actual)
        fin = min(NUM_NIVELES, inicio + CANTIDAD_VISIBLE)
        if fin - inicio < CANTIDAD_VISIBLE and inicio > 0:
            inicio = max(0, fin - CANTIDAD_VISIBLE)

        for i in range(inicio, fin):
            nivel = i + 1
            nivel_data = niveles[i]

            if usuario["reclamados_normal"][i]:
                icono_normal = "✅"
            elif nivel <= usuario["nivel"]:
                icono_normal = "🔓"
            else:
                icono_normal = "🔒"

            if not vip_activo:
                icono_vip = "👑"
            else:
                if usuario["reclamados_vip"][i]:
                    icono_vip = "✅"
                elif nivel <= usuario["nivel"]:
                    icono_vip = "🔓"
                else:
                    icono_vip = "🔒"

            if nivel_data["es_cofre_normal"]:
                txt_normal = "🎁 cofre"
            else:
                r = nivel_data["recompensa_normal"]
                if r:
                    emoji = "🚀" if r["tipo"] == "naves" else ("🛡️" if r["tipo"] == "defensas" else ("🌑" if r["tipo"] == "materia_oscura" else "🪙"))
                    txt_normal = f"{emoji} {r['tipo'][:4]} x{r['cantidad']}"
                else:
                    txt_normal = "?"

            if nivel_data["es_cofre_vip"]:
                txt_vip = "🎁 cofre VIP"
            else:
                r = nivel_data["recompensa_vip"]
                if r:
                    emoji = "🚀" if r["tipo"] == "naves" else ("🛡️" if r["tipo"] == "defensas" else ("🌑" if r["tipo"] == "materia_oscura" else "🪙"))
                    txt_vip = f"{emoji} {r['tipo'][:4]} x{r['cantidad']}"
                else:
                    txt_vip = "?"

            mensaje += f"{icono_normal} N{nivel}  {txt_normal}  {icono_vip} {txt_vip}\n"

        mensaje += "━━━━━━━━━━━━━━━━━━━━\n"
        mensaje += f"\n🌀 ──────────────── 🌀"

        keyboard = []
        if usuario["nivel"] > 0:
            n_act = usuario["nivel"]
            if n_act - 1 < len(usuario["reclamados_normal"]) and not usuario["reclamados_normal"][n_act - 1]:
                keyboard.append([InlineKeyboardButton("🎁 RECLAMAR NORMAL", callback_data=f"pase_reclamar_normal_{n_act}")])

        if vip_activo:
            for i in range(usuario["nivel"]):
                if i < len(usuario["reclamados_vip"]) and not usuario["reclamados_vip"][i]:
                    keyboard.append([InlineKeyboardButton(f"👑 RECLAMAR VIP N{i+1}", callback_data=f"pase_reclamar_vip_{i+1}")])
                    break

        keyboard.append([InlineKeyboardButton("🔄 ACTUALIZAR", callback_data="menu_pase_batalla")])
        keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal")])

        # Usar enviar_menu_con_foto SIN answer (ya se hizo antes)
        try:
            if query:
                await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen="themas/pase_batalla.jpg")
            elif update.message:
                await update.message.reply_text(
                    mensaje,
                    reply_markup=InlineKeyboardMarkup(keyboard),
                    parse_mode="HTML"
                )
        except BadRequest as e:
            s = str(e)
            if "Message is not modified" in s:
                logger.debug("ℹ️ Menú sin cambios, no se editó.")
            else:
                logger.error(f"❌ Error editando menú del pase: {e}")
    finally:
        if old_universo:
            set_current_universo(old_universo)
        else:
            clear_current_universo()


@requiere_login
async def comando_pase(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await menu_pase_batalla(update, context)


# ================= EXPORTAR =================

def registrar_handlers_pase():
    return [
        CommandHandler("pase", comando_pase),
        CallbackQueryHandler(pase_callback_handler, pattern="^(menu_pase_batalla|pase_reclamar_)")
    ]

__all__ = [
    'menu_pase_batalla',
    'pase_callback_handler',
    'agregar_monedas',
    'registrar_handlers_pase',
    'verificar_reinicio',
    'safe_answer',
]
