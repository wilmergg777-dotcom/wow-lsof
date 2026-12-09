# sistema_misiones/misiones_base.py
"""
Funciones base para misiones.
📸 TODOS LOS MENÚS CON IMAGEN (miciones_base.jpg)
🔧 SEPARADORES UNIFICADOS (20 caracteres)
🔒 FIX: firma CORRECTA de obtener_luna_por_coordenadas (galaxia, sistema, orbita, universo_id)
🔒 FIX: virar_mision usa FaseMision.VUELTA en vez de string "vuelta"
🔒 FIX: safe_answer() helper para evitar crashes por query expirado
🔒 FIX: logger central (setup_module_logger)
🔒 FIX: except: → except Exception
🔒 FIX: getattr para atributos dinámicos (origen_luna_id)
🔒 FIX: map(int, ...) con try/except
🔒 FIX: guards `if not query: return` en handlers
🔒 FIX: imports con try/except (luna, historial_bajas, manejar_seleccion_naves)
🔒 FIX: try/except global en handlers
🔒 FIX: limpieza context.user_data tras éxito
🔒 FIX: añadido __all__
"""

import logging
import random
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, Tuple
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.error import BadRequest
from telegram.ext import ContextTypes, ConversationHandler

from log_config import setup_module_logger
logger = setup_module_logger(__name__)

from auth_system import requiere_login, obtener_username, enviar_menu_con_foto
from database import get_current_universo, set_current_universo, clear_current_universo
from utils import abreviar_numero
from modulos_config import esta_activo, MODULOS_DISPONIBLES

from .base_datos import obtener_misiones_usuario
from .animaciones import formatear_tiempo_corto, generar_animacion_vuelo, generar_barra_progreso

# Imagen por defecto
IMAGEN_BASE = "themas/miciones_base.jpg"

# ============================================================
# CONSTANTE GLOBAL PARA LUNA
# ============================================================

try:
    from UltimateXnova import LUNA_DISPONIBLE
except (ImportError, AttributeError):
    LUNA_DISPONIBLE = True


# ============================================================
# 🔒 HELPER: safe_answer
# ============================================================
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
            logger.warning("⚠️ [misiones_base] Query expirado, ignorando answer()")
            return False
        elif "already answered" in s.lower() or "query is already" in s.lower():
            logger.debug("ℹ️ [misiones_base] Query ya respondido, ignorando answer()")
            return False
        logger.error(f"❌ [misiones_base] Error al responder query: {e}")
        return False
    except Exception as e:
        logger.error(f"❌ [misiones_base] Error inesperado al responder query: {e}")
        return False


# ============================================================
# 🔒 HELPER: extraer gal/sis/orb
# ============================================================
def _extraer_gal_sis_orb(coords) -> Tuple[Optional[int], Optional[int], Optional[int]]:
    """Extrae (galaxia, sistema, orbita) de un dict o de un objeto Coordenadas."""
    try:
        if isinstance(coords, dict):
            return int(coords.get("galaxia", 0)), int(coords.get("sistema", 0)), int(coords.get("orbita", 0))
        if hasattr(coords, "galaxia"):
            return int(coords.galaxia), int(coords.sistema), int(coords.orbita)
    except (ValueError, TypeError):
        pass
    return None, None, None


def _obtener_luna_segura(coords, universo_id: int):
    """
    🔒 FIX: wrapper con la firma CORRECTA de obtener_luna_por_coordenadas.
    Retorna la luna o None.
    """
    try:
        from luna import obtener_luna_por_coordenadas
        g, s, o = _extraer_gal_sis_orb(coords)
        if g is None or s is None or o is None:
            return None
        return obtener_luna_por_coordenadas(g, s, o, universo_id)
    except Exception as e:
        logger.debug(f"⚠️ [misiones_base] obtener_luna_segura falló: {e}")
        return None


def _set_atributo_seguro(obj, attr: str, valor) -> bool:
    """Asigna atributo dinámico de forma segura."""
    try:
        setattr(obj, attr, valor)
        return True
    except Exception as e:
        logger.debug(f"⚠️ [misiones_base] No se pudo asignar {attr}: {e}")
        return False


# ============================================================
# FUNCIONES AUXILIARES
# ============================================================

