# sistema_misiones/misiones_luna.py
"""
🌑 EXTRACCIÓN DE MATERIA OSCURA (MO)
Sistema de misiones unificado con tiempos fijos (25 min ida, 25 min vuelta),
probabilidad 30% de éxito y cantidad 1-20 MO.

⚠️ REGLA IMPORTANTE: Si la misión tiene ÉXITO y encuentra MO,
   el extractor se DESTRUYE al entregar la MO (no regresa).
   Si la misión FALLA, el extractor también se pierde (no regresa).

📸 TODOS LOS MENÚS CON IMAGEN (extraccion_mo.jpg)
🔧 SEPARADORES UNIFICADOS (20 caracteres)
🔒 FIX: safe_answer() helper para evitar crashes por query expirado
🔒 FIX: logger central (setup_module_logger)
🔒 FIX: except: → except Exception
🔒 FIX: int(partes[3]) y split(":") con try/except
🔒 FIX: setattr seguro para supervivientes_atacante
🔒 FIX: _obtener_lunas_usuario no muta el dict original (copia)
🔒 FIX: guards `if not query: return` en handlers
🔒 FIX: try/except global en handlers
🔒 FIX: max(0, ...) al descontar extractores
🔒 FIX: añadido __all__
"""

import logging
import random
import time
from datetime import datetime, timedelta
from typing import Dict, Optional, List, Tuple, Any
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.error import BadRequest
from telegram.ext import ContextTypes, ConversationHandler

from log_config import setup_module_logger
logger = setup_module_logger(__name__)

from database import get_current_universo
from auth_system import obtener_username, enviar_menu_con_foto
from utils import abreviar_numero

from modelos import Mision, TipoMision, EstadoMision, FaseMision, Coordenadas, Flota
from base_datos import guardar_mision, obtener_misiones_usuario, MisionRepository
from animaciones import formatear_tiempo_corto

# ============================================================
# ESTADOS Y CONSTANTES
# ============================================================

ESTADO_EXMO_SELECCIONAR_CANTIDAD = 20
ESTADO_EXMO_CONFIRMAR = 21

TIEMPO_IDA_MO = 1500          # 25 minutos en segundos
TIEMPO_VUELTA_MO = 1500       # 25 minutos en segundos (no se usa, la nave no regresa)
PROBABILIDAD_EXITO_MO = 0.30  # 30%
MO_MINIMO = 1
MO_MAXIMO = 20

IMAGEN_EXMO = "themas/extraccion_mo.jpg"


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
            logger.warning("⚠️ [misiones_luna] Query expirado, ignorando answer()")
            return False
        elif "already answered" in s.lower() or "query is already" in s.lower():
            logger.debug("ℹ️ [misiones_luna] Query ya respondido, ignorando answer()")
            return False
        logger.error(f"❌ [misiones_luna] Error al responder query: {e}")
        return False
    except Exception as e:
        logger.error(f"❌ [misiones_luna] Error inesperado al responder query: {e}")
        return False


def _set_atributo_seguro(obj, attr: str, valor) -> bool:
    """🔒 FIX: asigna atributo dinámico de forma segura."""
    try:
        setattr(obj, attr, valor)
        return True
    except Exception as e:
        logger.debug(f"⚠️ [misiones_luna] No se pudo asignar {attr}: {e}")
        return False


def _parse_int_seguro(valor) -> Optional[int]:
    """🔒 FIX: convierte a int de forma segura."""
    try:
        return int(valor)
    except (ValueError, TypeError):
        return None


# ============================================================
# HELPERS INTERNOS
# ============================================================

