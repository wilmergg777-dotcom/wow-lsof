# sistema_misiones/procesador.py
"""
Procesamiento de misiones completadas.
📸 TODOS LOS MENÚS CON IMAGEN (batallass.jpg)
🔧 SEPARADORES UNIFICADOS (20 caracteres)
🔒 FIX: os importado a nivel de módulo (antes NameError)
🔒 FIX: InlineKeyboardMarkup importado a nivel de módulo
🔒 FIX: mision.fase = FaseMision.VUELTA (enum) en vez de string "vuelta"
🔒 FIX: from edificios import obtener_edificios (antes defensa)
🔒 FIX: from investigaciones import obtener_nivel_investigacion (helper correcto)
🔒 FIX: mision.defensor puede ser None → obtener_username_seguro
🔒 FIX: except: → except Exception
🔒 FIX: try/except en _importar_modulo ampliado
🔒 FIX: __all__ añadido
"""

import os
import logging
import asyncio
import random
import importlib
from datetime import datetime, timedelta
from typing import List, Tuple, Optional, Dict, Any

from telegram import InlineKeyboardButton, InlineKeyboardMarkup

from log_config import setup_module_logger
logger = setup_module_logger(__name__)

from database import get_current_universo
from .base_datos import MisionRepository, registrar_baja
from .modelos import Mision, EstadoMision, FaseMision


# ============================================================
# IMAGEN POR DEFECTO
# ============================================================
IMAGEN_BATALLA = "themas/batallass.jpg"


# ============================================================
# HELPERS
# ============================================================

def _obtener_tipo_str(mision) -> str:
    """Obtiene el tipo de misión como string, manejando Enum o string."""
    try:
        tipo = mision.tipo
        if hasattr(tipo, 'value'):
            return tipo.value
        return str(tipo)
    except Exception:
        return "desconocido"


def _obtener_username_seguro(user_id) -> str:
    """🔒 FIX: wrapper seguro para obtener_username que tolera None."""
    if user_id is None:
        return "Desconocido"
    try:
        from auth_system import obtener_username
        return obtener_username(user_id)
    except Exception as e:
        logger.debug(f"⚠️ [procesador] obtener_username falló para {user_id}: {e}")
        return f"Usuario_{user_id}"


def _safe_dict(valor) -> Dict[str, Any]:
    """Garantiza dict."""
    return valor if isinstance(valor, dict) else {}


def _safe_int(valor, default: int = 0) -> int:
    """Convierte a int de forma segura."""
    try:
        return int(valor)
    except (ValueError, TypeError):
        return default


# ============================================================
# IMPORTACIONES DINÁMICAS PARA MÓDULOS OPCIONALES
# ============================================================

def _importar_modulo(nombre: str):
    """
    Intenta importar un módulo y devuelve el objeto o None si falla.
    🔒 FIX: captura más que ImportError (SyntaxError, Exception).
    """
    try:
        return importlib.import_module(f".{nombre}", package="sistema_misiones")
    except ImportError as e:
        logger.warning(f"⚠️ Módulo {nombre} no disponible: {e}")
        return None
    except Exception as e:
        logger.error(f"❌ Error inesperado importando {nombre}: {e}", exc_info=True)
        return None


# Cargar módulos opcionales
modulo_ataque = _importar_modulo("ataque")
modulo_expedicion = _importar_modulo("expedicion")
modulo_transporte = _importar_modulo("transporte")
modulo_despliegue = _importar_modulo("despliegue")
modulo_misiones_luna = _importar_modulo("misiones_luna")
modulo_recolector = _importar_modulo("recolector")


# ============================================================
# FUNCIONES WRAPPER PARA PROCESAR EVENTOS
# ============================================================

def _procesar_ataque(mision, universo_id):
    if modulo_ataque is None or not hasattr(modulo_ataque, 'procesar_ataque'):
        logger.warning("⚠️ procesar_ataque no disponible")
        return {"resultado": "error", "mensaje": "Módulo de ataque no disponible"}
    try:
        return modulo_ataque.procesar_ataque(mision, universo_id)
    except Exception as e:
        logger.error(f"❌ [procesador] Error en procesar_ataque: {e}", exc_info=True)
        return {"resultado": "error", "mensaje": str(e)}


def _procesar_expedicion(mision, universo_id):
    if modulo_expedicion is None or not hasattr(modulo_expedicion, 'procesar_expedicion'):
        logger.warning("⚠️ procesar_expedicion no disponible")
        return {"resultado": "error", "mensaje": "Módulo de expedición no disponible"}
    try:
        return modulo_expedicion.procesar_expedicion(mision, universo_id)
    except Exception as e:
        logger.error(f"❌ [procesador] Error en procesar_expedicion: {e}", exc_info=True)
        return {"resultado": "error", "mensaje": str(e)}


def _procesar_transporte(mision, universo_id):
    if modulo_transporte is None or not hasattr(modulo_transporte, 'procesar_transporte'):
        logger.warning("⚠️ procesar_transporte no disponible")
        return {"resultado": "error", "mensaje": "Módulo de transporte no disponible"}
    try:
        return modulo_transporte.procesar_transporte(mision, universo_id)
    except Exception as e:
        logger.error(f"❌ [procesador] Error en procesar_transporte: {e}", exc_info=True)
        return {"resultado": "error", "mensaje": str(e)}


def _procesar_despliegue(mision, universo_id):
    if modulo_despliegue is None or not hasattr(modulo_despliegue, 'procesar_despliegue'):
        logger.warning("⚠️ procesar_despliegue no disponible")
        return {"resultado": "error", "mensaje": "Módulo de despliegue no disponible"}
    try:
        return modulo_despliegue.procesar_despliegue(mision, universo_id)
    except Exception as e:
        logger.error(f"❌ [procesador] Error en procesar_despliegue: {e}", exc_info=True)
        return {"resultado": "error", "mensaje": str(e)}


def _procesar_flotas_estacionadas_vencidas(universo_id):
    if modulo_despliegue is None or not hasattr(modulo_despliegue, 'procesar_flotas_estacionadas_vencidas'):
        return
    try:
        return modulo_despliegue.procesar_flotas_estacionadas_vencidas(universo_id)
    except Exception as e:
        logger.error(f"❌ [procesador] Error procesando flotas vencidas: {e}", exc_info=True)


def _procesar_extraccion_mo(mision, universo_id):
    if modulo_misiones_luna is None or not hasattr(modulo_misiones_luna, 'procesar_extraccion_mo'):
        logger.warning("⚠️ procesar_extraccion_mo no disponible")
        return {"resultado": "error", "mensaje": "Módulo de extracción MO no disponible"}
    try:
        return modulo_misiones_luna.procesar_extraccion_mo(mision, universo_id)
    except Exception as e:
        logger.error(f"❌ [procesador] Error en procesar_extraccion_mo: {e}", exc_info=True)
        return {"resultado": "error", "mensaje": str(e)}


def _procesar_recoleccion(mision, universo_id):
    if modulo_recolector is None or not hasattr(modulo_recolector, 'procesar_recoleccion'):
        logger.warning("⚠️ procesar_recoleccion no disponible")
        return {"resultado": "error", "mensaje": "Módulo de recolección no disponible"}
    try:
        return modulo_recolector.procesar_recoleccion(mision, universo_id)
    except Exception as e:
        logger.error(f"❌ [procesador] Error en procesar_recoleccion: {e}", exc_info=True)
        return {"resultado": "error", "mensaje": str(e)}


# ============================================================
# FUNCIÓN AUXILIAR PARA ENVIAR MENÚ CON FOTO DESDE BOT
# ============================================================