def devolver_naves_origen(mision, universo_id: int):
    """Devuelve las naves al origen de la misión (planeta o luna)."""
    try:
        naves_vuelta = getattr(mision, "naves_vuelta", None)
        if not naves_vuelta:
            return

        from flota import obtener_flota, guardar_flota

        # 🔒 FIX: getattr para origen_luna_id
        origen_luna_id = getattr(mision, "origen_luna_id", None)

        if origen_luna_id:
            try:
                from luna import obtener_flota_luna, guardar_flota_luna
                flota = obtener_flota_luna(mision.atacante, origen_luna_id, universo_id)
                if not isinstance(flota, dict):
                    flota = {}
                for nave, cantidad in naves_vuelta.items():
                    if cantidad > 0:
                        flota[nave] = flota.get(nave, 0) + cantidad
                guardar_flota_luna(mision.atacante, origen_luna_id, flota, universo_id)
            except ImportError:
                logger.error("❌ [misiones_base] luna.py no disponible para devolver naves")
        else:
            flota = obtener_flota(mision.atacante, universo_id)
            if not isinstance(flota, dict):
                flota = {}
            for nave, cantidad in naves_vuelta.items():
                if cantidad > 0:
                    flota[nave] = flota.get(nave, 0) + cantidad
            guardar_flota(mision.atacante, flota, universo_id)
    except Exception as e:
        logger.error(f"❌ [misiones_base] Error en devolver_naves_origen: {e}", exc_info=True)


def _tiene_naves_combate(user_id: int, universo_id: int) -> bool:
    try:
        from flota import obtener_flota
        flota = obtener_flota(user_id, universo_id)
        if not isinstance(flota, dict):
            return False
        naves_combate = [
            n for n, c in flota.items()
            if c > 0 and n not in [
                'nave_carga_pequena', 'nave_carga_grande', 'reciclador',
                'sonda_espionaje', 'sonda_espionaje_avanzada', 'satelite_solar',
                'extractor_mo', 'mega_reciclador'
            ]
        ]
        return len(naves_combate) > 0
    except Exception:
        return False


def _tiene_misiles_interplanetarios(user_id: int, universo_id: int) -> bool:
    try:
        from defensa import obtener_defensas
        defensas = obtener_defensas(user_id, universo_id)
        return isinstance(defensas, dict) and defensas.get('misil_interplanetario', 0) > 0
    except Exception:
        return False


def _tiene_sondas_espionaje(user_id: int, universo_id: int) -> bool:
    try:
        from flota import obtener_flota
        flota = obtener_flota(user_id, universo_id)
        if not isinstance(flota, dict):
            return False
        return flota.get('sonda_espionaje', 0) > 0 or flota.get('sonda_espionaje_avanzada', 0) > 0
    except Exception:
        return False


def _tiene_recicladores(user_id: int, universo_id: int) -> bool:
    try:
        from flota import obtener_flota
        flota = obtener_flota(user_id, universo_id)
        if not isinstance(flota, dict):
            return False
        return flota.get('reciclador', 0) > 0 or flota.get('mega_reciclador', 0) > 0
    except Exception:
        return False


def _tiene_naves_carga(user_id: int, universo_id: int) -> bool:
    try:
        from flota import obtener_flota
        flota = obtener_flota(user_id, universo_id)
        if not isinstance(flota, dict):
            return False
        return flota.get('nave_carga_pequena', 0) > 0 or flota.get('nave_carga_grande', 0) > 0
    except Exception:
        return False


def _tiene_ataques_activos(user_id: int, universo_id: int) -> bool:
    try:
        misiones = obtener_misiones_usuario(user_id, universo_id)
        if not isinstance(misiones, dict):
            return False
        for mision in misiones.values():
            if isinstance(mision, dict) and \
               mision.get("tipo") in ["ataque", "ataque_sac"] and \
               mision.get("estado") == "en_vuelo":
                return True
    except Exception:
        pass
    return False


# ============================================================
# LÍMITE DE ATAQUES CON NAVES (6 EN 24H)
# ============================================================

def verificar_limite_ataques(user_id: int, coords: dict, universo_id: int, tipo_mision: str) -> tuple:
    try:
        if tipo_mision not in ["ataque", "ataque_sac"]:
            return True, 0, "✅ Misión permitida (no cuenta como ataque con naves)"

        from database import load_json
        from .config import ATAQUES_HISTORIAL_FILE, LIMITE_ATAQUES_24H

        historial = load_json(ATAQUES_HISTORIAL_FILE, {}, universo_id=universo_id)
        if not isinstance(historial, dict):
            historial = {}

        uid = str(user_id)
        key = f"{coords['galaxia']}:{coords['sistema']}:{coords['orbita']}"

        if uid not in historial or not isinstance(historial[uid], dict):
            historial[uid] = {}

        ataques = historial[uid].get(key, [])
        if not isinstance(ataques, list):
            ataques = []

        ahora = datetime.now()
        limite = ahora - timedelta(hours=24)

        ataques_recientes = []
        for a in ataques:
            if not isinstance(a, dict):
                continue
            if a.get("tipo") in ["ataque", "ataque_sac"]:
                try:
                    fecha = datetime.fromisoformat(a["fecha"])
                    if fecha > limite:
                        ataques_recientes.append(a)
                except Exception:
                    continue

        if len(ataques_recientes) >= LIMITE_ATAQUES_24H:
            fechas = []
            for a in ataques_recientes:
                try:
                    fechas.append(datetime.fromisoformat(a["fecha"]))
                except Exception:
                    continue
            if fechas:
                mas_antiguo = min(fechas)
                expira = mas_antiguo + timedelta(hours=24)
                tiempo_restante = int((expira - ahora).total_seconds())
            else:
                expira = ahora + timedelta(hours=24)
                tiempo_restante = 86400

            mensaje = (
                f"❌ Has superado el límite de {LIMITE_ATAQUES_24H} ataques con naves a este planeta en 24 horas.\n"
                f"📊 Ataques realizados: {len(ataques_recientes)}/{LIMITE_ATAQUES_24H}\n"
                f"⏱️ Próximo ataque disponible: {expira.strftime('%H:%M:%S')}\n"
                f"⏳ Tiempo restante: {formatear_tiempo_corto(tiempo_restante)}"
            )
            return False, tiempo_restante, mensaje

        return True, 0, "✅ Puedes atacar"

    except Exception as e:
        logger.error(f"❌ [misiones_base] Error en verificar_limite_ataques: {e}", exc_info=True)
        return True, 0, "✅ Puedes atacar (verificación falló)"


