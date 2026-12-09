# sistema_misiones/handlers.py
"""
Handlers y callbacks para el sistema de misiones.
📸 TODOS LOS MENÚS CON IMAGEN (batallass.jpg)
🔧 SEPARADORES UNIFICADOS (20 caracteres)
🔒 FIX: safe_answer() helper para evitar crashes por query expirado
🔒 FIX: logger central (setup_module_logger)
🔒 FIX: firma CORRECTA de obtener_luna_por_coordenadas (galaxia, sistema, orbita, universo_id)
🔒 FIX: import correcto de obtener_mision (no obtener_mision_por_id)
🔒 FIX: _cancelar_conv (reemplaza lambda u,c: ConversationHandler.END)
🔒 FIX: context.user_data con try/finally (limpieza garantizada)
🔒 FIX: except: → except Exception
🔒 FIX: map(int, ...) con try/except
🔒 FIX: setattr seguro para mision.destino_luna_id
🔒 FIX: guards `if not query: return` en handlers de callback
🔒 FIX: split(":") con validación
🔒 FIX: try/except global en handlers principales
🔒 FIX: imports internos con try/except
"""

import logging
import random
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, Tuple
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.error import BadRequest
from telegram.ext import ContextTypes, ConversationHandler, CommandHandler, MessageHandler, filters, CallbackQueryHandler

from log_config import setup_module_logger
logger = setup_module_logger(__name__)

from auth_system import requiere_login, obtener_username, enviar_menu_con_foto
from database import get_current_universo, set_current_universo, clear_current_universo
from utils import abreviar_numero
from modulos_config import esta_activo, MODULOS_DISPONIBLES

from .base_datos import obtener_misiones_usuario
from .animaciones import formatear_tiempo_corto, generar_animacion_vuelo, generar_barra_progreso

# 🔒 FIX: import con try/except
try:
    from .procesador import procesar_misiones_completadas, _mostrar_informe_detallado
except ImportError:
    async def procesar_misiones_completadas(*args, **kwargs):
        return 0
    async def _mostrar_informe_detallado(*args, **kwargs):
        return None, None

# ========== 📋 MISIONES DIARIAS ==========
try:
    from misiones_diarias import actualizar_progreso_por_accion
    MISIONES_DIARIAS_DISPONIBLE = True
except ImportError:
    MISIONES_DIARIAS_DISPONIBLE = False
    def actualizar_progreso_por_accion(*args, **kwargs):
        pass

# ============================================================
# IMPORTACIONES DESDE misiones_base
# ============================================================
try:
    from .misiones_base import (
        recibir_coordenadas,
        mision_coordenadas_inicio,
        ver_detalle_mision,
        historial_bajas_handler,
        virar_mision,
    )
except ImportError as e:
    logger.error(f"❌ [handlers] No se pudo importar misiones_base: {e}")
    async def recibir_coordenadas(*args, **kwargs):
        return ConversationHandler.END
    async def mision_coordenadas_inicio(*args, **kwargs):
        return ConversationHandler.END
    async def ver_detalle_mision(*args, **kwargs):
        return
    async def historial_bajas_handler(*args, **kwargs):
        return
    async def virar_mision(*args, **kwargs):
        return ConversationHandler.END

# Simulador (opcional)
try:
    from simulador import iniciar_simulador, simular_combate_handler
except ImportError:
    iniciar_simulador = None
    simular_combate_handler = None

# ============================================================
# ESTADOS
# ============================================================
ESTADO_ESPERANDO_COORDENADAS = 1
ESTADO_SELECCION_MISILES = 4
ESTADO_SELECCION_SONDAS = 5
ESTADO_SELECCION_TIEMPO_ESTACIONAMIENTO = 6
ESTADO_SELECCION_RECURSOS_MEZCLA = 7

# Imagen por defecto
IMAGEN_MISIONES = "themas/batallass.jpg"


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
            logger.warning("⚠️ [handlers] Query expirado, ignorando answer()")
            return False
        elif "already answered" in s.lower() or "query is already" in s.lower():
            logger.debug("ℹ️ [handlers] Query ya respondido, ignorando answer()")
            return False
        logger.error(f"❌ [handlers] Error al responder query: {e}")
        return False
    except Exception as e:
        logger.error(f"❌ [handlers] Error inesperado al responder query: {e}")
        return False


# ============================================================
# 🔒 HELPER: cancelar conversación (reemplaza lambda)
# ============================================================
async def _cancelar_conv(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🔒 FIX: cancelación válida como coroutine."""
    if update.callback_query:
        await safe_answer(update.callback_query)
    for key in list(context.user_data.keys()):
        if key.startswith('mision_') or key.startswith('naves_') or \
           key.startswith('nav_') or key.startswith('rec_') or \
           key.startswith('misil_') or key.startswith('esp_') or \
           key.startswith('sonda_'):
            context.user_data.pop(key, None)
    if update.message:
        try:
            await update.message.reply_text("❌ Operación cancelada.")
        except Exception:
            pass
    return ConversationHandler.END


# ============================================================
# 🔒 HELPER: obtener coordenadas desde coords_dict (para luna)
# ============================================================
def _extraer_gal_sis_orb(coords) -> Tuple[Optional[int], Optional[int], Optional[int]]:
    """🔒 FIX: extrae (galaxia, sistema, orbita) de un dict o de un objeto Coordenadas."""
    try:
        if isinstance(coords, dict):
            return int(coords.get("galaxia", 0)), int(coords.get("sistema", 0)), int(coords.get("orbita", 0))
        if hasattr(coords, "galaxia"):
            return int(coords.galaxia), int(coords.sistema), int(coords.orbita)
    except (ValueError, TypeError):
        pass
    return None, None, None


def _obtener_luna_segura(user_id: int, coords, universo_id: int):
    """
    🔒 FIX: wrapper para obtener_luna_por_coordenadas con la firma CORRECTA.
    Retorna la luna o None.
    """
    try:
        from luna import obtener_luna_por_coordenadas
        g, s, o = _extraer_gal_sis_orb(coords)
        if g is None or s is None or o is None:
            return None
        return obtener_luna_por_coordenadas(g, s, o, universo_id)
    except Exception as e:
        logger.debug(f"⚠️ [handlers] obtener_luna_segura falló: {e}")
        return None


def _set_atributo_seguro(obj, attr: str, valor) -> bool:
    """🔒 FIX: asigna atributo dinámico de forma segura."""
    try:
        setattr(obj, attr, valor)
        return True
    except Exception as e:
        logger.debug(f"⚠️ [handlers] No se pudo asignar {attr}: {e}")
        return False


# ============================================================
# FUNCIONES AUXILIARES
# ============================================================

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


def _tiene_extractor_mo(user_id: int, universo_id: int) -> bool:
    try:
        from flota import obtener_flota
        flota = obtener_flota(user_id, universo_id)
        return isinstance(flota, dict) and flota.get('extractor_mo', 0) > 0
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


def _tiene_recicladores(user_id: int, universo_id: int) -> bool:
    try:
        from flota import obtener_flota
        flota = obtener_flota(user_id, universo_id)
        if not isinstance(flota, dict):
            return False
        return flota.get('reciclador', 0) > 0 or flota.get('mega_reciclador', 0) > 0
    except Exception:
        return False


def _redondear_a_5(valor: int) -> int:
    """🔒 FIX: sin banker's rounding."""
    import math
    try:
        if valor >= 0:
            return int(math.floor(valor / 5 + 0.5)) * 5
        return int(math.ceil(valor / 5 - 0.5)) * 5
    except Exception:
        return 0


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


def _calcular_capacidad_total(naves: dict, universo_id: int) -> int:
    try:
        from flota import CONFIG_NAVES
    except ImportError:
        return 0
    if not isinstance(naves, dict) or not isinstance(CONFIG_NAVES, dict):
        return 0
    capacidad_total = 0
    for nave, cantidad in naves.items():
        if cantidad > 0 and nave in CONFIG_NAVES:
            config = CONFIG_NAVES[nave]
            if isinstance(config, dict):
                capacidad = config.get("capacidad", 0)
                try:
                    capacidad_total += int(capacidad) * int(cantidad)
                except (ValueError, TypeError):
                    pass
    return capacidad_total


def _calcular_consumo_para_naves(naves: dict, distancia: int, universo_id: int, multiplicador: float = 1.0) -> int:
    try:
        from .calculos import calcular_consumo_deuterio
        consumo = calcular_consumo_deuterio(distancia, naves)
        return int(consumo * multiplicador)
    except Exception:
        return 0


def _parsear_coords(coords_str: str) -> Optional[dict]:
    """🔒 FIX: parsea 'g:s:o' con validación."""
    if not isinstance(coords_str, str):
        return None
    partes = coords_str.split(":")
    if len(partes) != 3:
        return None
    try:
        return {"galaxia": int(partes[0]), "sistema": int(partes[1]), "orbita": int(partes[2])}
    except (ValueError, TypeError):
        return None


# ============================================================
# 🆕 CALLBACK PARA INFORME DE BATALLA
# ============================================================

async def batalla_informe_handler(update: Update, context: ContextTypes.DEFAULT_TYPE, mision_id: str):
    """
    Muestra el informe detallado de la batalla.
    """
    try:
        query = update.callback_query
        if not query:
            return
        await safe_answer(query)

        user_id = query.from_user.id
        universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

        # 🔒 FIX: import correcto
        try:
            from .base_datos import obtener_mision
            mision_data = obtener_mision(mision_id, universo_id)
        except ImportError:
            mision_data = None

        if not mision_data:
            mensaje = "❌ Misión no encontrada."
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
            return

        try:
            from .modelos import Mision
            mision = Mision.from_dict(mision_data.to_dict() if hasattr(mision_data, "to_dict") else mision_data)
        except Exception as e:
            logger.error(f"❌ [handlers] Error reconstruyendo misión: {e}")
            mision = mision_data

        if not getattr(mision, "resultado", None):
            mensaje = "❌ No hay resultados disponibles para esta misión."
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
            return

        # 🔒 FIX: import ya está al inicio del archivo, no dentro de la función
        if _mostrar_informe_detallado is None:
            mensaje = "❌ Módulo de informe no disponible."
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
            return

        mensaje, reply_markup = await _mostrar_informe_detallado(mision, mision.resultado, universo_id)

        if mensaje and reply_markup:
            await enviar_menu_con_foto(update, mensaje, reply_markup, "HTML", IMAGEN_MISIONES)
        else:
            mensaje = "❌ Error generando el informe detallado."
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)

    except Exception as e:
        logger.error(f"❌ [handlers] Error en batalla_informe_handler: {e}", exc_info=True)


# ============================================================
# FUNCIONES DE INICIO DE MISIÓN (CON BLOQUEO)
# ============================================================

async def _iniciar_mision_bloqueable(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
    modulo_clave: str,
    modulo_nombre_default: str,
    tipo_mision: str,
):
    """🔒 FIX: helper común para las misiones que verifican módulo activo."""
    query = update.callback_query
    if query:
        await safe_answer(query)
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

    if not esta_activo(modulo_clave, universo_id):
        nombre = MODULOS_DISPONIBLES.get(modulo_clave, modulo_nombre_default)
        mensaje = (
            f"🔒 <b>{nombre} DESACTIVADA</b>\n\n"
            f"La misión de {nombre} no está disponible en este universo.\n"
            "Por favor, consulta con la administración.\n\n"
            "🌀 ──────────────── 🌀"
        )
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
        return False

    context.user_data['mision_tipo'] = tipo_mision
    await mision_coordenadas_inicio(update, context)
    return True


async def mision_ataque_inicio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await _iniciar_mision_bloqueable(update, context, "mision_ataque", "ATAQUE", "ataque")


async def mision_transporte_inicio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await _iniciar_mision_bloqueable(update, context, "mision_transporte", "TRANSPORTE", "transporte")


async def mision_expedicion_inicio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await _iniciar_mision_bloqueable(update, context, "mision_expedicion", "EXPEDICIÓN", "expedicion")


async def mision_espionaje_inicio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await _iniciar_mision_bloqueable(update, context, "mision_espionaje", "ESPIONAJE", "espionaje")


async def mision_recoleccion_inicio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await _iniciar_mision_bloqueable(update, context, "mision_recoleccion", "RECOLECCIÓN", "recoleccion")


async def mision_extracion_mo_inicio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if query:
        await safe_answer(query)
    universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
    if not esta_activo("mision_extracion_mo", universo_id):
        nombre = MODULOS_DISPONIBLES.get("mision_extracion_mo", "EXTRACCIÓN MO")
        mensaje = (
            f"🔒 <b>{nombre} DESACTIVADA</b>\n\n"
            f"La misión de {nombre} no está disponible en este universo.\n"
            "Por favor, consulta con la administración.\n\n"
            "🌀 ──────────────── 🌀"
        )
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
        return
    try:
        from .misiones_luna import menu_extraccion_mo
        await menu_extraccion_mo(update, context)
    except ImportError:
        mensaje = (
            "🌑 <b>EXTRACCIÓN DE MO</b>\n\n"
            "Redirigiendo al sistema de extracción de Materia Oscura...\n"
            "Usa el menú de Extracción de MO para enviar extractores.\n\n"
            "⚠️ Esta función está en desarrollo."
        )
        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)


# ============================================================
# WRAPPERS SAC
# ============================================================

async def sac_crear_pedir_coords(update, context):
    try:
        from .sac import sac_crear_pedir_coords as _s
        return await _s(update, context)
    except ImportError:
        await safe_answer(update.callback_query, "Módulo SAC no disponible", show_alert=True)


async def sac_menu(update, context):
    try:
        from .sac import sac_menu as _s
        return await _s(update, context)
    except ImportError:
        await safe_answer(update.callback_query, "Módulo SAC no disponible", show_alert=True)


async def sac_unirse_menu(update, context):
    try:
        from .sac import sac_unirse_menu as _s
        return await _s(update, context)
    except ImportError:
        await safe_answer(update.callback_query, "Módulo SAC no disponible", show_alert=True)


async def sac_invitar_aliado(update, context):
    try:
        from .sac import sac_invitar_aliado as _s
        return await _s(update, context)
    except ImportError:
        await safe_answer(update.callback_query, "Módulo SAC no disponible", show_alert=True)


async def sac_unirse_seleccionar(update, context):
    try:
        from .sac import sac_unirse_seleccionar as _s
        return await _s(update, context)
    except ImportError:
        await safe_answer(update.callback_query, "Módulo SAC no disponible", show_alert=True)


async def sac_unirse_confirmar(update, context):
    try:
        from .sac import sac_unirse_confirmar as _s
        return await _s(update, context)
    except ImportError:
        await safe_answer(update.callback_query, "Módulo SAC no disponible", show_alert=True)


async def sac_gestionar(update, context):
    try:
        from .sac import sac_gestionar as _s
        return await _s(update, context)
    except ImportError:
        await safe_answer(update.callback_query, "Módulo SAC no disponible", show_alert=True)


async def sac_lanzar(update, context):
    try:
        from .sac import sac_lanzar as _s
        return await _s(update, context)
    except ImportError:
        await safe_answer(update.callback_query, "Módulo SAC no disponible", show_alert=True)


# ============================================================
# MENÚ PRINCIPAL
# ============================================================