async def enviar_menu_con_foto_for_bot(
    bot,
    chat_id,
    texto,
    keyboard,
    parse_mode="HTML",
    imagen=IMAGEN_BATALLA,
):
    """
    Envía un mensaje con foto y botones usando el bot.
    🔒 FIX: os importado, InlineKeyboardMarkup importado, try/except robusto.
    """
    if bot is None or chat_id is None:
        logger.warning("⚠️ [procesador] enviar_menu_con_foto_for_bot sin bot o chat_id")
        return

    try:
        from pathlib import Path

        BASE_DIR = Path(__file__).resolve().parent.parent
        ruta_imagen = os.path.join(BASE_DIR, imagen)
        if not os.path.exists(ruta_imagen):
            ruta_imagen = os.path.join(BASE_DIR, "themas", "batallass.jpg")

        # Intentar enviar con foto
        if os.path.exists(ruta_imagen):
            try:
                with open(ruta_imagen, 'rb') as foto:
                    await bot.send_photo(
                        chat_id=chat_id,
                        photo=foto,
                        caption=texto,
                        reply_markup=InlineKeyboardMarkup(keyboard) if keyboard else None,
                        parse_mode=parse_mode,
                    )
                return
            except Exception as e:
                logger.warning(f"⚠️ [procesador] Falló send_photo, intentando send_message: {e}")

        # Fallback: enviar solo texto
        await bot.send_message(
            chat_id=chat_id,
            text=texto,
            reply_markup=InlineKeyboardMarkup(keyboard) if keyboard else None,
            parse_mode=parse_mode,
        )
    except Exception as e:
        logger.error(f"❌ [procesador] Error enviando menú con foto: {e}", exc_info=True)


# ============================================================
# 🆕 PROCESAR IMPACTO DE MISILES
# ============================================================

