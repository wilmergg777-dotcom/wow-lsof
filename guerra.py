"""
Manejo de estado de misiones.
🔒 FIX: marcar_retirada sin doble asignación + sin doble avanzar_a_vuelta
🔒 FIX: marcar_retirada tolera fase=VUELTA (no crashea con ValueError)
🔒 FIX: validación de tipo en naves_supervivientes
🔒 FIX: validación de tiempo_vuelta (positivo, numérico)
🔒 FIX: try/except en métodos públicos
🔒 FIX: logger central (setup_module_logger)
🔒 FIX: excepción custom EstadoMisionError
🔒 FIX: añadido __all__
"""

import logging
from typing import Dict, Optional, Any
from datetime import datetime, timedelta

from log_config import setup_module_logger
logger = setup_module_logger(__name__)

from .modelos import Mision, EstadoMision, FaseMision


# ================= EXCEPCIÓN CUSTOM =================

class EstadoMisionError(Exception):
    """Excepción para errores de transición de estado de misión."""
    pass


# ================= HELPERS =================

def _validar_naves_dict(naves) -> Dict[str, int]:
    """
    🔒 FIX: valida y normaliza un dict de naves.
    Retorna dict {str: int} con solo cantidades positivas.
    Si el input es inválido, retorna {}.
    """
    if not isinstance(naves, dict):
        logger.warning(f"⚠️ [estado] naves inválidas: {type(naves).__name__}")
        return {}
    resultado = {}
    for nave, cant in naves.items():
        try:
            cant_int = int(cant)
        except (ValueError, TypeError):
            continue
        if cant_int > 0:
            resultado[str(nave)] = cant_int
    return resultado


def _validar_tiempo_vuelta(mision: Mision) -> int:
    """🔒 FIX: valida que tiempo_vuelta sea numérico positivo."""
    try:
        tiempo = getattr(mision, "tiempo_vuelta", None)
        if tiempo is None:
            logger.warning("⚠️ [estado] mision.tiempo_vuelta es None, usando 0")
            return 0
        tiempo_int = int(tiempo)
        if tiempo_int < 0:
            logger.warning(f"⚠️ [estado] tiempo_vuelta negativo ({tiempo_int}), usando 0")
            return 0
        return tiempo_int
    except (ValueError, TypeError) as e:
        logger.error(f"❌ [estado] tiempo_vuelta inválido: {e}")
        return 0


# ================= CLASE PRINCIPAL =================