def _obtener_lunas_usuario(user_id: int, universo_id: int) -> List[Dict]:
    """
    Obtiene las lunas del usuario con sus coordenadas y propietario de la órbita.
    🔒 FIX: NO muta el dict original (crea copia enriquecida).
    """
    try:
        from luna import obtener_lunas_usuario
        lunas = obtener_lunas_usuario(user_id, universo_id)
        if not isinstance(lunas, list):
            return []

        # 🔒 FIX: crear copias y NO mutar el original
        lunas_enriquecidas = []
        try:
            from galaxia import obtener_info_orbita
        except ImportError:
            obtener_info_orbita = None

        for luna_orig in lunas:
            if not isinstance(luna_orig, dict):
                continue
            luna = dict(luna_orig)  # copia
            coords = luna.get("coordenadas", {})
            if coords and obtener_info_orbita is not None:
                try:
                    info = obtener_info_orbita(
                        coords.get("galaxia", 1),
                        coords.get("sistema", 1),
                        coords.get("orbita", 1),
                        universo_id,
                    )
                    if isinstance(info, dict):
                        luna["propietario_orbita"] = info.get("propietario")
                    else:
                        luna["propietario_orbita"] = None
                except Exception as e:
                    logger.debug(f"⚠️ [misiones_luna] obtener_info_orbita falló: {e}")
                    luna["propietario_orbita"] = None
            else:
                luna["propietario_orbita"] = None
            lunas_enriquecidas.append(luna)

        return lunas_enriquecidas

    except Exception as e:
        logger.error(f"❌ [misiones_luna] Error obteniendo lunas: {e}", exc_info=True)
        return []


# ============================================================
# MENÚ PRINCIPAL
# ============================================================