async def _procesar_impacto_misiles(mision: Mision, universo_id: int, bot=None) -> Dict:
    """Procesa el impacto de misiles en el destino."""
    try:
        from defensa import obtener_defensas, guardar_defensas
        from utils import abreviar_numero

        defensor_id = mision.defensor
        cantidad_misiles = getattr(mision, 'cantidad_misiles', 0) or 0
        if cantidad_misiles == 0:
            try:
                cantidad_misiles = sum(mision.naves.to_dict().values())
            except Exception:
                cantidad_misiles = 0

        coords = mision.destino_coords
        coord_str = f"{coords.galaxia}:{coords.sistema}:{coords.orbita}"

        # Obtener defensas del defensor
        defensas = obtener_defensas(defensor_id, universo_id) if defensor_id else {}
        if not isinstance(defensas, dict):
            defensas = {}

        # Misiles interceptores del defensor
        interceptores = defensas.get('misil_interceptor', 0)

        # Calcular cuántos misiles son interceptados
        interceptores_usados = min(interceptores, cantidad_misiles)
        misiles_efectivos = cantidad_misiles - interceptores_usados

        # Restar interceptores usados
        defensas['misil_interceptor'] = max(0, interceptores - interceptores_usados)

        # Destruir defensas con los misiles efectivos
        defensas_destruidas: Dict[str, int] = {}
        if misiles_efectivos > 0:
            defensas_lista = [
                d for d, c in defensas.items()
                if c > 0 and d not in ['misil_interceptor', 'misil_interplanetario']
            ]
            for _ in range(misiles_efectivos):
                if defensas_lista:
                    defensa_sel = random.choice(defensas_lista)
                    defensas[defensa_sel] = max(0, defensas.get(defensa_sel, 0) - 1)
                    defensas_destruidas[defensa_sel] = defensas_destruidas.get(defensa_sel, 0) + 1
                    if defensas[defensa_sel] == 0:
                        defensas_lista.remove(defensa_sel)
                else:
                    break

        if defensor_id:
            guardar_defensas(defensor_id, defensas, universo_id)

        resultado = {
            "resultado": "impacto",
            "misiles_enviados": cantidad_misiles,
            "interceptores_usados": interceptores_usados,
            "misiles_efectivos": misiles_efectivos,
            "defensas_destruidas": defensas_destruidas,
            "total_defensas_destruidas": sum(defensas_destruidas.values()),
        }

        # Botones
        keyboard = [
            [InlineKeyboardButton("📋 INFORME DE BATALLA", callback_data=f"batalla_informe:{mision.id}")],
            [InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")],
        ]

        # Notificar al defensor
        if bot and defensor_id:
            try:
                atacante_nombre = _obtener_username_seguro(mision.atacante)
                texto_defensor = (
                    f"💥 <b>¡IMPACTO DE MISILES!</b>\n\n"
                    f"📍 Coordenadas: {coord_str}\n"
                    f"👤 Atacante: @{atacante_nombre}\n"
                    f"🚀 Misiles lanzados: {cantidad_misiles}\n"
                    f"🛡️ Misiles interceptados: {interceptores_usados}\n"
                    f"💥 Defensas destruidas: {sum(defensas_destruidas.values())}\n"
                )
                if defensas_destruidas:
                    texto_defensor += "\n📋 <b>Defensas destruidas:</b>\n"
                    try:
                        from defensa import CONFIG_DEFENSAS
                        for def_name, cant in defensas_destruidas.items():
                            if cant > 0:
                                config = CONFIG_DEFENSAS.get(def_name, {}) if isinstance(CONFIG_DEFENSAS, dict) else {}
                                if not isinstance(config, dict):
                                    config = {}
                                icono = config.get("icono", "🛡️")
                                nombre = config.get("nombre", def_name)
                                texto_defensor += f"   {icono} {nombre}: {cant}\n"
                    except Exception:
                        pass
                texto_defensor += f"\n📋 Misión ID: {mision.id}"

                await enviar_menu_con_foto_for_bot(
                    bot, defensor_id, texto_defensor, keyboard, "HTML", IMAGEN_BATALLA
                )
            except Exception as e:
                logger.error(f"❌ [procesador] Error notificando defensor misiles: {e}", exc_info=True)

        # Notificar al atacante
        if bot:
            try:
                defensor_nombre = _obtener_username_seguro(defensor_id)
                texto_atacante = (
                    f"💥 <b>RESULTADO DE ATAQUE CON MISILES</b>\n\n"
                    f"🎯 Objetivo: {coord_str}\n"
                    f"👤 Defensor: @{defensor_nombre}\n"
                    f"🚀 Misiles lanzados: {cantidad_misiles}\n"
                    f"🛡️ Misiles interceptados: {interceptores_usados}\n"
                    f"💥 Defensas destruidas: {sum(defensas_destruidas.values())}\n"
                )
                if defensas_destruidas:
                    texto_atacante += "\n📋 <b>Defensas destruidas:</b>\n"
                    try:
                        from defensa import CONFIG_DEFENSAS
                        for def_name, cant in defensas_destruidas.items():
                            if cant > 0:
                                config = CONFIG_DEFENSAS.get(def_name, {}) if isinstance(CONFIG_DEFENSAS, dict) else {}
                                if not isinstance(config, dict):
                                    config = {}
                                icono = config.get("icono", "🛡️")
                                nombre = config.get("nombre", def_name)
                                texto_atacante += f"   {icono} {nombre}: {cant}\n"
                    except Exception:
                        pass
                texto_atacante += f"\n📋 Misión ID: {mision.id}"

                await enviar_menu_con_foto_for_bot(
                    bot, mision.atacante, texto_atacante, keyboard, "HTML", IMAGEN_BATALLA
                )
            except Exception as e:
                logger.error(f"❌ [procesador] Error notificando atacante misiles: {e}", exc_info=True)

        return resultado

    except Exception as e:
        logger.error(f"❌ [procesador] Error en _procesar_impacto_misiles: {e}", exc_info=True)
        return {"resultado": "error", "mensaje": str(e)}


# ============================================================
# FUNCIÓN PRINCIPAL
# ============================================================

async def procesar_misiones_completadas(
    universo_id: Optional[int] = None,
    bot=None,
) -> List[Tuple[str, Mision, Optional[Dict]]]:
    """
    Procesa todas las misiones que han llegado a su destino o han regresado.
    """
    logger.info("🔍 [DEBUG] ====== INICIO procesar_misiones_completadas ======")

    try:
        if universo_id is None:
            universo_id = get_current_universo()
        logger.info(f"🔍 [DEBUG] Universo ID: {universo_id}")

        repo = MisionRepository(universo_id)
        misiones = repo.get_en_vuelo()
        logger.info(f"🔍 [DEBUG] Misiones en vuelo encontradas: {len(misiones)}")

        ahora = datetime.now()
        completadas: List[Tuple[str, Mision, Optional[Dict]]] = []

        # Procesar flotas estacionadas vencidas
        try:
            _procesar_flotas_estacionadas_vencidas(universo_id)
        except Exception as e:
            logger.error(f"❌ [procesador] Error procesando flotas estacionadas: {e}", exc_info=True)

        for mision in misiones:
            try:
                tipo_str = _obtener_tipo_str(mision)

                # ===== VERIFICAR FASE DE IDA =====
                if mision.esta_en_ida() and ahora >= mision.fin_ida:
                    logger.info(f"✅ Misión {mision.id} lista para procesar en destino")

                    resultado = await _procesar_evento_destino(mision, universo_id, bot)

                    if resultado:
                        mision.resultado = resultado

                    # MISILES: sin vuelta
                    if tipo_str == "misiles":
                        mision.estado = EstadoMision.COMPLETADA
                        repo.save(mision)
                        completadas.append((mision.id, mision, resultado))
                        logger.info(f"💥 Misión de misiles completada: {mision.id}")
                        continue

                    # EXPEDICIÓN CON EXPLOSIÓN: sin vuelta
                    if tipo_str == "expedicion" and resultado and resultado.get("evento") == "explosion":
                        mision.estado = EstadoMision.COMPLETADA
                        repo.save(mision)
                        completadas.append((mision.id, mision, resultado))
                        logger.info(f"💥 Expedición con explosión completada: {mision.id}")
                        continue

                    # ESPIONAJE: sin vuelta
                    if tipo_str == "espionaje":
                        mision.estado = EstadoMision.COMPLETADA
                        repo.save(mision)
                        completadas.append((mision.id, mision, resultado))
                        logger.info(f"🕵️ Espionaje completado: {mision.id}")
                        continue

                    # DESPLIEGUE / DESPLIEGUE INTERNO: sin vuelta
                    if tipo_str in ["despliegue", "despliegue_interno"]:
                        mision.estado = EstadoMision.COMPLETADA
                        repo.save(mision)
                        completadas.append((mision.id, mision, resultado))
                        logger.info(f"🚀 Despliegue completado: {mision.id}")
                        continue

                    # DESPLIEGUE DEFENSIVO: sin vuelta
                    if tipo_str == "despliegue_defensivo":
                        mision.estado = EstadoMision.COMPLETADA
                        repo.save(mision)
                        completadas.append((mision.id, mision, resultado))
                        logger.info(f"🛡️ Despliegue defensivo completado: {mision.id}")
                        if bot:
                            try:
                                await _notificar_despliegue_defensivo_llegada(mision, universo_id, bot)
                            except Exception as e:
                                logger.error(f"❌ [procesador] Error notificando despliegue defensivo: {e}", exc_info=True)
                        continue

                    # EXTRACCIÓN MO: sin vuelta
                    if tipo_str == "extraccion_mo":
                        mision.estado = EstadoMision.COMPLETADA
                        repo.save(mision)
                        completadas.append((mision.id, mision, resultado))
                        logger.info(f"🌑 Extracción MO completada: {mision.id}")
                        if bot:
                            try:
                                await _notificar_extraccion_mo(mision, universo_id, bot)
                            except Exception as e:
                                logger.error(f"❌ [procesador] Error notificando extracción MO: {e}", exc_info=True)
                        continue

                    # RECICLAJE: sin vuelta
                    if tipo_str == "recolector":
                        mision.estado = EstadoMision.COMPLETADA
                        repo.save(mision)
                        completadas.append((mision.id, mision, resultado))
                        logger.info(f"💰 Reciclaje completado: {mision.id}")
                        if bot:
                            try:
                                await _notificar_reciclaje(mision, universo_id, bot)
                            except Exception as e:
                                logger.error(f"❌ [procesador] Error notificando reciclaje: {e}", exc_info=True)
                        continue

                    # OTRAS MISIONES: avanzar a vuelta
                    # 🔒 FIX: usar FaseMision.VUELTA (enum)
                    naves_vuelta = mision.supervivientes_atacante or mision.naves.to_dict()
                    mision.fase = FaseMision.VUELTA
                    mision.naves_vuelta = naves_vuelta
                    mision.fin_vuelta = ahora + timedelta(seconds=mision.tiempo_vuelta)
                    repo.save(mision)
                    logger.info(f"🔄 Misión avanzada a vuelta: {mision.id}")

                # ===== VERIFICAR FASE DE VUELTA =====
                elif mision.esta_en_vuelta() and ahora >= mision.fin_vuelta:
                    logger.info(f"✅ Misión {mision.id} completando vuelta")
                    if mision.naves_vuelta:
                        try:
                            from .misiones_base import devolver_naves_origen
                            devolver_naves_origen(mision, universo_id)
                            logger.info(f"✅ Naves devueltas al origen: {mision.id}")
                            if bot:
                                await _notificar_regreso(mision, universo_id, bot)
                            else:
                                logger.warning("⚠️ No hay bot para notificar regreso")
                        except Exception as e:
                            logger.error(f"❌ [procesador] Error devolviendo naves: {e}", exc_info=True)

                    mision.estado = EstadoMision.COMPLETADA
                    repo.save(mision)
                    completadas.append((mision.id, mision, mision.resultado))
                    logger.info(f"✅ Misión completada: {mision.id}")

            except Exception as e:
                logger.error(f"❌ [procesador] Error procesando misión {mision.id}: {e}", exc_info=True)

        logger.info(f"🔍 [DEBUG] ====== FIN procesar_misiones_completadas, completadas: {len(completadas)} ======")
        return completadas

    except Exception as e:
        logger.error(f"❌ [procesador] Error en procesar_misiones_completadas: {e}", exc_info=True)
        return []


async def _procesar_evento_destino(mision: Mision, universo_id: int, bot=None) -> Optional[Dict]:
    """Procesa el evento que ocurre en el destino según el tipo de misión."""
    tipo_str = _obtener_tipo_str(mision)
    logger.info(f"🔍 [DEBUG] _procesar_evento_destino: {mision.id}, tipo: {tipo_str}")

    try:
        if tipo_str in ["ataque", "ataque_sac"]:
            resultado = _procesar_ataque(mision, universo_id)
            if resultado and _safe_dict(resultado.get("bajas_atacante")):
                registrar_baja(mision.atacante, mision.id, resultado["bajas_atacante"], universo_id)
            if resultado and _safe_dict(resultado.get("bajas_defensor")):
                registrar_baja(mision.defensor, mision.id, resultado["bajas_defensor"], universo_id)
            if resultado:
                try:
                    from .misiones_base import registrar_ataque_historial
                    coords = {
                        "galaxia": mision.destino_coords.galaxia,
                        "sistema": mision.destino_coords.sistema,
                        "orbita": mision.destino_coords.orbita,
                    }
                    resultado["naves_enviadas"] = mision.naves.to_dict()
                    registrar_ataque_historial(mision.atacante, coords, tipo_str, resultado, universo_id)
                except Exception as e:
                    logger.warning(f"⚠️ [procesador] registrar_ataque_historial falló: {e}")

                try:
                    from .ranking import registrar_batalla_ranking
                    registrar_batalla_ranking(
                        mision_id=mision.id,
                        atacante_id=mision.atacante,
                        defensor_id=mision.defensor,
                        coords=coords,
                        resultado=resultado,
                        universo_id=universo_id,
                        es_sac=(tipo_str == "ataque_sac"),
                        participantes_sac=getattr(mision, 'participantes_sac', []),
                    )
                except ImportError:
                    logger.warning("⚠️ Ranking no disponible para registrar batalla")
                except Exception as e:
                    logger.error(f"❌ [procesador] Error registrando batalla en ranking: {e}")

            if bot:
                await _notificar_batalla(mision, resultado, universo_id, bot)
            return resultado

        elif tipo_str == "expedicion":
            return _procesar_expedicion(mision, universo_id)

        elif tipo_str in ["transporte", "transporte_interno"]:
            resultado = _procesar_transporte(mision, universo_id)
            if bot and resultado:
                await _notificar_transporte_llegada(mision, resultado, universo_id, bot)
            return resultado

        elif tipo_str in ["despliegue", "despliegue_defensivo", "despliegue_interno"]:
            return _procesar_despliegue(mision, universo_id)

        elif tipo_str == "misiles":
            return await _procesar_impacto_misiles(mision, universo_id, bot)

        elif tipo_str == "espionaje":
            return await _procesar_espionaje(mision, universo_id, bot)

        elif tipo_str == "extraccion_mo":
            return _procesar_extraccion_mo(mision, universo_id)

        elif tipo_str == "recolector":
            return _procesar_recoleccion(mision, universo_id)

        else:
            logger.warning(f"⚠️ Tipo de misión desconocido: {tipo_str}")
            return {"resultado": "desconocido", "mensaje": f"Tipo no reconocido: {tipo_str}"}

    except Exception as e:
        logger.error(f"❌ [procesador] Error en _procesar_evento_destino para {mision.id}: {e}", exc_info=True)
        return {"resultado": "error", "mensaje": f"Error procesando misión: {str(e)}"}


# ============================================================
# NOTIFICACIÓN DE BATALLA (RESUMEN CORTO + BOTÓN)
# ============================================================

async def _notificar_batalla(mision: Mision, resultado: Dict, universo_id: int, bot):
    """Envía un resumen corto de la batalla con botón al informe detallado."""
    if not resultado or not bot:
        return

    try:
        from utils import abreviar_numero

        atacante_id = mision.atacante
        defensor_id = mision.defensor
        coords = mision.destino_coords
        coord_str = f"{coords.galaxia}:{coords.sistema}:{coords.orbita}"

        atacante_nombre = _obtener_username_seguro(atacante_id)
        defensor_nombre = _obtener_username_seguro(defensor_id)

        resultado_str = resultado.get("resultado", "desconocido")
        bajas_atacante = _safe_dict(resultado.get("bajas_atacante"))
        bajas_defensor = _safe_dict(resultado.get("bajas_defensor"))
        defensas_destruidas = _safe_dict(resultado.get("defensas_destruidas"))
        botin = _safe_dict(resultado.get("botin"))
        escombros = _safe_dict(resultado.get("escombros_generados"))
        prob_luna = resultado.get("probabilidad_luna", 0)
        luna_creada = resultado.get("luna_creada", False)
        puntos = resultado.get("puntos_batalla", 0)

        total_bajas_atacante = sum(bajas_atacante.values())
        total_bajas_defensor = sum(bajas_defensor.values())
        total_defensas_destruidas = sum(defensas_destruidas.values())
        total_botin = sum(botin.values())

        mensaje = (
            f"⚔️ ──────────────── ⚔️\n"
            f"<b>RESUMEN DE BATALLA</b>\n"
            f"⚔️ ──────────────── ⚔️\n\n"
            f"🎯 Objetivo: [{coord_str}]\n"
            f"👤 Defensor: @{defensor_nombre}\n"
            f"📊 Resultado: <b>{resultado_str.upper().replace('_', ' ')}</b>\n\n"
            f"💀 <b>BAJAS</b>\n"
            f"   Atacante: {total_bajas_atacante} naves\n"
            f"   Defensor: {total_bajas_defensor} naves"
        )
        if total_defensas_destruidas > 0:
            mensaje += f" + {total_defensas_destruidas} defensas"
        mensaje += "\n\n"

        if total_botin > 0:
            mensaje += f"💰 <b>BOTÍN</b>: +{abreviar_numero(total_botin)} recursos\n\n"

        if sum(escombros.values()) > 0:
            mensaje += f"🌑 <b>ESCOMBROS</b>: {abreviar_numero(escombros.get('metal', 0))}M + {abreviar_numero(escombros.get('cristal', 0))}C\n\n"

        mensaje += f"🌙 <b>LUNA</b>: {prob_luna * 100:.1f}% {'✅ CREADA' if luna_creada else '❌ No'}\n"
        if puntos > 0:
            mensaje += f"⭐ <b>PUNTOS</b>: +{puntos}\n"
        mensaje += f"\n━━━━━━━━━━━━━━━━━━━━\n"
        mensaje += f"📋 Misión ID: {mision.id}"

        keyboard = [
            [InlineKeyboardButton("📋 INFORME DE BATALLA", callback_data=f"batalla_informe:{mision.id}")],
            [InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")],
        ]

        # Enviar al atacante
        await enviar_menu_con_foto_for_bot(
            bot, atacante_id, mensaje, keyboard, "HTML", IMAGEN_BATALLA
        )

        # Enviar al defensor (reemplazar BOTÍN por RECURSOS PERDIDOS)
        mensaje_defensor = mensaje.replace("BOTÍN", "RECURSOS PERDIDOS")
        if total_botin > 0:
            mensaje_defensor = mensaje_defensor.replace("+", "-")
        await enviar_menu_con_foto_for_bot(
            bot, defensor_id, mensaje_defensor, keyboard, "HTML", IMAGEN_BATALLA
        )

        logger.info(f"📨 Resumen de batalla enviado a {atacante_id} y {defensor_id}")

    except Exception as e:
        logger.error(f"❌ [procesador] Error en _notificar_batalla: {e}", exc_info=True)


# ============================================================
# INFORME DETALLADO DE MISILES
# ============================================================

async def _mostrar_informe_misiles(mision: Mision, resultado: Dict, universo_id: int):
    """Muestra el informe detallado de un ataque con misiles."""
    try:
        from utils import abreviar_numero
        from defensa import CONFIG_DEFENSAS

        atacante_id = mision.atacante
        defensor_id = mision.defensor
        coords = mision.destino_coords
        coord_str = f"{coords.galaxia}:{coords.sistema}:{coords.orbita}"
        origen_coords = mision.origen_coords
        origen_str = f"{origen_coords.galaxia}:{origen_coords.sistema}:{origen_coords.orbita}"

        atacante_nombre = _obtener_username_seguro(atacante_id)
        defensor_nombre = _obtener_username_seguro(defensor_id)

        misiles_enviados = resultado.get("misiles_enviados", 0)
        interceptores_usados = resultado.get("interceptores_usados", 0)
        defensas_destruidas = _safe_dict(resultado.get("defensas_destruidas"))

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"💥 <b>INFORME DE ATAQUE CON MISILES</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"👤 <b>ATACANTE:</b> @{atacante_nombre}\n"
            f"📍 <b>Origen:</b> [{origen_str}]\n\n"
            f"👤 <b>DEFENSOR:</b> @{defensor_nombre}\n"
            f"📍 <b>Destino:</b> [{coord_str}]\n\n"
            f"🚀 Misiles lanzados: {misiles_enviados}\n"
            f"🛡️ Misiles interceptados: {interceptores_usados}\n"
            f"💥 Misiles efectivos: {misiles_enviados - interceptores_usados}\n\n"
            f"🛡️ <b>DEFENSAS DESTRUIDAS</b>\n"
        )

        if defensas_destruidas:
            try:
                for def_name, cant in defensas_destruidas.items():
                    if cant > 0:
                        config = CONFIG_DEFENSAS.get(def_name, {}) if isinstance(CONFIG_DEFENSAS, dict) else {}
                        if not isinstance(config, dict):
                            config = {}
                        icono = config.get("icono", "🛡️")
                        nombre = config.get("nombre", def_name)
                        mensaje += f"   {icono} {nombre}: {cant}\n"
            except Exception:
                pass
        else:
            mensaje += "   Ninguna defensa destruida\n"

        mensaje += f"\n📋 Misión ID: {mision.id}\n"
        mensaje += f"\n🌀 ──────────────── 🌀"

        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
        return mensaje, keyboard

    except Exception as e:
        logger.error(f"❌ [procesador] Error en _mostrar_informe_misiles: {e}", exc_info=True)
        return "❌ Error generando informe de misiles.", [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]


# ============================================================
# MOSTRAR INFORME DETALLADO DE BATALLA
# ============================================================

async def _mostrar_informe_detallado(mision: Mision, resultado: Dict, universo_id: int, bot=None, update=None):
    """
    Muestra el informe detallado de la batalla con rondas.
    Si es un ataque con misiles, redirige a _mostrar_informe_misiles.
    """
    if not resultado:
        return None, None

    # ===== DETECTAR ATAQUE CON MISILES =====
    if resultado.get("resultado") == "impacto":
        return await _mostrar_informe_misiles(mision, resultado, universo_id)

    try:
        from utils import abreviar_numero
        from flota import CONFIG_NAVES
        from defensa import CONFIG_DEFENSAS

        atacante_id = mision.atacante
        defensor_id = mision.defensor
        coords = mision.destino_coords
        coord_str = f"{coords.galaxia}:{coords.sistema}:{coords.orbita}"
        origen_coords = mision.origen_coords
        origen_str = f"{origen_coords.galaxia}:{origen_coords.sistema}:{origen_coords.orbita}"

        atacante_nombre = _obtener_username_seguro(atacante_id)
        defensor_nombre = _obtener_username_seguro(defensor_id)

        resultado_str = resultado.get("resultado", "desconocido")
        rondas = resultado.get("rondas", [])
        bajas_atacante = _safe_dict(resultado.get("bajas_atacante"))
        bajas_defensor = _safe_dict(resultado.get("bajas_defensor"))
        defensas_destruidas = _safe_dict(resultado.get("defensas_destruidas"))
        botin = _safe_dict(resultado.get("botin"))
        escombros = _safe_dict(resultado.get("escombros_generados"))
        prob_luna = resultado.get("probabilidad_luna", 0)
        luna_creada = resultado.get("luna_creada", False)
        puntos = resultado.get("puntos_batalla", 0)
        botin_limitado = resultado.get("botin_limitado_por_capacidad", False)
        botin_original = _safe_dict(resultado.get("botin_original"))

        mensaje = (
            f"🌀 ──────────────── 🌀\n"
            f"📋 <b>INFORME DE ENFRENTAMIENTO</b>\n"
            f"🌀 ──────────────── 🌀\n\n"
            f"👤 <b>ATACANTE:</b> @{atacante_nombre}\n"
            f"📍 <b>Origen:</b> [{origen_str}]\n\n"
            f"👤 <b>DEFENSOR:</b> @{defensor_nombre}\n"
            f"📍 <b>Destino:</b> [{coord_str}]\n\n"
        )

        # Rondas
        if isinstance(rondas, list) and rondas:
            for ronda in rondas:
                if not isinstance(ronda, dict):
                    continue
                num = ronda.get("ronda", 1)
                mensaje += f"━━━━━━━━━━━━━━━━━━━━\n"
                mensaje += f"<b>📊 RONDA {num}</b>\n"
                mensaje += f"━━━━━━━━━━━━━━━━━━━━\n"

                mensaje += f"🚀 <b>ATACANTE</b>\n"
                bajas_r = _safe_dict(ronda.get("bajas_atacante"))
                if bajas_r:
                    try:
                        for nave, cant in bajas_r.items():
                            if cant > 0:
                                config = CONFIG_NAVES.get(nave, {}) if isinstance(CONFIG_NAVES, dict) else {}
                                if not isinstance(config, dict):
                                    config = {}
                                icono = config.get("icono", "🚀")
                                nombre = config.get("nombre", nave)
                                mensaje += f"   {icono} {nombre}: pierde {cant}\n"
                    except Exception:
                        pass
                else:
                    mensaje += "   Ninguna baja\n"

                mensaje += f"\n🛡️ <b>DEFENSOR</b>\n"
                bajas_r = _safe_dict(ronda.get("bajas_defensor"))
                def_r = _safe_dict(ronda.get("defensas_destruidas"))
                if bajas_r:
                    try:
                        for nave, cant in bajas_r.items():
                            if cant > 0:
                                config = CONFIG_NAVES.get(nave, {}) if isinstance(CONFIG_NAVES, dict) else {}
                                if not isinstance(config, dict):
                                    config = {}
                                icono = config.get("icono", "🚀")
                                nombre = config.get("nombre", nave)
                                mensaje += f"   {icono} {nombre}: pierde {cant}\n"
                    except Exception:
                        pass
                if def_r:
                    try:
                        for def_name, cant in def_r.items():
                            if cant > 0:
                                config = CONFIG_DEFENSAS.get(def_name, {}) if isinstance(CONFIG_DEFENSAS, dict) else {}
                                if not isinstance(config, dict):
                                    config = {}
                                icono = config.get("icono", "🛡️")
                                nombre = config.get("nombre", def_name)
                                mensaje += f"   {icono} {nombre}: pierde {cant} 💥\n"
                    except Exception:
                        pass
                if not bajas_r and not def_r:
                    mensaje += "   Ninguna baja\n"

                dano_a = ronda.get("dano_atacante", 0)
                dano_d = ronda.get("dano_defensor", 0)
                mensaje += f"\n💥 <b>DAÑO INFLIGIDO</b>\n"
                mensaje += f"   Atacante: {dano_a}\n"
                mensaje += f"   Defensor: {dano_d}\n\n"
        else:
            mensaje += f"━━━━━━━━━━━━━━━━━━━━\n"
            mensaje += f"<b>📊 DESARROLLO DEL COMBATE</b>\n"
            mensaje += f"━━━━━━━━━━━━━━━━━━━━\n"
            if bajas_atacante or bajas_defensor or defensas_destruidas:
                if bajas_atacante:
                    mensaje += f"🚀 Atacante pierde {sum(bajas_atacante.values())} naves\n"
                if bajas_defensor:
                    mensaje += f"🛡️ Defensor pierde {sum(bajas_defensor.values())} naves\n"
                if defensas_destruidas:
                    mensaje += f"🛡️ Defensor pierde {sum(defensas_destruidas.values())} defensas\n"
            else:
                mensaje += "No se registraron bajas\n"
            mensaje += "\n"

        # Resultado final
        mensaje += f"━━━━━━━━━━━━━━━━━━━━\n"
        mensaje += f"<b>🏆 RESULTADO FINAL</b>\n"
        mensaje += f"━━━━━━━━━━━━━━━━━━━━\n"
        mensaje += f"⚔️ <b>{resultado_str.upper().replace('_', ' ')}</b>\n\n"

        total_ba = sum(bajas_atacante.values()) if bajas_atacante else 0
        total_bd = sum(bajas_defensor.values()) if bajas_defensor else 0
        total_dd = sum(defensas_destruidas.values()) if defensas_destruidas else 0
        mensaje += f"💀 <b>BAJAS TOTALES</b>\n"
        mensaje += f"   Atacante: {total_ba} naves\n"
        if total_bd > 0 or total_dd > 0:
            dt = f" + {total_dd} defensas" if total_dd > 0 else ""
            mensaje += f"   Defensor: {total_bd} naves{dt}\n"
        mensaje += "\n"

        # Botín
        if botin and sum(botin.values()) > 0:
            mensaje += f"💰 <b>BOTÍN OBTENIDO</b> (70% de recursos)\n"
            for recurso, cant in botin.items():
                if cant > 0:
                    icono = "🔩" if recurso == "metal" else "💎" if recurso == "cristal" else "🧪"
                    mensaje += f"   {icono} {recurso.capitalize()}: +{abreviar_numero(cant)}\n"
            if botin_limitado and botin_original:
                t_orig = sum(botin_original.values())
                t_bot = sum(botin.values())
                mensaje += f"   <i>Capacidad: {abreviar_numero(t_bot)} usados de {abreviar_numero(t_orig)}</i>\n"
            mensaje += "\n"

        # Escombros
        if escombros and sum(escombros.values()) > 0:
            mensaje += f"🌑 <b>ESCOMBROS GENERADOS</b>\n"
            mensaje += f"   🔩 Metal: {abreviar_numero(escombros.get('metal', 0))}\n"
            mensaje += f"   💎 Cristal: {abreviar_numero(escombros.get('cristal', 0))}\n"
            mensaje += f"   <i>Acumulados en la órbita del defensor</i>\n\n"

        # Luna
        mensaje += f"🌙 <b>PROBABILIDAD DE LUNA</b>: {prob_luna * 100:.1f}%\n"
        mensaje += f"   (Mínimo 20% para crear luna)\n"
        mensaje += f"   {'✅ ¡Se ha creado una luna!' if luna_creada else '❌ No se formó luna'}\n\n"

        if puntos > 0:
            mensaje += f"⭐ <b>PUNTOS DE BATALLA</b>: +{puntos}\n\n"

        mensaje += f"━━━━━━━━━━━━━━━━━━━━\n"

        keyboard = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]
        return mensaje, keyboard

    except Exception as e:
        logger.error(f"❌ [procesador] Error en _mostrar_informe_detallado: {e}", exc_info=True)
        return "❌ Error generando informe.", [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]