def registrar_ataque_historial(user_id: int, coords: dict, tipo_mision: str, resultado: dict, universo_id: int) -> bool:
    try:
        if tipo_mision not in ["ataque", "ataque_sac"]:
            return True

        from database import load_json, save_json
        from .config import ATAQUES_HISTORIAL_FILE

        historial = load_json(ATAQUES_HISTORIAL_FILE, {}, universo_id=universo_id)
        if not isinstance(historial, dict):
            historial = {}

        uid = str(user_id)
        key = f"{coords['galaxia']}:{coords['sistema']}:{coords['orbita']}"

        if uid not in historial or not isinstance(historial[uid], dict):
            historial[uid] = {}

        if key not in historial[uid] or not isinstance(historial[uid][key], list):
            historial[uid][key] = []

        historial[uid][key].append({
            "fecha": datetime.now().isoformat(),
            "tipo": tipo_mision,
            "resultado": resultado.get("resultado", "desconocido") if isinstance(resultado, dict) else "desconocido",
            "naves_enviadas": resultado.get("naves_enviadas", {}) if isinstance(resultado, dict) else {},
        })

        if len(historial[uid][key]) > 50:
            historial[uid][key] = historial[uid][key][-50:]

        return save_json(ATAQUES_HISTORIAL_FILE, historial, universo_id=universo_id)
    except Exception as e:
        logger.error(f"❌ [misiones_base] Error en registrar_ataque_historial: {e}", exc_info=True)
        return False


# ============================================================
# LÍMITE DE MISILES (1000 EN 24H)
# ============================================================

def verificar_limite_misiles(user_id: int, coords: dict, cantidad_misiles: int, universo_id: int) -> tuple:
    try:
        from database import load_json
        from .config import MISILES_HISTORIAL_FILE, LIMITE_MISILES_24H

        historial = load_json(MISILES_HISTORIAL_FILE, {}, universo_id=universo_id)
        if not isinstance(historial, dict):
            historial = {}

        uid = str(user_id)
        key = f"{coords['galaxia']}:{coords['sistema']}:{coords['orbita']}"

        if uid not in historial or not isinstance(historial[uid], dict):
            historial[uid] = {}

        registros = historial[uid].get(key, [])
        if not isinstance(registros, list):
            registros = []

        ahora = datetime.now()
        limite = ahora - timedelta(hours=24)

        registros_recientes = []
        for r in registros:
            if not isinstance(r, dict):
                continue
            try:
                fecha = datetime.fromisoformat(r["fecha"])
                if fecha > limite:
                    registros_recientes.append(r)
            except Exception:
                continue

        misiles_usados = sum(r.get("cantidad", 0) for r in registros_recientes if isinstance(r.get("cantidad"), (int, float)))
        misiles_restantes = max(0, LIMITE_MISILES_24H - misiles_usados)

        if misiles_usados + cantidad_misiles > LIMITE_MISILES_24H:
            if registros_recientes:
                fechas = []
                for r in registros_recientes:
                    try:
                        fechas.append(datetime.fromisoformat(r["fecha"]))
                    except Exception:
                        continue
                if fechas:
                    mas_antiguo = min(fechas)
                    expira = mas_antiguo + timedelta(hours=24)
                    tiempo_restante = int((expira - ahora).total_seconds())
                else:
                    tiempo_restante = 86400
            else:
                tiempo_restante = 86400

            mensaje = (
                f"❌ Has superado el límite de {LIMITE_MISILES_24H} misiles a este planeta en 24 horas.\n"
                f"📊 Misiles usados en 24h: {misiles_usados}/{LIMITE_MISILES_24H}\n"
                f"📦 Misiles restantes: {misiles_restantes}\n"
                f"🚀 Misiles que intentas enviar: {cantidad_misiles}\n"
                f"⏱️ Límite se restablece en: {formatear_tiempo_corto(tiempo_restante)}"
            )
            return False, tiempo_restante, mensaje, misiles_usados, misiles_restantes

        return True, 0, "✅ Puedes enviar misiles", misiles_usados, misiles_restantes

    except Exception as e:
        logger.error(f"❌ [misiones_base] Error en verificar_limite_misiles: {e}", exc_info=True)
        return True, 0, "✅ Puedes enviar misiles (verificación falló)", 0, 0