@requiere_login
async def menu_misiones_principal(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        query = update.callback_query
        if not query:
            return
        await safe_answer(query)

        user_id = query.from_user.id
        universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

        old_universo = get_current_universo()
        set_current_universo(universo_id)

        try:
            try:
                await procesar_misiones_completadas(universo_id)
            except Exception as e:
                logger.error(f"❌ [handlers] Error procesando misiones: {e}")

            username_tag = obtener_username(user_id)
            ubicacion_actual = context.user_data.get('luna_actual', None)

            if ubicacion_actual:
                try:
                    from luna import obtener_recursos_luna, obtener_flota_luna, obtener_luna_por_id
                    recursos = obtener_recursos_luna(user_id, ubicacion_actual, universo_id)
                    flota = obtener_flota_luna(user_id, ubicacion_actual, universo_id)
                    luna = obtener_luna_por_id(ubicacion_actual, universo_id)
                    if luna and isinstance(luna, dict):
                        c = luna.get('coordenadas', {})
                        coords_str = f"{c.get('galaxia', '?')}:{c.get('sistema', '?')}:{c.get('orbita', '?')} (🌙 Luna)"
                    else:
                        coords_str = "🌙 Luna (coords desconocidas)"
                except Exception as e:
                    logger.warning(f"⚠️ [handlers] Error obteniendo datos de luna: {e}")
                    from recursos import obtener_recursos_usuario
                    from flota import obtener_flota
                    from galaxia import obtener_planeta_principal
                    recursos = obtener_recursos_usuario(user_id, universo_id)
                    flota = obtener_flota(user_id, universo_id)
                    planeta = obtener_planeta_principal(user_id, universo_id)
                    c = planeta.get("coordenadas", {}) if isinstance(planeta, dict) else {}
                    coords_str = f"{c.get('galaxia', '?')}:{c.get('sistema', '?')}:{c.get('orbita', '?')} (🌍 Planeta)"
            else:
                from recursos import obtener_recursos_usuario
                from flota import obtener_flota
                from galaxia import obtener_planeta_principal
                recursos = obtener_recursos_usuario(user_id, universo_id)
                flota = obtener_flota(user_id, universo_id)
                planeta = obtener_planeta_principal(user_id, universo_id)
                c = planeta.get("coordenadas", {}) if isinstance(planeta, dict) else {}
                coords_str = f"{c.get('galaxia', '?')}:{c.get('sistema', '?')}:{c.get('orbita', '?')} (🌍 Planeta)"

            if not isinstance(recursos, dict):
                recursos = {}
            if not isinstance(flota, dict):
                flota = {}

            misiones = obtener_misiones_usuario(user_id, universo_id)
            if not isinstance(misiones, dict):
                misiones = {}
            misiones_activas = {k: v for k, v in misiones.items() if isinstance(v, dict) and v.get("estado") == "en_vuelo"}
            total_naves = sum(flota.values())

            mensaje = (
                f"🌀 ──────────────── 🌀\n"
                f"🚀 <b>COMANDO DE MISIONES</b> - {username_tag}\n"
                f"🌀 ──────────────── 🌀\n\n"
                f"📍 Ubicación: {coords_str}\n"
                f"💎 Recursos: 🔩 {abreviar_numero(recursos.get('metal', 0))} | 💎 {abreviar_numero(recursos.get('cristal', 0))} | 🧪 {abreviar_numero(recursos.get('deuterio', 0))}\n\n"
                f"🚀 Flota base: {total_naves} naves\n"
                f"✈️ Misiones activas: {len(misiones_activas)}\n\n"
            )

            if flota:
                try:
                    from flota import CONFIG_NAVES
                    flota_items = []
                    for nave, cantidad in flota.items():
                        if cantidad > 0:
                            config = CONFIG_NAVES.get(nave, {}) if isinstance(CONFIG_NAVES, dict) else {}
                            if not isinstance(config, dict):
                                config = {}
                            icono = config.get("icono", "🚀")
                            nombre = config.get("nombre", nave)
                            flota_items.append(f"{icono}{nombre[:4]} {cantidad}")
                    if flota_items:
                        mensaje += f"📦 <b>FLOTA:</b> {' | '.join(flota_items[:8])}\n"
                        if len(flota_items) > 8:
                            mensaje += f"   ... y {len(flota_items) - 8} tipos mas\n"
                except Exception:
                    pass
            else:
                mensaje += "📦 <b>FLOTA:</b> Ninguna nave\n"

            mensaje += f"\n🌀 ──────────────── 🌀\n\n"
            mensaje += "<b>SELECCIONA UNA ACCIÓN:</b>\n\n"

            keyboard = []

            keyboard.append([InlineKeyboardButton("🚀 EXPEDICIÓN / ATAQUE", callback_data="mision_expedicion_unificada")])
            keyboard.append([InlineKeyboardButton("🪤 SIMULADOR DE BATALLA", callback_data="simulador_batalla")])
            keyboard.append([InlineKeyboardButton("✈️ VER MIS FLOTAS EN VUELO", callback_data="mision_ver")])

            try:
                from .sac import obtener_invitaciones_usuario
                invitaciones = obtener_invitaciones_usuario(user_id, universo_id)
                if invitaciones:
                    keyboard.append([InlineKeyboardButton("🤝 UNIRSE A SAC", callback_data="sac_unirse_menu")])
            except Exception:
                pass

            keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="menu_principal")])

            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)

        finally:
            if old_universo is not None:
                set_current_universo(old_universo)
            else:
                clear_current_universo()

    except Exception as e:
        logger.error(f"❌ [handlers] Error en menu_misiones_principal: {e}", exc_info=True)


# ============================================================
# VER MISIONES ACTIVAS
# ============================================================

@requiere_login
async def misiones_activas_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        query = update.callback_query
        if not query:
            return
        await safe_answer(query)

        user_id = query.from_user.id
        universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

        old_universo = get_current_universo()
        set_current_universo(universo_id)

        try:
            try:
                await procesar_misiones_completadas(universo_id)
            except Exception as e:
                logger.error(f"❌ [handlers] Error procesando misiones: {e}")

            username_tag = obtener_username(user_id)
            misiones = obtener_misiones_usuario(user_id, universo_id)
            if not isinstance(misiones, dict):
                misiones = {}
            misiones_activas = {
                k: v for k, v in misiones.items()
                if isinstance(v, dict) and v.get("estado") == "en_vuelo"
            }

            if not misiones_activas:
                mensaje = (
                    f"🌀 ──────────────── 🌀\n"
                    f"✈️ <b>FLOTAS EN VUELO</b> - {username_tag}\n"
                    f"🌀 ──────────────── 🌀\n\n"
                    f"📭 No tienes misiones activas.\n\n"
                    f"🚀 Usa 'Expedición / Ataque' para comenzar.\n\n"
                    f"🌀 ──────────────── 🌀"
                )
                keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
                await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
                return

            ahora = datetime.now()
            mensaje = (
                f"🌀 ──────────────── 🌀\n"
                f"✈️ <b>FLOTAS EN VUELO</b> - {username_tag}\n"
                f"🌀 ──────────────── 🌀\n"
                f"📊 {len(misiones_activas)} misiones activas\n\n"
            )

            keyboard = []
            from .modelos import Mision
            for idx, (mid, mision_data) in enumerate(list(misiones_activas.items())[:5], 1):
                try:
                    mision = Mision.from_dict(mision_data)

                    if mision.esta_en_ida():
                        total = mision.tiempo_ida
                        fin = mision.fin_ida
                        fase = "IDA"
                        estado_icono = "➡️"
                    else:
                        total = mision.tiempo_vuelta
                        fin = mision.fin_vuelta
                        fase = "VUELTA"
                        estado_icono = "⬅️"

                    seg_rest = max(0, int((fin - ahora).total_seconds()))
                    progreso = 1 - (seg_rest / total) if total > 0 else 1
                    anim = generar_animacion_vuelo(progreso, ida=mision.esta_en_ida())
                    barra = generar_barra_progreso(progreso)

                    tipo_val = mision.tipo.value
                    if tipo_val in ["ataque", "ataque_sac"]:
                        tipo_icono = "⚔️"
                    elif tipo_val == "expedicion":
                        tipo_icono = "🛰️"
                    elif tipo_val in ["transporte", "transporte_interno"]:
                        tipo_icono = "📦"
                    elif tipo_val == "misiles":
                        tipo_icono = "💥"
                    else:
                        tipo_icono = "🚀"

                    coords = mision.destino_coords
                    destino = f"[{coords.galaxia}:{coords.sistema}:{coords.orbita}]"

                    if tipo_val in ["ataque", "ataque_sac", "transporte", "despliegue", "despliegue_defensivo", "misiles"]:
                        defensor_nombre = obtener_username(mision.defensor)
                        destino = f"@{defensor_nombre} ({destino})"

                    total_naves = sum(mision.naves.to_dict().values())
                    if tipo_val == "misiles":
                        cantidad_texto = f"🚀 {total_naves} misiles"
                    else:
                        cantidad_texto = f"🚀 {total_naves} naves"

                    mensaje += (
                        f"\n{idx}. {tipo_icono} <b>{tipo_val.upper()}</b> {estado_icono} {fase}\n"
                        f"   {anim}\n"
                        f"   ⏱️ {formatear_tiempo_corto(seg_rest)} • {barra} {int(progreso*100)}%\n"
                        f"   🎯 {destino}\n"
                        f"   {cantidad_texto}\n"
                    )

                    keyboard.append([InlineKeyboardButton(f"📋 Ver detalle #{idx}", callback_data=f"mision_detalle:{mid}")])

                    if mision.esta_en_ida() and tipo_val not in ["misiles", "despliegue_interno"] and not mision.es_retirada:
                        keyboard.append([InlineKeyboardButton(f"🔄 Virar naves #{idx}", callback_data=f"mision_virar:{mid}")])

                    if tipo_val in ["ataque", "ataque_sac"]:
                        keyboard.append([InlineKeyboardButton(f"🤝 Crear SAC #{idx}", callback_data=f"mision_sac_crear:{mid}")])
                except Exception as e:
                    logger.warning(f"⚠️ [handlers] Error procesando misión {mid}: {e}")
                    continue

            mensaje += f"\n🌀 ──────────────── 🌀"

            if _tiene_ataques_activos(user_id, universo_id):
                keyboard.append([InlineKeyboardButton("🤝 CREAR SAC DESDE ATAQUE", callback_data="sac_crear")])

            keyboard.append([InlineKeyboardButton("🔄 ACTUALIZAR", callback_data="mision_ver")])
            keyboard.append([InlineKeyboardButton("🚀 NUEVA MISIÓN", callback_data="menu_misiones")])
            keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")])

            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)

        finally:
            if old_universo is not None:
                set_current_universo(old_universo)
            else:
                clear_current_universo()

    except Exception as e:
        logger.error(f"❌ [handlers] Error en misiones_activas_handler: {e}", exc_info=True)


# ============================================================
# SELECTOR DE TIEMPO DE ESTACIONAMIENTO
# ============================================================

async def mostrar_selector_tiempo_estacionamiento(update: Update, context: ContextTypes.DEFAULT_TYPE, coords_str: str):
    try:
        query = update.callback_query
        if query:
            await safe_answer(query)

        user_id = (query.from_user.id if query else update.effective_user.id)
        universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

        coords = _parsear_coords(coords_str)
        if coords:
            context.user_data['mision_coords_destino'] = coords
            context.user_data['mision_tipo'] = 'despliegue_defensivo'

            try:
                from galaxia import obtener_info_orbita
                info = obtener_info_orbita(coords["galaxia"], coords["sistema"], coords["orbita"], universo_id)
                if info.get("ocupado"):
                    context.user_data['mision_destino_id'] = info.get("propietario")
            except Exception:
                pass

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"🛡️ <b>DESPLIEGUE DEFENSIVO</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"📍 Destino: {coords_str}\n\n"
            f"Selecciona el tiempo de estacionamiento:\n"
            f"<i>Las naves defenderán el planeta por el tiempo elegido</i>\n\n"
            f"🌀 ──────────────── 🌀"
        )

        keyboard = [
            [InlineKeyboardButton("⏱️ 1 HORA", callback_data=f"estacionar:{coords_str}:3600")],
            [InlineKeyboardButton("⏱️ 2 HORAS", callback_data=f"estacionar:{coords_str}:7200")],
            [InlineKeyboardButton("⏱️ 4 HORAS", callback_data=f"estacionar:{coords_str}:14400")],
            [InlineKeyboardButton("⏱️ 6 HORAS", callback_data=f"estacionar:{coords_str}:21600")],
            [InlineKeyboardButton("⏱️ 12 HORAS", callback_data=f"estacionar:{coords_str}:43200")],
            [InlineKeyboardButton("⏱️ 24 HORAS", callback_data=f"estacionar:{coords_str}:86400")],
            [InlineKeyboardButton("⏱️ 48 HORAS", callback_data=f"estacionar:{coords_str}:172800")],
            [InlineKeyboardButton("◀️ CANCELAR", callback_data="menu_misiones")]
        ]

        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
        return ESTADO_SELECCION_TIEMPO_ESTACIONAMIENTO

    except Exception as e:
        logger.error(f"❌ [handlers] Error en mostrar_selector_tiempo_estacionamiento: {e}", exc_info=True)
        return ConversationHandler.END


# ============================================================
# HANDLERS DE ACCIONES ESPECIALES
# ============================================================

async def _iniciar_ataque_naves(update: Update, context: ContextTypes.DEFAULT_TYPE, coords_str: str):
    try:
        query = update.callback_query
        if query:
            await safe_answer(query)
        universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

        if not esta_activo("mision_ataque", universo_id):
            nombre = MODULOS_DISPONIBLES.get("mision_ataque", "ATAQUE")
            mensaje = f"🔒 <b>{nombre} DESACTIVADA</b>\n\nLa misión de {nombre} no está disponible en este universo.\n\n🌀 ──────────────── 🌀"
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
            return

        coords = _parsear_coords(coords_str)
        if not coords:
            mensaje = "❌ Coordenadas inválidas."
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
            return

        context.user_data['mision_coords_destino'] = coords
        context.user_data['mision_tipo'] = 'ataque'

        from galaxia import obtener_info_orbita
        info = obtener_info_orbita(coords["galaxia"], coords["sistema"], coords["orbita"], universo_id)
        if info.get("ocupado"):
            context.user_data['mision_destino_id'] = info.get("propietario")
        else:
            mensaje = "❌ La coordenada no está ocupada."
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
            return

        await manejar_seleccion_naves(update, context)
    except Exception as e:
        logger.error(f"❌ [handlers] Error en _iniciar_ataque_naves: {e}", exc_info=True)