# ============================================================
# NOTIFICACIONES
# ============================================================

async def _notificar_transporte_llegada(mision: Mision, resultado: Dict, universo_id: int, bot):
    if not bot:
        return
    try:
        from utils import abreviar_numero

        receptor_id = mision.defensor
        if not receptor_id:
            return

        recursos_entregados = _safe_dict(resultado.get("recursos_entregados"))
        if not recursos_entregados or sum(recursos_entregados.values()) == 0:
            return

        atacante_nombre = _obtener_username_seguro(mision.atacante)
        coords = mision.origen_coords
        coord_origen = f"{coords.galaxia}:{coords.sistema}:{coords.orbita}"

        texto_recursos = ""
        for recurso, cantidad in recursos_entregados.items():
            if cantidad > 0:
                icono = "🔩" if recurso == "metal" else "💎" if recurso == "cristal" else "🧪"
                texto_recursos += f"   {icono} {recurso.capitalize()}: +{abreviar_numero(cantidad)}\n"

        mensaje = (
            f"📦 <b>¡RECURSOS RECIBIDOS!</b>\n\n"
            f"👤 Remitente: @{atacante_nombre}\n"
            f"📍 Origen: {coord_origen}\n"
            f"📦 Recursos entregados:\n{texto_recursos}\n"
            f"📋 Misión ID: {mision.id}"
        )

        await bot.send_message(chat_id=receptor_id, text=mensaje, parse_mode="HTML")
        logger.info(f"📨 Notificación de transporte enviada al receptor {receptor_id}")
    except Exception as e:
        logger.error(f"❌ [procesador] Error en _notificar_transporte_llegada: {e}", exc_info=True)