def registrar_misiles_historial(user_id: int, coords: dict, cantidad_misiles: int, universo_id: int) -> bool:
    try:
        from database import load_json, save_json
        from .config import MISILES_HISTORIAL_FILE

        historial = load_json(MISILES_HISTORIAL_FILE, {}, universo_id=universo_id)
        if not isinstance(historial, dict):
            historial = {}

        uid = str(user_id)
        key = f"{coords['galaxia']}:{coords['sistema']}:{coords['orbita']}"

        if uid not in historial or not isinstance(historial[uid], dict):
            historial[uid] = {}

        if key not in historial[uid] or not isinstance(historial[uid][key], list):
            historial[uid][key] = []

        historial[uid][key].append({
            "fecha": datetime.now().isoformat(),
            "cantidad": cantidad_misiles,
        })

        if len(historial[uid][key]) > 100:
            historial[uid][key] = historial[uid][key][-100:]

        return save_json(MISILES_HISTORIAL_FILE, historial, universo_id=universo_id)
    except Exception as e:
        logger.error(f"❌ [misiones_base] Error en registrar_misiles_historial: {e}", exc_info=True)
        return False


# ============================================================
# FUNCIONES PRINCIPALES
# ============================================================

@requiere_login
async def mision_coordenadas_inicio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        query = update.callback_query
        if not query:
            return ConversationHandler.END
        await safe_answer(query)
        logger.info(f"📍 mision_coordenadas_inicio llamado por usuario {query.from_user.id}")

        galaxias_str = "1-9 (las que estén activas)"
        try:
            from galaxia import obtener_galaxias_activas
            universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
            galaxias_activas = obtener_galaxias_activas(universo_id)
            if galaxias_activas:
                galaxias_str = ", ".join(str(g) for g in galaxias_activas)
        except Exception as e:
            logger.debug(f"⚠️ [misiones_base] Error obteniendo galaxias: {e}")

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"🚀 <b>EXPEDICIÓN / ATAQUE / TRANSPORTE / DESPLIEGUE</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"Introduce las coordenadas de destino en formato <code>galaxia:sistema:órbita</code>\n"
            f"Ejemplo: <code>1:150:8</code>\n\n"
            f"Rangos: Galaxia ({galaxias_str}), Sistema 1-500, Órbita 1-16\n\n"
            f"<i>Escribe /cancelar para volver</i>"
        )

        keyboard = [[InlineKeyboardButton("◀️ CANCELAR", callback_data="menu_misiones")]]

        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=IMAGEN_BASE)
        return 1

    except Exception as e:
        logger.error(f"❌ [misiones_base] Error en mision_coordenadas_inicio: {e}", exc_info=True)
        return ConversationHandler.END