class MisionStateManager:
    """Gestiona el estado de una misión de manera segura."""

    def __init__(self, mision: Mision):
        if not isinstance(mision, Mision):
            raise TypeError(
                f"MisionStateManager espera una Mision, recibió {type(mision).__name__}"
            )
        self._mision = mision

    @property
    def mision(self) -> Mision:
        return self._mision

    # ================= VERIFICACIONES =================

    def puede_completar_ida(self, ahora: Optional[datetime] = None) -> bool:
        """
        Verifica si la misión está lista para completar la fase de ida.
        """
        try:
            if not self._mision.esta_en_vuelo or not self._mision.esta_en_ida():
                return False
            if self._mision.es_retirada:
                return False
            # 🔒 FIX: `ahora is not None` explícito (aunque datetime nunca es falsy)
            momento = ahora if ahora is not None else datetime.now()
            return momento >= self._mision.fin_ida
        except Exception as e:
            logger.error(f"❌ [estado] Error en puede_completar_ida: {e}", exc_info=True)
            return False

    def puede_completar_vuelta(self, ahora: Optional[datetime] = None) -> bool:
        """
        Verifica si la misión está lista para completar la fase de vuelta.
        """
        try:
            if not self._mision.esta_en_vuelo or not self._mision.esta_en_vuelta():
                return False
            momento = ahora if ahora is not None else datetime.now()
            return momento >= self._mision.fin_vuelta
        except Exception as e:
            logger.error(f"❌ [estado] Error en puede_completar_vuelta: {e}", exc_info=True)
            return False

    # ================= TRANSICIONES =================

    def avanzar_a_vuelta(self, naves_supervivientes: Dict[str, int]):
        """
        Avanza la misión a la fase de vuelta.

        Args:
            naves_supervivientes: dict {nombre_nave: cantidad} de naves que vuelven

        Raises:
            EstadoMisionError: si la misión no está en vuelo o no está en fase de ida.
        """
        try:
            if not self._mision.esta_en_vuelo or not self._mision.esta_en_ida():
                raise EstadoMisionError(
                    "Solo se puede avanzar a vuelta desde la fase de ida "
                    f"(estado actual: {getattr(self._mision, 'estado', '?')}, "
                    f"fase actual: {getattr(self._mision, 'fase', '?')})"
                )

            # 🔒 FIX: validar naves
            naves_limpias = _validar_naves_dict(naves_supervivientes)

            ahora = datetime.now()
            self._mision.fase = FaseMision.VUELTA
            self._mision.naves_vuelta = naves_limpias

            # 🔒 FIX: validar tiempo_vuelta
            tiempo = _validar_tiempo_vuelta(self._mision)
            fin_vuelta = ahora + timedelta(seconds=tiempo)
            self._mision.fin_vuelta = fin_vuelta

            logger.debug(
                f"🔄 Misión {getattr(self._mision, 'id', '?')} avanzada a VUELTA "
                f"(fin: {fin_vuelta.strftime('%H:%M:%S')})"
            )
        except EstadoMisionError:
            raise
        except Exception as e:
            logger.error(f"❌ [estado] Error en avanzar_a_vuelta: {e}", exc_info=True)
            raise EstadoMisionError(f"Error avanzando a vuelta: {e}") from e

    def marcar_completada(self, resultado: Optional[Dict] = None):
        """
        Marca la misión como completada.

        Args:
            resultado: dict opcional con el resultado de la misión
        """
        try:
            # 🔒 FIX: validación de transición
            if getattr(self._mision, "estado", None) == EstadoMision.COMPLETADA:
                logger.warning(
                    f"⚠️ [estado] Misión {getattr(self._mision, 'id', '?')} "
                    f"ya estaba completada, ignorando."
                )
                return

            self._mision.estado = EstadoMision.COMPLETADA
            if resultado:
                if not isinstance(resultado, dict):
                    logger.warning(f"⚠️ [estado] resultado no es dict: {type(resultado).__name__}")
                    resultado = {"raw": str(resultado)}
                self._mision.resultado = resultado

            logger.debug(
                f"✅ Misión {getattr(self._mision, 'id', '?')} marcada como COMPLETADA"
            )
        except Exception as e:
            logger.error(f"❌ [estado] Error en marcar_completada: {e}", exc_info=True)

    def marcar_retirada(self):
        """
        Marca la misión como retirada (virar naves).

        🔒 FIX: ya no hace doble asignación ni doble avanzar_a_vuelta.
        Si la misión ya está en fase de VUELTA, solo actualiza naves_vuelta.
        Si está en fase de IDA, delega en avanzar_a_vuelta.
        """
        try:
            if getattr(self._mision, "es_retirada", False):
                logger.warning(
                    f"⚠️ [estado] Misión {getattr(self._mision, 'id', '?')} "
                    f"ya estaba retirada, ignorando."
                )
                return

            self._mision.es_retirada = True

            # 🔒 FIX: obtener naves y validar
            try:
                naves_dict = self._mision.naves.to_dict()
            except Exception as e:
                logger.error(f"❌ [estado] No se pudo leer mision.naves: {e}", exc_info=True)
                naves_dict = {}

            naves_limpias = _validar_naves_dict(naves_dict)

            # 🔒 FIX: detectar fase para evitar ValueError
            fase_actual = getattr(self._mision, "fase", None)

            if fase_actual == FaseMision.VUELTA:
                # Ya está en vuelta: solo actualizar naves_vuelta
                self._mision.naves_vuelta = naves_limpias
                logger.debug(
                    f"🔄 Misión {getattr(self._mision, 'id', '?')} retirada "
                    f"en fase de VUELTA (naves actualizadas)"
                )
            else:
                # Está en ida: delegar en avanzar_a_vuelta (que hará la validación)
                self.avanzar_a_vuelta(naves_limpias)

            logger.debug(
                f"🔙 Misión {getattr(self._mision, 'id', '?')} marcada como RETIRADA"
            )
        except EstadoMisionError:
            raise
        except Exception as e:
            logger.error(f"❌ [estado] Error en marcar_retirada: {e}", exc_info=True)
            raise EstadoMisionError(f"Error marcando retirada: {e}") from e


# ================= EXPORTAR =================

__all__ = [
    'MisionStateManager',
    'EstadoMisionError',
]