async def _notificar_despliegue_defensivo_llegada(mision: Mision, universo_id: int, bot):
    if not bot:
        return
    try:
        from flota import CONFIG_NAVES

        defensor_id = mision.defensor
        if not defensor_id:
            return

        atacante_nombre = _obtener_username_seguro(mision.atacante)
        coords = mision.destino_coords
        coord_destino = f"{coords.galaxia}:{coords.sistema}:{coords.orbita}"

        naves = mision.naves.to_dict()
        texto_naves = ""
        for nave, cantidad in naves.items():
            if cantidad > 0:
                config = CONFIG_NAVES.get(nave, {}) if isinstance(CONFIG_NAVES, dict) else {}
                if not isinstance(config, dict):
                    config = {}
                icono = config.get("icono", "🚀")
                nombre = config.get("nombre", nave)
                texto_naves += f"   {icono} {nombre}: {cantidad}\n"

        t_est = mision.tiempo_estacionamiento or 0
        if t_est:
            texto_tiempo = f"{t_est // 3600}h"
        else:
            texto_tiempo = "Indefinido"

        mensaje = (
            f"🛡️ <b>¡DEFENSAS RECIBIDAS!</b>\n\n"
            f"👤 Aliado: @{atacante_nombre}\n"
            f"📍 Destino: {coord_destino}\n"
            f"🚀 Naves estacionadas:\n{texto_naves}\n"
            f"⏱️ Estacionamiento: {texto_tiempo}\n\n"
            f"<i>Estas naves defenderán tu planeta.</i>\n"
            f"📋 Misión ID: {mision.id}"
        )

        await bot.send_message(chat_id=defensor_id, text=mensaje, parse_mode="HTML")
        logger.info(f"📨 Notificación de despliegue defensivo enviada al aliado {defensor_id}")
    except Exception as e:
        logger.error(f"❌ [procesador] Error en _notificar_despliegue_defensivo_llegada: {e}", exc_info=True)