@requiere_login
async def recibir_coordenadas(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        if not update.message or not update.message.text:
            return 1

        logger.info(f"📥 Recibí coordenadas: {update.message.text} - Usuario: {update.effective_user.id}")

        user_id = update.effective_user.id
        texto = update.message.text.strip()
        partes = texto.split(':')

        if len(partes) != 3:
            mensaje = "❌ Formato incorrecto. Usa galaxia:sistema:órbita"
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=IMAGEN_BASE)
            return 1

        # 🔒 FIX: map(int, ...) con try/except
        try:
            galaxia = int(partes[0])
            sistema = int(partes[1])
            orbita = int(partes[2])
        except (ValueError, TypeError):
            mensaje = "❌ Coordenadas deben ser números."
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=IMAGEN_BASE)
            return 1

        if not (1 <= sistema <= 500):
            mensaje = "❌ Sistema debe estar entre 1 y 500."
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=IMAGEN_BASE)
            return 1
        if not (1 <= orbita <= 16):
            mensaje = "❌ Órbita debe estar entre 1 y 16."
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=IMAGEN_BASE)
            return 1

        universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
        try:
            from galaxia import obtener_galaxias_activas
            galaxias_activas = obtener_galaxias_activas(universo_id)
            if galaxia not in galaxias_activas:
                mensaje = f"❌ La galaxia {galaxia} no está activa. Galaxias disponibles: {', '.join(str(g) for g in galaxias_activas)}"
                keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
                await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=IMAGEN_BASE)
                return 1
        except Exception as e:
            logger.warning(f"⚠️ [misiones_base] No se pudo verificar galaxias activas: {e}")
            if not (1 <= galaxia <= 9):
                mensaje = "❌ Galaxia debe estar entre 1 y 9."
                keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
                await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=IMAGEN_BASE)
                return 1

        coords = {"galaxia": galaxia, "sistema": sistema, "orbita": orbita}
        context.user_data['mision_coords_destino'] = coords
        coordenada_str = f"{galaxia}:{sistema}:{orbita}"

        logger.info(f"📍 Coordenadas procesadas: {coordenada_str} - Usuario: {user_id}")

        try:
            from galaxia import obtener_info_orbita
            info = obtener_info_orbita(galaxia, sistema, orbita, universo_id)
            if not isinstance(info, dict):
                info = {}
            logger.info(f"ℹ️ Info órbita: ocupado={info.get('ocupado')}, propietario={info.get('propietario')}")
        except Exception as e:
            logger.error(f"❌ [misiones_base] Error obteniendo info de órbita: {e}", exc_info=True)
            mensaje = "❌ Error al verificar la órbita. Intenta de nuevo."
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=IMAGEN_BASE)
            return 1

        # ===== EXPEDICIÓN EN ÓRBITA 16 =====
        if orbita == 16:
            logger.info("🚀 Órbita 16 - Expedición")
            if not esta_activo("mision_expedicion", universo_id):
                nombre = MODULOS_DISPONIBLES.get("mision_expedicion", "EXPEDICIÓN")
                mensaje = (
                    f"🔒 <b>{nombre} DESACTIVADA</b>\n\n"
                    f"La misión de expedición no está disponible en este universo.\n"
                    "Por favor, consulta con la administración.\n\n"
                    "🌀 ──────────────── 🌀"
                )
                keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
                await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=IMAGEN_BASE)
                return ConversationHandler.END

            # 🔒 FIX: import con try/except (evita circular import)
            try:
                from .handlers import manejar_seleccion_naves
            except ImportError as e:
                logger.error(f"❌ [misiones_base] No se pudo importar manejar_seleccion_naves: {e}")
                mensaje = "❌ Error interno: módulo de selección no disponible."
                keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
                await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=IMAGEN_BASE)
                return ConversationHandler.END

            context.user_data['mision_tipo'] = 'expedicion'
            context.user_data['mision_destino_id'] = user_id
            return await manejar_seleccion_naves(update, context)

        # ===== COORDENADA VACÍA =====
        if not info.get("ocupado"):
            logger.info("📍 Coordenada desocupada")
            mensaje = (
                f"🌀 ──────────────── 🌀\n"
                f"📭 <b>COORDENADA DESOCUPADA</b>\n"
                f"🌀 ──────────────── 🌀\n\n"
                f"📍 Coordenada: {coordenada_str}\n\n"
                f"No se encuentra vida en esa órbita.\n"
                f"La coordenada está vacía y no hay nada que hacer aquí.\n\n"
                f"🌀 ──────────────── 🌀"
            )
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=IMAGEN_BASE)
            return ConversationHandler.END

        propietario_id = info.get("propietario")
        propietario_nombre = obtener_username(propietario_id) if propietario_id else "Desconocido"

        logger.info(f"👤 Propietario: {propietario_nombre} (ID: {propietario_id})")

        es_propio = (propietario_id == user_id)
        logger.info(f"👤 ¿Es propio? {es_propio}")

        es_aliado_flag = False
        if not es_propio and propietario_id:
            try:
                from alianza import es_aliado
                es_aliado_flag = es_aliado(user_id, propietario_id, universo_id)
                logger.info(f"🤝 ¿Es aliado? {es_aliado_flag}")
            except Exception as e:
                logger.warning(f"⚠️ [misiones_base] Error verificando alianza: {e}")
                es_aliado_flag = False

        tiene_luna = False
        if propietario_id and LUNA_DISPONIBLE:
            luna = _obtener_luna_segura(coords, universo_id)
            tiene_luna = luna is not None
            logger.info(f"🌙 ¿Tiene luna? {tiene_luna}")

        # ===== CASO 1: PROPIA =====
        if es_propio:
            if not tiene_luna:
                logger.info("📍 Propia SIN LUNA")
                mensaje = (
                    f"🌀 ──────────────── 🌀\n"
                    f"📍 <b>COORDENADA PROPIA</b>\n"
                    f"🌀 ──────────────── 🌀\n\n"
                    f"📍 Coordenada: {coordenada_str}\n"
                    f"🌍 Planeta sin luna\n\n"
                    f"❌ No se puede realizar ninguna misión.\n"
                    f"<b>Debes construir una luna</b> para realizar operaciones.\n\n"
                    f"🌀 ──────────────── 🌀"
                )
                keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
                await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=IMAGEN_BASE)
                return ConversationHandler.END

            logger.info("📍 Propia CON LUNA")
            mensaje = (
                f"🌀 ──────────────── 🌀\n"
                f"📍 <b>COORDENADA PROPIA CON LUNA</b>\n"
                f"🌀 ──────────────── 🌀\n\n"
                f"📍 Coordenada: {coordenada_str}\n"
                f"🌍 Planeta con luna 🌙\n\n"
                f"Selecciona una acción:\n"
                f"🌀 ──────────────── 🌀"
            )
            keyboard = []

            if esta_activo("mision_transporte", universo_id):
                keyboard.append([InlineKeyboardButton("🚀 Desplegar flota", callback_data=f"mision_desplegar_flota_{coordenada_str}")])
                keyboard.append([InlineKeyboardButton("📦 Transportar recursos", callback_data=f"mision_transportar_recursos_{coordenada_str}")])

            if esta_activo("mision_extracion_mo", universo_id):
                keyboard.append([InlineKeyboardButton("🌑 Extracción de MO", callback_data=f"mision_extraccion_mo_{coordenada_str}")])

            if not keyboard:
                keyboard.append([InlineKeyboardButton("❌ Sin acciones disponibles", callback_data="noop")])

            keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")])
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=IMAGEN_BASE)
            return ConversationHandler.END

        # ===== CASO 2: ALIADO =====
        if es_aliado_flag:
            logger.info("📍 Aliado")
            mensaje = (
                f"🌀 ──────────────── 🌀\n"
                f"📍 <b>COORDENADA DE ALIADO</b>\n"
                f"🌀 ──────────────── 🌀\n\n"
                f"📍 Coordenada: {coordenada_str}\n"
                f"👥 Propietario: {propietario_nombre} (Aliado)\n"
                f"🌍 {'Planeta con luna 🌙' if tiene_luna else 'Planeta sin luna'}\n\n"
                f"Selecciona una acción:\n"
                f"🌀 ──────────────── 🌀"
            )
            keyboard = []

            if esta_activo("mision_transporte", universo_id):
                keyboard.append([InlineKeyboardButton("📦 Transportar recursos", callback_data=f"mision_transportar_recursos_{coordenada_str}")])
                if _tiene_naves_combate(user_id, universo_id):
                    keyboard.append([InlineKeyboardButton("🛡️ Desplegar defensa", callback_data=f"mision_desplegar_defensa_{coordenada_str}")])

            if not keyboard:
                keyboard.append([InlineKeyboardButton("❌ Sin acciones disponibles", callback_data="noop")])

            keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")])
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=IMAGEN_BASE)
            return ConversationHandler.END

        # ===== CASO 3: ENEMIGO =====
        logger.info("⚔️ Coordenada enemiga")

        puede_atacar, tiempo_restante, mensaje_limite = verificar_limite_ataques(user_id, coords, universo_id, "ataque")

        if not puede_atacar:
            mensaje = (
                f"🌀 ──────────────── 🌀\n"
                f"⛔ <b>LÍMITE DE ATAQUES CON NAVES ALCANZADO</b>\n"
                f"🌀 ──────────────── 🌀\n\n"
                f"{mensaje_limite}\n\n"
                f"Puedes usar <b>MISILES</b> (tienen su propio límite de 1000 en 24h) o <b>ESPIONAJE</b>.\n\n"
                f"🌀 ──────────────── 🌀"
            )
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=IMAGEN_BASE)
            return ConversationHandler.END

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"📍 <b>COORDENADA ENEMIGA</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"📍 Coordenada: {coordenada_str}\n"
            f"👤 Propietario: {propietario_nombre} (Enemigo)\n\n"
            f"⚡ Objetivo enemigo detectado\n"
            f"Selecciona una acción:\n"
            f"🌀 ──────────────── 🌀"
        )
        keyboard = []

        if esta_activo("mision_ataque", universo_id):
            if _tiene_naves_combate(user_id, universo_id):
                keyboard.append([InlineKeyboardButton("⚔️ ATACAR CON NAVES", callback_data=f"mision_atacar_naves_{coordenada_str}")])
            if _tiene_misiles_interplanetarios(user_id, universo_id):
                keyboard.append([InlineKeyboardButton("💥 ATACAR CON MISILES", callback_data=f"mision_atacar_misiles_{coordenada_str}")])

        if esta_activo("mision_espionaje", universo_id):
            if _tiene_sondas_espionaje(user_id, universo_id):
                keyboard.append([InlineKeyboardButton("🕵️ ESPIONAR", callback_data=f"mision_espionaje_{coordenada_str}")])

        if esta_activo("mision_recoleccion", universo_id):
            try:
                from .config import ESCOMBROS_FILE
                from database import load_json
                escombros_data = load_json(ESCOMBROS_FILE, {}, universo_id=universo_id)
                if not isinstance(escombros_data, dict):
                    escombros_data = {}
                key = f"{galaxia}:{sistema}:{orbita}"
                escombros = escombros_data.get(key, {})
                if not isinstance(escombros, dict):
                    escombros = {}
                if (escombros.get("metal", 0) > 0 or escombros.get("cristal", 0) > 0) and _tiene_recicladores(user_id, universo_id):
                    keyboard.append([InlineKeyboardButton("💰 RECOLECTAR ESCOMBROS", callback_data=f"mision_recolector_{coordenada_str}")])
            except Exception as e:
                logger.warning(f"⚠️ [misiones_base] Error verificando escombros: {e}")

        if not keyboard:
            keyboard.append([InlineKeyboardButton("❌ Sin acciones disponibles", callback_data="noop")])

        keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")])

        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=IMAGEN_BASE)
        return ConversationHandler.END

    except Exception as e:
        logger.error(f"❌ [misiones_base] Error en recibir_coordenadas: {e}", exc_info=True)
        return ConversationHandler.END