async def _iniciar_extraccion_mo(update: Update, context: ContextTypes.DEFAULT_TYPE, coords_str: str):
    try:
        query = update.callback_query
        if query:
            await safe_answer(query)
        universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

        if not esta_activo("mision_extracion_mo", universo_id):
            nombre = MODULOS_DISPONIBLES.get("mision_extracion_mo", "EXTRACCIÓN MO")
            mensaje = f"🔒 <b>{nombre} DESACTIVADA</b>\n\nLa misión de {nombre} no está disponible en este universo.\n\n🌀 ──────────────── 🌀"
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
            return

        try:
            from .misiones_luna import menu_extraccion_mo
            if coords_str and coords_str != "menu":
                c = _parsear_coords(coords_str)
                if c:
                    context.user_data['mision_coords_destino'] = c
            await menu_extraccion_mo(update, context)
        except ImportError:
            mensaje = (
                "🌑 <b>EXTRACCIÓN DE MO</b>\n\n"
                "Redirigiendo al sistema de extracción de Materia Oscura...\n"
                "Usa el menú de Extracción de MO para enviar extractores.\n\n"
                "⚠️ Esta función está en desarrollo."
            )
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
    except Exception as e:
        logger.error(f"❌ [handlers] Error en _iniciar_extraccion_mo: {e}", exc_info=True)


async def _iniciar_recolector(update: Update, context: ContextTypes.DEFAULT_TYPE, coords_str: str):
    try:
        query = update.callback_query
        if query:
            await safe_answer(query)
        universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

        if not esta_activo("mision_recoleccion", universo_id):
            nombre = MODULOS_DISPONIBLES.get("mision_recoleccion", "RECOLECCIÓN")
            mensaje = f"🔒 <b>{nombre} DESACTIVADA</b>\n\nLa misión de {nombre} no está disponible en este universo.\n\n🌀 ──────────────── 🌀"
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
            return

        try:
            from .recolector import menu_recolector_escombros
            if coords_str and coords_str != "menu":
                c = _parsear_coords(coords_str)
                if c:
                    context.user_data['mision_coords_destino'] = c
            await menu_recolector_escombros(update, context)
        except ImportError:
            mensaje = (
                "💰 <b>RECOLECTOR DE ESCOMBROS</b>\n\n"
                "Redirigiendo al recolector de escombros...\n"
                "Usa el menú de Recolector para enviar recicladores.\n\n"
                "⚠️ Esta función está en desarrollo."
            )
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
    except Exception as e:
        logger.error(f"❌ [handlers] Error en _iniciar_recolector: {e}", exc_info=True)


async def _iniciar_desplegar_defensa(update: Update, context: ContextTypes.DEFAULT_TYPE, coords_str: str):
    return await mostrar_selector_tiempo_estacionamiento(update, context, coords_str)


async def _iniciar_desplegar_flota(update: Update, context: ContextTypes.DEFAULT_TYPE, coords_str: str):
    try:
        query = update.callback_query
        if query:
            await safe_answer(query)
        universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

        if not esta_activo("mision_transporte", universo_id):
            nombre = MODULOS_DISPONIBLES.get("mision_transporte", "TRANSPORTE")
            mensaje = f"🔒 <b>{nombre} DESACTIVADA</b>\n\nLa misión de transporte no está disponible en este universo.\n\n🌀 ──────────────── 🌀"
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
            return

        coords = _parsear_coords(coords_str)
        if coords:
            context.user_data['mision_coords_destino'] = coords
            context.user_data['mision_tipo'] = 'despliegue'

            from galaxia import obtener_info_orbita
            info = obtener_info_orbita(coords["galaxia"], coords["sistema"], coords["orbita"], universo_id)
            if info.get("ocupado"):
                context.user_data['mision_destino_id'] = info.get("propietario")

        user_id = (query.from_user.id if query else update.effective_user.id)

        # 🔒 FIX: usar wrapper con firma correcta
        luna = _obtener_luna_segura(user_id, coords, universo_id)
        tiene_luna = luna is not None

        if tiene_luna:
            mensaje = (
                f"🌀 ──────────────── 🌀\n"
                f"🚀 <b>DESPLIEGUE DE FLOTA</b>\n"
                f"🌀 ──────────────── 🌀\n\n"
                f"📍 Destino: {coords_str}\n\n"
                f"Selecciona el tipo de despliegue:\n"
                f"🌀 ──────────────── 🌀"
            )
            keyboard = [
                [InlineKeyboardButton("🚀 Desplegar al planeta", callback_data=f"despliegue_planeta_{coords_str}")],
                [InlineKeyboardButton("🌙 Desplegar a la luna", callback_data=f"despliegue_luna_{coords_str}")],
                [InlineKeyboardButton("◀️ CANCELAR", callback_data="menu_misiones")]
            ]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
        else:
            await manejar_seleccion_naves(update, context)
    except Exception as e:
        logger.error(f"❌ [handlers] Error en _iniciar_desplegar_flota: {e}", exc_info=True)


async def _iniciar_transportar_recursos(update: Update, context: ContextTypes.DEFAULT_TYPE, coords_str: str):
    try:
        query = update.callback_query
        if query:
            await safe_answer(query)
        universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

        if not esta_activo("mision_transporte", universo_id):
            nombre = MODULOS_DISPONIBLES.get("mision_transporte", "TRANSPORTE")
            mensaje = f"🔒 <b>{nombre} DESACTIVADA</b>\n\nLa misión de {nombre} no está disponible en este universo.\n\n🌀 ──────────────── 🌀"
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
            return

        coords = _parsear_coords(coords_str)
        if coords:
            context.user_data['mision_coords_destino'] = coords
            context.user_data['mision_tipo'] = 'transporte'

            from galaxia import obtener_info_orbita
            info = obtener_info_orbita(coords["galaxia"], coords["sistema"], coords["orbita"], universo_id)
            if info.get("ocupado"):
                context.user_data['mision_destino_id'] = info.get("propietario")

        context.user_data['recursos_transporte'] = {'metal': 0, 'cristal': 0, 'deuterio': 0}
        context.user_data['capacidad_neta_transporte'] = 0

        await manejar_seleccion_naves_carga(update, context)
    except Exception as e:
        logger.error(f"❌ [handlers] Error en _iniciar_transportar_recursos: {e}", exc_info=True)


# ============================================================
# SELECTORES DE NAVES, RECURSOS, MISILES, SONDAS
# ============================================================