async def _notificar_extraccion_mo(mision: Mision, universo_id: int, bot):
    if not bot:
        return
    try:
        resultado = _safe_dict(mision.resultado)
        exito = resultado.get("exito", False)
        cantidad_mo = resultado.get("mo_obtenido", 0)

        atacante_id = mision.atacante
        defensor_id = mision.defensor
        coords = mision.destino_coords
        coord_destino = f"{coords.galaxia}:{coords.sistema}:{coords.orbita}"

        atacante_nombre = _obtener_username_seguro(atacante_id)
        defensor_nombre = _obtener_username_seguro(defensor_id)

        if exito:
            mensaje_atacante = (
                f"🌑 <b>¡EXTRACCIÓN MO EXITOSA!</b>\n\n"
                f"🎯 Objetivo: {coord_destino}\n"
                f"👤 Defensor: @{defensor_nombre}\n"
                f"✅ Has extraído <b>{cantidad_mo}</b> unidades de MO.\n\n"
                f"📋 Misión ID: {mision.id}"
            )
        else:
            mensaje_atacante = (
                f"🌑 <b>EXTRACCIÓN MO FALLIDA</b>\n\n"
                f"🎯 Objetivo: {coord_destino}\n"
                f"👤 Defensor: @{defensor_nombre}\n"
                f"❌ No se encontró MO.\n\n"
                f"📋 Misión ID: {mision.id}"
            )

        if defensor_id:
            if exito:
                mensaje_defensor = (
                    f"🌑 <b>¡EXTRACCIÓN MO EXITOSA DEL ATACANTE!</b>\n\n"
                    f"👤 Atacante: @{atacante_nombre}\n"
                    f"📍 Origen: {coord_destino}\n"
                    f"⚠️ Extrajo <b>{cantidad_mo}</b> unidades de MO.\n\n"
                    f"📋 Misión ID: {mision.id}"
                )
            else:
                mensaje_defensor = (
                    f"🌑 <b>EXTRACCIÓN MO FALLIDA DEL ATACANTE</b>\n\n"
                    f"👤 Atacante: @{atacante_nombre}\n"
                    f"📍 Origen: {coord_destino}\n"
                    f"✅ No obtuvo nada.\n\n"
                    f"📋 Misión ID: {mision.id}"
                )
            try:
                await bot.send_message(chat_id=defensor_id, text=mensaje_defensor, parse_mode="HTML")
            except Exception as e:
                logger.error(f"❌ [procesador] Error notificando MO defensor: {e}")

        try:
            await bot.send_message(chat_id=atacante_id, text=mensaje_atacante, parse_mode="HTML")
            logger.info(f"📨 Notificación MO enviada al atacante {atacante_id}")
        except Exception as e:
            logger.error(f"❌ [procesador] Error notificando MO atacante: {e}")
    except Exception as e:
        logger.error(f"❌ [procesador] Error en _notificar_extraccion_mo: {e}", exc_info=True)


async def _notificar_reciclaje(mision: Mision, universo_id: int, bot):
    if not bot:
        return
    try:
        from utils import abreviar_numero

        resultado = _safe_dict(mision.resultado)
        recursos_recogidos = _safe_dict(resultado.get("recursos_recogidos"))
        deuterio_generado = resultado.get("deuterio_generado", 0)
        escombros_restantes = _safe_dict(resultado.get("escombros_restantes"))

        atacante_id = mision.atacante
        defensor_id = mision.defensor
        coords = mision.destino_coords
        coord_destino = f"{coords.galaxia}:{coords.sistema}:{coords.orbita}"

        atacante_nombre = _obtener_username_seguro(atacante_id)
        defensor_nombre = _obtener_username_seguro(defensor_id)

        texto_recursos = ""
        for recurso, cantidad in recursos_recogidos.items():
            if cantidad > 0:
                icono = "🔩" if recurso == "metal" else "💎" if recurso == "cristal" else "🧪"
                texto_recursos += f"   {icono} {recurso.capitalize()}: {abreviar_numero(cantidad)}\n"
        if deuterio_generado > 0:
            texto_recursos += f"   🧪 Deuterio (10%): {abreviar_numero(deuterio_generado)}\n"

        mensaje_recolector = (
            f"💰 <b>RECICLAJE COMPLETADO</b>\n\n"
            f"🎯 Órbita: {coord_destino}\n"
            f"👤 Propietario: @{defensor_nombre}\n"
            f"📦 Recursos recogidos:\n{texto_recursos if texto_recursos else '   Ninguno'}\n"
        )
        if escombros_restantes and sum(escombros_restantes.values()) > 0:
            mensaje_recolector += f"⚠️ <b>Escombros restantes</b>\n"
        else:
            mensaje_recolector += "✅ Todos los escombros han sido recogidos.\n"
        mensaje_recolector += f"\n📋 Misión ID: {mision.id}"

        if defensor_id and defensor_id != atacante_id:
            mensaje_defensor = (
                f"💰 <b>RECICLAJE DE ESCOMBROS EN TU ÓRBITA</b>\n\n"
                f"👤 Recolector: @{atacante_nombre}\n"
                f"📍 Órbita: {coord_destino}\n"
                f"📦 Recursos recogidos:\n{texto_recursos if texto_recursos else '   Ninguno'}\n"
                f"\n📋 Misión ID: {mision.id}"
            )
            try:
                await bot.send_message(chat_id=defensor_id, text=mensaje_defensor, parse_mode="HTML")
            except Exception as e:
                logger.error(f"❌ [procesador] Error notificando reciclaje al dueño: {e}")

        try:
            await bot.send_message(chat_id=atacante_id, text=mensaje_recolector, parse_mode="HTML")
            logger.info(f"📨 Notificación de reciclaje enviada al recolector {atacante_id}")
        except Exception as e:
            logger.error(f"❌ [procesador] Error notificando reciclaje al recolector: {e}")
    except Exception as e:
        logger.error(f"❌ [procesador] Error en _notificar_reciclaje: {e}", exc_info=True)