# ============================================================
# FUNCIONES IMPLEMENTADAS: Ver detalle, Virar y Historial de bajas
# ============================================================

@requiere_login
async def ver_detalle_mision(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        query = update.callback_query
        if not query:
            return
        await safe_answer(query)

        user_id = query.from_user.id
        universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
        mision_id = query.data.replace("mision_detalle:", "")

        from .base_datos import MisionRepository
        repo = MisionRepository(universo_id)
        mision = repo.get(mision_id)

        if not mision:
            mensaje = "❌ Misión no encontrada."
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="mision_ver")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=IMAGEN_BASE)
            return

        ahora = datetime.now()
        coords = mision.destino_coords
        coord_str = f"{coords.galaxia}:{coords.sistema}:{coords.orbita}"

        origen_coords = mision.origen_coords
        origen_str = f"{origen_coords.galaxia}:{origen_coords.sistema}:{origen_coords.orbita}"

        if mision.esta_en_ida():
            fase = "IDA"
            fin = mision.fin_ida
            total = mision.tiempo_ida
        else:
            fase = "VUELTA"
            fin = mision.fin_vuelta
            total = mision.tiempo_vuelta

        seg_rest = max(0, int((fin - ahora).total_seconds()))
        progreso = 1 - (seg_rest / total) if total > 0 else 1
        anim = generar_animacion_vuelo(progreso, ida=mision.esta_en_ida())
        barra = generar_barra_progreso(progreso)

        naves_enviadas = mision.naves.to_dict()
        naves_texto = ""
        try:
            from flota import CONFIG_NAVES
            for nave, cantidad in naves_enviadas.items():
                if cantidad > 0:
                    config = CONFIG_NAVES.get(nave, {}) if isinstance(CONFIG_NAVES, dict) else {}
                    if not isinstance(config, dict):
                        config = {}
                    icono = config.get("icono", "🚀")
                    nombre = config.get("nombre", nave)
                    naves_texto += f"   {icono} {nombre}: {cantidad}\n"
        except Exception:
            for nave, cantidad in naves_enviadas.items():
                naves_texto += f"   🚀 {nave}: {cantidad}\n"

        resultado = mision.resultado or {}
        if not isinstance(resultado, dict):
            resultado = {}
        botin = resultado.get("botin", {})
        bajas_atacante = resultado.get("bajas_atacante", {})
        bajas_defensor = resultado.get("bajas_defensor", {})

        tipo_str = mision.tipo.value.upper()
        cantidad_label = "misiles" if mision.tipo.value == "misiles" else "naves"

        if mision.tipo.value in ["ataque", "ataque_sac", "transporte", "despliegue", "despliegue_defensivo", "misiles"]:
            defensor_nombre = obtener_username(mision.defensor) if mision.defensor else "Desconocido"
            destino_str = f"@{defensor_nombre} ([{coord_str}])"
        else:
            destino_str = f"[{coord_str}]"

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"📋 <b>DETALLE DE MISIÓN</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🆔 ID: {mision_id[-12:]}\n"
            f"📊 Tipo: {tipo_str}\n"
            f"📍 Origen: [{origen_str}]\n"
            f"🎯 Destino: {destino_str}\n\n"
            f"⏱️ Fase: {fase}\n"
            f"   {anim}\n"
            f"   ⏳ Restante: {formatear_tiempo_corto(seg_rest)}\n"
            f"   {barra} {int(progreso * 100)}%\n\n"
            f"🚀 <b>{cantidad_label.upper()} enviados:</b>\n"
            f"{naves_texto}\n"
        )

        if bajas_atacante or bajas_defensor:
            mensaje += "💀 <b>Bajas reportadas:</b>\n"
            if bajas_atacante:
                total_bajas_atacante = sum(bajas_atacante.values())
                mensaje += f"   Atacante: {total_bajas_atacante} {cantidad_label}\n"
            if bajas_defensor:
                total_bajas_defensor = sum(bajas_defensor.values())
                mensaje += f"   Defensor: {total_bajas_defensor} {cantidad_label}\n"
            mensaje += "\n"

        if botin:
            total_botin = sum(botin.values())
            mensaje += f"💰 Botín obtenido: {abreviar_numero(total_botin)}\n"

        mensaje += f"\n🌀 ──────────────── 🌀"

        keyboard = [
            [InlineKeyboardButton("◀️ VOLVER", callback_data="mision_ver")]
        ]

        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=IMAGEN_BASE)

    except Exception as e:
        logger.error(f"❌ [misiones_base] Error en ver_detalle_mision: {e}", exc_info=True)