async def menu_extraccion_mo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """🌑 Menú principal de extracción de MO."""
    try:
        query = update.callback_query
        if query:
            await safe_answer(query)
            user_id = query.from_user.id
            message = query.message
        else:
            user_id = update.effective_user.id if update.effective_user else None
            message = update.message

        if user_id is None:
            return

        universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
        username_tag = obtener_username(user_id)

        # Obtener extractores disponibles
        try:
            from flota import obtener_flota
            flota = obtener_flota(user_id, universo_id)
            if not isinstance(flota, dict):
                flota = {}
        except Exception as e:
            logger.error(f"❌ [misiones_luna] Error obteniendo flota: {e}")
            flota = {}

        extractores = flota.get('extractor_mo', 0)

        # Obtener misiones activas
        misiones_activas = []
        try:
            todas = obtener_misiones_usuario(user_id, universo_id)
            if isinstance(todas, dict):
                for mid, m in todas.items():
                    if isinstance(m, dict) and m.get("tipo") == "extraccion_mo" and m.get("estado") == "en_vuelo":
                        misiones_activas.append(m)
        except Exception as e:
            logger.error(f"❌ [misiones_luna] Error obteniendo misiones activas: {e}")

        # Obtener lunas
        lunas = _obtener_lunas_usuario(user_id, universo_id)

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"🌑 <b>EXTRACCIÓN DE MATERIA OSCURA</b> - {username_tag}\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"📦 <b>EXTRACTORES DISPONIBLES:</b> {extractores}\n"
            f"✈️ <b>MISIONES ACTIVAS:</b> {len(misiones_activas)}\n"
            f"🌙 <b>LUNAS DISPONIBLES:</b> {len(lunas)}\n\n"
            f"⏱️ Tiempo de viaje: 25 min (ida) + 25 min (vuelta)\n"
            f"🌑 Probabilidad de éxito: 30%\n"
            f"🌑 MO obtenido: 1-20 unidades por éxito\n"
            f"⚠️ <b>El extractor se destruye al entregar la MO</b> (no regresa)\n"
            f"<i>Las naves NO regresan automáticamente tras la extracción.</i>\n\n"
            f"🌀 ──────────────── 🌀"
        )

        keyboard = []
        if extractores > 0 and lunas:
            keyboard.append([InlineKeyboardButton("🚀 ENVIAR EXTRACTORES", callback_data="exmo_enviar")])
        else:
            if extractores == 0:
                keyboard.append([InlineKeyboardButton("❌ Sin extractores", callback_data="noop")])
            elif not lunas:
                keyboard.append([InlineKeyboardButton("❌ Sin lunas", callback_data="noop")])

        keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")])

        if query:
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=IMAGEN_EXMO)
        elif message:
            await message.reply_text(mensaje, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")

    except Exception as e:
        logger.error(f"❌ [misiones_luna] Error en menu_extraccion_mo: {e}", exc_info=True)


# ============================================================
# SELECCIÓN DE LUNA Y CANTIDAD
# ============================================================

async def exmo_enviar_extractores(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Muestra las lunas disponibles para enviar extractores."""
    try:
        query = update.callback_query
        if not query:
            return
        await safe_answer(query)

        user_id = query.from_user.id
        universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

        try:
            from flota import obtener_flota
            flota = obtener_flota(user_id, universo_id)
            if not isinstance(flota, dict):
                flota = {}
        except Exception:
            flota = {}

        extractores = flota.get('extractor_mo', 0)

        if extractores == 0:
            mensaje = (
                "❌ No tienes extractores de MO disponibles.\n"
                "Construye extractores en el hangar."
            )
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="exmo_menu")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=IMAGEN_EXMO)
            return

        lunas = _obtener_lunas_usuario(user_id, universo_id)
        if not lunas:
            mensaje = (
                "❌ No tienes lunas disponibles.\n"
                "Construye una luna primero."
            )
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="exmo_menu")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=IMAGEN_EXMO)
            return

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"🌑 <b>SELECCIONAR LUNA</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"📦 Extractores disponibles: {extractores}\n\n"
            f"Selecciona una luna para enviar extractores:\n"
            f"<i>El dueño de la órbita será notificado.</i>\n\n"
            f"🌀 ──────────────── 🌀"
        )

        keyboard = []
        for luna in lunas[:10]:
            coords = luna.get("coordenadas", {})
            if not isinstance(coords, dict):
                coords = {}
            coord_str = f"{coords.get('galaxia', 1)}:{coords.get('sistema', 1)}:{coords.get('orbita', 1)}"
            nivel = luna.get("nivel_base", 1)
            luna_id = luna.get("id")
            propietario = luna.get("propietario_orbita")
            propietario_nombre = obtener_username(propietario) if propietario else "Desconocido"
            keyboard.append([
                InlineKeyboardButton(
                    f"🌙 {coord_str} (Nv.{nivel}) - @{propietario_nombre[:8]}",
                    callback_data=f"exmo_luna:{luna_id}:{coord_str}:{propietario if propietario else 0}"
                )
            ])

        keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="exmo_menu")])

        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=IMAGEN_EXMO)

    except Exception as e:
        logger.error(f"❌ [misiones_luna] Error en exmo_enviar_extractores: {e}", exc_info=True)


async def exmo_seleccionar_luna(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Selecciona una luna y muestra selector de cantidad."""
    try:
        query = update.callback_query
        if not query:
            return ConversationHandler.END
        await safe_answer(query)

        data = query.data
        partes = data.split(":")
        if len(partes) != 4:
            mensaje = "❌ Datos inválidos."
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="exmo_menu")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=IMAGEN_EXMO)
            return ConversationHandler.END

        luna_id = partes[1]
        coord_str = partes[2]

        # 🔒 FIX: parseo seguro de partes[3]
        defensor_id: Optional[int] = None
        if partes[3] != "0":
            parsed = _parse_int_seguro(partes[3])
            defensor_id = parsed  # puede ser None si falla

        # Guardar en contexto
        context.user_data['exmo_luna_id'] = luna_id
        context.user_data['exmo_coords_str'] = coord_str
        context.user_data['exmo_defensor_id'] = defensor_id

        # Obtener información de la luna
        universo_id = get_current_universo() or context.user_data.get('universo_id', 1)
        nivel_base = 1
        try:
            from luna import obtener_luna_por_id
            luna = obtener_luna_por_id(luna_id, universo_id)
            if isinstance(luna, dict):
                nivel_base = luna.get("nivel_base", 1)
        except Exception as e:
            logger.debug(f"⚠️ [misiones_luna] Error obteniendo luna: {e}")

        user_id = query.from_user.id
        try:
            from flota import obtener_flota
            flota = obtener_flota(user_id, universo_id)
            if not isinstance(flota, dict):
                flota = {}
        except Exception:
            flota = {}

        extractores = flota.get('extractor_mo', 0)
        max_extractores = min(10, extractores)

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"🌑 <b>SELECCIONAR CANTIDAD</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"📍 Luna: {coord_str}\n"
            f"📊 Nivel base: {nivel_base}\n"
            f"📦 Extractores disponibles: {extractores}\n"
            f"⚠️ Riesgo de interceptación: 70% (siempre falla con ese riesgo)\n"
            f"🌑 Éxito: 30% → 1-20 MO\n\n"
            f"Selecciona la cantidad de extractores a enviar:\n"
            f"(Máximo: {max_extractores})\n\n"
            f"🌀 ──────────────── 🌀"
        )

        keyboard = []
        opciones = [1, 2, 3, 5, 10]
        for op in opciones:
            if op <= max_extractores:
                keyboard.append([
                    InlineKeyboardButton(f"{op} EXTRACTORES", callback_data=f"exmo_cantidad:{op}")
                ])

        if max_extractores > 10:
            keyboard.append([
                InlineKeyboardButton(f"MAX ({max_extractores})", callback_data=f"exmo_cantidad:{max_extractores}")
            ])

        keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="exmo_enviar")])

        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=IMAGEN_EXMO)
        return ESTADO_EXMO_SELECCIONAR_CANTIDAD

    except Exception as e:
        logger.error(f"❌ [misiones_luna] Error en exmo_seleccionar_luna: {e}", exc_info=True)
        return ConversationHandler.END