async def _notificar_regreso(mision: Mision, universo_id: int, bot):
    if not bot:
        return
    try:
        from utils import abreviar_numero
        from flota import CONFIG_NAVES

        user_id = mision.atacante
        coords = mision.origen_coords
        coord_str = f"{coords.galaxia}:{coords.sistema}:{coords.orbita}"

        naves_regresan = mision.naves_vuelta or {}
        total_naves = sum(naves_regresan.values())
        naves_enviadas = mision.naves.to_dict()
        total_enviadas = sum(naves_enviadas.values())

        naves_texto = ""
        if naves_regresan:
            for nave, cant in naves_regresan.items():
                if cant > 0:
                    config = CONFIG_NAVES.get(nave, {}) if isinstance(CONFIG_NAVES, dict) else {}
                    if not isinstance(config, dict):
                        config = {}
                    icono = config.get("icono", "🚀")
                    nombre = config.get("nombre", nave)
                    naves_texto += f"   {icono} {nombre}: {cant}\n"
        else:
            naves_texto = "   Ninguna nave regresó\n"

        botin = _safe_dict(mision.resultado.get("botin") if mision.resultado else {})
        botin_texto = ""
        if botin and sum(botin.values()) > 0:
            for recurso, cant in botin.items():
                if cant > 0:
                    icono = "🔩" if recurso == "metal" else "💎" if recurso == "cristal" else "🧪"
                    botin_texto += f"   {icono} {recurso.capitalize()}: {abreviar_numero(cant)}\n"
        else:
            botin_texto = "   Sin recursos\n"

        tipo_nombre = mision.tipo.value.upper() if hasattr(mision.tipo, 'value') else str(mision.tipo).upper()

        mensaje = (
            f"🔄 <b>TUS NAVES HAN REGRESADO</b>\n\n"
            f"📍 Origen: {coord_str}\n"
            f"📊 Misión: {tipo_nombre}\n"
            f"📅 Llegada: {datetime.now().strftime('%H:%M:%S')}\n\n"
            f"🚀 <b>NAVES QUE REGRESARON</b>:\n"
            f"{naves_texto}\n"
            f"📦 Total: {total_naves} naves (de {total_enviadas} enviadas)\n\n"
            f"💰 <b>RECURSOS TRAÍDOS</b>:\n"
            f"{botin_texto}"
        )

        await bot.send_message(chat_id=user_id, text=mensaje, parse_mode="HTML")
        logger.info(f"📨 Notificación de regreso enviada a {user_id}")
    except Exception as e:
        logger.error(f"❌ [procesador] Error en _notificar_regreso: {e}", exc_info=True)


# ============================================================
# ESPIONAJE
# ============================================================

async def _procesar_espionaje(mision: Mision, universo_id: int, bot=None) -> Dict:
    try:
        from utils import abreviar_numero
        from flota import obtener_flota, CONFIG_NAVES
        from recursos import obtener_recursos_usuario
        from defensa import obtener_defensas, CONFIG_DEFENSAS
        # 🔒 FIX: import correcto de edificios
        from edificios import obtener_niveles_edificios
        # 🔒 FIX: investigaciones correctas
        from investigaciones import obtener_datos_investigacion

        atacante_id = mision.atacante
        defensor_id = mision.defensor
        coords = mision.destino_coords
        coord_str = f"{coords.galaxia}:{coords.sistema}:{coords.orbita}"

        atacante_nombre = _obtener_username_seguro(atacante_id)
        defensor_nombre = _obtener_username_seguro(defensor_id)

        sondas_enviadas = _safe_dict(mision.sondas_enviadas)
        sondas_normales_atacante = sondas_enviadas.get("sonda_espionaje", 0)
        sondas_avanzadas_atacante = sondas_enviadas.get("sonda_espionaje_avanzada", 0)
        total_sondas_atacante = sondas_normales_atacante + sondas_avanzadas_atacante

        flota_defensor = obtener_flota(defensor_id, universo_id) if defensor_id else {}
        if not isinstance(flota_defensor, dict):
            flota_defensor = {}
        sondas_normales_defensor = flota_defensor.get("sonda_espionaje", 0)
        sondas_avanzadas_defensor = flota_defensor.get("sonda_espionaje_avanzada", 0)

        prob_base = 0.30
        bonus_ataque = min(sondas_avanzadas_atacante * 0.05, 0.50)
        penalizacion_normal = min(sondas_normales_defensor * 0.02, 0.30)
        penalizacion_avanzada = min(sondas_avanzadas_defensor * 0.04, 0.40)

        # Bonus por tecnología de espionaje del atacante
        nivel_tecnologia = 0
        try:
            datos_inv = obtener_datos_investigacion(atacante_id, universo_id)
            if isinstance(datos_inv, dict):
                investigaciones = datos_inv.get("investigaciones", {})
                if isinstance(investigaciones, dict):
                    nivel_tecnologia = investigaciones.get('tecnologia_espionaje', 0)
        except Exception as e:
            logger.debug(f"⚠️ [procesador] Error obteniendo tecnología espionaje: {e}")
        bonus_tecnologia = nivel_tecnologia * 0.02

        prob_exito = prob_base + bonus_ataque + bonus_tecnologia - penalizacion_normal - penalizacion_avanzada
        prob_exito = max(0.05, min(0.95, prob_exito))

        exito = random.random() < prob_exito

        resultado = {
            "exito": exito,
            "probabilidad": prob_exito,
            "sondas_enviadas": sondas_enviadas,
            "sondas_atacante": {"normales": sondas_normales_atacante, "avanzadas": sondas_avanzadas_atacante},
            "sondas_defensor": {"normales": sondas_normales_defensor, "avanzadas": sondas_avanzadas_defensor},
        }

        info_defensor = {}
        if exito and defensor_id:
            try:
                recursos = obtener_recursos_usuario(defensor_id, universo_id)
                flota = obtener_flota(defensor_id, universo_id)
                defensas = obtener_defensas(defensor_id, universo_id)
                edificios = obtener_niveles_edificios(defensor_id, universo_id)

                info_defensor = {
                    "recursos": recursos if isinstance(recursos, dict) else {},
                    "flota": {k: v for k, v in flota.items() if v > 0} if isinstance(flota, dict) else {},
                    "defensas": {k: v for k, v in defensas.items() if v > 0} if isinstance(defensas, dict) else {},
                    "edificios": edificios if isinstance(edificios, dict) else {},
                }
                resultado["info_defensor"] = info_defensor
            except Exception as e:
                logger.error(f"❌ [procesador] Error obteniendo info del defensor: {e}", exc_info=True)

        await _notificar_espionaje(mision, resultado, info_defensor, bot, coord_str, atacante_nombre, defensor_nombre)

        mision.resultado = resultado
        return resultado

    except Exception as e:
        logger.error(f"❌ [procesador] Error en _procesar_espionaje: {e}", exc_info=True)
        return {"exito": False, "error": str(e)}