@requiere_login
async def virar_mision(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        query = update.callback_query
        if not query:
            return ConversationHandler.END
        await safe_answer(query)

        user_id = query.from_user.id
        universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
        mision_id = query.data.replace("mision_virar:", "")

        from .base_datos import MisionRepository
        from .modelos import FaseMision
        repo = MisionRepository(universo_id)
        mision = repo.get(mision_id)

        if not mision:
            mensaje = "❌ Misión no encontrada."
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="mision_ver")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=IMAGEN_BASE)
            return ConversationHandler.END

        if not mision.esta_en_ida() or mision.es_retirada:
            mensaje = "❌ Esta misión no se puede virar. Solo se puede virar en fase IDA."
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="mision_ver")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=IMAGEN_BASE)
            return ConversationHandler.END

        # 🔒 FIX: usar enum FaseMision.VUELTA en vez de string
        mision.es_retirada = True
        mision.fase = FaseMision.VUELTA
        mision.fin_vuelta = datetime.now() + timedelta(seconds=60)
        mision.naves_vuelta = mision.naves.to_dict()
        repo.save(mision)

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"🔄 <b>VIRADO DE NAVES</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"✅ Las naves de la misión {mision_id[-12:]} están regresando a su origen.\n"
            f"📅 Regreso estimado: {mision.fin_vuelta.strftime('%H:%M:%S')}\n\n"
            f"Recibirás una notificación cuando lleguen a casa.\n\n"
            f"🌀 ──────────────── 🌀"
        )
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="mision_ver")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=IMAGEN_BASE)

    except Exception as e:
        logger.error(f"❌ [misiones_base] Error en virar_mision: {e}", exc_info=True)

    return ConversationHandler.END


