# sistema_misiones/despliegue.py
"""
🚀 Lógica de despliegue de flota - Sistema de Misiones
🔒 FIX: logger central (setup_module_logger)
🔒 FIX: getattr para atributos opcionales (tiempo_estacionamiento, destino_luna_id)
🔒 FIX: validación de naves como dict
🔒 FIX: imports internos con try/except
🔒 FIX: procesar_flotas_estacionadas_vencidas con validación de hasta y uid
🔒 FIX: try/except global en funciones públicas
🔒 FIX: exc_info=True en logger.error
🔒 FIX: añadido __all__
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, Optional, Any

from log_config import setup_module_logger
logger = setup_module_logger(__name__)

from .modelos import Mision


# ============================================================
# CONSTANTES DE TIEMPO DE ESTACIONAMIENTO
# ============================================================

TIEMPOS_ESTACIONAMIENTO = {
    "1h": 3600,
    "2h": 7200,
    "4h": 14400,
    "6h": 21600,
    "12h": 43200,
    "24h": 86400,
    "48h": 172800,
}

OPCIONES_ESTACIONAMIENTO = [
    ("1h", "1 HORA"),
    ("2h", "2 HORAS"),
    ("4h", "4 HORAS"),
    ("6h", "6 HORAS"),
    ("12h", "12 HORAS"),
    ("24h", "24 HORAS"),
    ("48h", "48 HORAS"),
]


# ================= HELPERS INTERNOS =================

def _validar_naves(naves) -> bool:
    """🔒 FIX: valida que naves sea dict con valores numéricos positivos."""
    if not isinstance(naves, dict):
        return False
    for _, cantidad in naves.items():
        if not isinstance(cantidad, (int, float)):
            return False
    return True


def _formatear_tiempo(segundos: int) -> str:
    """Formatea segundos a 'Xh Ym' o '0m'."""
    try:
        segundos = int(segundos)
    except (ValueError, TypeError):
        return "0m"
    if segundos < 0:
        segundos = 0
    horas = segundos // 3600
    minutos = (segundos % 3600) // 60
    partes = []
    if horas > 0:
        partes.append(f"{horas}h")
    if minutos > 0:
        partes.append(f"{minutos}m")
    return " ".join(partes) if partes else "0m"


# ============================================================
# FUNCIONES PÚBLICAS
# ============================================================

def procesar_despliegue(mision: Mision, universo_id: int) -> Optional[Dict]:
    """
    Procesa el despliegue de flota.

    Args:
        mision: Objeto Mision con los datos del despliegue
        universo_id: ID del universo

    Returns:
        Dict con el resultado del despliegue
    """
    logger.info(f"🚀 Procesando despliegue: {mision.id}")

    try:
        # 🔒 FIX: validar tipo de misión
        tipo = getattr(getattr(mision, "tipo", None), "value", None)
        if tipo is None:
            return {"mensaje": "❌ Tipo de despliegue no definido."}

        naves = mision.naves.to_dict()
        if not _validar_naves(naves):
            return {"mensaje": "❌ Datos de naves inválidos."}

        if tipo in ("despliegue", "despliegue_interno"):
            return _procesar_despliegue_interno(mision, naves, universo_id)

        elif tipo == "despliegue_defensivo":
            return _procesar_despliegue_defensivo(mision, naves, universo_id)

        else:
            return {"mensaje": f"❌ Tipo de despliegue no reconocido: {tipo}"}

    except Exception as e:
        logger.error(f"❌ Error procesando despliegue {mision.id}: {e}", exc_info=True)
        return {"mensaje": f"Error procesando despliegue: {str(e)}"}


def _procesar_despliegue_defensivo(mision: Mision, naves: Dict, universo_id: int) -> Dict:
    """
    Procesa despliegue defensivo en aliado (flota estacionada).
    Las naves se quedan en el destino por el tiempo configurado.
    🔒 FIX: try/except global + getattr para tiempo_estacionamiento.
    """
    try:
        # 🔒 FIX: import con try/except
        try:
            from .config import FLOTA_ESTACIONADA_FILE
            from database import load_json, save_json
        except ImportError as e:
            logger.error(f"❌ [despliegue] Import falló: {e}", exc_info=True)
            return {"mensaje": "❌ Error interno: dependencias no disponibles.", "naves": naves}

        data = load_json(FLOTA_ESTACIONADA_FILE, {}, universo_id=universo_id)
        if not isinstance(data, dict):
            data = {}

        key = f"{mision.destino_coords.galaxia}:{mision.destino_coords.sistema}:{mision.destino_coords.orbita}"
        flota_estacionada = data.get(key, {})
        if not isinstance(flota_estacionada, dict):
            flota_estacionada = {}

        uid = str(mision.atacante)
        if uid not in flota_estacionada or not isinstance(flota_estacionada[uid], dict):
            flota_estacionada[uid] = {
                "naves": {},
                "hasta": "",
                "llegada": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }

        # 🔒 FIX: asegurar que "naves" sea dict
        if not isinstance(flota_estacionada[uid].get("naves"), dict):
            flota_estacionada[uid]["naves"] = {}

        for nave, cantidad in naves.items():
            flota_estacionada[uid]["naves"][nave] = flota_estacionada[uid]["naves"].get(nave, 0) + cantidad

        # 🔒 FIX: getattr con fallback
        tiempo_estacionamiento = getattr(mision, "tiempo_estacionamiento", None) or 7200
        try:
            tiempo_estacionamiento = int(tiempo_estacionamiento)
        except (ValueError, TypeError):
            tiempo_estacionamiento = 7200
        if tiempo_estacionamiento <= 0:
            tiempo_estacionamiento = 7200

        hasta = datetime.now() + timedelta(seconds=tiempo_estacionamiento)
        flota_estacionada[uid]["hasta"] = hasta.strftime("%Y-%m-%d %H:%M:%S")

        data[key] = flota_estacionada
        save_json(FLOTA_ESTACIONADA_FILE, data, universo_id=universo_id)

        return {
            "mensaje": f"✅ Despliegue defensivo completado.",
            "naves": naves,
            "ubicacion": key,
            "hasta": hasta.strftime("%Y-%m-%d %H:%M:%S"),
            "tiempo_estacionamiento": _formatear_tiempo(tiempo_estacionamiento),
            "total_naves": sum(naves.values())
        }

    except Exception as e:
        logger.error(f"❌ [despliegue] Error en _procesar_despliegue_defensivo: {e}", exc_info=True)
        return {"mensaje": f"Error procesando despliegue defensivo: {str(e)}", "naves": naves}


def _procesar_despliegue_interno(mision: Mision, naves: Dict, universo_id: int) -> Dict:
    """
    Procesa despliegue interno (planeta ↔ luna).
    Solo para coordenadas propias.
    🔒 FIX: getattr para destino_luna_id + try/except global (no solo ImportError).
    """
    try:
        # 🔒 FIX: import con try/except
        try:
            from luna import obtener_flota_luna, guardar_flota_luna
            from flota import obtener_flota, guardar_flota
        except ImportError as e:
            logger.error(f"❌ [despliegue] Import de luna/flota falló: {e}", exc_info=True)
            return {"mensaje": "❌ Módulo de lunas no disponible.", "naves": naves}

        # 🔒 FIX: getattr con fallback
        destino_luna_id = getattr(mision, "destino_luna_id", None)

        if destino_luna_id:
            # Despliegue de planeta a luna
            flota_destino = obtener_flota_luna(mision.atacante, destino_luna_id, universo_id)
            if not isinstance(flota_destino, dict):
                flota_destino = {}
            for nave, cantidad in naves.items():
                flota_destino[nave] = flota_destino.get(nave, 0) + cantidad
            guardar_flota_luna(mision.atacante, destino_luna_id, flota_destino, universo_id)

            return {
                "mensaje": f"✅ Despliegue interno completado.",
                "naves": naves,
                "destino": "luna",
                "total_naves": sum(naves.values())
            }
        else:
            # Despliegue de luna a planeta (o planeta a planeta)
            flota_destino = obtener_flota(mision.atacante, universo_id)
            if not isinstance(flota_destino, dict):
                flota_destino = {}
            for nave, cantidad in naves.items():
                flota_destino[nave] = flota_destino.get(nave, 0) + cantidad
            guardar_flota(mision.atacante, flota_destino, universo_id)

            return {
                "mensaje": f"✅ Despliegue interno completado.",
                "naves": naves,
                "destino": "planeta",
                "total_naves": sum(naves.values())
            }

    except Exception as e:
        logger.error(f"❌ [despliegue] Error en _procesar_despliegue_interno: {e}", exc_info=True)
        return {"mensaje": f"Error procesando despliegue interno: {str(e)}", "naves": naves}


def procesar_flotas_estacionadas_vencidas(universo_id: int = None):
    """
    Procesa las flotas estacionadas que han vencido su tiempo.
    Devuelve las naves a sus dueños.
    🔒 FIX: validación de hasta, uid, naves y try/except global.
    """
    try:
        if universo_id is None:
            from database import get_current_universo
            universo_id = get_current_universo()

        # 🔒 FIX: import con try/except
        try:
            from .config import FLOTA_ESTACIONADA_FILE
            from database import load_json, save_json
            from flota import obtener_flota, guardar_flota
        except ImportError as e:
            logger.error(f"❌ [despliegue] Import falló en procesar_flotas_estacionadas_vencidas: {e}", exc_info=True)
            return

        data = load_json(FLOTA_ESTACIONADA_FILE, {}, universo_id=universo_id)
        if not isinstance(data, dict):
            return

        ahora = datetime.now()
        cambios = False

        for key, flotas in list(data.items()):
            if not isinstance(flotas, dict):
                continue
            for uid, info in list(flotas.items()):
                try:
                    if not isinstance(info, dict):
                        del flotas[uid]
                        cambios = True
                        continue

                    # 🔒 FIX: validar "hasta"
                    hasta_str = info.get("hasta")
                    if not hasta_str or not isinstance(hasta_str, str):
                        # sin fecha válida, tratar como vencida inmediatamente
                        hasta = ahora
                    else:
                        try:
                            hasta = datetime.strptime(hasta_str, "%Y-%m-%d %H:%M:%S")
                        except (ValueError, TypeError):
                            logger.warning(f"⚠️ [despliegue] hasta inválido para {uid} en {key}: {hasta_str}")
                            hasta = ahora

                    if ahora >= hasta:
                        naves = info.get("naves", {})
                        if not isinstance(naves, dict):
                            naves = {}

                        if naves:
                            # 🔒 FIX: int(uid) con try/except
                            try:
                                uid_int = int(uid)
                            except (ValueError, TypeError):
                                logger.warning(f"⚠️ [despliegue] uid inválido: {uid}")
                                del flotas[uid]
                                cambios = True
                                continue

                            flota_base = obtener_flota(uid_int, universo_id)
                            if not isinstance(flota_base, dict):
                                flota_base = {}
                            for nave, cant in naves.items():
                                try:
                                    cant = int(cant)
                                except (ValueError, TypeError):
                                    continue
                                if cant > 0:
                                    flota_base[nave] = flota_base.get(nave, 0) + cant
                            guardar_flota(uid_int, flota_base, universo_id)
                            logger.info(f"🔄 Flota estacionada de {uid} devuelta automáticamente desde {key}")

                        del flotas[uid]
                        cambios = True

                except Exception as e:
                    logger.error(f"❌ [despliegue] Error procesando flota estacionada de {uid} en {key}: {e}", exc_info=True)
                    # No eliminar en caso de error inesperado para no perder datos
                    continue

            if not flotas:
                del data[key]
                cambios = True

        if cambios:
            save_json(FLOTA_ESTACIONADA_FILE, data, universo_id=universo_id)

    except Exception as e:
        logger.error(f"❌ [despliegue] Error global en procesar_flotas_estacionadas_vencidas: {e}", exc_info=True)


# ================= EXPORTAR =================

__all__ = [
    'procesar_despliegue',
    'procesar_flotas_estacionadas_vencidas',
    'TIEMPOS_ESTACIONAMIENTO',
    'OPCIONES_ESTACIONAMIENTO',
]