async def _notificar_espionaje(mision: Mision, resultado: Dict, info_defensor: Dict, bot, coord_str: str, atacante_nombre: str, defensor_nombre: str):
    if not bot:
        return
    try:
        from utils import abreviar_numero
        from flota import CONFIG_NAVES
        from defensa import CONFIG_DEFENSAS

        exito = resultado.get("exito", False)
        prob_exito = resultado.get("probabilidad", 0)
        sondas_enviadas = _safe_dict(resultado.get("sondas_enviadas"))
        total_sondas = sum(sondas_enviadas.values()) if sondas_enviadas else 0
        sondas_normales = sondas_enviadas.get("sonda_espionaje", 0)
        sondas_avanzadas = sondas_enviadas.get("sonda_espionaje_avanzada", 0)

        mensaje_atacante = (
            f"🕵️ ──────────────── 🕵️\n"
            f"<b>INFORME DE ESPIONAJE</b>\n"
            f"🕵️ ──────────────── 🕵️\n\n"
            f"🎯 Objetivo: {coord_str}\n"
            f"👤 Defensor: @{defensor_nombre}\n"
            f"📊 Probabilidad de éxito: {prob_exito * 100:.1f}%\n"
        )

        if exito and info_defensor:
            mensaje_atacante += "\n✅ <b>¡ESPIONAJE EXITOSO!</b>\n\n"

            recursos = _safe_dict(info_defensor.get("recursos"))
            if recursos:
                mensaje_atacante += "💎 <b>Recursos:</b>\n"
                mensaje_atacante += f"   🔩 Metal: {abreviar_numero(recursos.get('metal', 0))}\n"
                mensaje_atacante += f"   💎 Cristal: {abreviar_numero(recursos.get('cristal', 0))}\n"
                mensaje_atacante += f"   🧪 Deuterio: {abreviar_numero(recursos.get('deuterio', 0))}\n"

            flota = _safe_dict(info_defensor.get("flota"))
            if flota:
                mensaje_atacante += "\n🚀 <b>Flota:</b>\n"
                for nave, cant in list(flota.items())[:5]:
                    config = CONFIG_NAVES.get(nave, {}) if isinstance(CONFIG_NAVES, dict) else {}
                    if not isinstance(config, dict):
                        config = {}
                    icono = config.get("icono", "🚀")
                    nombre = config.get("nombre", nave)
                    mensaje_atacante += f"   {icono} {nombre}: {cant}\n"
                if len(flota) > 5:
                    mensaje_atacante += f"   ... y {len(flota) - 5} tipos más\n"

            defensas = _safe_dict(info_defensor.get("defensas"))
            if defensas:
                mensaje_atacante += "\n🛡️ <b>Defensas:</b>\n"
                for def_id, cant in list(defensas.items())[:5]:
                    config = CONFIG_DEFENSAS.get(def_id, {}) if isinstance(CONFIG_DEFENSAS, dict) else {}
                    if not isinstance(config, dict):
                        config = {}
                    icono = config.get("icono", "🛡️")
                    nombre = config.get("nombre", def_id)
                    mensaje_atacante += f"   {icono} {nombre}: {cant}\n"
                if len(defensas) > 5:
                    mensaje_atacante += f"   ... y {len(defensas) - 5} tipos más\n"

            edificios = _safe_dict(info_defensor.get("edificios"))
            if edificios:
                mensaje_atacante += "\n🏗️ <b>Edificios (niveles):</b>\n"
                for edif, nivel in list(edificios.items())[:3]:
                    mensaje_atacante += f"   • {edif.replace('_', ' ').title()}: {nivel}\n"
                if len(edificios) > 3:
                    mensaje_atacante += f"   ... y {len(edificios) - 3} más\n"
        else:
            mensaje_atacante += "\n❌ <b>¡ESPIONAJE FALLIDO!</b>\n"
            mensaje_atacante += "Las sondas fueron detectadas y destruidas.\n"

        mensaje_atacante += f"\n━━━━━━━━━━━━━━━━━━━━\n"
        mensaje_atacante += f"📋 Misión ID: {mision.id}"

        keyboard = []
        if exito and info_defensor:
            keyboard.append([
                InlineKeyboardButton("🎮 SIMULAR COMBATE", callback_data=f"simular_combate:{mision.id}")
            ])
        keyboard.append([InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")])

        mensaje_defensor = (
            f"🕵️ <b>¡HAS SIDO ESPIADO!</b>\n\n"
            f"📍 Coordenadas: {coord_str}\n"
            f"👤 Espía: @{atacante_nombre}\n"
            f"📊 Resultado: {'✅ ÉXITO' if exito else '❌ FRACASO'}\n"
            f"🚀 Sondas enviadas: {total_sondas}\n"
            f"   🛸 Normales: {sondas_normales}\n"
            f"   🚀 Avanzadas: {sondas_avanzadas}\n"
            f"📊 Probabilidad: {prob_exito * 100:.1f}%\n"
            f"{'✅ El espía obtuvo información.' if exito else '❌ El espía fue detectado.'}"
        )
        keyboard_defensor = [[InlineKeyboardButton("◀️ VOLVER", callback_data="menu_misiones")]]

        await enviar_menu_con_foto_for_bot(
            bot, mision.atacante, mensaje_atacante, keyboard, "HTML", IMAGEN_BATALLA
        )
        if mision.defensor:
            await enviar_menu_con_foto_for_bot(
                bot, mision.defensor, mensaje_defensor, keyboard_defensor, "HTML", IMAGEN_BATALLA
            )
        logger.info(f"📨 Notificaciones espionaje enviadas")

    except Exception as e:
        logger.error(f"❌ [procesador] Error en _notificar_espionaje: {e}", exc_info=True)


# ============================================================
# FUNCIONES EXISTENTES
# ============================================================

async def procesar_mision_especifica(mision_id: str, universo_id: Optional[int] = None, bot=None) -> Optional[Dict]:
    try:
        if universo_id is None:
            universo_id = get_current_universo()

        repo = MisionRepository(universo_id)
        mision = repo.get(mision_id)

        if not mision:
            logger.warning(f"⚠️ Misión no encontrada: {mision_id}")
            return None

        if mision.estado != EstadoMision.EN_VUELO:
            logger.warning(f"⚠️ La misión no está en vuelo: {mision_id}")
            return None

        ahora = datetime.now()
        tipo_str = _obtener_tipo_str(mision)

        if mision.esta_en_ida():
            mision.fin_ida = ahora
            resultado = await _procesar_evento_destino(mision, universo_id, bot)
            if resultado:
                mision.resultado = resultado

            if tipo_str in ["misiles", "despliegue", "despliegue_interno", "espionaje", "extraccion_mo", "recolector"]:
                mision.estado = EstadoMision.COMPLETADA
                repo.save(mision)
                return resultado

            naves_vuelta = mision.supervivientes_atacante or mision.naves.to_dict()
            # 🔒 FIX: usar enum
            mision.fase = FaseMision.VUELTA
            mision.naves_vuelta = naves_vuelta
            mision.fin_vuelta = ahora + timedelta(seconds=mision.tiempo_vuelta)
            repo.save(mision)
            return resultado

        elif mision.esta_en_vuelta():
            mision.fin_vuelta = ahora
            if mision.naves_vuelta:
                try:
                    from .misiones_base import devolver_naves_origen
                    devolver_naves_origen(mision, universo_id)
                    if bot:
                        await _notificar_regreso(mision, universo_id, bot)
                except Exception as e:
                    logger.error(f"❌ [procesador] Error devolviendo naves: {e}", exc_info=True)

            mision.estado = EstadoMision.COMPLETADA
            repo.save(mision)
            return mision.resultado

        return None

    except Exception as e:
        logger.error(f"❌ [procesador] Error en procesar_mision_especifica: {e}", exc_info=True)
        return None


def limpiar_misiones_antiguas(universo_id: Optional[int] = None, dias: int = 30) -> int:
    try:
        if universo_id is None:
            universo_id = get_current_universo()

        from .config import MISIONES_FLOTA_FILE
        from database import load_json, save_json

        data = load_json(MISIONES_FLOTA_FILE, {}, universo_id=universo_id)
        if not isinstance(data, dict):
            return 0

        ahora = datetime.now()
        eliminadas = 0

        for mision_id, mision_data in list(data.items()):
            if not isinstance(mision_data, dict):
                continue
            if mision_data.get("estado") == "completada":
                try:
                    fin_vuelta = datetime.fromisoformat(mision_data["fin_vuelta"])
                    if (ahora - fin_vuelta).days > dias:
                        del data[mision_id]
                        eliminadas += 1
                except (KeyError, ValueError, TypeError):
                    try:
                        fin_ida = datetime.fromisoformat(mision_data["fin_ida"])
                        if (ahora - fin_ida).days > dias:
                            del data[mision_id]
                            eliminadas += 1
                    except Exception:
                        pass

        if eliminadas > 0:
            save_json(MISIONES_FLOTA_FILE, data, universo_id=universo_id)
            logger.info(f"🧹 Eliminadas {eliminadas} misiones antiguas en universo {universo_id}")

        return eliminadas
    except Exception as e:
        logger.error(f"❌ [procesador] Error en limpiar_misiones_antiguas: {e}", exc_info=True)
        return 0


# ============================================================
# EXPORTAR
# ============================================================
__all__ = [
    'procesar_misiones_completadas',
    'procesar_mision_especifica',
    'limpiar_misiones_antiguas',
    'enviar_menu_con_foto_for_bot',
    '_mostrar_informe_detallado',
    '_procesar_impacto_misiles',
    '_procesar_espionaje',
]