@requiere_login
async def historial_bajas_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        query = update.callback_query
        if not query:
            return
        await safe_answer(query)

        user_id = query.from_user.id
        universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
        username = obtener_username(user_id)

        # 🔒 FIX: import con try/except
        try:
            from .base_datos import obtener_historial_bajas_usuario
            bajas = obtener_historial_bajas_usuario(user_id, universo_id)
        except ImportError:
            logger.warning("⚠️ [misiones_base] obtener_historial_bajas_usuario no disponible")
            bajas = {}

        if not isinstance(bajas, dict):
            bajas = {}

        if not bajas:
            mensaje = (
                f"🌀 ──────────────── 🌀\n"
                f"💀 <b>HISTORIAL DE BAJAS</b> - {username}\n"
                f"🌀 ──────────────── 🌀\n\n"
                f"📭 No tienes bajas registradas.\n\n"
                f"🌀 ──────────────── 🌀"
            )
        else:
            total_bajas = sum(bajas.values())
            mensaje = (
                f"🌀 ──────────────── 🌀\n"
                f"💀 <b>HISTORIAL DE BAJAS</b> - {username}\n"
                f"🌀 ──────────────── 🌀\n\n"
                f"📊 Total de bajas acumuladas: {total_bajas} naves\n\n"
            )
            top_naves = sorted(bajas.items(), key=lambda x: x[1], reverse=True)[:5]
            if top_naves:
                mensaje += "🔝 <b>Naves más perdidas:</b>\n"
                try:
                    from flota import CONFIG_NAVES
                    for nave, cantidad in top_naves:
                        config = CONFIG_NAVES.get(nave, {}) if isinstance(CONFIG_NAVES, dict) else {}
                        if not isinstance(config, dict):
                            config = {}
                        icono = config.get("icono", "🚀")
                        nombre = config.get("nombre", nave)
                        mensaje += f"   {icono} {nombre}: {cantidad}\n"
                except Exception:
                    for nave, cantidad in top_naves:
                        mensaje += f"   🚀 {nave}: {cantidad}\n"
            mensaje += f"\n🌀 ──────────────── 🌀"

        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=IMAGEN_BASE)

    except Exception as e:
        logger.error(f"❌ [misiones_base] Error en historial_bajas_handler: {e}", exc_info=True)


# ============================================================
# EXPORTAR
# ============================================================
__all__ = [
    'mision_coordenadas_inicio',
    'recibir_coordenadas',
    'ver_detalle_mision',
    'virar_mision',
    'historial_bajas_handler',
    'devolver_naves_origen',
    'verificar_limite_ataques',
    'registrar_ataque_historial',
    'verificar_limite_misiles',
    'registrar_misiles_historial',
    # Helpers
    'safe_answer',
    'LUNA_DISPONIBLE',
]