async def exmo_seleccionar_cantidad(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Selecciona la cantidad de extractores."""
    try:
        query = update.callback_query
        if not query:
            return ConversationHandler.END
        await safe_answer(query)

        data = query.data
        partes = data.split(":")
        if len(partes) != 2:
            await safe_answer(query, "❌ Datos inválidos.", show_alert=True)
            return ConversationHandler.END

        # 🔒 FIX: int() con try/except
        cantidad = _parse_int_seguro(partes[1])
        if cantidad is None or cantidad <= 0:
            await safe_answer(query, "❌ Cantidad inválida.", show_alert=True)
            return ConversationHandler.END

        context.user_data['exmo_cantidad'] = cantidad
        return await exmo_mostrar_confirmacion(update, context)

    except Exception as e:
        logger.error(f"❌ [misiones_luna] Error en exmo_seleccionar_cantidad: {e}", exc_info=True)
        return ConversationHandler.END


async def exmo_mostrar_confirmacion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Muestra confirmación antes de enviar."""
    try:
        query = update.callback_query
        if query:
            await safe_answer(query)
            message = query.message
        else:
            message = update.message

        luna_id = context.user_data.get('exmo_luna_id')
        coord_str = context.user_data.get('exmo_coords_str')
        cantidad = context.user_data.get('exmo_cantidad', 0)
        defensor_id = context.user_data.get('exmo_defensor_id')

        if not luna_id or not coord_str or cantidad <= 0:
            mensaje = "❌ Datos incompletos."
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="exmo_menu")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=IMAGEN_EXMO)
            return ConversationHandler.END

        universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

        nivel_base = 1
        try:
            from luna import obtener_luna_por_id
            luna = obtener_luna_por_id(luna_id, universo_id)
            if isinstance(luna, dict):
                nivel_base = luna.get("nivel_base", 1)
        except Exception:
            pass

        defensor_nombre = obtener_username(defensor_id) if defensor_id else "Dueño desconocido"

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"🌑 <b>CONFIRMAR EXTRACCIÓN</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"📍 Luna: {coord_str}\n"
            f"👤 Dueño de la órbita: @{defensor_nombre}\n"
            f"📊 Nivel base: {nivel_base}\n"
            f"🚀 Extractores: {cantidad}\n"
            f"🌑 Probabilidad de éxito: 30%\n"
            f"🌑 MO posible: 1-20 unidades por éxito\n"
            f"⏱️ Tiempo de viaje: 25 min ida + 25 min vuelta\n\n"
            f"⚠️ <i>Si la misión tiene éxito, el extractor se destruye al entregar la MO.</i>\n"
            f"⚠️ <i>Si falla, el extractor también se pierde.</i>\n\n"
            f"🌀 ──────────────── 🌀"
        )

        keyboard = [
            [InlineKeyboardButton("✅ CONFIRMAR ENVÍO", callback_data="exmo_confirmar")],
            [InlineKeyboardButton("❌ CANCELAR", callback_data="exmo_menu")]
        ]

        if query:
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=IMAGEN_EXMO)
        elif message:
            await message.reply_text(mensaje, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML")

        return ESTADO_EXMO_CONFIRMAR

    except Exception as e:
        logger.error(f"❌ [misiones_luna] Error en exmo_mostrar_confirmacion: {e}", exc_info=True)
        return ConversationHandler.END


# ============================================================
# EJECUCIÓN DE LA MISIÓN (USANDO SISTEMA CENTRAL)
# ============================================================

async def exmo_confirmar_envio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Confirma el envío de extractores creando una misión en el sistema central."""
    try:
        query = update.callback_query
        if not query:
            return ConversationHandler.END
        await safe_answer(query)

        user_id = query.from_user.id
        universo_id = get_current_universo() or context.user_data.get('universo_id', 1)

        luna_id = context.user_data.get('exmo_luna_id')
        coord_str = context.user_data.get('exmo_coords_str')
        cantidad = context.user_data.get('exmo_cantidad', 0)
        defensor_id = context.user_data.get('exmo_defensor_id')

        if not luna_id or not coord_str or cantidad <= 0:
            mensaje = "❌ Datos incompletos."
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="exmo_menu")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=IMAGEN_EXMO)
            return ConversationHandler.END

        # Verificar extractores
        try:
            from flota import obtener_flota, guardar_flota
            flota = obtener_flota(user_id, universo_id)
            if not isinstance(flota, dict):
                flota = {}
        except Exception as e:
            logger.error(f"❌ [misiones_luna] Error importando flota: {e}")
            mensaje = "❌ Error interno: módulo de flota no disponible."
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="exmo_menu")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=IMAGEN_EXMO)
            return ConversationHandler.END

        extractores = flota.get('extractor_mo', 0)

        if extractores < cantidad:
            mensaje = (
                f"❌ No tienes suficientes extractores.\n"
                f"Disponibles: {extractores}\n"
                f"Seleccionados: {cantidad}"
            )
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="exmo_menu")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=IMAGEN_EXMO)
            return ConversationHandler.END

        # Descontar extractores
        # 🔒 FIX: max(0, ...) para evitar negativos
        flota['extractor_mo'] = max(0, extractores - cantidad)
        if flota['extractor_mo'] == 0:
            flota.pop('extractor_mo', None)
        guardar_flota(user_id, flota, universo_id)

        # Obtener coordenadas de la luna
        coords = {}
        try:
            from luna import obtener_luna_por_id
            luna = obtener_luna_por_id(luna_id, universo_id)
            if isinstance(luna, dict):
                coords = luna.get("coordenadas", {})
                if not isinstance(coords, dict):
                    coords = {}
        except Exception:
            pass

        if not coords:
            mensaje = "❌ No se pudieron obtener las coordenadas de la luna."
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="exmo_menu")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=IMAGEN_EXMO)
            return ConversationHandler.END

        # Obtener origen (planeta principal)
        try:
            from galaxia import obtener_planeta_principal
            origen = obtener_planeta_principal(user_id, universo_id)
        except Exception:
            origen = None

        if not origen:
            mensaje = "❌ No tienes planeta principal."
            keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="exmo_menu")]]
            await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=IMAGEN_EXMO)
            return ConversationHandler.END
        coords_origen = origen.get("coordenadas")

        # Calcular distancia
        try:
            from galaxia import calcular_distancia
            distancia = calcular_distancia(coords_origen, coords)
        except Exception:
            distancia = 0

        # Crear misión con tiempos fijos
        mision_id = f"mision_{int(time.time())}_{random.randint(1000, 9999)}"

        ahora = datetime.now()
        fin_ida = ahora + timedelta(seconds=TIEMPO_IDA_MO)
        fin_vuelta = fin_ida + timedelta(seconds=TIEMPO_VUELTA_MO)

        origen_coords_obj = Coordenadas.from_dict(coords_origen)
        destino_coords_obj = Coordenadas.from_dict(coords)

        naves_dict = {"extractor_mo": cantidad}
        flota_obj = Flota.from_dict(naves_dict)

        mision = Mision(
            id=mision_id,
            tipo=TipoMision.EXTRACCION_MO,
            atacante=user_id,
            defensor=defensor_id,
            origen_coords=origen_coords_obj,
            destino_coords=destino_coords_obj,
            naves=flota_obj,
            distancia=distancia,
            tiempo_ida=TIEMPO_IDA_MO,
            tiempo_vuelta=TIEMPO_VUELTA_MO,
            inicio=ahora,
            fin_ida=fin_ida,
            fin_vuelta=fin_vuelta,
            fase=FaseMision.IDA,
            estado=EstadoMision.EN_VUELO,
            deuterio_consumido=0,
            es_retirada=False,
        )

        # 🔒 FIX: setattr seguro para campos dinámicos
        _set_atributo_seguro(mision, "luna_id", luna_id)
        _set_atributo_seguro(mision, "cantidad_extractores", cantidad)
        _set_atributo_seguro(mision, "mo_obtenido", 0)
        _set_atributo_seguro(mision, "exito", False)

        # Guardar en el repositorio central
        guardar_mision(mision_id, mision.to_dict(), universo_id)

        # Notificar al defensor (dueño de la órbita) que se ha detectado extracción
        if defensor_id and defensor_id != user_id:
            try:
                await context.bot.send_message(
                    chat_id=defensor_id,
                    text=(
                        f"🌑 <b>¡EXTRACCIÓN DE MO DETECTADA!</b>\n\n"
                        f"👤 Atacante: @{obtener_username(user_id)}\n"
                        f"📍 Luna: {coord_str}\n"
                        f"🚀 Extractores enviados: {cantidad}\n"
                        f"⏱️ Llegada estimada: {fin_ida.strftime('%H:%M')}\n\n"
                        f"<i>Si tienes defensas, puedes interceptar la misión.</i>"
                    ),
                    parse_mode="HTML"
                )
            except Exception as e:
                logger.error(f"⚠️ [misiones_luna] Error notificando al defensor: {e}")

        # Limpiar contexto
        for key in ['exmo_luna_id', 'exmo_coords_str', 'exmo_cantidad', 'exmo_defensor_id']:
            context.user_data.pop(key, None)

        # Mensaje de confirmación
        tiempo_texto = formatear_tiempo_corto(TIEMPO_IDA_MO)

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"🌑 <b>EXTRACCIÓN ENVIADA</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"📍 Luna: {coord_str}\n"
            f"🚀 Extractores enviados: {cantidad}\n"
            f"⏱️ Tiempo de ida: {tiempo_texto}\n"
            f"📅 Llegada estimada: {fin_ida.strftime('%H:%M:%S')}\n\n"
            f"⚠️ Los extractores NO REGRESAN (se destruyen al entregar la MO o al fallar).\n"
            f"Recibirás el resultado cuando los extractores lleguen.\n\n"
            f"🌀 ──────────────── 🌀"
        )

        keyboard = [
            [InlineKeyboardButton("📋 VER MIS FLOTAS EN VUELO", callback_data="mision_ver")],
            [InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]
        ]

        await enviar_menu_con_foto(update, mensaje, keyboard, "HTML", imagen=IMAGEN_EXMO)
        return ConversationHandler.END

    except Exception as e:
        logger.error(f"❌ [misiones_luna] Error en exmo_confirmar_envio: {e}", exc_info=True)
        return ConversationHandler.END


# ============================================================
# PROCESAMIENTO DE LA MISIÓN (LLAMADO DESDE procesador.py)
# ============================================================

def procesar_extraccion_mo(mision: Mision, universo_id: int) -> Dict:
    """
    Procesa el resultado de una misión de extracción MO cuando llega al destino.
    Esta función es llamada desde procesador.py _procesar_evento_destino.

    ⚠️ REGLA: Los extractores se DESTRUYEN al llegar a destino (éxito o fracaso).
               No regresan al planeta. Por eso se asigna supervivientes_atacante = {}.
    """
    try:
        logger.info(f"🌑 Procesando extracción MO: {mision.id}")

        # Determinar éxito (30%)
        exito = random.random() < PROBABILIDAD_EXITO_MO

        mo_obtenido = 0
        if exito:
            mo_obtenido = random.randint(MO_MINIMO, MO_MAXIMO)

        # Guardar resultado en la misión
        mision.resultado = {
            "exito": exito,
            "mo_obtenido": mo_obtenido,
            "cantidad_extractores": getattr(mision, 'cantidad_extractores', 0),
            "defensor_id": mision.defensor,
            "atacante_id": mision.atacante,
            "coords": {
                "galaxia": mision.destino_coords.galaxia,
                "sistema": mision.destino_coords.sistema,
                "orbita": mision.destino_coords.orbita,
            },
        }

        # Si éxito, otorgar MO al atacante
        if exito and mo_obtenido > 0:
            try:
                from recursos import obtener_recursos_usuario, guardar_recursos_usuario
                recursos = obtener_recursos_usuario(mision.atacante, universo_id)
                if not isinstance(recursos, dict):
                    recursos = {}
                recursos["materia_oscura"] = recursos.get("materia_oscura", 0) + mo_obtenido
                guardar_recursos_usuario(mision.atacante, recursos, universo_id)
                logger.info(f"🌑 Otorgados {mo_obtenido} MO al usuario {mision.atacante}")
            except Exception as e:
                logger.error(f"❌ [misiones_luna] Error otorgando MO: {e}", exc_info=True)

        # ⚠️ EL EXTRACTOR SE DESTRUYE AL LLEGAR (ÉXITO O FRACASO)
        # 🔒 FIX: setattr seguro
        _set_atributo_seguro(mision, "supervivientes_atacante", {})

        return mision.resultado

    except Exception as e:
        logger.error(f"❌ [misiones_luna] Error en procesar_extraccion_mo: {e}", exc_info=True)
        return {"exito": False, "mo_obtenido": 0, "error": str(e)}


# ============================================================
# CALLBACK HANDLER
# ============================================================

async def exmo_callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Manejador de callbacks de extracción MO."""
    try:
        query = update.callback_query
        if not query:
            return
        data = query.data

        if data == "exmo_menu":
            await menu_extraccion_mo(update, context)
        elif data == "exmo_enviar":
            await exmo_enviar_extractores(update, context)
        elif data.startswith("exmo_luna:"):
            await exmo_seleccionar_luna(update, context)
        elif data.startswith("exmo_cantidad:"):
            await exmo_seleccionar_cantidad(update, context)
        elif data == "exmo_confirmar":
            await exmo_confirmar_envio(update, context)
        else:
            await safe_answer(query, "Opción no válida", show_alert=True)

    except Exception as e:
        logger.error(f"❌ [misiones_luna] Error en exmo_callback_handler: {e}", exc_info=True)


# ============================================================
# FUNCIONES DE COMPATIBILIDAD (para mantener el sistema antiguo)
# ============================================================

def obtener_misiones_mo(user_id: int, universo_id: int) -> Dict:
    """Obtiene las misiones de extracción MO del usuario desde el sistema central."""
    try:
        todas = obtener_misiones_usuario(user_id, universo_id)
        if not isinstance(todas, dict):
            return {}
        return {k: v for k, v in todas.items() if isinstance(v, dict) and v.get("tipo") == "extraccion_mo"}
    except Exception as e:
        logger.error(f"❌ [misiones_luna] Error en obtener_misiones_mo: {e}")
        return {}


def guardar_mision_mo(mision_id: str, mision_data: Dict, universo_id: int) -> bool:
    """Guarda una misión de extracción MO (usando sistema central)."""
    try:
        from modelos import Mision
        from base_datos import guardar_mision
        mision = Mision.from_dict(mision_data)
        guardar_mision(mision_id, mision.to_dict(), universo_id)
        return True
    except Exception as e:
        logger.error(f"❌ [misiones_luna] Error en guardar_mision_mo: {e}", exc_info=True)
        return False


def procesar_misiones_mo_background(universo_id: int = None):
    """
    Procesa misiones MO completadas (legacy, ahora se hace en procesador.py).
    Esta función se mantiene por compatibilidad pero no hace nada.
    """
    logger.info("procesar_misiones_mo_background llamado - ahora se usa el sistema central")
    # El procesamiento real se hace en procesador.py mediante _procesar_evento_destino


# ============================================================
# EXPORTAR
# ============================================================
__all__ = [
    'menu_extraccion_mo',
    'exmo_enviar_extractores',
    'exmo_seleccionar_luna',
    'exmo_seleccionar_cantidad',
    'exmo_mostrar_confirmacion',
    'exmo_confirmar_envio',
    'procesar_extraccion_mo',
    'exmo_callback_handler',
    'obtener_misiones_mo',
    'guardar_mision_mo',
    'procesar_misiones_mo_background',
    # Constantes
    'TIEMPO_IDA_MO',
    'TIEMPO_VUELTA_MO',
    'PROBABILIDAD_EXITO_MO',
    'MO_MINIMO',
    'MO_MAXIMO',
    'ESTADO_EXMO_SELECCIONAR_CANTIDAD',
    'ESTADO_EXMO_CONFIRMAR',
    # Helpers
    'safe_answer',
]


# ═══════════════════════════════════════════════════════════════════
# v7.33 — ALIASES que espera UltimateXnova.py (la extracción de MO
# quedaba desactivada con fallbacks vacíos porque faltaban estos nombres)
# ═══════════════════════════════════════════════════════════════════
extraccion_callback_handler = exmo_callback_handler
procesar_extraccion_background = procesar_misiones_mo_background


def obtener_conversation_handlers_misiones_luna():
    """La extracción de MO funciona por callbacks; sin ConversationHandlers."""
    return []