async def manejar_seleccion_naves(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        if update.callback_query:
            query = update.callback_query
            await safe_answer(query)
            user_id = query.from_user.id
            message = query.message
        else:
            user_id = update.effective_user.id
            message = update.message

        universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

        from flota import obtener_flota, CONFIG_NAVES
        flota = obtener_flota(user_id, universo_id)
        if not isinstance(flota, dict):
            flota = {}
        if not isinstance(CONFIG_NAVES, dict):
            CONFIG_NAVES = {}

        naves_combate = {}
        for nave, cantidad in flota.items():
            if cantidad > 0 and nave in CONFIG_NAVES:
                config = CONFIG_NAVES[nave]
                if isinstance(config, dict) and config.get("ataque", 0) > 0:
                    naves_combate[nave] = cantidad

        if not naves_combate:
            mensaje = (
                "❌ No tienes naves de combate disponibles.\n"
                "Construye naves en el hangar primero."
            )
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
            return

        if 'naves_seleccion' not in context.user_data:
            context.user_data['naves_seleccion'] = {}

        for nave in naves_combate:
            if nave not in context.user_data['naves_seleccion']:
                context.user_data['naves_seleccion'][nave] = 0

        await mostrar_menu_seleccion_naves(update, context, message)

    except Exception as e:
        logger.error(f"❌ [handlers] Error en manejar_seleccion_naves: {e}", exc_info=True)


async def manejar_seleccion_naves_carga(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        if update.callback_query:
            query = update.callback_query
            await safe_answer(query)
            user_id = query.from_user.id
            message = query.message
        else:
            user_id = update.effective_user.id
            message = update.message

        universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

        from flota import obtener_flota, CONFIG_NAVES
        flota = obtener_flota(user_id, universo_id)
        if not isinstance(flota, dict):
            flota = {}
        if not isinstance(CONFIG_NAVES, dict):
            CONFIG_NAVES = {}

        naves_carga = {}
        for nave, cantidad in flota.items():
            if cantidad > 0 and nave in CONFIG_NAVES:
                config = CONFIG_NAVES[nave]
                if isinstance(config, dict) and config.get("capacidad", 0) > 0:
                    naves_carga[nave] = cantidad

        if not naves_carga:
            mensaje = (
                "❌ No tienes naves de carga disponibles.\n"
                "Construye naves de carga en el hangar primero."
            )
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
            return

        if 'naves_seleccion' not in context.user_data:
            context.user_data['naves_seleccion'] = {}

        for nave in naves_carga:
            if nave not in context.user_data['naves_seleccion']:
                context.user_data['naves_seleccion'][nave] = 0

        await mostrar_menu_seleccion_naves(update, context, message)

    except Exception as e:
        logger.error(f"❌ [handlers] Error en manejar_seleccion_naves_carga: {e}", exc_info=True)


async def mostrar_menu_seleccion_naves(update: Update, context: ContextTypes.DEFAULT_TYPE, message):
    try:
        if update.callback_query:
            user_id = update.callback_query.from_user.id
        else:
            user_id = update.effective_user.id

        universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

        from flota import obtener_flota, CONFIG_NAVES
        flota = obtener_flota(user_id, universo_id)
        if not isinstance(flota, dict):
            flota = {}
        if not isinstance(CONFIG_NAVES, dict):
            CONFIG_NAVES = {}

        naves_disponibles = {}
        for nave, cantidad in flota.items():
            if cantidad > 0 and nave in CONFIG_NAVES:
                naves_disponibles[nave] = cantidad

        seleccion = context.user_data.get('naves_seleccion', {})
        if not isinstance(seleccion, dict):
            seleccion = {}
        tipo_mision = context.user_data.get('mision_tipo', 'ataque')

        if tipo_mision == 'transporte':
            titulo = "📦 SELECCIONAR NAVES DE CARGA"
            subtitulo = "Selecciona las naves de carga para el transporte."
            boton_confirmar = "✅ CONTINUAR CON RECURSOS"
            callback_confirmar = "nav_confirmar_transporte"
        elif tipo_mision == 'despliegue':
            titulo = "🚀 SELECCIONAR NAVES PARA DESPLIEGUE"
            subtitulo = "Selecciona las naves a desplegar."
            boton_confirmar = "✅ CONFIRMAR MISIÓN"
            callback_confirmar = "nav_confirmar"
        elif tipo_mision == 'expedicion':
            titulo = "🛰️ SELECCIONAR NAVES PARA EXPEDICIÓN"
            subtitulo = "Selecciona las naves para la expedición."
            boton_confirmar = "✅ CONFIRMAR MISIÓN"
            callback_confirmar = "nav_confirmar"
        else:
            titulo = "⚔️ SELECCIONAR NAVES DE COMBATE"
            subtitulo = "Selecciona las naves para el ataque."
            boton_confirmar = "✅ CONFIRMAR MISIÓN"
            callback_confirmar = "nav_confirmar"

        coords_destino = context.user_data.get('mision_coords_destino')
        destino_str = f"{coords_destino['galaxia']}:{coords_destino['sistema']}:{coords_destino['orbita']}" if coords_destino else "Desconocido"
        defensor_id = context.user_data.get('mision_destino_id')
        defensor_nombre = obtener_username(defensor_id) if defensor_id else "Desconocido"

        capacidad_total = _calcular_capacidad_total(seleccion, universo_id)
        consumo_estimado = 0
        tiempo_estimado = 0
        capacidad_neta = capacidad_total

        if coords_destino and sum(seleccion.values()) > 0:
            try:
                from galaxia import obtener_planeta_principal, calcular_distancia
                from .calculos import calcular_tiempo_vuelo
                from razas_facciones import obtener_factor_velocidad

                origen = obtener_planeta_principal(user_id, universo_id)
                if origen:
                    coords_origen = origen.get("coordenadas")
                    if coords_origen:
                        distancia = calcular_distancia(coords_origen, coords_destino)
                        factor_velocidad = obtener_factor_velocidad(user_id, universo_id)

                        multiplicador = 1.5 if tipo_mision == 'transporte' else 1.0
                        consumo_estimado = _calcular_consumo_para_naves(seleccion, distancia, universo_id, multiplicador)
                        capacidad_neta = max(0, capacidad_total - consumo_estimado)
                        tiempo_estimado = calcular_tiempo_vuelo(distancia, factor_velocidad)
            except Exception as e:
                logger.debug(f"⚠️ [handlers] Error calculando consumo/tiempo: {e}")

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"{titulo}\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"📍 Destino: {destino_str}\n"
            f"👤 Propietario: {defensor_nombre}\n"
            f"🛸 Tipo: {tipo_mision.upper()}\n\n"
            f"{subtitulo}\n\n"
        )

        keyboard = []
        for nave, max_cant in naves_disponibles.items():
            config = CONFIG_NAVES.get(nave, {})
            if not isinstance(config, dict):
                config = {}
            icono = config.get("icono", "🚀")
            nombre = config.get("nombre", nave)
            cant_sel = seleccion.get(nave, 0)
            restante = max_cant - cant_sel
            capacidad_nave = config.get("capacidad", 0)

            capacidad_texto = f" ({capacidad_nave} cap)" if capacidad_nave > 0 else ""
            mensaje += f"{icono} <b>{nombre}</b>{capacidad_texto} | Seleccionadas: <b>{cant_sel}</b> / {max_cant}\n"

            fila = []
            fila.append(InlineKeyboardButton(icono, callback_data="nav_noop"))

            if cant_sel == 0:
                p50 = _redondear_a_5(max_cant * 0.5)
                p80 = _redondear_a_5(max_cant * 0.8)
                if p50 > 0:
                    fila.append(InlineKeyboardButton(f"+{p50}", callback_data=f"nav_sel2:{nave}:+{p50}"))
                if p80 > 0 and p80 != p50:
                    fila.append(InlineKeyboardButton(f"+{p80}", callback_data=f"nav_sel2:{nave}:+{p80}"))
                if restante > 0:
                    fila.append(InlineKeyboardButton("MAX", callback_data=f"nav_sel2:{nave}:+{restante}"))
            else:
                p10 = _redondear_a_5(max_cant * 0.1)
                p50 = _redondear_a_5(max_cant * 0.5)
                p80 = _redondear_a_5(max_cant * 0.8)

                resta10 = min(cant_sel, p10)
                resta50 = min(cant_sel, p50)
                if resta10 > 0:
                    fila.append(InlineKeyboardButton(f"-{resta10}", callback_data=f"nav_sel2:{nave}:-{resta10}"))
                if resta50 > 0 and resta50 != resta10:
                    fila.append(InlineKeyboardButton(f"-{resta50}", callback_data=f"nav_sel2:{nave}:-{resta50}"))

                suma50 = min(restante, p50)
                suma80 = min(restante, p80)
                if suma50 > 0:
                    fila.append(InlineKeyboardButton(f"+{suma50}", callback_data=f"nav_sel2:{nave}:+{suma50}"))
                if suma80 > 0 and suma80 != suma50:
                    fila.append(InlineKeyboardButton(f"+{suma80}", callback_data=f"nav_sel2:{nave}:+{suma80}"))
                if restante > 0:
                    fila.append(InlineKeyboardButton("MAX", callback_data=f"nav_sel2:{nave}:+{restante}"))

            keyboard.append(fila)

        total_naves_sel = sum(seleccion.values())
        mensaje += f"\n📊 <b>Total naves seleccionadas:</b> {total_naves_sel}"
        mensaje += f"\n📦 <b>Capacidad de carga total:</b> {abreviar_numero(capacidad_total)}"
        if consumo_estimado > 0:
            mensaje += f"\n🧪 <b>Consumo de deuterio:</b> {abreviar_numero(consumo_estimado)}"
            mensaje += f"\n📦 <b>Capacidad neta disponible:</b> {abreviar_numero(capacidad_neta)}"
            if tipo_mision == 'transporte' and capacidad_neta < 0:
                mensaje += f"\n⚠️ <b>¡ATENCIÓN!</b> El consumo supera la capacidad total. Necesitas más naves de carga."

        if tiempo_estimado > 0:
            mensaje += f"\n⏱️ <b>Tiempo de viaje:</b> {formatear_tiempo_corto(tiempo_estimado)}"

        mensaje += f"\n\n🌀 ──────────────── 🌀"

        keyboard.append([
            InlineKeyboardButton(boton_confirmar, callback_data=callback_confirmar),
            InlineKeyboardButton("❌ CANCELAR", callback_data="menu_misiones")
        ])

        reply_markup = InlineKeyboardMarkup(keyboard)

        if update.callback_query:
            await enviar_menu_con_foto(update, mensaje, reply_markup, "HTML", IMAGEN_MISIONES)
        else:
            await message.reply_text(text=mensaje, reply_markup=reply_markup, parse_mode="HTML")

    except Exception as e:
        logger.error(f"❌ [handlers] Error en mostrar_menu_seleccion_naves: {e}", exc_info=True)


async def manejar_ajuste_naves(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        query = update.callback_query
        if not query:
            return
        await safe_answer(query)

        data = query.data
        logger.info(f"🔧 Ajuste de naves: {data}")

        partes = data.split(':')
        if len(partes) != 3:
            await safe_answer(query, "❌ Datos inválidos.", show_alert=True)
            return

        nave = partes[1]
        try:
            cambio = int(partes[2])
        except ValueError:
            await safe_answer(query, "❌ Cantidad inválida.", show_alert=True)
            return

        user_id = query.from_user.id
        universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

        from flota import obtener_flota, CONFIG_NAVES
        flota = obtener_flota(user_id, universo_id)
        if not isinstance(flota, dict):
            flota = {}

        if nave not in flota or flota[nave] <= 0:
            await safe_answer(query, "❌ No tienes esta nave disponible.", show_alert=True)
            return

        if not isinstance(CONFIG_NAVES, dict) or nave not in CONFIG_NAVES:
            await safe_answer(query, "❌ Nave no reconocida.", show_alert=True)
            return

        seleccion = context.user_data.get('naves_seleccion', {})
        if not isinstance(seleccion, dict):
            seleccion = {}
        actual = seleccion.get(nave, 0)
        max_cant = flota[nave]

        nuevo = actual + cambio
        if nuevo < 0:
            nuevo = 0
        if nuevo > max_cant:
            nuevo = max_cant

        seleccion[nave] = nuevo
        context.user_data['naves_seleccion'] = seleccion

        await mostrar_menu_seleccion_naves(update, context, query.message)

    except Exception as e:
        logger.error(f"❌ [handlers] Error en manejar_ajuste_naves: {e}", exc_info=True)


async def confirmar_mision(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        query = update.callback_query
        if not query:
            return
        await safe_answer(query)

        user_id = query.from_user.id
        universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

        seleccion = context.user_data.get('naves_seleccion', {})
        if not isinstance(seleccion, dict):
            seleccion = {}
        naves_enviadas = {nave: cant for nave, cant in seleccion.items() if cant > 0}

        if not naves_enviadas:
            mensaje = "❌ No has seleccionado ninguna nave."
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
            return

        tipo_mision = context.user_data.get('mision_tipo', 'ataque')
        coords_destino = context.user_data.get('mision_coords_destino')
        defensor_id = context.user_data.get('mision_destino_id')

        if not coords_destino:
            mensaje = "❌ Error: no se encontraron coordenadas de destino."
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
            return

        if tipo_mision == 'transporte':
            from galaxia import obtener_planeta_principal, calcular_distancia
            origen = obtener_planeta_principal(user_id, universo_id)
            if not origen:
                mensaje = "❌ No tienes planeta principal."
                keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
                await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
                return
            coords_origen = origen.get("coordenadas")
            distancia = calcular_distancia(coords_origen, coords_destino)
            consumo = _calcular_consumo_para_naves(naves_enviadas, distancia, universo_id, 1.5)
            capacidad_total = _calcular_capacidad_total(naves_enviadas, universo_id)
            capacidad_neta = max(0, capacidad_total - consumo)
            if capacidad_neta <= 0:
                mensaje = (
                    f"❌ No hay capacidad neta disponible para transportar recursos.\n"
                    f"Capacidad total: {abreviar_numero(capacidad_total)}\n"
                    f"Consumo deuterio: {abreviar_numero(consumo)}\n"
                    f"Necesitas más naves de carga."
                )
                keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
                await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
                return
            context.user_data['naves_seleccion'] = seleccion
            await mostrar_selector_recursos_con_capacidad(update, context, capacidad_neta)
            return

        await _ejecutar_mision_normal(update, context, naves_enviadas, coords_destino, defensor_id, tipo_mision)

    except Exception as e:
        logger.error(f"❌ [handlers] Error en confirmar_mision: {e}", exc_info=True)


async def confirmar_transporte_redirigir(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await confirmar_mision(update, context)


async def mostrar_selector_recursos_con_capacidad(update: Update, context: ContextTypes.DEFAULT_TYPE, capacidad_neta: int):
    try:
        query = update.callback_query
        if query:
            await safe_answer(query)
            message = query.message
        else:
            message = update.message

        recursos_sel = context.user_data.get('recursos_transporte', {'metal': 0, 'cristal': 0, 'deuterio': 0})
        if not isinstance(recursos_sel, dict):
            recursos_sel = {'metal': 0, 'cristal': 0, 'deuterio': 0}
        for k in ['metal', 'cristal', 'deuterio']:
            if k not in recursos_sel:
                recursos_sel[k] = 0

        suma_actual = sum(recursos_sel.values())
        espacio_restante = max(0, capacidad_neta - suma_actual)

        user_id = (query.from_user.id if query else update.effective_user.id)
        universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

        from recursos import obtener_recursos_usuario
        recursos_disp = obtener_recursos_usuario(user_id, universo_id)
        if not isinstance(recursos_disp, dict):
            recursos_disp = {}

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"📦 <b>SELECCIÓN DE RECURSOS PARA TRANSPORTE</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"📦 Capacidad neta disponible: <b>{abreviar_numero(capacidad_neta)}</b>\n"
            f"📦 Espacio restante: <b>{abreviar_numero(espacio_restante)}</b>\n\n"
            f"Selecciona las cantidades de cada recurso (usa los botones + y -):\n\n"
            f"🔩 <b>Metal</b>: {abreviar_numero(recursos_sel['metal'])} / {abreviar_numero(recursos_disp.get('metal', 0))} disponibles\n"
            f"💎 <b>Cristal</b>: {abreviar_numero(recursos_sel['cristal'])} / {abreviar_numero(recursos_disp.get('cristal', 0))} disponibles\n"
            f"🧪 <b>Deuterio</b>: {abreviar_numero(recursos_sel['deuterio'])} / {abreviar_numero(recursos_disp.get('deuterio', 0))} disponibles\n\n"
            f"<i>Puedes ajustar cada recurso individualmente.</i>\n"
            f"<b>Total a transportar: {abreviar_numero(suma_actual)}</b>\n\n"
            f"🌀 ──────────────── 🌀"
        )

        keyboard = []

        for recurso, icono in [("metal", "🔩"), ("cristal", "💎"), ("deuterio", "🧪")]:
            fila = [InlineKeyboardButton(icono, callback_data="rec_noop")]
            if recursos_sel[recurso] > 0:
                fila.append(InlineKeyboardButton("-10%", callback_data=f"rec_ajuste:{recurso}:-10"))
                fila.append(InlineKeyboardButton("-50%", callback_data=f"rec_ajuste:{recurso}:-50"))
            if espacio_restante > 0 and recursos_sel[recurso] < recursos_disp.get(recurso, 0):
                fila.append(InlineKeyboardButton("+10%", callback_data=f"rec_ajuste:{recurso}:+10"))
                fila.append(InlineKeyboardButton("+50%", callback_data=f"rec_ajuste:{recurso}:+50"))
                fila.append(InlineKeyboardButton("MAX", callback_data=f"rec_ajuste:{recurso}:max"))
            keyboard.append(fila)

        keyboard.append([
            InlineKeyboardButton("✅ CONFIRMAR TRANSPORTE", callback_data="rec_confirmar"),
            InlineKeyboardButton("❌ CANCELAR", callback_data="menu_misiones")
        ])

        reply_markup = InlineKeyboardMarkup(keyboard)

        if query:
            await enviar_menu_con_foto(update, mensaje, reply_markup, "HTML", IMAGEN_MISIONES)
        else:
            await message.reply_text(text=mensaje, reply_markup=reply_markup, parse_mode="HTML")

        context.user_data['capacidad_neta_transporte'] = capacidad_neta
        return ESTADO_SELECCION_RECURSOS_MEZCLA

    except Exception as e:
        logger.error(f"❌ [handlers] Error en mostrar_selector_recursos_con_capacidad: {e}", exc_info=True)
        return ConversationHandler.END


async def manejar_ajuste_recursos_transporte(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        query = update.callback_query
        if not query:
            return
        await safe_answer(query)

        data = query.data
        partes = data.split(':')
        if len(partes) != 3:
            await safe_answer(query, "❌ Datos inválidos.", show_alert=True)
            return

        recurso = partes[1]
        operacion = partes[2]

        recursos_sel = context.user_data.get('recursos_transporte', {'metal': 0, 'cristal': 0, 'deuterio': 0})
        if not isinstance(recursos_sel, dict):
            recursos_sel = {'metal': 0, 'cristal': 0, 'deuterio': 0}
        capacidad_neta = context.user_data.get('capacidad_neta_transporte', 0)
        suma_actual = sum(recursos_sel.values())
        espacio_restante = capacidad_neta - suma_actual

        user_id = query.from_user.id
        universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

        from recursos import obtener_recursos_usuario
        recursos_disp = obtener_recursos_usuario(user_id, universo_id)
        if not isinstance(recursos_disp, dict):
            recursos_disp = {}

        if operacion.startswith('+'):
            if espacio_restante <= 0:
                await safe_answer(query, "❌ No hay espacio restante.", show_alert=True)
                return
            if recursos_sel[recurso] >= recursos_disp.get(recurso, 0):
                await safe_answer(query, "❌ No tienes suficiente de ese recurso.", show_alert=True)
                return

            if operacion == '+10':
                incremento = max(1, int(recursos_disp.get(recurso, 0) * 0.1))
            elif operacion == '+50':
                incremento = max(1, int(recursos_disp.get(recurso, 0) * 0.5))
            elif operacion == 'max':
                incremento = min(recursos_disp.get(recurso, 0) - recursos_sel[recurso], espacio_restante)
            else:
                incremento = 0

            if incremento <= 0:
                await safe_answer(query, "❌ No se puede aumentar más.", show_alert=True)
                return

            if incremento > espacio_restante:
                incremento = espacio_restante
            if incremento > recursos_disp.get(recurso, 0) - recursos_sel[recurso]:
                incremento = recursos_disp.get(recurso, 0) - recursos_sel[recurso]

            if incremento <= 0:
                await safe_answer(query, "❌ No se puede aumentar más.", show_alert=True)
                return

            recursos_sel[recurso] += incremento

        elif operacion.startswith('-'):
            if recursos_sel[recurso] <= 0:
                await safe_answer(query, "❌ No hay cantidad para reducir.", show_alert=True)
                return
            if operacion == '-10':
                decremento = max(1, int(recursos_sel[recurso] * 0.1))
            elif operacion == '-50':
                decremento = max(1, int(recursos_sel[recurso] * 0.5))
            else:
                decremento = 0
            if decremento <= 0:
                decremento = 1
            if decremento > recursos_sel[recurso]:
                decremento = recursos_sel[recurso]
            recursos_sel[recurso] -= decremento

        else:
            await safe_answer(query, "❌ Operación inválida.", show_alert=True)
            return

        context.user_data['recursos_transporte'] = recursos_sel

        nueva_suma = sum(recursos_sel.values())
        if nueva_suma > capacidad_neta:
            factor = capacidad_neta / nueva_suma if nueva_suma > 0 else 0
            for key in recursos_sel:
                recursos_sel[key] = int(recursos_sel[key] * factor)
            context.user_data['recursos_transporte'] = recursos_sel

        await mostrar_selector_recursos_con_capacidad(update, context, capacidad_neta)

    except Exception as e:
        logger.error(f"❌ [handlers] Error en manejar_ajuste_recursos_transporte: {e}", exc_info=True)


async def confirmar_recursos_transporte(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        query = update.callback_query
        if not query:
            return
        await safe_answer(query)

        recursos_sel = context.user_data.get('recursos_transporte', {'metal': 0, 'cristal': 0, 'deuterio': 0})
        if not isinstance(recursos_sel, dict):
            recursos_sel = {'metal': 0, 'cristal': 0, 'deuterio': 0}

        if sum(recursos_sel.values()) == 0:
            mensaje = "❌ No has seleccionado ningún recurso para transportar."
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
            return

        user_id = query.from_user.id
        universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
        coords_destino = context.user_data.get('mision_coords_destino')
        defensor_id = context.user_data.get('mision_destino_id')
        naves_enviadas = {nave: cant for nave, cant in context.user_data.get('naves_seleccion', {}).items() if cant > 0}

        if not naves_enviadas:
            mensaje = "❌ No se seleccionaron naves de carga."
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
            return

        await _ejecutar_transporte(update, context, naves_enviadas, coords_destino, defensor_id, recursos_sel)

    except Exception as e:
        logger.error(f"❌ [handlers] Error en confirmar_recursos_transporte: {e}", exc_info=True)


# ============================================================
# EJECUCIÓN DE MISIONES
# ============================================================

async def _ejecutar_despliegue_defensivo(update, context, naves_enviadas, coords_destino, defensor_id, tiempo_estacionamiento):
    try:
        query = update.callback_query
        user_id = query.from_user.id if query else update.effective_user.id
        universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

        from galaxia import obtener_planeta_principal, calcular_distancia
        from razas_facciones import obtener_factor_velocidad
        from .calculos import calcular_tiempo_vuelo, calcular_tiempo_vuelta, calcular_consumo_deuterio
        from recursos import obtener_recursos_usuario, guardar_recursos_usuario
        from flota import obtener_flota, guardar_flota
        from .modelos import Mision, TipoMision, EstadoMision, FaseMision, Coordenadas, Flota
        from .base_datos import guardar_mision
        import time, random

        origen = obtener_planeta_principal(user_id, universo_id)
        if not origen:
            mensaje = "❌ No tienes planeta principal."
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
            return
        coords_origen = origen.get("coordenadas")

        distancia = calcular_distancia(coords_origen, coords_destino)
        factor_velocidad = obtener_factor_velocidad(user_id, universo_id)

        tiempo_ida = calcular_tiempo_vuelo(distancia, factor_velocidad)
        tiempo_vuelta = calcular_tiempo_vuelta(tiempo_ida)
        consumo_deuterio = calcular_consumo_deuterio(distancia, naves_enviadas)

        recursos = obtener_recursos_usuario(user_id, universo_id)
        if recursos.get("deuterio", 0) < consumo_deuterio:
            mensaje = (
                f"❌ No tienes suficiente deuterio.\n"
                f"Necesitas: {abreviar_numero(consumo_deuterio)}\n"
                f"Tienes: {abreviar_numero(recursos.get('deuterio', 0))}"
            )
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
            return

        recursos["deuterio"] = recursos.get("deuterio", 0) - consumo_deuterio
        guardar_recursos_usuario(user_id, recursos, universo_id)

        flota = obtener_flota(user_id, universo_id)
        for nave, cantidad in naves_enviadas.items():
            flota[nave] = max(0, flota.get(nave, 0) - cantidad)
            if flota[nave] == 0:
                flota.pop(nave, None)
        guardar_flota(user_id, flota, universo_id)

        mision_id = f"mision_{int(time.time())}_{random.randint(1000, 9999)}"
        ahora = datetime.now()
        fin_ida = ahora + timedelta(seconds=tiempo_ida)
        fin_vuelta = fin_ida + timedelta(seconds=tiempo_vuelta)

        origen_coords_obj = Coordenadas.from_dict(coords_origen)
        destino_coords_obj = Coordenadas.from_dict(coords_destino)
        flota_obj = Flota.from_dict(naves_enviadas)

        mision = Mision(
            id=mision_id,
            tipo=TipoMision.DESPLIEGUE_DEFENSIVO,
            atacante=user_id,
            defensor=defensor_id,
            origen_coords=origen_coords_obj,
            destino_coords=destino_coords_obj,
            naves=flota_obj,
            distancia=distancia,
            tiempo_ida=tiempo_ida,
            tiempo_vuelta=tiempo_vuelta,
            inicio=ahora,
            fin_ida=fin_ida,
            fin_vuelta=fin_vuelta,
            fase=FaseMision.IDA,
            estado=EstadoMision.EN_VUELO,
            deuterio_consumido=consumo_deuterio,
            es_retirada=False,
            tiempo_estacionamiento=tiempo_estacionamiento,
        )

        guardar_mision(mision_id, mision.to_dict(), universo_id)

        try:
            atacante_nombre = obtener_username(user_id)
            from flota import CONFIG_NAVES
            naves_texto = "\n".join(
                [f"   {CONFIG_NAVES.get(n, {}).get('icono', '🚀')} {CONFIG_NAVES.get(n, {}).get('nombre', n)}: {c}"
                 for n, c in naves_enviadas.items()]
            )
            await context.bot.send_message(
                chat_id=defensor_id,
                text=(
                    f"🛡️ <b>¡RECIBIRÁS DEFENSAS DE @{atacante_nombre}!</b>\n\n"
                    f"📍 Destino: {coords_destino['galaxia']}:{coords_destino['sistema']}:{coords_destino['orbita']}\n"
                    f"🚀 Naves enviadas:\n{naves_texto}\n"
                    f"⏱️ Tiempo de llegada: ~{formatear_tiempo_corto(tiempo_ida)}\n"
                    f"⏱️ Estacionamiento: {tiempo_estacionamiento // 3600}h\n\n"
                    f"<i>Estas naves defenderán tu planeta durante ese tiempo.</i>"
                ),
                parse_mode="HTML",
            )
        except Exception as e:
            logger.error(f"⚠️ [handlers] Error notificando aliado: {e}")

        # Limpiar contexto
        for key in ['naves_seleccion', 'mision_coords_destino', 'mision_destino_id',
                    'mision_tipo', 'tiempo_estacionamiento']:
            context.user_data.pop(key, None)

        horas = tiempo_estacionamiento // 3600
        tiempo_texto = f"{horas}h"

        mensaje = (
            f"✅ <b>DESPLIEGUE DEFENSIVO ENVIADO</b>\n\n"
            f"🎯 Destino: {coords_destino['galaxia']}:{coords_destino['sistema']}:{coords_destino['orbita']}\n"
            f"👤 Defensor: {obtener_username(defensor_id)}\n"
            f"🚀 Naves enviadas:\n"
        )
        for nave, cantidad in naves_enviadas.items():
            from flota import CONFIG_NAVES
            config = CONFIG_NAVES.get(nave, {})
            icono = config.get("icono", "🚀")
            nombre = config.get("nombre", nave)
            mensaje += f"   {icono} {nombre}: {cantidad}\n"

        mensaje += (
            f"\n⏱️ Tiempo de viaje: {formatear_tiempo_corto(tiempo_ida)}\n"
            f"🧪 Deuterio gastado: {abreviar_numero(consumo_deuterio)}\n"
            f"⏱️ Estacionamiento: {tiempo_texto}\n\n"
            f"Las naves regresarán automáticamente después del estacionamiento."
        )

        keyboard = [
            [InlineKeyboardButton("📋 VER MIS FLOTAS EN VUELO", callback_data="mision_ver")],
            [InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")],
        ]
        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)

    except Exception as e:
        logger.error(f"❌ [handlers] Error en _ejecutar_despliegue_defensivo: {e}", exc_info=True)


async def _ejecutar_transporte(update, context, naves_enviadas, coords_destino, defensor_id, recursos_sel):
    try:
        query = update.callback_query
        user_id = query.from_user.id if query else update.effective_user.id
        universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

        from galaxia import obtener_planeta_principal, calcular_distancia
        from razas_facciones import obtener_factor_velocidad
        from .calculos import calcular_tiempo_vuelo, calcular_tiempo_vuelta
        from recursos import obtener_recursos_usuario, guardar_recursos_usuario
        from flota import obtener_flota, guardar_flota
        from .modelos import Mision, TipoMision, EstadoMision, FaseMision, Coordenadas, Flota
        from .base_datos import guardar_mision
        import time, random

        recursos_disp = obtener_recursos_usuario(user_id, universo_id)
        if not isinstance(recursos_disp, dict):
            recursos_disp = {}

        for recurso, cantidad in recursos_sel.items():
            if cantidad > recursos_disp.get(recurso, 0):
                mensaje = (
                    f"❌ No tienes suficiente {recurso.upper()}.\n"
                    f"Necesitas: {abreviar_numero(cantidad)}\n"
                    f"Tienes: {abreviar_numero(recursos_disp.get(recurso, 0))}"
                )
                keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
                await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
                return

        for recurso, cantidad in recursos_sel.items():
            recursos_disp[recurso] = recursos_disp.get(recurso, 0) - cantidad
        guardar_recursos_usuario(user_id, recursos_disp, universo_id)

        origen = obtener_planeta_principal(user_id, universo_id)
        if not origen:
            # Reembolsar recursos
            for recurso, cantidad in recursos_sel.items():
                recursos_disp[recurso] = recursos_disp.get(recurso, 0) + cantidad
            guardar_recursos_usuario(user_id, recursos_disp, universo_id)

            mensaje = "❌ No tienes planeta principal."
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
            return
        coords_origen = origen.get("coordenadas")

        distancia = calcular_distancia(coords_origen, coords_destino)
        factor_velocidad = obtener_factor_velocidad(user_id, universo_id)

        tiempo_ida = calcular_tiempo_vuelo(distancia, factor_velocidad)
        tiempo_vuelta = calcular_tiempo_vuelta(tiempo_ida)
        multiplicador = 1.5
        consumo_deuterio = _calcular_consumo_para_naves(naves_enviadas, distancia, universo_id, multiplicador)

        if recursos_disp.get("deuterio", 0) < consumo_deuterio:
            for recurso, cantidad in recursos_sel.items():
                recursos_disp[recurso] = recursos_disp.get(recurso, 0) + cantidad
            guardar_recursos_usuario(user_id, recursos_disp, universo_id)

            mensaje = (
                f"❌ No tienes suficiente deuterio para el viaje.\n"
                f"Necesitas: {abreviar_numero(consumo_deuterio)}\n"
                f"Tienes: {abreviar_numero(recursos_disp.get('deuterio', 0))}"
            )
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
            return

        recursos_disp["deuterio"] = recursos_disp.get("deuterio", 0) - consumo_deuterio
        guardar_recursos_usuario(user_id, recursos_disp, universo_id)

        flota = obtener_flota(user_id, universo_id)
        for nave, cantidad in naves_enviadas.items():
            flota[nave] = max(0, flota.get(nave, 0) - cantidad)
            if flota[nave] == 0:
                flota.pop(nave, None)
        guardar_flota(user_id, flota, universo_id)

        mision_id = f"mision_{int(time.time())}_{random.randint(1000, 9999)}"
        ahora = datetime.now()
        fin_ida = ahora + timedelta(seconds=tiempo_ida)
        fin_vuelta = fin_ida + timedelta(seconds=tiempo_vuelta)

        origen_coords_obj = Coordenadas.from_dict(coords_origen)
        destino_coords_obj = Coordenadas.from_dict(coords_destino)
        flota_obj = Flota.from_dict(naves_enviadas)

        mision = Mision(
            id=mision_id,
            tipo=TipoMision.TRANSPORTE,
            atacante=user_id,
            defensor=defensor_id,
            origen_coords=origen_coords_obj,
            destino_coords=destino_coords_obj,
            naves=flota_obj,
            distancia=distancia,
            tiempo_ida=tiempo_ida,
            tiempo_vuelta=tiempo_vuelta,
            inicio=ahora,
            fin_ida=fin_ida,
            fin_vuelta=fin_vuelta,
            fase=FaseMision.IDA,
            estado=EstadoMision.EN_VUELO,
            deuterio_consumido=consumo_deuterio,
            es_retirada=False,
            recursos_transportados=recursos_sel,
        )

        guardar_mision(mision_id, mision.to_dict(), universo_id)

        try:
            atacante_nombre = obtener_username(user_id)
            recursos_texto = (
                f"   🔩 Metal: {abreviar_numero(recursos_sel.get('metal', 0))}\n"
                f"   💎 Cristal: {abreviar_numero(recursos_sel.get('cristal', 0))}\n"
                f"   🧪 Deuterio: {abreviar_numero(recursos_sel.get('deuterio', 0))}"
            )
            await context.bot.send_message(
                chat_id=defensor_id,
                text=(
                    f"📦 <b>¡TRANSPORTE DE RECURSOS EN CAMINO!</b>\n\n"
                    f"👤 Remitente: @{atacante_nombre}\n"
                    f"📍 Origen: {coords_origen['galaxia']}:{coords_origen['sistema']}:{coords_origen['orbita']}\n"
                    f"🎯 Destino: {coords_destino['galaxia']}:{coords_destino['sistema']}:{coords_destino['orbita']}\n"
                    f"📦 Recursos transportados:\n{recursos_texto}\n"
                    f"⏱️ Tiempo de llegada: ~{formatear_tiempo_corto(tiempo_ida)}\n\n"
                    f"<i>Recibirás los recursos cuando la flota llegue a destino.</i>"
                ),
                parse_mode="HTML",
            )
        except Exception as e:
            logger.error(f"⚠️ [handlers] Error notificando receptor de transporte: {e}")

        mensaje = (
            f"✅ <b>TRANSPORTE ENVIADO</b>\n\n"
            f"🎯 Destino: {coords_destino['galaxia']}:{coords_destino['sistema']}:{coords_destino['orbita']}\n"
            f"👤 Receptor: {obtener_username(defensor_id)}\n"
            f"🚀 Naves enviadas:\n"
        )
        for nave, cantidad in naves_enviadas.items():
            from flota import CONFIG_NAVES
            config = CONFIG_NAVES.get(nave, {})
            icono = config.get("icono", "🚀")
            nombre = config.get("nombre", nave)
            mensaje += f"   {icono} {nombre}: {cantidad}\n"

        mensaje += (
            f"\n📦 Recursos transportados:\n"
            f"   🔩 Metal: {abreviar_numero(recursos_sel.get('metal', 0))}\n"
            f"   💎 Cristal: {abreviar_numero(recursos_sel.get('cristal', 0))}\n"
            f"   🧪 Deuterio: {abreviar_numero(recursos_sel.get('deuterio', 0))}\n"
            f"\n⏱️ Tiempo de viaje: {formatear_tiempo_corto(tiempo_ida)}\n"
            f"🧪 Deuterio gastado: {abreviar_numero(consumo_deuterio)}\n\n"
            f"Recibirás confirmación cuando los recursos sean entregados."
        )

        keyboard = [
            [InlineKeyboardButton("📋 VER MIS FLOTAS EN VUELO", callback_data="mision_ver")],
            [InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")],
        ]

        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)

        for key in ['naves_seleccion', 'recursos_transporte', 'capacidad_neta_transporte',
                    'mision_coords_destino', 'mision_destino_id', 'mision_tipo']:
            context.user_data.pop(key, None)

    except Exception as e:
        logger.error(f"❌ [handlers] Error en _ejecutar_transporte: {e}", exc_info=True)


async def _ejecutar_mision_normal(update, context, naves_enviadas, coords_destino, defensor_id, tipo_mision):
    try:
        query = update.callback_query
        user_id = query.from_user.id if query else update.effective_user.id
        universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

        from galaxia import obtener_planeta_principal, calcular_distancia
        from razas_facciones import obtener_factor_velocidad
        from .calculos import calcular_tiempo_vuelo, calcular_tiempo_vuelta, calcular_consumo_deuterio
        from recursos import obtener_recursos_usuario, guardar_recursos_usuario
        from flota import obtener_flota, guardar_flota
        from .modelos import Mision, TipoMision, EstadoMision, FaseMision, Coordenadas, Flota
        from .base_datos import guardar_mision
        import time, random

        origen = obtener_planeta_principal(user_id, universo_id)
        if not origen:
            mensaje = "❌ No tienes planeta principal."
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
            return
        coords_origen = origen.get("coordenadas")

        distancia = calcular_distancia(coords_origen, coords_destino)
        factor_velocidad = obtener_factor_velocidad(user_id, universo_id)

        tiempo_ida = calcular_tiempo_vuelo(distancia, factor_velocidad)
        tiempo_vuelta = calcular_tiempo_vuelta(tiempo_ida)

        multiplicador = 1.0
        if tipo_mision == 'transporte':
            multiplicador = 1.5
        elif tipo_mision == 'despliegue':
            multiplicador = 1.0

        consumo_deuterio = int(calcular_consumo_deuterio(distancia, naves_enviadas) * multiplicador)

        recursos = obtener_recursos_usuario(user_id, universo_id)
        if not isinstance(recursos, dict):
            recursos = {}
        if recursos.get("deuterio", 0) < consumo_deuterio:
            mensaje = (
                f"❌ No tienes suficiente deuterio.\n"
                f"Necesitas: {abreviar_numero(consumo_deuterio)}\n"
                f"Tienes: {abreviar_numero(recursos.get('deuterio', 0))}"
            )
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
            return

        recursos["deuterio"] = recursos.get("deuterio", 0) - consumo_deuterio
        guardar_recursos_usuario(user_id, recursos, universo_id)

        flota = obtener_flota(user_id, universo_id)
        if not isinstance(flota, dict):
            flota = {}
        for nave, cantidad in naves_enviadas.items():
            flota[nave] = max(0, flota.get(nave, 0) - cantidad)
            if flota[nave] == 0:
                flota.pop(nave, None)
        guardar_flota(user_id, flota, universo_id)

        tipo_map = {
            'ataque': TipoMision.ATAQUE,
            'expedicion': TipoMision.EXPEDICION,
            'despliegue': TipoMision.DESPLIEGUE,
        }
        mision_tipo = tipo_map.get(tipo_mision, TipoMision.ATAQUE)

        mision_id = f"mision_{int(time.time())}_{random.randint(1000, 9999)}"
        ahora = datetime.now()
        fin_ida = ahora + timedelta(seconds=tiempo_ida)
        fin_vuelta = fin_ida + timedelta(seconds=tiempo_vuelta)

        origen_coords_obj = Coordenadas.from_dict(coords_origen)
        destino_coords_obj = Coordenadas.from_dict(coords_destino)
        flota_obj = Flota.from_dict(naves_enviadas)

        mision = Mision(
            id=mision_id,
            tipo=mision_tipo,
            atacante=user_id,
            defensor=defensor_id,
            origen_coords=origen_coords_obj,
            destino_coords=destino_coords_obj,
            naves=flota_obj,
            distancia=distancia,
            tiempo_ida=tiempo_ida,
            tiempo_vuelta=tiempo_vuelta,
            inicio=ahora,
            fin_ida=fin_ida,
            fin_vuelta=fin_vuelta,
            fase=FaseMision.IDA,
            estado=EstadoMision.EN_VUELO,
            deuterio_consumido=consumo_deuterio,
            es_retirada=False,
        )

        guardar_mision(mision_id, mision.to_dict(), universo_id)

        if MISIONES_DIARIAS_DISPONIBLE:
            try:
                if tipo_mision == 'expedicion':
                    actualizar_progreso_por_accion(user_id, "expediciones_enviadas", 1, universo_id)
                elif tipo_mision == 'ataque':
                    actualizar_progreso_por_accion(user_id, "ataques_naves_realizados", 1, universo_id)
            except Exception as e:
                logger.error(f"❌ [handlers] Error actualizando progreso: {e}")

        for key in ['naves_seleccion', 'mision_coords_destino', 'mision_destino_id', 'mision_tipo']:
            context.user_data.pop(key, None)

        mensaje = (
            f"✅ <b>MISIÓN ENVIADA</b>\n\n"
            f"🎯 Destino: {coords_destino['galaxia']}:{coords_destino['sistema']}:{coords_destino['orbita']}\n"
            f"🛸 Tipo: {tipo_mision.upper()}\n"
            f"🚀 Naves enviadas:\n"
        )
        for nave, cantidad in naves_enviadas.items():
            from flota import CONFIG_NAVES
            config = CONFIG_NAVES.get(nave, {})
            icono = config.get("icono", "🚀")
            nombre = config.get("nombre", nave)
            mensaje += f"   {icono} {nombre}: {cantidad}\n"

        mensaje += (
            f"\n⏱️ Tiempo de viaje: {formatear_tiempo_corto(tiempo_ida)}\n"
            f"🧪 Deuterio gastado: {abreviar_numero(consumo_deuterio)}\n\n"
            f"Recibirás el resultado cuando la misión llegue a destino."
        )

        keyboard = [
            [InlineKeyboardButton("📋 VER MIS FLOTAS EN VUELO", callback_data="mision_ver")],
            [InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")],
        ]

        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)

    except Exception as e:
        logger.error(f"❌ [handlers] Error en _ejecutar_mision_normal: {e}", exc_info=True)


# ============================================================
# SELECTOR DE MISILES
# ============================================================

async def _iniciar_ataque_misiles(update: Update, context: ContextTypes.DEFAULT_TYPE, coords_str: str):
    try:
        query = update.callback_query
        if query:
            await safe_answer(query)
        universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

        if not esta_activo("mision_ataque", universo_id):
            nombre = MODULOS_DISPONIBLES.get("mision_ataque", "ATAQUE")
            mensaje = f"🔒 <b>{nombre} DESACTIVADA</b>\n\nLa misión de {nombre} no está disponible en este universo.\n\n🌀 ──────────────── 🌀"
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
            return ConversationHandler.END

        coords = _parsear_coords(coords_str)
        if not coords:
            mensaje = "❌ Coordenadas inválidas."
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
            return ConversationHandler.END

        user_id = (query.from_user.id if query else update.effective_user.id)

        from defensa import obtener_defensas
        defensas = obtener_defensas(user_id, universo_id)
        if not isinstance(defensas, dict):
            defensas = {}
        max_misiles = defensas.get('misil_interplanetario', 0)

        if max_misiles == 0:
            mensaje = (
                "❌ No tienes misiles interplanetarios disponibles.\n"
                "Construye misiles en el menú de defensas."
            )
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
            return ConversationHandler.END

        from galaxia import obtener_info_orbita
        info = obtener_info_orbita(coords["galaxia"], coords["sistema"], coords["orbita"], universo_id)
        if not info.get("ocupado"):
            mensaje = "❌ La coordenada no está ocupada."
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
            return ConversationHandler.END

        defensor_id = info.get("propietario")

        context.user_data['mision_coords_destino'] = coords
        context.user_data['mision_destino_id'] = defensor_id
        context.user_data['mision_tipo'] = 'misiles'
        context.user_data['misil_seleccion'] = 0
        context.user_data['misil_max'] = max_misiles

        return await mostrar_menu_seleccion_misiles(update, context, query.message if query else update.message)

    except Exception as e:
        logger.error(f"❌ [handlers] Error en _iniciar_ataque_misiles: {e}", exc_info=True)
        return ConversationHandler.END


async def mostrar_menu_seleccion_misiles(update: Update, context: ContextTypes.DEFAULT_TYPE, message):
    try:
        seleccion = context.user_data.get('misil_seleccion', 0)
        max_misiles = context.user_data.get('misil_max', 0)
        restante = max_misiles - seleccion

        coords_destino = context.user_data.get('mision_coords_destino')
        destino_str = f"{coords_destino['galaxia']}:{coords_destino['sistema']}:{coords_destino['orbita']}" if coords_destino else "Desconocido"

        try:
            from .misiones_base import verificar_limite_misiles
            from .config import LIMITE_MISILES_24H
            user_id = update.effective_user.id if update.effective_user else update.callback_query.from_user.id
            universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
            if coords_destino:
                puede, tiempo, msg, usados, restantes = verificar_limite_misiles(
                    user_id, coords_destino, 0, universo_id
                )
            else:
                restantes = LIMITE_MISILES_24H
        except Exception as e:
            logger.warning(f"⚠️ [handlers] Error verificando límite de misiles: {e}")
            restantes = 999999

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"💥 <b>ATAQUE CON MISILES</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🎯 Objetivo: {destino_str}\n\n"
            f"Selecciona la cantidad de misiles para el ataque.\n"
            f"Usa los botones para ajustar la cantidad.\n\n"
            f"📦 Misiles disponibles: <b>{max_misiles}</b>\n"
            f"📦 Misiles seleccionados: <b>{seleccion}</b>\n"
            f"📊 Misiles restantes en 24h: <b>{restantes}</b>\n\n"
            f"⏱️ Tiempo de llegada: <b>5-7 minutos</b>\n"
            f"<i>Los misiles se destruyen al impactar (no hay vuelta)</i>\n\n"
            f"🌀 ──────────────── 🌀"
        )

        keyboard = []
        fila = [InlineKeyboardButton("💥", callback_data="misil_noop")]

        if seleccion == 0:
            p50 = _redondear_a_5(max_misiles * 0.5)
            p80 = _redondear_a_5(max_misiles * 0.8)
            if p50 > 0:
                fila.append(InlineKeyboardButton(f"+{p50}", callback_data=f"misil_sel2:+{p50}"))
            if p80 > 0 and p80 != p50:
                fila.append(InlineKeyboardButton(f"+{p80}", callback_data=f"misil_sel2:+{p80}"))
            if restante > 0:
                fila.append(InlineKeyboardButton("MAX", callback_data=f"misil_sel2:+{restante}"))
        else:
            p10 = _redondear_a_5(max_misiles * 0.1)
            p50 = _redondear_a_5(max_misiles * 0.5)
            p80 = _redondear_a_5(max_misiles * 0.8)

            resta10 = min(seleccion, p10)
            resta50 = min(seleccion, p50)
            if resta10 > 0:
                fila.append(InlineKeyboardButton(f"-{resta10}", callback_data=f"misil_sel2:-{resta10}"))
            if resta50 > 0 and resta50 != resta10:
                fila.append(InlineKeyboardButton(f"-{resta50}", callback_data=f"misil_sel2:-{resta50}"))

            suma50 = min(restante, p50)
            suma80 = min(restante, p80)
            if suma50 > 0:
                fila.append(InlineKeyboardButton(f"+{suma50}", callback_data=f"misil_sel2:+{suma50}"))
            if suma80 > 0 and suma80 != suma50:
                fila.append(InlineKeyboardButton(f"+{suma80}", callback_data=f"misil_sel2:+{suma80}"))
            if restante > 0:
                fila.append(InlineKeyboardButton("MAX", callback_data=f"misil_sel2:+{restante}"))

        keyboard.append(fila)

        keyboard.append([
            InlineKeyboardButton("✅ CONFIRMAR ATAQUE", callback_data="misil_confirmar"),
            InlineKeyboardButton("❌ CANCELAR", callback_data="menu_misiones"),
        ])

        reply_markup = InlineKeyboardMarkup(keyboard)

        if update.callback_query:
            await enviar_menu_con_foto(update, mensaje, reply_markup, "HTML", IMAGEN_MISIONES)
        else:
            await message.reply_text(text=mensaje, reply_markup=reply_markup, parse_mode="HTML")

        return ESTADO_SELECCION_MISILES

    except Exception as e:
        logger.error(f"❌ [handlers] Error en mostrar_menu_seleccion_misiles: {e}", exc_info=True)
        return ConversationHandler.END


async def manejar_ajuste_misiles(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        query = update.callback_query
        if not query:
            return
        await safe_answer(query)

        data = query.data
        logger.info(f"🔧 Ajuste de misiles: {data}")

        partes = data.split(':')
        if len(partes) != 2:
            await safe_answer(query, "❌ Datos inválidos.", show_alert=True)
            return

        try:
            cambio = int(partes[1])
        except ValueError:
            await safe_answer(query, "❌ Cantidad inválida.", show_alert=True)
            return

        actual = context.user_data.get('misil_seleccion', 0)
        max_misiles = context.user_data.get('misil_max', 0)

        nuevo = actual + cambio
        if nuevo < 0:
            nuevo = 0
        if nuevo > max_misiles:
            nuevo = max_misiles

        context.user_data['misil_seleccion'] = nuevo

        await mostrar_menu_seleccion_misiles(update, context, query.message)

    except Exception as e:
        logger.error(f"❌ [handlers] Error en manejar_ajuste_misiles: {e}", exc_info=True)


async def confirmar_ataque_misiles(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        query = update.callback_query
        if not query:
            return ConversationHandler.END
        await safe_answer(query)

        user_id = query.from_user.id
        universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

        seleccion = context.user_data.get('misil_seleccion', 0)
        if seleccion <= 0:
            mensaje = "❌ No has seleccionado ningún misil."
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
            return ConversationHandler.END

        coords_destino = context.user_data.get('mision_coords_destino')
        if not coords_destino:
            mensaje = "❌ Error: no se encontraron coordenadas de destino."
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
            return ConversationHandler.END

        defensor_id = context.user_data.get('mision_destino_id')
        if not defensor_id:
            mensaje = "❌ Error: no se encontró el objetivo."
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
            return ConversationHandler.END

        coords_str = f"{coords_destino['galaxia']}:{coords_destino['sistema']}:{coords_destino['orbita']}"

        try:
            from .misiones_base import verificar_limite_misiles, registrar_misiles_historial
            from .config import LIMITE_MISILES_24H

            puede_enviar, tiempo_restante, mensaje_limite, misiles_usados, misiles_restantes = verificar_limite_misiles(
                user_id, coords_destino, seleccion, universo_id
            )

            if not puede_enviar:
                mensaje = (
                    f"🌀 ──────────────── 🌀\n"
                    f"⛔ <b>LÍMITE DE MISILES ALCANZADO</b>\n"
                    f"🌀 ──────────────── 🌀\n\n"
                    f"{mensaje_limite}\n\n"
                    f"🌀 ──────────────── 🌀"
                )
                keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
                await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
                return ConversationHandler.END

            from defensa import obtener_defensas, guardar_defensas
            defensas_atacante = obtener_defensas(user_id, universo_id)
            if not isinstance(defensas_atacante, dict):
                defensas_atacante = {}
            misiles_disponibles = defensas_atacante.get('misil_interplanetario', 0)

            if misiles_disponibles < seleccion:
                mensaje = (
                    f"❌ No tienes suficientes misiles.\n"
                    f"Disponibles: {misiles_disponibles}\n"
                    f"Seleccionados: {seleccion}"
                )
                keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
                await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
                return ConversationHandler.END

            # 1. Descontar misiles del atacante
            defensas_atacante['misil_interplanetario'] = misiles_disponibles - seleccion
            guardar_defensas(user_id, defensas_atacante, universo_id)

            # 2. Registrar en historial
            registrar_misiles_historial(user_id, coords_destino, seleccion, universo_id)

            # 3. Crear misión
            from galaxia import obtener_planeta_principal
            from .modelos import Mision, TipoMision, EstadoMision, FaseMision, Coordenadas, Flota
            from .base_datos import guardar_mision
            import time, random

            origen = obtener_planeta_principal(user_id, universo_id)
            if not origen:
                mensaje = "❌ No tienes planeta principal."
                keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
                await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
                return ConversationHandler.END
            coords_origen = origen.get("coordenadas")

            tiempo_ida = random.randint(300, 420)
            tiempo_vuelta = 0

            mision_id = f"mision_{int(time.time())}_{random.randint(1000, 9999)}"
            ahora = datetime.now()
            fin_ida = ahora + timedelta(seconds=tiempo_ida)
            fin_vuelta = fin_ida

            origen_coords_obj = Coordenadas.from_dict(coords_origen)
            destino_coords_obj = Coordenadas.from_dict(coords_destino)

            naves_dict = {"misil_interplanetario": seleccion}
            flota_obj = Flota.from_dict(naves_dict)

            mision = Mision(
                id=mision_id,
                tipo=TipoMision.MISILES,
                atacante=user_id,
                defensor=defensor_id,
                origen_coords=origen_coords_obj,
                destino_coords=destino_coords_obj,
                naves=flota_obj,
                distancia=0,
                tiempo_ida=tiempo_ida,
                tiempo_vuelta=tiempo_vuelta,
                inicio=ahora,
                fin_ida=fin_ida,
                fin_vuelta=fin_vuelta,
                fase=FaseMision.IDA,
                estado=EstadoMision.EN_VUELO,
                deuterio_consumido=0,
                es_retirada=False,
                cantidad_misiles=seleccion,
                defensas_destruidas=None,
            )

            guardar_mision(mision_id, mision.to_dict(), universo_id)

            if MISIONES_DIARIAS_DISPONIBLE:
                try:
                    actualizar_progreso_por_accion(user_id, "misiles_ataques_realizados", 1, universo_id)
                except Exception:
                    pass

            # 4. Notificar al defensor
            try:
                await context.bot.send_message(
                    chat_id=defensor_id,
                    text=(
                        f"💥 <b>ATAQUE CON MISILES DETECTADO</b>\n\n"
                        f"📍 Coordenadas: {coords_str}\n"
                        f"🚀 Misiles en camino: {seleccion}\n"
                        f"⏱️ Tiempo de llegada: ~{tiempo_ida // 60} minutos\n\n"
                        f"👤 Atacante: {obtener_username(user_id)}\n\n"
                        f"<i>Los misiles impactarán automáticamente al llegar.</i>"
                    ),
                    parse_mode="HTML",
                )
            except Exception as e:
                logger.error(f"⚠️ [handlers] Error notificando defensor: {e}")

            # 5. Confirmación
            mensaje = (
                f"🌀 ──────────────── 🌀\n"
                f"💥 <b>ATAQUE CON MISILES</b>\n"
                f"🌀 ──────────────── 🌀\n\n"
                f"✅ Misiles lanzados exitosamente.\n\n"
                f"🎯 Objetivo: {coords_str}\n"
                f"👤 Defensor: {obtener_username(defensor_id)}\n"
                f"🚀 Misiles lanzados: {seleccion}\n"
                f"⏱️ Tiempo de llegada: ~{tiempo_ida // 60} minutos\n\n"
                f"📊 <b>LÍMITE DE MISILES EN 24H</b>\n"
                f"   📦 Misiles usados: {misiles_usados + seleccion}/{LIMITE_MISILES_24H}\n"
                f"   📦 Misiles restantes: {max(0, misiles_restantes - seleccion)}\n\n"
                f"<i>Los misiles se destruyen al impactar.\n"
                f"No hay naves que regresen.</i>\n\n"
                f"📋 ID de misión: {mision_id[-12:]}\n"
                f"Puedes ver el progreso en 'VER MIS FLOTAS EN VUELO'.\n\n"
                f"Recibirás el resultado cuando los misiles impacten.\n\n"
                f"🌀 ──────────────── 🌀"
            )

            keyboard = [
                [InlineKeyboardButton("📋 VER MIS FLOTAS EN VUELO", callback_data="mision_ver")],
                [InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")],
            ]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)

        except Exception as e:
            logger.error(f"❌ [handlers] Error en confirmar_ataque_misiles (inner): {e}", exc_info=True)

    except Exception as e:
        logger.error(f"❌ [handlers] Error en confirmar_ataque_misiles: {e}", exc_info=True)
    finally:
        for key in ['misil_seleccion', 'misil_max', 'mision_coords_destino',
                    'mision_destino_id', 'mision_tipo']:
            context.user_data.pop(key, None)

    return ConversationHandler.END


# ============================================================
# SELECTOR DE SONDAS Y ESPIONAJE
# ============================================================

async def _iniciar_espionaje(update: Update, context: ContextTypes.DEFAULT_TYPE, coords_str: str):
    try:
        query = update.callback_query
        if query:
            await safe_answer(query)
        universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

        if not esta_activo("mision_espionaje", universo_id):
            nombre = MODULOS_DISPONIBLES.get("mision_espionaje", "ESPIONAJE")
            mensaje = f"🔒 <b>{nombre} DESACTIVADA</b>\n\nLa misión de {nombre} no está disponible en este universo.\n\n🌀 ──────────────── 🌀"
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
            return ConversationHandler.END

        coords = _parsear_coords(coords_str)
        if not coords:
            mensaje = "❌ Coordenadas inválidas."
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
            return ConversationHandler.END

        user_id = (query.from_user.id if query else update.effective_user.id)

        from flota import obtener_flota
        flota = obtener_flota(user_id, universo_id)
        if not isinstance(flota, dict):
            flota = {}

        sondas_normales = flota.get('sonda_espionaje', 0)
        sondas_avanzadas = flota.get('sonda_espionaje_avanzada', 0)
        total_sondas = sondas_normales + sondas_avanzadas

        if total_sondas == 0:
            mensaje = (
                "❌ No tienes sondas de espionaje disponibles.\n"
                "Construye sondas en el hangar."
            )
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
            return ConversationHandler.END

        from galaxia import obtener_info_orbita
        info = obtener_info_orbita(coords["galaxia"], coords["sistema"], coords["orbita"], universo_id)
        if not info.get("ocupado"):
            mensaje = "❌ La coordenada no está ocupada."
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
            return ConversationHandler.END

        defensor_id = info.get("propietario")

        context.user_data['mision_coords_destino'] = coords
        context.user_data['mision_destino_id'] = defensor_id
        context.user_data['mision_tipo'] = 'espionaje'
        context.user_data['sonda_normal_max'] = sondas_normales
        context.user_data['sonda_avanzada_max'] = sondas_avanzadas
        context.user_data['sonda_normal_seleccion'] = 0
        context.user_data['sonda_avanzada_seleccion'] = 0

        return await mostrar_menu_seleccion_sondas(update, context, query.message if query else update.message)

    except Exception as e:
        logger.error(f"❌ [handlers] Error en _iniciar_espionaje: {e}", exc_info=True)
        return ConversationHandler.END


async def mostrar_menu_seleccion_sondas(update: Update, context: ContextTypes.DEFAULT_TYPE, message):
    try:
        normal_max = context.user_data.get('sonda_normal_max', 0)
        avanzada_max = context.user_data.get('sonda_avanzada_max', 0)
        normal_sel = context.user_data.get('sonda_normal_seleccion', 0)
        avanzada_sel = context.user_data.get('sonda_avanzada_seleccion', 0)
        total_sel = normal_sel + avanzada_sel

        coords_destino = context.user_data.get('mision_coords_destino')
        destino_str = f"{coords_destino['galaxia']}:{coords_destino['sistema']}:{coords_destino['orbita']}" if coords_destino else "Desconocido"

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"🕵️ <b>ESPIONAJE</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"🎯 Objetivo: {destino_str}\n\n"
            f"Selecciona la cantidad de sondas para enviar.\n"
            f"Usa los botones para ajustar las cantidades.\n\n"
            f"⏱️ Tiempo de viaje: <b>~6 minutos</b> (ida + vuelta)\n"
            f"<i>Las sondas se consumen al enviarlas.</i>\n\n"
        )

        keyboard = []

        for key_max, key_sel, icono, nombre in [
            ('sonda_normal_max', 'sonda_normal_seleccion', "🛸", "Sonda Normal"),
            ('sonda_avanzada_max', 'sonda_avanzada_seleccion', "🚀", "Sonda Avanzada"),
        ]:
            max_val = context.user_data.get(key_max, 0)
            if max_val <= 0:
                continue
            sel_val = context.user_data.get(key_sel, 0)
            restante = max_val - sel_val

            mensaje += f"{icono} <b>{nombre}</b> | Seleccionadas: <b>{sel_val}</b> / {max_val}\n"

            fila = [InlineKeyboardButton(icono, callback_data="esp_noop")]
            tipo = "normal" if "normal" in key_sel else "avanzada"

            if sel_val == 0:
                p50 = _redondear_a_5(max_val * 0.5)
                p80 = _redondear_a_5(max_val * 0.8)
                if p50 > 0:
                    fila.append(InlineKeyboardButton(f"+{p50}", callback_data=f"esp_sel2:{tipo}:+{p50}"))
                if p80 > 0 and p80 != p50:
                    fila.append(InlineKeyboardButton(f"+{p80}", callback_data=f"esp_sel2:{tipo}:+{p80}"))
                if restante > 0:
                    fila.append(InlineKeyboardButton("MAX", callback_data=f"esp_sel2:{tipo}:+{restante}"))
            else:
                p10 = _redondear_a_5(max_val * 0.1)
                p50 = _redondear_a_5(max_val * 0.5)
                p80 = _redondear_a_5(max_val * 0.8)

                resta10 = min(sel_val, p10)
                resta50 = min(sel_val, p50)
                if resta10 > 0:
                    fila.append(InlineKeyboardButton(f"-{resta10}", callback_data=f"esp_sel2:{tipo}:-{resta10}"))
                if resta50 > 0 and resta50 != resta10:
                    fila.append(InlineKeyboardButton(f"-{resta50}", callback_data=f"esp_sel2:{tipo}:-{resta50}"))

                suma50 = min(restante, p50)
                suma80 = min(restante, p80)
                if suma50 > 0:
                    fila.append(InlineKeyboardButton(f"+{suma50}", callback_data=f"esp_sel2:{tipo}:+{suma50}"))
                if suma80 > 0 and suma80 != suma50:
                    fila.append(InlineKeyboardButton(f"+{suma80}", callback_data=f"esp_sel2:{tipo}:+{suma80}"))
                if restante > 0:
                    fila.append(InlineKeyboardButton("MAX", callback_data=f"esp_sel2:{tipo}:+{restante}"))

            keyboard.append(fila)

        mensaje += f"\n📊 <b>Total sondas seleccionadas:</b> {total_sel}"
        if normal_max > 0:
            mensaje += f"\n🛸 Normales: {normal_sel}"
        if avanzada_max > 0:
            mensaje += f"\n🚀 Avanzadas: {avanzada_sel}"

        mensaje += f"\n\n🌀 ──────────────── 🌀"

        keyboard.append([
            InlineKeyboardButton("✅ CONFIRMAR ESPIONAJE", callback_data="esp_confirmar"),
            InlineKeyboardButton("❌ CANCELAR", callback_data="menu_misiones"),
        ])

        reply_markup = InlineKeyboardMarkup(keyboard)

        if update.callback_query:
            await enviar_menu_con_foto(update, mensaje, reply_markup, "HTML", IMAGEN_MISIONES)
        else:
            await message.reply_text(text=mensaje, reply_markup=reply_markup, parse_mode="HTML")

        return ESTADO_SELECCION_SONDAS

    except Exception as e:
        logger.error(f"❌ [handlers] Error en mostrar_menu_seleccion_sondas: {e}", exc_info=True)
        return ConversationHandler.END


async def manejar_ajuste_sondas(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        query = update.callback_query
        if not query:
            return
        await safe_answer(query)

        data = query.data
        partes = data.split(':')
        if len(partes) != 3:
            await safe_answer(query, "❌ Datos inválidos.", show_alert=True)
            return

        tipo = partes[1]
        try:
            cambio = int(partes[2])
        except ValueError:
            await safe_answer(query, "❌ Cantidad inválida.", show_alert=True)
            return

        if tipo not in ['normal', 'avanzada']:
            await safe_answer(query, "❌ Tipo de sonda inválido.", show_alert=True)
            return

        max_key = 'sonda_normal_max' if tipo == 'normal' else 'sonda_avanzada_max'
        sel_key = 'sonda_normal_seleccion' if tipo == 'normal' else 'sonda_avanzada_seleccion'

        max_val = context.user_data.get(max_key, 0)
        actual = context.user_data.get(sel_key, 0)

        nuevo = actual + cambio
        if nuevo < 0:
            nuevo = 0
        if nuevo > max_val:
            nuevo = max_val

        context.user_data[sel_key] = nuevo

        await mostrar_menu_seleccion_sondas(update, context, query.message)

    except Exception as e:
        logger.error(f"❌ [handlers] Error en manejar_ajuste_sondas: {e}", exc_info=True)


async def confirmar_espionaje(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        query = update.callback_query
        if not query:
            return ConversationHandler.END
        await safe_answer(query)

        user_id = query.from_user.id
        universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

        normal_sel = context.user_data.get('sonda_normal_seleccion', 0)
        avanzada_sel = context.user_data.get('sonda_avanzada_seleccion', 0)
        total_sel = normal_sel + avanzada_sel

        if total_sel <= 0:
            mensaje = "❌ No has seleccionado ninguna sonda."
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
            return ConversationHandler.END

        coords_destino = context.user_data.get('mision_coords_destino')
        if not coords_destino:
            mensaje = "❌ Error: no se encontraron coordenadas de destino."
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
            return ConversationHandler.END

        defensor_id = context.user_data.get('mision_destino_id')
        if not defensor_id:
            mensaje = "❌ Error: no se encontró el objetivo."
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
            return ConversationHandler.END

        coords_str = f"{coords_destino['galaxia']}:{coords_destino['sistema']}:{coords_destino['orbita']}"

        from flota import obtener_flota, guardar_flota
        flota = obtener_flota(user_id, universo_id)
        if not isinstance(flota, dict):
            flota = {}

        sondas_normales = flota.get('sonda_espionaje', 0)
        sondas_avanzadas = flota.get('sonda_espionaje_avanzada', 0)

        if sondas_normales < normal_sel:
            mensaje = (
                f"❌ No tienes suficientes sondas normales.\n"
                f"Disponibles: {sondas_normales}\n"
                f"Seleccionadas: {normal_sel}"
            )
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
            return ConversationHandler.END

        if sondas_avanzadas < avanzada_sel:
            mensaje = (
                f"❌ No tienes suficientes sondas avanzadas.\n"
                f"Disponibles: {sondas_avanzadas}\n"
                f"Seleccionadas: {avanzada_sel}"
            )
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
            return ConversationHandler.END

        if normal_sel > 0:
            flota['sonda_espionaje'] = sondas_normales - normal_sel
        if avanzada_sel > 0:
            flota['sonda_espionaje_avanzada'] = sondas_avanzadas - avanzada_sel

        guardar_flota(user_id, flota, universo_id)

        from galaxia import obtener_planeta_principal
        origen = obtener_planeta_principal(user_id, universo_id)
        if not origen:
            mensaje = "❌ No tienes planeta principal."
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
            return ConversationHandler.END
        coords_origen = origen.get("coordenadas")

        from .config import TIEMPO_ESPIONAJE_IDA, TIEMPO_ESPIONAJE_VUELTA
        from .modelos import Mision, TipoMision, EstadoMision, FaseMision, Coordenadas, Flota
        from .base_datos import guardar_mision
        import time, random

        mision_id = f"mision_{int(time.time())}_{random.randint(1000, 9999)}"
        ahora = datetime.now()
        fin_ida = ahora + timedelta(seconds=TIEMPO_ESPIONAJE_IDA)
        fin_vuelta = fin_ida + timedelta(seconds=TIEMPO_ESPIONAJE_VUELTA)

        origen_coords_obj = Coordenadas.from_dict(coords_origen)
        destino_coords_obj = Coordenadas.from_dict(coords_destino)

        naves_dict = {}
        if normal_sel > 0:
            naves_dict["sonda_espionaje"] = normal_sel
        if avanzada_sel > 0:
            naves_dict["sonda_espionaje_avanzada"] = avanzada_sel
        flota_obj = Flota.from_dict(naves_dict)

        mision = Mision(
            id=mision_id,
            tipo=TipoMision.ESPIONAJE,
            atacante=user_id,
            defensor=defensor_id,
            origen_coords=origen_coords_obj,
            destino_coords=destino_coords_obj,
            naves=flota_obj,
            distancia=1,
            tiempo_ida=TIEMPO_ESPIONAJE_IDA,
            tiempo_vuelta=TIEMPO_ESPIONAJE_VUELTA,
            inicio=ahora,
            fin_ida=fin_ida,
            fin_vuelta=fin_vuelta,
            fase=FaseMision.IDA,
            estado=EstadoMision.EN_VUELO,
            deuterio_consumido=0,
            es_retirada=False,
            sondas_enviadas=naves_dict,
        )

        guardar_mision(mision_id, mision.to_dict(), universo_id)

        atacante_nombre = obtener_username(user_id)
        defensor_nombre = obtener_username(defensor_id)
        tiempo_llegada = TIEMPO_ESPIONAJE_IDA // 60

        try:
            await context.bot.send_message(
                chat_id=defensor_id,
                text=(
                    f"🕵️ <b>¡ESPIONAJE EN CAMINO!</b>\n\n"
                    f"📍 Coordenadas: {coords_str}\n"
                    f"👤 Espía: @{atacante_nombre}\n"
                    f"🚀 Sondas detectadas: {total_sel}\n"
                    f"   🛸 Normales: {normal_sel}\n"
                    f"   🚀 Avanzadas: {avanzada_sel}\n"
                    f"⏱️ Tiempo de llegada: ~{tiempo_llegada} minutos\n\n"
                    f"Prepara tus defensas."
                ),
                parse_mode="HTML",
            )
        except Exception as e:
            logger.error(f"⚠️ [handlers] Error notificando defensor sobre espionaje: {e}")

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"🕵️ <b>ESPIONAJE ENVIADO</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"✅ Sondas enviadas exitosamente.\n\n"
            f"🎯 Objetivo: {coords_str}\n"
            f"👤 Defensor: @{defensor_nombre}\n"
            f"🚀 Sondas enviadas: {total_sel}\n"
            f"   🛸 Normales: {normal_sel}\n"
            f"   🚀 Avanzadas: {avanzada_sel}\n"
            f"⏱️ Tiempo de viaje: ~{tiempo_llegada} minutos (ida)\n\n"
            f"Recibirás el resultado cuando las sondas lleguen a destino.\n\n"
            f"🌀 ──────────────── 🌀"
        )

        keyboard = [
            [InlineKeyboardButton("📋 VER MIS FLOTAS EN VUELO", callback_data="mision_ver")],
            [InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")],
        ]

        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)

    except Exception as e:
        logger.error(f"❌ [handlers] Error en confirmar_espionaje: {e}", exc_info=True)
    finally:
        for key in ['sonda_normal_max', 'sonda_avanzada_max',
                    'sonda_normal_seleccion', 'sonda_avanzada_seleccion',
                    'mision_coords_destino', 'mision_destino_id', 'mision_tipo']:
            context.user_data.pop(key, None)

    return ConversationHandler.END


# ============================================================
# CALLBACK HANDLER PRINCIPAL
# ============================================================

async def misiones_callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        query = update.callback_query
        if not query:
            return
        data = query.data

        logger.info(f"📥 Callback de misiones: {data}")

        # ==================== INFORME DE BATALLA ====================
        if data.startswith("batalla_informe:"):
            mision_id = data.replace("batalla_informe:", "")
            return await batalla_informe_handler(update, context, mision_id)

        # ==================== SIMULAR COMBATE ====================
        if data.startswith("simular_combate:"):
            mision_id = data.replace("simular_combate:", "")
            if simular_combate_handler is not None:
                return await simular_combate_handler(update, context, mision_id)
            else:
                mensaje = "❌ Módulo de simulación no disponible."
                keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
                await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
                return

        elif data == "menu_misiones":
            await menu_misiones_principal(update, context)
        elif data == "mision_ver":
            await misiones_activas_handler(update, context)
        elif data == "mision_bajas":
            await historial_bajas_handler(update, context)
        elif data.startswith("mision_detalle:"):
            await ver_detalle_mision(update, context)
        elif data.startswith("mision_virar:"):
            return await virar_mision(update, context)
        elif data == "mision_expedicion_unificada":
            return await mision_coordenadas_inicio(update, context)
        elif data == "simulador_batalla":
            universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
            if not esta_activo("simulador_batalla", universo_id):
                nombre = MODULOS_DISPONIBLES.get("simulador_batalla", "SIMULADOR")
                mensaje = f"🔒 <b>{nombre} DESACTIVADO</b>\n\nEl simulador no está disponible en este universo.\n\n🌀 ──────────────── 🌀"
                keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
                await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
                return
            try:
                from simulador import iniciar_simulador
                return await iniciar_simulador(update, context)
            except ImportError:
                mensaje = "❌ <b>SIMULADOR NO DISPONIBLE</b>\n\nEl módulo no está instalado correctamente.\n\n🌀 ──────────────── 🌀"
                keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
                await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
                return

        # NUEVOS CALLBACKS
        elif data == "mision_ataque":
            await mision_ataque_inicio(update, context)
        elif data == "mision_transporte":
            await mision_transporte_inicio(update, context)
        elif data == "mision_expedicion":
            await mision_expedicion_inicio(update, context)
        elif data == "mision_espionaje":
            await mision_espionaje_inicio(update, context)
        elif data == "mision_recoleccion":
            await mision_recoleccion_inicio(update, context)
        elif data == "mision_extracion_mo":
            await mision_extracion_mo_inicio(update, context)

        elif data.startswith("mision_atacar_naves_"):
            coords_str = data.replace("mision_atacar_naves_", "")
            return await _iniciar_ataque_naves(update, context, coords_str)
        elif data.startswith("mision_atacar_misiles_"):
            coords_str = data.replace("mision_atacar_misiles_", "")
            return await _iniciar_ataque_misiles(update, context, coords_str)
        elif data.startswith("mision_espionaje_"):
            coords_str = data.replace("mision_espionaje_", "")
            return await _iniciar_espionaje(update, context, coords_str)
        elif data.startswith("mision_extraccion_mo_"):
            coords_str = data.replace("mision_extraccion_mo_", "")
            return await _iniciar_extraccion_mo(update, context, coords_str)
        elif data == "mision_extraccion_mo_menu":
            return await _iniciar_extraccion_mo(update, context, "menu")
        elif data.startswith("mision_recolector_"):
            coords_str = data.replace("mision_recolector_", "")
            return await _iniciar_recolector(update, context, coords_str)
        elif data == "mision_recolector_menu":
            return await _iniciar_recolector(update, context, "menu")
        elif data.startswith("mision_desplegar_flota_"):
            coords_str = data.replace("mision_desplegar_flota_", "")
            return await _iniciar_desplegar_flota(update, context, coords_str)
        elif data.startswith("mision_transportar_recursos_"):
            coords_str = data.replace("mision_transportar_recursos_", "")
            return await _iniciar_transportar_recursos(update, context, coords_str)
        elif data.startswith("mision_desplegar_defensa_"):
            coords_str = data.replace("mision_desplegar_defensa_", "")
            return await _iniciar_desplegar_defensa(update, context, coords_str)
        elif data.startswith("mision_sac_crear:"):
            try:
                from .sac import crear_sac_desde_mision
                return await crear_sac_desde_mision(update, context)
            except ImportError:
                await safe_answer(query, "Módulo SAC no disponible", show_alert=True)
                return

        # Selectores
        elif data.startswith("nav_sel2:"):
            return await manejar_ajuste_naves(update, context)
        elif data == "nav_confirmar":
            return await confirmar_mision(update, context)
        elif data == "nav_confirmar_transporte":
            return await confirmar_transporte_redirigir(update, context)
        elif data == "nav_noop":
            await safe_answer(query)
            return
        elif data.startswith("rec_ajuste:"):
            return await manejar_ajuste_recursos_transporte(update, context)
        elif data == "rec_confirmar":
            return await confirmar_recursos_transporte(update, context)
        elif data == "rec_noop":
            await safe_answer(query)
            return
        elif data.startswith("misil_sel2:"):
            return await manejar_ajuste_misiles(update, context)
        elif data == "misil_confirmar":
            return await confirmar_ataque_misiles(update, context)
        elif data == "misil_noop":
            await safe_answer(query)
            return
        elif data.startswith("esp_sel2:"):
            return await manejar_ajuste_sondas(update, context)
        elif data == "esp_confirmar":
            return await confirmar_espionaje(update, context)
        elif data == "esp_noop":
            await safe_answer(query)
            return
        elif data.startswith("estacionar:"):
            partes = data.split(":")
            if len(partes) == 3:
                coords_str = partes[1]
                try:
                    tiempo = int(partes[2])
                    context.user_data['tiempo_estacionamiento'] = tiempo
                    context.user_data['mision_tipo'] = 'despliegue_defensivo'
                    await manejar_seleccion_naves(update, context)
                except ValueError:
                    mensaje = "❌ Tiempo inválido."
                    keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
                    await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
            return
        elif data.startswith("despliegue_planeta_"):
            coords_str = data.replace("despliegue_planeta_", "")
            _set_atributo_seguro(None, "mision_destino_luna_id", None)  # guard por si acaso
            context.user_data['mision_destino_luna_id'] = None
            await manejar_seleccion_naves(update, context)
            return
        elif data.startswith("despliegue_luna_"):
            coords_str = data.replace("despliegue_luna_", "")
            user_id = query.from_user.id
            universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
            coords = context.user_data.get('mision_coords_destino')

            # 🔒 FIX: usar wrapper con firma correcta
            luna = _obtener_luna_segura(user_id, coords, universo_id)
            if luna:
                context.user_data['mision_destino_luna_id'] = luna.get("id")
            else:
                mensaje = "❌ No tienes luna en esta órbita."
                keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
                await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
                return
            await manejar_seleccion_naves(update, context)
            return
        elif data.startswith("transporte_planeta_"):
            coords_str = data.replace("transporte_planeta_", "")
            context.user_data['mision_destino_luna_id'] = None
            await _iniciar_transportar_recursos(update, context, coords_str)
            return
        elif data.startswith("transporte_luna_"):
            coords_str = data.replace("transporte_luna_", "")
            user_id = query.from_user.id
            universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
            coords = context.user_data.get('mision_coords_destino')

            luna = _obtener_luna_segura(user_id, coords, universo_id)
            if luna:
                context.user_data['mision_destino_luna_id'] = luna.get("id")
            else:
                mensaje = "❌ No tienes luna en esta órbita."
                keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
                await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", IMAGEN_MISIONES)
                return
            await _iniciar_transportar_recursos(update, context, coords_str)
            return

        # SAC
        elif data == "sac_menu":
            return await sac_menu(update, context)
        elif data == "sac_crear":
            return await sac_crear_pedir_coords(update, context)
        elif data == "sac_unirse_menu":
            return await sac_unirse_menu(update, context)
        elif data.startswith("sac_invitar:"):
            return await sac_invitar_aliado(update, context)
        elif data.startswith("sac_unirse_sel:"):
            return await sac_unirse_seleccionar(update, context)
        elif data == "sac_unirse_confirmar":
            return await sac_unirse_confirmar(update, context)
        elif data.startswith("sac_gestionar:"):
            return await sac_gestionar(update, context)
        elif data.startswith("sac_lanzar:"):
            return await sac_lanzar(update, context)

        else:
            logger.warning(f"⚠️ [handlers] Callback no manejado: {data}")
            await safe_answer(query, "Opción no válida", show_alert=True)

    except Exception as e:
        logger.error(f"❌ [handlers] Error en misiones_callback_handler: {e}", exc_info=True)


# ============================================================
# CONVERSATION HANDLER
# ============================================================

def obtener_conversation_handler_misiones():
    try:
        conversation_handler = ConversationHandler(
            entry_points=[
                CommandHandler("mision", mision_coordenadas_inicio),
                CallbackQueryHandler(mision_coordenadas_inicio, pattern="^mision_expedicion_unificada$"),
                CallbackQueryHandler(mision_coordenadas_inicio, pattern="^mision_coordenadas$"),
            ],
            states={
                ESTADO_ESPERANDO_COORDENADAS: [
                    MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_coordenadas),
                    CallbackQueryHandler(manejar_ajuste_naves, pattern="^nav_sel2:"),
                    CallbackQueryHandler(confirmar_mision, pattern="^nav_confirmar$"),
                    CallbackQueryHandler(confirmar_transporte_redirigir, pattern="^nav_confirmar_transporte$"),
                    CallbackQueryHandler(manejar_ajuste_recursos_transporte, pattern="^rec_ajuste:"),
                    CallbackQueryHandler(confirmar_recursos_transporte, pattern="^rec_confirmar$"),
                    CallbackQueryHandler(misiones_callback_handler, pattern="^mision_"),
                ],
                ESTADO_SELECCION_MISILES: [
                    CallbackQueryHandler(manejar_ajuste_misiles, pattern="^misil_sel2:"),
                    CallbackQueryHandler(confirmar_ataque_misiles, pattern="^misil_confirmar$"),
                    CallbackQueryHandler(misiones_callback_handler, pattern="^mision_"),
                ],
                ESTADO_SELECCION_SONDAS: [
                    CallbackQueryHandler(manejar_ajuste_sondas, pattern="^esp_sel2:"),
                    CallbackQueryHandler(confirmar_espionaje, pattern="^esp_confirmar$"),
                    CallbackQueryHandler(misiones_callback_handler, pattern="^mision_"),
                ],
                ESTADO_SELECCION_TIEMPO_ESTACIONAMIENTO: [
                    CallbackQueryHandler(manejar_seleccion_naves, pattern="^estacionar:"),
                    CallbackQueryHandler(misiones_callback_handler, pattern="^menu_misiones$"),
                ],
                ESTADO_SELECCION_RECURSOS_MEZCLA: [
                    CallbackQueryHandler(manejar_ajuste_recursos_transporte, pattern="^rec_ajuste:"),
                    CallbackQueryHandler(confirmar_recursos_transporte, pattern="^rec_confirmar$"),
                    CallbackQueryHandler(misiones_callback_handler, pattern="^menu_misiones$"),
                ],
            },
            fallbacks=[
                CommandHandler("cancelar", _cancelar_conv),
                CallbackQueryHandler(_cancelar_conv, pattern="^menu_misiones$"),
            ],
            per_message=False,
            allow_reentry=True,
        )
        return conversation_handler

    except Exception as e:
        logger.error(f"❌ [handlers] Error creando ConversationHandler: {e}", exc_info=True)
        return None


# ============================================================
# EXPORTAR
# ============================================================
__all__ = [
    'menu_misiones_principal',
    'misiones_activas_handler',
    'misiones_callback_handler',
    'obtener_conversation_handler_misiones',
    'manejar_seleccion_naves',
    'manejar_seleccion_naves_carga',
    'manejar_ajuste_naves',
    'confirmar_mision',
    'confirmar_transporte_redirigir',
    'confirmar_recursos_transporte',
    'manejar_ajuste_recursos_transporte',
    'manejar_ajuste_misiles',
    'confirmar_ataque_misiles',
    'manejar_ajuste_sondas',
    'confirmar_espionaje',
    'batalla_informe_handler',
    'mostrar_selector_tiempo_estacionamiento',
    'mision_ataque_inicio',
    'mision_transporte_inicio',
    'mision_expedicion_inicio',
    'mision_espionaje_inicio',
    'mision_recoleccion_inicio',
    'mision_extracion_mo_inicio',
    # Helpers
    'safe_answer',
]
